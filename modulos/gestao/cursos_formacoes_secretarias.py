"""Cursos/Formações nas secretarias das subunidades (CCS, CompGE, BTm e subunidades do BTm).

Todas usam os mesmos templates (gestao/comum/gestao_efetivos/cursos_formacoes/secretarias/) e estas
views genéricas; cada secretaria só difere na configuração (AREAS). As views de cada módulo
(views_ccs.py, views_btm.py, ...) mantêm os URLs e as permissões e delegam aqui.
"""
import re
from datetime import date, timedelta

from django import forms
from django.conf import settings
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone

from modulos.gestao.templates_secretarias import render_secretaria
from modulos.pessoas.vinculadas.models import (
    ControloCursosFormacoes,
    PessoaVinculada,
    PessoaVinculadaOferecimentoCursosFormacoes,
)
from modulos.anos import anos_aplicacao

TEMPLATES = 'gestao/comum/gestao_efetivos/cursos_formacoes/secretarias'
UNIDADE = 'Regimento de Transmissões'
SITUACOES_LISTA = ['Ativo', 'Adido', 'Adido Permanente', 'Soldado Recruta']
SITUACOES_FORM = ['Ativo', 'Adido', 'Adido Permanente']
DIAS_LIMITE_SIG_FORM = 61      # limite SIG-Form = início do curso - 61 dias
TOLERANCIA_PRAZO = 15          # no ano atual, mostra também até D + 15

DESPACHO = (
    ("", ""),
    ("Deferimento", "Deferimento"),
    ("Indeferimento", "Indeferimento"),
    ("Condicionado", "Condicionado"),
)

# Características de cada secretaria
AREAS = {
    'ccs': {'subunidades': ['CCS'], 'situacoes_form': ['Ativo'], 'sem_formacao': True, 'btm': False},
    'compge': {'subunidades': ['CompGE'], 'situacoes_form': SITUACOES_FORM, 'sem_formacao': False, 'btm': False},
    'btm': {'subunidades': ['BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'], 'situacoes_form': SITUACOES_FORM, 'sem_formacao': False, 'btm': True},
    'btm_ccs': {'subunidades': ['BTm/CCS'], 'situacoes_form': SITUACOES_FORM, 'sem_formacao': False, 'btm': False},
    'btm_ctm': {'subunidades': ['BTm/CTm'], 'situacoes_form': SITUACOES_FORM, 'sem_formacao': False, 'btm': False},
    'btm_ctmap': {'subunidades': ['BTm/CTmAp'], 'situacoes_form': SITUACOES_FORM, 'sem_formacao': False, 'btm': False},
}

SUFIXOS_URL = {
    'lista': '',
    'oferecimento': '_oferecimento',
    'pre_requisitos': '_pre_requisitos',
    'individual': '_oferecimento_individual',
    'mod16': '_oferecimento_individual_mod16',
    'oferecimentos': '_oferecimentos_lista',
    'editar': '_oferecimento_individual_editar',
    'apagar': '_oferecimento_individual_apagar',
}

RELACOES_PESSOA = (
    'user',
    'user__pessoa_vinculada_identificacao__situacao_atual',
    'user__pessoa_vinculada_identificacao__situacao_geral',
    'user__pessoa_vinculada_identificacao__posto_categoria_civil',
    'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
    'user__pessoa_vinculada_colocacao__subunidade',
    'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
)


def configuracao(area):
    cfg = dict(AREAS[area])
    prefixo = f'{area}_secretaria_controlo_cursos_formacoes'
    cfg['area'] = area
    cfg['urls'] = {chave: prefixo + sufixo for chave, sufixo in SUFIXOS_URL.items()}
    return cfg


# ---------------------------------------------------------------------------
# Filtros comuns
# ---------------------------------------------------------------------------

def anos_filtro():
    """De 2019 até ao ano atual + 10, do mais baixo para o mais alto."""
    return anos_aplicacao()


def ano_pedido(request, predefinido=None):
    try:
        return int(request.GET.get('ano', ''))
    except ValueError:
        return predefinido or timezone.localdate().year


