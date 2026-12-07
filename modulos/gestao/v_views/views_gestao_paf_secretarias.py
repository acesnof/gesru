"""Provas de Aptidão Física (PAF) nas secretarias das subunidades (CCS, CompGE, BTm e companhias do BTm) e na SecPes.

Uma só implementação para todas as áreas (antes eram sete cópias). As subunidades veem o seu pessoal ativo e o
perfil PAF de cada um no ano/semestre; só podem adicionar o perfil (dispensa e observações da subunidade) e
corrigir esses dois campos. Os resultados (realização, data, classificação, observações da EFM) são da EFM/SOIS
e aqui aparecem só para consulta.
"""
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaGestaoPAF
from modulos.anos import anos_aplicacao

# área -> (subunidades que vê, prefixo dos nomes dos URLs)
AREAS = {
    'ccs': (['CCS'], 'ccs_secretaria_gestao_paf'),
    'compge': (['CompGE'], 'compge_secretaria_gestao_paf'),
    'btm': (['BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'], 'btm_secretaria_gestao_paf'),
    'btm_ccs': (['BTm/CCS'], 'btm_ccs_secretaria_gestao_paf'),
    'btm_ctm': (['BTm/CTm'], 'btm_ctm_secretaria_gestao_paf'),
    'btm_ctmap': (['BTm/CTmAp'], 'btm_ctmap_secretaria_gestao_paf'),
    'em_secpes': (['CCS', 'CompGE', 'BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'], 'em_secpes_pessoal_gestao_paf'),
}


class PerfilPAFSubunidadeForm(forms.ModelForm):
    """Só os campos da subunidade: nunca toca nos resultados da EFM."""

    class Meta:
        model = PessoaVinculadaGestaoPAF
        fields = ['user', 'ano', 'semestre', 'dispensa', 'observacoes_subunidade']
        widgets = {
            'user': forms.HiddenInput(), 'ano': forms.HiddenInput(), 'semestre': forms.HiddenInput(),
            'observacoes_subunidade': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {'dispensa': 'Dispensado', 'observacoes_subunidade': 'Observações da subunidade'}


def _ano_semestre(request):
    ano = (request.GET.get('ano') or request.POST.get('ano') or '').strip()
    semestre = (request.GET.get('semestre') or request.POST.get('semestre') or '').strip()
    hoje = timezone.localdate()
    ano = int(ano) if ano.isdigit() else hoje.year
    if semestre not in ('1', '2'):
        semestre = '1' if hoje.month <= 6 else '2'  # semestre em que estamos
    return ano, semestre


def _pessoal(subunidades):
    return (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
        )
        .select_related(
            'user', 'user__pessoa_vinculada_foto', 'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__username')
    )


def atribuir_em_massa(request, area):
    """POST da própria página: cria o perfil PAF (ano/semestre) a cada militar selecionado que ainda não o tem."""
    subunidades, _ = AREAS[area]
    ano, semestre = _ano_semestre(request)
    ids = {int(x) for v in request.POST.getlist('users') for x in v.split(',') if x.isdigit()}
    permitidos = set(_pessoal(subunidades).filter(user_id__in=ids).values_list('user_id', flat=True))
    existentes = set(PessoaVinculadaGestaoPAF.objects.filter(
        user_id__in=permitidos, ano=str(ano), semestre=str(semestre)).values_list('user_id', flat=True))
    observacoes = (request.POST.get('observacoes_subunidade') or '').strip()[:255]
    dispensa = request.POST.get('dispensa') in ('on', '1', 'true')
    novos = [PessoaVinculadaGestaoPAF(user_id=uid, ano=str(ano), semestre=str(semestre), dispensa=dispensa,
                                      observacoes_subunidade=observacoes or None)
             for uid in sorted(permitidos - existentes)]
    PessoaVinculadaGestaoPAF.objects.bulk_create(novos)
    return JsonResponse({'success': True, 'criados': len(novos), 'ja_existiam': len(existentes)})


def _pode_alterar(request, area):
    """Na SecPes, consultar a lista não chega: alterar exige a mesma permissão do adicionar/editar."""
    if area == 'em_secpes':
        from modulos.permissoes import admin_em_secpes_pessoal_sarg_pessoal
        return admin_em_secpes_pessoal_sarg_pessoal(request.user)
    return True


def _tem_resultados_efm(paf):
    return bool(paf.realizacao or paf.data or paf.classificacao or paf.observacoes_efm)


