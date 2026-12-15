"""Guias de Marcha (novo sistema) — Pedido de autorização para utilização de Viatura Própria (VP).

O mesmo pedido e os mesmos documentos do antigo pedido de VAP, com o pessoal transportado inserido pessoa a pessoa.
As vistas são genéricas: servem a Área Individual, a Secretaria de Comando e as secretarias das subunidades."""
from decimal import Decimal

from django import forms
from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string

from modulos.administracao.models import ValorKmVAP
from modulos.gestao.guias_de_marcha import identificacao_pessoa, pessoas_guia_de_marcha
from modulos.pessoas.vinculadas.models import (
    GuiaDeMarchaPedidoVP, GuiaDeMarchaPedidoVPTransportado, PessoaVinculada,
)

VIA_VP = 'VP'
MOTIVOS_FORMULARIO = (  # como no pedido de VAP: a opção 1 (imposição de serviço) não é escolhida pelo requerente
    (2, 'Colocação ou transferência com mudança de residência do agregado familiar (100% do Abono)'),
    (3, 'Colocação ou transferência sem mudança de residência do agregado familiar (50% do Abono)'),
    (4, 'Frequência de Curso ou Estágio de duração superior a 60 dias (50% do Abono)'),
    (5, 'Diligência de duração superior a 60 dias (50% do Abono)'),
    (6, 'Outros motivos não previstos nas alíneas anteriores e do interesse do Utente (20% do Abono)'),
)


def guia_tem_vp(guia):
    return guia.via == VIA_VP


def distancia_km(vp_ou_guia, distancia_manual=None):
    guia = getattr(vp_ou_guia, 'guia', vp_ou_guia)
    if distancia_manual:
        return distancia_manual
    distancia = getattr(getattr(guia.destino, 'distancia_vap', None), 'distancia', None)
    return distancia or 0


def valores_km():
    return {v.motivo_codigo: v.valor for v in ValorKmVAP.objects.all() if v.motivo_codigo}


def valor_estimado(vp):
    """Distância × n.º de transportados (com o requerente) × valor ao km do motivo; a dobrar se for ida e volta."""
    if not vp or not vp.codigo_motivo:
        return None
    valor = valores_km().get(vp.codigo_motivo)
    if valor is None:
        return None
    total = Decimal(distancia_km(vp, vp.distancia_manual)) * vp.contar_transportados() * valor
    return (total * 2 if vp.ida_volta else total).quantize(Decimal('0.01'))


