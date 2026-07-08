from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from modulos.unidade.decorators import admin_unidade_servico_diario_puc

from modulos.administracao.models import EscalasServico, SeccaoGrupo
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.unidade.forms import ServicoDiarioPUCForm
from modulos.unidade.models import ServicoDiarioPUC, ServicoDiarioPUCAnexo, ListaTelefonica

from modulos.infoboard.v_views.visualizacao_views import get_infoboard_escalas_servico_context


def _pessoa_vinculada_do_request(request):
    try:
        return request.user.pessoa_vinculada
    except PessoaVinculada.DoesNotExist:
        return None
    except Exception:
        return None


def _utilizador_pode_gerir_puc(user):
    """
    Define se o utilizador pode ver o botão Gestão PUC no dashboard.

    Usa exatamente a mesma função do decorators.py:
    - ADMIN Administradores
    - CMD Comando
    - EM Secção de Pessoal
    - EM SOIS
    - EM Secção Logística
    - EM Secção de Formação
    """

    try:
        return admin_unidade_servico_diario_puc(user).exists()
    except Exception:
        return False


def _pucs_queryset():
    """
    Queryset base das PUC.

    A ordenação final NÃO é feita aqui, porque:
    - quando mostramos só ativas, queremos ordenar por data_hora_fim ascendente;
    - quando mostramos todas, queremos primeiro as ativas por data_hora_fim ascendente
      e depois as inativas por data_hora_fim descendente.

    Essa lógica fica em _contexto_puc().
    """

    return (
        ServicoDiarioPUC.objects
        .select_related(
            'entidade',
            'entidade__user',
            'entidade__user__pessoa_vinculada_identificacao',
            'entidade__user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'entidade__user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'entidade__user__pessoa_vinculada_identificacao__situacao_geral',
            'entidade__user__pessoa_vinculada_carreira_qualificacao',
            'entidade__user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'seccao_grupo',
        )
        .prefetch_related(
            Prefetch(
                'acoes',
                queryset=EscalasServico.objects.all().order_by('ordem', 'nome')
            ),
            'anexos',
        )
    )


def _contexto_puc(request):
    """
    Contexto das PUC.

    Regras de ordenação:

    1. Modo normal:
       Mostra apenas PUC ativas.
       Ordena por data_hora_fim ascendente.
       Assim, a PUC que termina mais perto da data/hora atual aparece primeiro.

    2. Modo todas:
       Mostra primeiro as ativas, também por data_hora_fim ascendente.
       Depois mostra as inativas, por data_hora_fim descendente.
       Assim, nas inativas, aparece primeiro a que terminou mais recentemente.
    """

    agora = timezone.now()
    mostrar_todas = request.GET.get('todas') == '1'

    pucs_base = _pucs_queryset()

    total_todas = ServicoDiarioPUC.objects.count()
    total_ativas = ServicoDiarioPUC.objects.filter(data_hora_fim__gte=agora).count()

    if mostrar_todas:
        pucs_ativas = (
            pucs_base
            .filter(data_hora_fim__gte=agora)
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        pucs_inativas = (
            pucs_base
            .filter(data_hora_fim__lt=agora)
            .order_by(
                '-data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        pucs = list(pucs_ativas) + list(pucs_inativas)
        total_visiveis = len(pucs)

    else:
        pucs = (
            pucs_base
            .filter(data_hora_fim__gte=agora)
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        total_visiveis = pucs.count()

    seccoes_grupos = SeccaoGrupo.objects.all().order_by('ordem', 'nome')

    escalas = (
        EscalasServico.objects
        .filter(
            ativa=True,
            espelho_os=True,
            tipo_servico__nome='Serviço Interno'
        )
        .order_by('ordem', 'nome')
    )

    return {
        'pucs': pucs,
        'mostrar_todas': mostrar_todas,
        'total_todas': total_todas,
        'total_ativas': total_ativas,
        'total_visiveis': total_visiveis,
        'seccoes_grupos': seccoes_grupos,
        'escalas': escalas,
        'agora': agora,
    }


def _contexto_dashboard_servico_diario(request):
    context = _contexto_puc(request)

    context.update({
        'lista_telefonica': ListaTelefonica.objects.order_by('-data', '-id').first(),
        'pode_gerir_puc': _utilizador_pode_gerir_puc(request.user),
    })

    context.update(get_infoboard_escalas_servico_context())

    return context


@login_required(login_url="/login/")
def unidade_servico_diario_dashboard(request):
    context = _contexto_dashboard_servico_diario(request)
    return render(request, 'unidade/servico_diario/dashboard.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
def unidade_servico_diario_puc(request):
    context = _contexto_puc(request)
    return render(request, 'unidade/servico_diario/ponto_unico_contacto.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
def unidade_servico_diario_puc_tabela(request):
    context = _contexto_puc(request)

    html = render_to_string(
        'unidade/servico_diario/partials/_puc_tabela.html',
        context,
        request=request
    )

    return JsonResponse({
        'html': html,
        'total_ativas': context['total_ativas'],
        'total_todas': context['total_todas'],
        'total_visiveis': context['total_visiveis'],
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
def unidade_servico_diario_puc_modal(request, puc_id=None):
    puc = None

    if puc_id:
        puc = get_object_or_404(ServicoDiarioPUC, id=puc_id)

    form = ServicoDiarioPUCForm(instance=puc)

    html = render_to_string(
        'unidade/servico_diario/partials/_puc_modal_form.html',
        {
            'form': form,
            'puc': puc,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
@require_POST
def unidade_servico_diario_puc_guardar(request, puc_id=None):
    puc = None

    if puc_id:
        puc = get_object_or_404(ServicoDiarioPUC, id=puc_id)

    form = ServicoDiarioPUCForm(
        request.POST,
        request.FILES,
        instance=puc
    )

    if form.is_valid():
        puc = form.save(commit=False)
        puc.entidade = _pessoa_vinculada_do_request(request)
        puc.save()
        form.save_m2m()

        ficheiros = request.FILES.getlist('anexos')
        for ficheiro in ficheiros:
            ServicoDiarioPUCAnexo.objects.create(
                puc=puc,
                ficheiro=ficheiro,
                nome_original=ficheiro.name
            )

        return JsonResponse({
            'success': True,
            'message': 'PUC gravada com sucesso.'
        })

    html = render_to_string(
        'unidade/servico_diario/partials/_puc_modal_form.html',
        {
            'form': form,
            'puc': puc,
        },
        request=request
    )

    return JsonResponse({
        'success': False,
        'html': html
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
def unidade_servico_diario_puc_apagar_modal(request, puc_id):
    puc = get_object_or_404(ServicoDiarioPUC, id=puc_id)

    html = render_to_string(
        'unidade/servico_diario/partials/_puc_modal_apagar.html',
        {
            'puc': puc,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
@require_POST
def unidade_servico_diario_puc_apagar(request, puc_id):
    puc = get_object_or_404(ServicoDiarioPUC, id=puc_id)
    puc.delete()

    return JsonResponse({
        'success': True,
        'message': 'PUC apagada com sucesso.'
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_servico_diario_puc, login_url='/acesso_negado/')
@require_POST
def unidade_servico_diario_puc_anexo_apagar(request, anexo_id):
    anexo = get_object_or_404(ServicoDiarioPUCAnexo, id=anexo_id)
    anexo.delete()

    return JsonResponse({
        'success': True,
        'message': 'Anexo apagado com sucesso.'
    })