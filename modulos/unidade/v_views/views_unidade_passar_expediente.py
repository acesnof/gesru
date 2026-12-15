from datetime import date, datetime

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Max, Min, Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from modulos.unidade.decorators import admin_unidade_passar_expediente

from modulos.administracao.models import EscalasServico, SeccaoGrupo
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.unidade.forms import PASSARExpedienteForm
from modulos.unidade.models import PASSARExpediente, PASSARExpedienteAnexo, ListaTelefonica

from modulos.infoboard.v_views.visualizacao_views import get_infoboard_escalas_servico_context


def _pessoa_vinculada_do_request(request):
    try:
        return request.user.pessoa_vinculada
    except PessoaVinculada.DoesNotExist:
        return None
    except Exception:
        return None


def _utilizador_pode_gerir_passar(user):
    """
    Define se o utilizador pode administrar o Expediente do PASSAR.

    Usa exatamente a mesma função do decorators.py:
    - ADMIN Administradores
    - CMD Comando
    - EM Secção de Pessoal
    - EM SOIS
    - EM Secção Logística
    - EM Secção de Formação
    - CCS Comando
    - CCS Adjunto do Comandante
    """

    try:
        return admin_unidade_passar_expediente(user).exists()
    except Exception:
        return False


def _passars_queryset():
    """
    Queryset base das PASSAR.

    A ordenação final NÃO é feita aqui, porque:
    - quando mostramos só ativas, queremos ordenar por data_hora_fim ascendente;
    - quando mostramos todas, queremos primeiro as ativas por data_hora_fim ascendente
      e depois as inativas por data_hora_fim descendente.

    Essa lógica fica em _contexto_passar().
    """

    return (
        PASSARExpediente.objects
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


def anos_filtro_passar(request):
    """
    Anos disponíveis no filtro «Ver todos» do Expediente (mais recente primeiro)
    e o ano escolhido em ?ano= (por defeito, o ano atual).
    """

    ano_atual = timezone.localdate().year
    limites = PASSARExpediente.objects.aggregate(
        primeiro=Min('data_hora_inicio'),
        ultimo=Max('data_hora_fim'),
    )
    ano_min = timezone.localtime(limites['primeiro']).year if limites['primeiro'] else ano_atual
    ano_max = timezone.localtime(limites['ultimo']).year if limites['ultimo'] else ano_atual
    anos = list(range(max(ano_max, ano_atual), min(ano_min, ano_atual) - 1, -1))

    try:
        ano_escolhido = int(request.GET.get('ano') or ano_atual)
    except (TypeError, ValueError):
        ano_escolhido = ano_atual

    return anos, ano_escolhido


def filtrar_passar_por_ano(queryset, ano):
    """Itens cujo período (início → fim) toca o ano indicado."""

    return queryset.filter(
        data_hora_inicio__date__lte=date(ano, 12, 31),
        data_hora_fim__date__gte=date(ano, 1, 1),
    )


def data_hora_em_vigor_passar(request):
    """
    Data/hora escolhida no filtro «Em vigor em» (?em_vigor=dd/mm/aaaa hh:mm).
    Por defeito (vazio ou inválido) usa a data/hora atual, ao minuto.
    Devolve (datetime com fuso, texto).
    """

    texto = (request.GET.get('em_vigor') or '').strip()

    for formato in ('%d/%m/%Y %H:%M', '%d/%m/%Y'):
        try:
            valor = datetime.strptime(texto, formato)
        except ValueError:
            continue
        return timezone.make_aware(valor), texto

    agora = timezone.localtime().replace(second=0, microsecond=0)
    return agora, agora.strftime('%d/%m/%Y %H:%M')


def filtrar_passar_em_vigor(queryset, data_hora):
    """Itens em vigor na data/hora indicada (início ≤ data/hora ≤ fim)."""

    return queryset.filter(data_hora_inicio__lte=data_hora, data_hora_fim__gte=data_hora)


def _contexto_passar(request):
    """
    Contexto das PASSAR.

    Regras de ordenação:

    1. Modo normal:
       Mostra apenas PASSAR ativas.
       Ordena por data_hora_fim ascendente.
       Assim, a PASSAR que termina mais perto da data/hora atual aparece primeiro.

    2. Modo todas:
       Mostra primeiro as ativas, também por data_hora_fim ascendente.
       Depois mostra as inativas, por data_hora_fim descendente.
       Assim, nas inativas, aparece primeiro a que terminou mais recentemente.
    """

    agora = timezone.now()
    mostrar_todas = request.GET.get('todas') == '1'

    passars_base = _passars_queryset()

    total_todas = PASSARExpediente.objects.count()
    total_ativas = PASSARExpediente.objects.filter(data_hora_fim__gte=agora).count()

    anos, ano_escolhido = anos_filtro_passar(request)
    em_vigor, em_vigor_texto = data_hora_em_vigor_passar(request)

    if mostrar_todas:
        passars_base = filtrar_passar_por_ano(passars_base, ano_escolhido)

        passars_ativas = (
            passars_base
            .filter(data_hora_fim__gte=agora)
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        passars_inativas = (
            passars_base
            .filter(data_hora_fim__lt=agora)
            .order_by(
                '-data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        passars = list(passars_ativas) + list(passars_inativas)
        total_visiveis = len(passars)

    else:
        # Filtro «Em vigor em» (por defeito, a data/hora atual).
        passars_filtradas = filtrar_passar_em_vigor(passars_base, em_vigor)

        passars = (
            passars_filtradas
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        total_visiveis = passars.count()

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
        'passars': passars,
        'mostrar_todas': mostrar_todas,
        'total_todas': total_todas,
        'total_ativas': total_ativas,
        'total_visiveis': total_visiveis,
        'seccoes_grupos': seccoes_grupos,
        'escalas': escalas,
        'agora': agora,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'em_vigor_texto': em_vigor_texto,
        'pode_gerir_passar': _utilizador_pode_gerir_passar(request.user),
    }


def _contexto_dashboard_servico_diario(request):
    context = _contexto_passar(request)

    context.update({
        'lista_telefonica': ListaTelefonica.objects.order_by('-data', '-id').first(),
    })

    context.update(get_infoboard_escalas_servico_context())

    return context


@login_required(login_url="/login/")
def unidade_passar_expediente(request):
    context = _contexto_passar(request)
    return render(request, 'unidade/passar/expediente/index.html', context)


@login_required(login_url="/login/")
def unidade_passar_expediente_tabela(request):
    context = _contexto_passar(request)

    html = render_to_string(
        'unidade/passar/expediente/partials/_passar_tabela.html',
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
@user_passes_test(admin_unidade_passar_expediente, login_url='/acesso_negado/')
def unidade_passar_expediente_modal(request, passar_id=None):
    passar = None

    if passar_id:
        passar = get_object_or_404(PASSARExpediente, id=passar_id)

    form = PASSARExpedienteForm(instance=passar)

    html = render_to_string(
        'unidade/passar/expediente/partials/_passar_modal_form.html',
        {
            'form': form,
            'passar': passar,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_passar_expediente, login_url='/acesso_negado/')
@require_POST
def unidade_passar_expediente_guardar(request, passar_id=None):
    passar = None

    if passar_id:
        passar = get_object_or_404(PASSARExpediente, id=passar_id)

    form = PASSARExpedienteForm(
        request.POST,
        request.FILES,
        instance=passar
    )

    if form.is_valid():
        passar = form.save(commit=False)
        passar.entidade = _pessoa_vinculada_do_request(request)
        passar.save()
        form.save_m2m()

        ficheiros = request.FILES.getlist('anexos')
        for ficheiro in ficheiros:
            PASSARExpedienteAnexo.objects.create(
                passar=passar,
                ficheiro=ficheiro,
                nome_original=ficheiro.name
            )

        return JsonResponse({
            'success': True,
            'message': 'PASSAR gravada com sucesso.'
        })

    html = render_to_string(
        'unidade/passar/expediente/partials/_passar_modal_form.html',
        {
            'form': form,
            'passar': passar,
        },
        request=request
    )

    return JsonResponse({
        'success': False,
        'html': html
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_passar_expediente, login_url='/acesso_negado/')
def unidade_passar_expediente_apagar_modal(request, passar_id):
    passar = get_object_or_404(PASSARExpediente, id=passar_id)

    html = render_to_string(
        'unidade/passar/expediente/partials/_passar_modal_apagar.html',
        {
            'passar': passar,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_passar_expediente, login_url='/acesso_negado/')
@require_POST
def unidade_passar_expediente_apagar(request, passar_id):
    passar = get_object_or_404(PASSARExpediente, id=passar_id)
    passar.delete()

    return JsonResponse({
        'success': True,
        'message': 'PASSAR apagada com sucesso.'
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_passar_expediente, login_url='/acesso_negado/')
@require_POST
def unidade_passar_expediente_anexo_apagar(request, anexo_id):
    anexo = get_object_or_404(PASSARExpedienteAnexo, id=anexo_id)
    anexo.delete()

    return JsonResponse({
        'success': True,
        'message': 'Anexo apagado com sucesso.'
    })