def modal_massa(request, area):
    """Mesmo modal do «+», mas para os militares selecionados (em vez da identificação, quantos são)."""
    ano, semestre = _ano_semestre(request)
    users = [x for x in (request.GET.get('users') or '').split(',') if x.isdigit()]
    html = render_to_string('gestao/comum/gestao_efetivos/paf/modals/_perfil.html', {
        'form': PerfilPAFSubunidadeForm(initial={'ano': ano, 'semestre': semestre}),
        'titulo': f'Atribuir perfil PAF · {ano}/{semestre}.º semestre',
        'action_url': f'{request.path}?ano={ano}&semestre={semestre}',
        'massa_users': ','.join(users), 'massa_total': len(users),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def apagar(request, area):
    """GET: modal de confirmação; POST: apaga. Só perfis da subunidade e ainda sem resultados da EFM."""
    subunidades, _ = AREAS[area]
    pk = request.POST.get('paf') or request.GET.get('paf')
    paf = get_object_or_404(PessoaVinculadaGestaoPAF.objects.select_related('user__pessoa_vinculada'),
                            pk=pk if str(pk).isdigit() else 0,
                            user_id__in=_pessoal(subunidades).values('user_id'))
    bloqueado = _tem_resultados_efm(paf)
    if request.method == 'POST':
        if bloqueado:
            raise PermissionDenied
        paf.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/comum/gestao_efetivos/paf/modals/_apagar.html', {
        'paf': paf, 'bloqueado': bloqueado,
        'action_url': f'{request.path}?ano={paf.ano}&semestre={paf.semestre}',
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def lista(request, area):
    acao = request.POST.get('acao') if request.method == 'POST' else request.GET.get('modal')
    if acao in ('atribuir_massa', 'massa', 'apagar'):
        if not _pode_alterar(request, area):
            raise PermissionDenied
        if acao == 'atribuir_massa':
            return atribuir_em_massa(request, area)
        if acao == 'massa':
            return modal_massa(request, area)
        return apagar(request, area)
    subunidades, nome_url = AREAS[area]
    ano, semestre = _ano_semestre(request)
    pessoas = list(_pessoal(subunidades))
    pafs = {
        p.user_id: p for p in PessoaVinculadaGestaoPAF.objects.filter(
            user_id__in=[p.user_id for p in pessoas], ano=str(ano), semestre=str(semestre))
    }
    from modulos.gestao.v_views.views_em_sois import _map_situacao_diaria_atual
    situacoes = _map_situacao_diaria_atual(user_ids=[p.user_id for p in pessoas], ref_dt=timezone.now())
    linhas = [{'pessoa': p, 'paf': pafs.get(p.user_id), 'situacao': situacoes.get(p.user_id)} for p in pessoas]
    contexto = {
        'linhas': linhas, 'ano': ano, 'semestre': semestre,
        'anos': anos_aplicacao(),
        'subunidades': subunidades if len(subunidades) > 1 else [],
        'url_adicionar': nome_url + '_individual_adicionar', 'url_editar': nome_url + '_individual_editar',
        'total_com_perfil': len(pafs), 'total': len(linhas),
    }
    return render(request, 'gestao/comum/gestao_efetivos/paf/index.html', contexto)


def _resposta_modal(request, form, pessoa, titulo, action_url):
    html = render_to_string('gestao/comum/gestao_efetivos/paf/modals/_perfil.html', {
        'form': form, 'pessoa': pessoa, 'titulo': titulo, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


def adicionar(request, area, pk):
    subunidades, nome_url = AREAS[area]
    pessoa = get_object_or_404(_pessoal(subunidades), user_id=pk)
    ano, semestre = _ano_semestre(request)
    existente = PessoaVinculadaGestaoPAF.objects.filter(user_id=pk, ano=str(ano), semestre=str(semestre)).first()
    if existente:
        return editar(request, area, pk, existente.pk)
    form = PerfilPAFSubunidadeForm(request.POST or None, initial={'user': pk, 'ano': ano, 'semestre': semestre})
    if request.method == 'POST':
        if form.is_valid() and form.cleaned_data['user'].pk == pk:
            form.save()
            return JsonResponse({'success': True})
    url = reverse(nome_url + '_individual_adicionar', kwargs={'pk': pk}) + f'?ano={ano}&semestre={semestre}'
    return _resposta_modal(request, form, pessoa, f'Adicionar perfil PAF · {ano}/{semestre}.º semestre', url)


def editar(request, area, pk, pkk):
    subunidades, nome_url = AREAS[area]
    pessoa = get_object_or_404(_pessoal(subunidades), user_id=pk)
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, pk=pkk, user_id=pk)
    dados = None
    if request.method == 'POST':
        # utilizador, ano e semestre não mudam aqui
        dados = request.POST.copy()
        dados.update({'user': paf.user_id, 'ano': paf.ano, 'semestre': paf.semestre})
    form = PerfilPAFSubunidadeForm(dados, instance=paf)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    url = reverse(nome_url + '_individual_editar', kwargs={'pk': pk, 'pkk': pkk})
    return _resposta_modal(request, form, pessoa, f'Editar perfil PAF · {paf.ano}/{paf.semestre}.º semestre', url)