class GuiaDeMarchaPedidoVPForm(forms.ModelForm):
    motivo = forms.TypedChoiceField(choices=MOTIVOS_FORMULARIO, coerce=int, required=False, label='Descrição do motivo',
                                    widget=forms.RadioSelect(attrs={'class': 'form-check-input gm-vp-motivo'}))

    class Meta:
        model = GuiaDeMarchaPedidoVP
        fields = ['despacho', 'matricula', 'ida_volta', 'nr_gesdoc', 'distancia_manual']
        widgets = {
            'despacho': forms.TextInput(attrs={'class': 'form-control gm-doc-input', 'autocomplete': 'off'}),
            'matricula': forms.TextInput(attrs={'class': 'form-control gm-doc-input text-uppercase', 'autocomplete': 'off',
                                                'placeholder': 'Ex.: 69-IM-42'}),
            'ida_volta': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'gm-vp-ida-volta'}),
            'nr_gesdoc': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'distancia_manual': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'id': 'gm-vp-distancia-manual'}),
        }

    def __init__(self, *args, guia=None, permitir_distancia=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.guia = guia
        if not permitir_distancia:
            del self.fields['distancia_manual']
        self.fields['matricula'].required = True
        self.fields['matricula'].error_messages['required'] = 'Indique a matrícula da viatura.'
        self.fields['matricula'].widget.attrs['required'] = 'required'
        if self.instance.pk:
            self.fields['motivo'].initial = self.instance.opcao
        if guia is not None and not self.instance.despacho and guia.em_virtude_de:
            # O despacho que autoriza a marcha é, em regra, o «Em virtude de (a)» da Guia de Marcha
            self.initial['despacho'] = guia.em_virtude_de
        # os transportados já gravados continuam escolhíveis mesmo que tenham deixado de estar Ativos/Adidos
        self.pessoas_validas = pessoas_guia_de_marcha(
            incluir=list(self.instance.transportados.values_list('pessoa_id', flat=True)) if self.instance.pk else None)
        self.transportados = []

    def full_clean(self):
        super().full_clean()
        for nome in self.errors:  # campos com erro assinalados na folha
            if nome in self.fields:
                w = self.fields[nome].widget
                w.attrs['class'] = (w.attrs.get('class', '') + ' is-invalid').strip()

    def clean_matricula(self):
        return (self.cleaned_data.get('matricula') or '').strip().upper()

    def clean(self):
        dados = super().clean()
        ids = self.data.getlist('transportado_pessoa')
        guias = self.data.getlist('transportado_guia')
        linhas = []
        for i, valor in enumerate(ids):
            if str(valor).isdigit() and int(valor) not in [p for p, _ in linhas]:
                linhas.append((int(valor), (guias[i] if i < len(guias) else '').strip()[:50]))
        if len(linhas) > GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS:
            self.add_error(None, 'No máximo {} utentes transportados.'.format(GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS))
            linhas = linhas[:GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS]
        if self.guia is not None:
            linhas = [(p, g) for p, g in linhas if p != self.guia.titular_id]  # o requerente já conta
        validas = {p.pk: p for p in self.pessoas_validas.filter(pk__in=[p for p, _ in linhas])}
        self.transportados = [(validas[p], g) for p, g in linhas if p in validas]
        return dados

    @transaction.atomic
    def save(self, criado_por=None):
        vp = super().save(commit=False)
        if not vp.pk:
            vp.guia = self.guia
            vp.criado_por = criado_por
        motivo = self.cleaned_data.get('motivo')
        for numero, _codigo in GuiaDeMarchaPedidoVP.MOTIVOS:
            if numero != 1:  # a opção 1 não se mexe aqui
                setattr(vp, 'opcao_{}'.format(numero), numero == motivo)
        vp.save()
        vp.transportados.all().delete()
        GuiaDeMarchaPedidoVPTransportado.objects.bulk_create([
            GuiaDeMarchaPedidoVPTransportado(pedido=vp, ordem=o, pessoa=p, guia_texto=g)
            for o, (p, g) in enumerate(self.transportados)
        ])
        return vp


# ------------------------------------------------------------------ Vistas genéricas
# «ctx» (dicionário) de cada contexto:
#   base: 'ai' | 'comando' | 'secretaria'; area: área da secretaria (subunidades)
#   urls: {'voltar', 'form', 'apagar', 'imprimir', 'autorizacao'}; sempre_editavel: bool; permitir_distancia: bool

TEMPLATES_FORM = {
    'ai': 'gestao/guias_de_marcha/vp/form_ai.html',
    'comando': 'gestao/guias_de_marcha/vp/form_comando.html',
    'secretaria': 'gestao/guias_de_marcha/vp/form_secretaria.html',
}


def _vp_da_guia(guia):
    return GuiaDeMarchaPedidoVP.objects.filter(guia=guia).first()


def vp_formulario(request, guia, ctx):
    if not guia_tem_vp(guia):
        raise Http404('A Guia de Marcha não é em Viatura Própria (VP).')
    vp = _vp_da_guia(guia)
    editavel = vp is None or vp.pode_ser_alterado or ctx.get('sempre_editavel')
    form = GuiaDeMarchaPedidoVPForm((request.POST or None) if editavel else None, instance=vp, guia=guia,
                                    permitir_distancia=ctx.get('permitir_distancia', False))
    if request.method == 'POST' and editavel and form.is_valid():
        form.save(criado_por=request.user)
        return HttpResponseRedirect(ctx['urls']['form'] + '?gravado=1')

    if request.method == 'POST':
        transportados = [{'pessoa': p.pk, 'guia': g} for p, g in form.transportados]
    elif vp:
        transportados = [{'pessoa': t.pessoa_id, 'guia': t.guia_texto} for t in vp.transportados.order_by('ordem')]
    else:
        transportados = []
    distancia = getattr(getattr(guia.destino, 'distancia_vap', None), 'distancia', None)
    contexto = {
        'guia': guia, 'vp': vp, 'form': form, 'editavel': editavel, 'ctx': ctx, 'urls': ctx['urls'],
        'pessoas': [{'id': p.pk, 'text': identificacao_pessoa(p)} for p in form.pessoas_validas],
        'transportados': transportados,
        'maximo_transportados': GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS,
        'calculo': {
            'distancia': (vp.distancia_manual if vp and vp.distancia_manual else distancia) or 0,
            'valores': {codigo: float(valor) for codigo, valor in valores_km().items()},
            'codigos': {numero: codigo for numero, codigo in GuiaDeMarchaPedidoVP.MOTIVOS},
        },
        'distancia_destino': distancia,
        'gravado': request.GET.get('gravado') == '1',
        'outros': getattr(guia.titular.user, 'pessoa_vinculada_outros_dados', None),
    }
    template = TEMPLATES_FORM[ctx['base']]
    if ctx['base'] == 'secretaria':
        from modulos.gestao.templates_secretarias import render_secretaria
        return render_secretaria(request, template, contexto, area=ctx['area'])
    return render(request, template, contexto)


def vp_apagar(request, guia, ctx):
    vp = _vp_da_guia(guia)
    if vp is None:
        raise Http404()
    pode = vp.pode_ser_alterado or ctx.get('sempre_editavel')
    if request.method == 'POST':
        if pode:
            vp.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar pedido de VP',
        'pergunta': 'Tem a certeza que pretende apagar o pedido de utilização de Viatura Própria da Guia de Marcha n.º {}?'.format(
            guia.numero_ano),
        'bloquear': not pode,
        'aviso': '' if pode else 'O pedido já está «{}» na Secção Financeira e não pode ser apagado.'.format(vp.estado),
        'action_url': ctx['urls']['apagar'],
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def vp_imprimir(request, guia, ctx):
    vp = _vp_da_guia(guia)
    if vp is None:
        raise Http404()
    return render(request, 'gestao/guias_de_marcha/vp/imprimir.html', {
        'vap': vp, 'valor_km': ValorKmVAP.objects.all(), 'quantidade_transportados': vp.contar_transportados(),
        'urls': ctx['urls'],
    })


def vp_autorizacao(request, guia, ctx):
    return render(request, 'gestao/guias_de_marcha/vp/autorizacao_proprietario.html', {
        'guia_marcha': GuiaDeMarchaPedidoVP(guia=guia).guia_marcha, 'urls': ctx['urls'],
    })


# ------------------------------------------------------------------ Secção Financeira (SecLog)
import copy  # noqa: E402

from modulos.gestao.guias_de_marcha import TitularChoiceField  # noqa: E402

CAMPOS_CONTA_CORRENTE = [
    'distancia_manual', 'nr_gesdoc', 'ida_volta', 'data_regresso_gm', 'despacho', 'matricula',
    'opcao_1', 'opcao_2', 'opcao_3', 'opcao_4', 'opcao_5', 'opcao_6',
    'data', 'estado', 'data_estado', 'conta_corrente', 'observacoes',
]


def _copiar_widgets(form, origem):
    """Usa os widgets do formulário do antigo pedido de VAP (o documento da conta corrente é o mesmo)."""
    for nome, campo in origem.base_fields.items():
        if nome in form.fields:
            form.fields[nome].widget = copy.deepcopy(campo.widget)
            form.fields[nome].label = campo.label
            if hasattr(form.fields[nome], 'choices'):
                # as opções são as do campo novo (ex.: pessoal Ativo e Adido com subunidade), não as do formulário antigo
                form.fields[nome].widget.choices = form.fields[nome].choices


class GuiaDeMarchaPedidoVPEstadoForm(forms.ModelForm):
    """Modal da Financeira: estado, data e observações."""

    class Meta:
        model = GuiaDeMarchaPedidoVP
        fields = ['estado', 'data_estado', 'observacoes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from modulos.gestao.forms import GuiasMarchaPedidoVAPEstadoModalForm
        _copiar_widgets(self, GuiasMarchaPedidoVAPEstadoModalForm)
        self.fields['data_estado'].input_formats = ['%d/%m/%Y', '%Y-%m-%d']


class GuiaDeMarchaPedidoVPContaCorrenteForm(forms.ModelForm):
    """Validação da conta corrente: os mesmos campos do antigo pedido de VAP (transporta_1..6 = lista de transportados)."""

    class Meta:
        model = GuiaDeMarchaPedidoVP
        fields = CAMPOS_CONTA_CORRENTE

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        pessoas = pessoas_guia_de_marcha(
            incluir=list(self.instance.transportados.values_list('pessoa_id', flat=True)) if self.instance.pk else None)
        # As 6 listas mostram as mesmas pessoas: as opções constroem-se uma só vez (e não uma consulta por lista)
        opcoes = [('', '---------')] + [(p.pk, identificacao_pessoa(p)) for p in pessoas]
        transportados = list(self.instance.transportados.order_by('ordem')) if self.instance.pk else []
        for n in range(1, GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS + 1):
            atual = transportados[n - 1] if n <= len(transportados) else None
            self.fields['transporta_{}'.format(n)] = TitularChoiceField(
                queryset=pessoas, required=False, label=False, initial=atual.pessoa_id if atual else None)
            self.fields['guia_marcha_transporta_{}'.format(n)] = forms.CharField(
                required=False, max_length=50, label=False, initial=atual.guia_texto if atual else '')
        from modulos.gestao.forms import GuiasMarchaPedidoVAPContaCorrenteForm
        _copiar_widgets(self, GuiasMarchaPedidoVAPContaCorrenteForm)
        for n in range(1, GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS + 1):
            self.fields['transporta_{}'.format(n)].widget.choices = opcoes
            # a GM do transportado é texto livre no novo modelo (no antigo era uma lista das guias antigas)
            self.fields['guia_marcha_transporta_{}'.format(n)].widget = forms.TextInput(
                attrs={'class': 'guia_marcha_transporta_{}_individual'.format(n), 'autocomplete': 'off', 'style': 'width:100%;'})
        for nome in ('data', 'data_estado', 'data_regresso_gm'):
            if nome in self.fields:
                self.fields[nome].input_formats = ['%d/%m/%Y', '%Y-%m-%d']

    @transaction.atomic
    def save(self, commit=True):
        vp = super().save()
        vp.transportados.all().delete()
        linhas, vistos = [], set()
        for n in range(1, GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS + 1):
            pessoa = self.cleaned_data.get('transporta_{}'.format(n))
            if pessoa and pessoa.pk not in vistos and pessoa.pk != vp.guia.titular_id:
                vistos.add(pessoa.pk)
                linhas.append(GuiaDeMarchaPedidoVPTransportado(
                    pedido=vp, ordem=len(linhas), pessoa=pessoa,
                    guia_texto=(self.cleaned_data.get('guia_marcha_transporta_{}'.format(n)) or '')[:50]))
        GuiaDeMarchaPedidoVPTransportado.objects.bulk_create(linhas)
        if hasattr(vp, '_cache_transportados'):
            del vp._cache_transportados
        return vp