def filtro_limite_sig_form(ano, hoje):
    """Cursos com limite SIG-Form no ano; no ano atual, também os ainda no prazo ou até D + 15."""
    desvio = timedelta(days=DIAS_LIMITE_SIG_FORM)
    filtro = Q(data_inicio__gte=date(ano, 1, 1) + desvio, data_inicio__lte=date(ano, 12, 31) + desvio)
    if ano == hoje.year:
        filtro |= Q(data_inicio__gte=hoje - timedelta(days=TOLERANCIA_PRAZO) + desvio)
    return filtro


def anotar_prazo(cursos, hoje):
    """curso.prazo: negativo = faltam dias (D - n), 0 = D, positivo = ultrapassado (D + n). Ordena pelo prazo."""
    for curso in cursos:
        curso.prazo = (hoje - curso.data_limite_sig_form).days if curso.data_inicio else None
    cursos.sort(key=lambda c: (c.prazo is None, c.prazo if c.prazo is not None else 0, c.data_inicio or hoje, c.curso or ''))
    return cursos


def linhas_pre_requisitos(texto):
    """Muda de linha depois de «:» e antes de « - » (os hífenes dentro das palavras ficam)."""
    texto = re.sub(r':\s*', ':\n', texto or '')
    texto = re.sub(r'(?:^|\s+)-\s*', '\n- ', texto)
    return [linha.strip() for linha in texto.split('\n') if linha.strip()]


def oferecimentos_area(cfg):
    return PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        user__conta_administrativa=False,
        user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso=UNIDADE,
        user__user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=cfg['subunidades'],
        user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=SITUACOES_LISTA,
    )


# ---------------------------------------------------------------------------
# Formulário do oferecimento (um só para todas as secretarias)
# ---------------------------------------------------------------------------

class OferecimentoCursoForm(forms.ModelForm):
    data_oferecimento = forms.DateField(
        required=True, input_formats=['%Y-%m-%d', *settings.DATE_INPUT_FORMATS],
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'), label='Data do requerimento')
    preenche_pre_requisitos = forms.BooleanField(
        required=False, label='O militar/civil preenche os pré-requisitos? (se o curso os tiver)')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, label='Proposta despacho')
    observacoes = forms.CharField(required=False, max_length=255, label='Observações')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = ['user', 'data_oferecimento', 'nr_mod16', 'preenche_pre_requisitos', 'despacho', 'prioridade', 'observacoes']

    def __init__(self, *args, cfg, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.curso = curso or self.instance.curso
        pessoas = PessoaVinculada.objects.filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso=UNIDADE,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=cfg['subunidades'],
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=cfg['situacoes_form'],
        )
        if cfg['sem_formacao']:
            pessoas = pessoas.filter(Q(user__pessoa_vinculada_identificacao__em_formacao=False)
                                     | Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True))
        filtro = Q(pk__in=pessoas.values('pk'))
        if self.instance.user_id:
            filtro |= Q(pk=self.instance.user_id)  # ao editar, a pessoa do oferecimento mantém-se na lista
        campo = self.fields['user']
        campo.label = 'Militar/Civil'
        campo.queryset = (
            PessoaVinculada.objects.filter(filtro)
            .select_related(*RELACOES_PESSOA)
            .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                      'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
        )
        campo.widget.attrs.update({'class': 'form-select', 'data-pessoa': '1'})
        self.fields['nr_mod16'].widget.attrs['autocomplete'] = 'off'
        # Só o BTm propõe despacho, prioridade e observações (nas outras ficam como estão)
        if not cfg['btm']:
            for nome in ('despacho', 'prioridade', 'observacoes'):
                del self.fields[nome]

    def save(self, commit=True):
        oferecimento = super().save(commit=False)
        if not oferecimento.curso_id:
            oferecimento.curso = self.curso
        if commit:
            oferecimento.save()
        return oferecimento


# ---------------------------------------------------------------------------
# Views genéricas
# ---------------------------------------------------------------------------

def lista(request, area):
    cfg = configuracao(area)
    hoje = timezone.localdate()
    ano = ano_pedido(request)
    cursos = ControloCursosFormacoes.objects.filter(filtro_limite_sig_form(ano, hoje), aprovado=True)
    contagens = dict(
        oferecimentos_area(cfg).filter(curso__in=cursos)
        .values('curso_id').annotate(total=Count('id')).values_list('curso_id', 'total')
    )
    cursos = list(cursos)
    for curso in cursos:
        curso.total_oferecimentos = contagens.get(curso.pk, 0)
    contexto = {'cfg': cfg, 'cursos_formacoes': anotar_prazo(cursos, hoje), 'ano': ano, 'anos': anos_filtro(), 'hoje': hoje}
    return render_secretaria(request, f'{TEMPLATES}/lista.html', contexto, area=area)


def lista_oferecimentos(request, area):
    cfg = configuracao(area)
    hoje = timezone.localdate()
    curso_escolhido = None
    get_curso = request.GET.get('curso') or ''
    if get_curso.isdigit():
        curso_escolhido = ControloCursosFormacoes.objects.filter(pk=int(get_curso)).first()
    # Vindo de um curso, o ano é o do início desse curso
    predefinido = curso_escolhido.data_inicio.year if curso_escolhido and curso_escolhido.data_inicio else None
    ano = ano_pedido(request, predefinido) if 'ano' in request.GET else (predefinido or hoje.year)

    oferecimentos = (
        oferecimentos_area(cfg)
        .filter(curso__data_inicio__year=ano)
        .select_related('curso', *[f'user__{r}' for r in RELACOES_PESSOA])
        .order_by('curso__data_inicio', 'curso__curso', 'prioridade', 'data_oferecimento')
    )
    if curso_escolhido:
        oferecimentos = oferecimentos.filter(curso=curso_escolhido)
    contexto = {
        'cfg': cfg, 'hoje': hoje, 'ano': ano, 'anos': anos_filtro(),
        'cursos': ControloCursosFormacoes.objects.filter(data_inicio__year=ano, aprovado=True).order_by('data_inicio', 'curso'),
        'curso_escolhido': curso_escolhido, 'oferecimentos': oferecimentos,
    }
    return render_secretaria(request, f'{TEMPLATES}/lista_oferecimentos.html', contexto, area=area)


def pre_requisitos(request, area, pk):
    curso = get_object_or_404(ControloCursosFormacoes, id=pk)
    html = render_to_string('gestao/comum/gestao_efetivos/cursos_formacoes/modals/_pre_requisitos.html', {
        'curso': curso, 'linhas': linhas_pre_requisitos(curso.pre_requisitos),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def _modal_oferecimento(request, cfg, curso=None, oferecimento=None):
    if request.method == 'POST':
        form = OferecimentoCursoForm(request.POST, cfg=cfg, curso=curso, instance=oferecimento)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Oferecimento guardado.'})
    else:
        form = OferecimentoCursoForm(cfg=cfg, curso=curso, instance=oferecimento)
    html = render_to_string(f'{TEMPLATES}/modals/_oferecimento_form.html', {
        'cfg': cfg, 'form': form, 'curso': form.curso, 'oferecimento': oferecimento,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def oferecimento_adicionar(request, area, pk):
    curso = get_object_or_404(ControloCursosFormacoes, id=pk)
    return _modal_oferecimento(request, configuracao(area), curso=curso)


def oferecimento_editar(request, area, pk):
    cfg = configuracao(area)
    oferecimento = get_object_or_404(oferecimentos_area(cfg).select_related('curso'), id=pk)
    return _modal_oferecimento(request, cfg, oferecimento=oferecimento)


def oferecimento_apagar(request, area, pk):
    cfg = configuracao(area)
    oferecimento = get_object_or_404(
        oferecimentos_area(cfg).select_related('curso', *[f'user__{r}' for r in RELACOES_PESSOA]), id=pk)
    if request.method == 'POST':
        oferecimento.delete()
        return JsonResponse({'success': True, 'message': 'Oferecimento apagado.'})
    html = render_to_string(f'{TEMPLATES}/modals/_oferecimento_apagar.html', {'cfg': cfg, 'oferecimento': oferecimento}, request=request)
    return JsonResponse({'success': False, 'html': html})


def oferecimento_individual(request, area, pk):
    """Documento do oferecimento (para imprimir), num separador próprio."""
    oferecimento = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk)
    return render(request, 'gestao/comum/gestao_efetivos/cursos_formacoes/oferecimento.html', {
        'individual': 1, 'oferecimento_individual': oferecimento, 'cfg': configuracao(area),
    })


def oferecimento_mod16(request, area, pk):
    oferecimento = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk)
    return render(request, 'gestao/comum/gestao_efetivos/cursos_formacoes/modelo16.html', {
        'oferecimento_individual': oferecimento,
    })
