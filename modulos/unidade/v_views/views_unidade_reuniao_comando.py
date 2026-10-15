from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render, get_object_or_404
import datetime
from django.contrib import messages
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.db.models import Q, Prefetch, F, Case, When, Value, DateField
from django.db.models.functions import Coalesce
from modulos.qop.models import *
from modulos.unidade.forms import *
from modulos.unidade.filters import *
from modulos.unidade.models import *
from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from django.db.models import Max
from django.views.decorators.http import require_POST
from django.db.models import Prefetch
from django.http import JsonResponse
from datetime import datetime, date, timedelta


def _data_hora_local(valor):
    """Converte datas com fuso para a hora local da aplicação."""
    if isinstance(valor, datetime) and timezone.is_aware(valor):
        return timezone.localtime(valor)
    return valor


def _ler_data_hora_reuniao(valor):
    """Os campos datetime-local enviam a hora local sem informação de fuso."""
    valor = datetime.fromisoformat(valor)
    if timezone.is_naive(valor):
        valor = timezone.make_aware(valor, timezone.get_current_timezone())
    return _data_hora_local(valor)


def _formatar_numero_atividade(atividade):
    if not atividade or not atividade.numero or not atividade.data:
        return ""
    return f"{atividade.numero:02d}/{str(atividade.data.year)[-2:]}"


def _obter_ultima_atualizacao_atividade(atividade):
    """
    Devolve a última atualização da atividade, já pronta para mostrar.
    Exemplo: 21/03/2026 - Contactado o responsável.
    """
    if not atividade:
        return ""

    atualizacao = atividade.atualizacoes.order_by("-data", "-id").first()
    if not atualizacao:
        return ""

    data_txt = atualizacao.data.strftime("%d/%m/%Y") if atualizacao.data else ""
    if data_txt and atualizacao.atualizacao:
        return f"{data_txt} - {atualizacao.atualizacao}"
    return atualizacao.atualizacao or ""


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_administracao, login_url='/acesso_negado/')
def unidade_reuniao_comando_administracao(request):
    grupos = ReuniaoComandoGrupos.objects.all().order_by('ordem')

    context = {
        "grupos": grupos
    }

    return render(
        request,
        'unidade/reuniao_comando/reuniao_comando_administracao.html',
        context
    )


@login_required
def modal_grupo(request, grupo_id=None):
    grupo = None

    if grupo_id:
        grupo = get_object_or_404(ReuniaoComandoGrupos, id=grupo_id)

    context = {
        "grupo": grupo
    }

    html = render_to_string(
        "unidade/reuniao_comando/modals/modal_grupo.html",
        context,
        request=request
    )

    return JsonResponse({"html": html})


@login_required
@user_passes_test(admin_reuniao_comando_administracao)
def guardar_grupo(request):
    id_grupo = request.POST.get("id")

    if id_grupo:
        grupo = ReuniaoComandoGrupos.objects.get(id=id_grupo)
    else:
        grupo = ReuniaoComandoGrupos()

    grupo.nome = request.POST.get("nome")
    grupo.abreviatura = request.POST.get("abreviatura")
    grupo.ordem = request.POST.get("ordem")

    grupo.cmdt_consideracoes_finais = request.POST.get("cmdt_consideracoes_finais") == "true"
    grupo.consideracoes_finais = request.POST.get("consideracoes_finais") == "true"

    grupo.save()

    return JsonResponse({"success": True})


@login_required
@user_passes_test(admin_reuniao_comando_administracao)
def apagar_grupo(request, grupo_id):
    grupo = get_object_or_404(ReuniaoComandoGrupos, id=grupo_id)

    grupo.delete()

    return JsonResponse({"success": True})


@login_required
def modal_grupo_pessoas(request, grupo_id):
    grupo = get_object_or_404(ReuniaoComandoGrupos, id=grupo_id)

    rel, _ = ReuniaoComandoGruposPessoas.objects.get_or_create(
        grupo=grupo
    )

    pessoas_grupo = rel.pessoas.all()

    pessoas = PessoaVinculada.objects.filter(
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Colaborador"
        ) |
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        )
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    ).exclude(
        id__in=pessoas_grupo
    )

    context = {
        "grupo": grupo,
        "pessoas_grupo": pessoas_grupo,
        "pessoas": pessoas,
    }

    html = render_to_string(
        "unidade/reuniao_comando/modals/modal_grupo_pessoas.html",
        context,
        request=request
    )

    return JsonResponse({"html": html})


@login_required
def adicionar_pessoa_grupo(request):
    grupo_id = request.POST.get("grupo")
    pessoa_id = request.POST.get("pessoa")

    rel, _ = ReuniaoComandoGruposPessoas.objects.get_or_create(
        grupo_id=grupo_id
    )

    rel.pessoas.add(pessoa_id)

    return JsonResponse({"success": True})


@login_required
def remover_pessoa_grupo(request):
    grupo_id = request.POST.get("grupo")
    pessoa_id = request.POST.get("pessoa")

    rel = ReuniaoComandoGruposPessoas.objects.get(grupo_id=grupo_id)

    rel.pessoas.remove(pessoa_id)

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def unidade_reuniao_comando(request):
    ano = request.GET.get("ano")

    if not ano:
        ano = timezone.localdate().year
    else:
        ano = int(ano)

    anos = list(range(2026, timezone.localdate().year + 11))

    reunioes = ReuniaoComando.objects.filter(
        data_hora_inicio__year=ano
    ).prefetch_related(
        "atividades_pendentes_reuniao",
        "planos_manutencao_reuniao",
        Prefetch(
            "reuniaocomandoagenda_set",
            queryset=ReuniaoComandoAgenda.objects.order_by("ordem", "id"),
        ),
    ).order_by("-data_hora_inicio", "-id")

    botoes_grupo = {}

    try:
        pessoa = PessoaVinculada.objects.get(user=request.user)

        grupos_user = ReuniaoComandoGrupos.objects.filter(
            pessoas_grupo__pessoas=pessoa
        ).distinct()

        participacoes = ReuniaoComandoParticipante.objects.filter(
            grupo__in=grupos_user
        ).select_related(
            "reuniao",
            "grupo"
        )

        for p in participacoes:
            if p.reuniao_id not in botoes_grupo:
                botoes_grupo[p.reuniao_id] = []

            if p.grupo not in botoes_grupo[p.reuniao_id]:
                botoes_grupo[p.reuniao_id].append(p.grupo)

    except PessoaVinculada.DoesNotExist:
        pass

    admin_ata = request.user.groups.filter(
        name="UNIDADE - Reunião do Comando - Ata - Administração"
    ).exists()

    pode_ver_acoes = admin_ata or bool(botoes_grupo)

    aps_por_reuniao = {}
    for reuniao in reunioes:
        aps_por_reuniao[reuniao.id] = reuniao.atividades_pendentes_reuniao.count() + reuniao.planos_manutencao_reuniao.count()

    context = {
        "reunioes": reunioes,
        "anos": anos,
        "ano": ano,
        "botoes_grupo": botoes_grupo,
        "admin_ata": admin_ata,
        "pode_ver_acoes": pode_ver_acoes,
        "aps_por_reuniao": aps_por_reuniao,
    }

    return render(
        request,
        "unidade/reuniao_comando/reuniao_comando.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao, login_url='/acesso_negado/')
def unidade_reuniao_comando_adicionar(request):
    grupos = ReuniaoComandoGrupos.objects.all().order_by('ordem')

    hoje = date.today()
    ano = hoje.year

    ultima = ReuniaoComando.objects.filter(
        data_hora_inicio__year=ano
    ).order_by('-numero').first()

    numero = ultima.numero + 1 if ultima else 1

    grupos_pessoas = {}

    relacoes = ReuniaoComandoGruposPessoas.objects.select_related(
        "grupo"
    ).prefetch_related(
        "pessoas"
    )

    for r in relacoes:
        grupos_pessoas[r.grupo_id] = r.pessoas.all()

    # -----------------------------
    # GRAVAR
    # -----------------------------

    if request.method == "POST":

        data_hora_inicio = request.POST.get("data_hora_inicio")
        data_hora_fim = request.POST.get("data_hora_fim")
        numero = request.POST.get("numero")

        # validação campos obrigatórios
        if not data_hora_inicio or not data_hora_fim:
            messages.error(request, "A reunião precisa de ter Data/Hora de início e fim.")
            return redirect(request.path)

        # validar formato
        try:
            data_hora_inicio = _ler_data_hora_reuniao(data_hora_inicio)
            data_hora_fim = _ler_data_hora_reuniao(data_hora_fim)
        except ValueError:
            messages.error(request, "O formato da Data/Hora não é válido.")
            return redirect(request.path)

        reuniao = ReuniaoComando.objects.create(
            numero=numero,
            data_hora_inicio=data_hora_inicio,
            data_hora_fim=data_hora_fim
        )

        for g in grupos:

            if request.POST.get(f"check_{g.id}"):

                pessoa_id = request.POST.get(f"pessoa_{g.id}")

                if pessoa_id:
                    ReuniaoComandoParticipante.objects.create(
                        reuniao=reuniao,
                        grupo=g,
                        pessoa_id=pessoa_id
                    )

        messages.success(request, "Reunião criada com sucesso.")

        return redirect("unidade_reuniao_comando")

    context = {
        "numero": numero,
        "grupos": grupos,
        "grupos_pessoas": grupos_pessoas
    }

    return render(
        request,
        "unidade/reuniao_comando/reuniao_comando_adicionar.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao, login_url='/acesso_negado/')
def unidade_reuniao_comando_editar(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)

    grupos = ReuniaoComandoGrupos.objects.all().order_by('ordem')

    grupos_pessoas = {}

    relacoes = ReuniaoComandoGruposPessoas.objects.select_related(
        "grupo"
    ).prefetch_related(
        "pessoas"
    )

    for r in relacoes:
        grupos_pessoas[r.grupo_id] = r.pessoas.all()

    participantes = ReuniaoComandoParticipante.objects.filter(
        reuniao=reuniao
    )

    participantes_dict = {}

    for p in participantes:
        participantes_dict[p.grupo_id] = p.pessoa_id

    if request.method == "POST":

        data_hora_inicio = request.POST.get("data_hora_inicio")
        data_hora_fim = request.POST.get("data_hora_fim")

        if not data_hora_inicio or not data_hora_fim:
            messages.error(request, "A reunião precisa de ter Data/Hora de início e fim.")
            return redirect(request.path)

        try:
            data_hora_inicio = _ler_data_hora_reuniao(data_hora_inicio)
            data_hora_fim = _ler_data_hora_reuniao(data_hora_fim)
        except ValueError:
            messages.error(request, "O formato da Data/Hora não é válido.")
            return redirect(request.path)

        reuniao.data_hora_inicio = data_hora_inicio
        reuniao.data_hora_fim = data_hora_fim
        reuniao.save()

        ReuniaoComandoParticipante.objects.filter(
            reuniao=reuniao
        ).delete()

        for g in grupos:

            if request.POST.get(f"check_{g.id}"):

                pessoa_id = request.POST.get(f"pessoa_{g.id}")

                if pessoa_id:
                    ReuniaoComandoParticipante.objects.create(
                        reuniao=reuniao,
                        grupo=g,
                        pessoa_id=pessoa_id
                    )

        messages.success(request, "Reunião atualizada com sucesso.")

        return redirect("unidade_reuniao_comando")

    context = {
        "modo": "editar",
        "reuniao": reuniao,
        "numero": reuniao.numero,
        "data": reuniao.data_hora_inicio,
        "grupos": grupos,
        "grupos_pessoas": grupos_pessoas,
        "participantes_dict": participantes_dict
    }

    return render(
        request,
        "unidade/reuniao_comando/reuniao_comando_adicionar.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao, login_url='/acesso_negado/')
def unidade_reuniao_comando_apagar(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)

    ReuniaoComandoParticipante.objects.filter(
        reuniao=reuniao
    ).delete()

    reuniao.delete()

    messages.success(request, "Reunião apagada com sucesso.")

    return redirect("unidade_reuniao_comando")


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_agenda_modal(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)

    agenda = ReuniaoComandoAgenda.objects.filter(
        reuniao_comando=reuniao
    ).order_by("ordem", "id")

    context = {
        "reuniao": reuniao,
        "agenda": agenda
    }

    return render(
        request,
        "unidade/reuniao_comando/modals/modal_agenda.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_agenda_guardar(request):
    if request.method == "POST":
        reuniao_id = request.POST.get("reuniao_id")
        item = request.POST.get("item")

        with transaction.atomic():
            reuniao = get_object_or_404(ReuniaoComando.objects.select_for_update(), id=reuniao_id)
            ultima_ordem = ReuniaoComandoAgenda.objects.filter(
                reuniao_comando=reuniao
            ).aggregate(ultima=Max("ordem"))["ultima"]
            ReuniaoComandoAgenda.objects.create(
                reuniao_comando=reuniao,
                item=item,
                ordem=(ultima_ordem or 0) + 1,
            )

        return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
@require_POST
def unidade_reuniao_comando_agenda_ordenar(request):
    try:
        ids = [int(valor) for valor in request.POST.getlist("itens[]")]
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "erro": "Ordem inválida."}, status=400)

    with transaction.atomic():
        reuniao = get_object_or_404(
            ReuniaoComando.objects.select_for_update(), id=request.POST.get("reuniao_id")
        )
        itens = list(ReuniaoComandoAgenda.objects.select_for_update().filter(reuniao_comando=reuniao))
        if len(ids) != len(itens) or set(ids) != {item.id for item in itens}:
            return JsonResponse({
                "success": False,
                "erro": "A agenda foi alterada. Feche e volte a abrir o modal antes de ordenar.",
            }, status=400)
        posicoes = {item_id: posicao for posicao, item_id in enumerate(ids, start=1)}
        for item in itens:
            item.ordem = posicoes[item.id]
        ReuniaoComandoAgenda.objects.bulk_update(itens, ["ordem"])

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_agenda_apagar(request, item_id):
    item = get_object_or_404(ReuniaoComandoAgenda, id=item_id)

    item.delete()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_agenda_editar(request):
    if request.method == "POST":
        item_id = request.POST.get("item_id")
        item = request.POST.get("item")

        agenda = get_object_or_404(ReuniaoComandoAgenda, id=item_id)

        agenda.item = item
        agenda.save()

        return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_itens(request):
    reuniao_id = request.GET.get("reuniao")
    grupo_id = request.GET.get("grupo")
    tipo = request.GET.get("tipo")

    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    grupo = None

    if tipo in ["cf", "cmdt_cf"]:
        itens = ReuniaoComandoAtaItem.objects.filter(
            reuniao_comando=reuniao,
            tipo=tipo
        ).prefetch_related("subitens")
    else:
        grupo = get_object_or_404(ReuniaoComandoGrupos, id=grupo_id)

        itens = ReuniaoComandoAtaItem.objects.filter(
            reuniao_comando=reuniao,
            grupo=grupo,
            tipo="grupo"
        ).prefetch_related("subitens")

    context = {
        "reuniao": reuniao,
        "grupo": grupo,
        "tipo": tipo if tipo else "grupo",
        "itens": itens
    }

    return render(
        request,
        "unidade/reuniao_comando/reuniao_comando_ata_itens.html",
        context
    )


@login_required
def unidade_reuniao_comando_ata_item_modal(request):
    reuniao_id = request.GET.get("reuniao")
    grupo_id = request.GET.get("grupo")
    tipo = request.GET.get("tipo")

    item_id = request.GET.get("item_id")
    texto = request.GET.get("texto")
    editar = request.GET.get("editar")

    context = {
        "reuniao_id": reuniao_id,
        "grupo_id": grupo_id,
        "tipo": tipo,
        "item_id": item_id,
        "texto": texto,
        "editar": editar,
    }

    return render(
        request,
        "unidade/reuniao_comando/modals/modal_item.html",
        context
    )


@login_required
def unidade_reuniao_comando_ata_item_guardar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    reuniao_id = request.POST.get("reuniao")
    grupo_id = request.POST.get("grupo")
    item = (request.POST.get("item") or "").strip()
    tipo = request.POST.get("tipo") or "grupo"

    if not reuniao_id or not item:
        return JsonResponse({"success": False, "erro": "Dados em falta"}, status=400)

    ReuniaoComandoAtaItem.objects.create(
        reuniao_comando_id=reuniao_id,
        grupo_id=grupo_id if tipo == "grupo" else None,
        tipo=tipo,
        item=item
    )

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_item_editar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    item_id = request.POST.get("item_id")
    texto = (request.POST.get("item") or "").strip()

    if not item_id or not texto:
        return JsonResponse({"success": False, "erro": "Dados em falta"}, status=400)

    item = get_object_or_404(ReuniaoComandoAtaItem, id=item_id)
    item.item = texto
    item.save(update_fields=["item"])

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_item_apagar(request, item_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    item = get_object_or_404(ReuniaoComandoAtaItem, id=item_id)
    item.delete()

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_subitem_modal(request):
    item_id = request.GET.get("item")
    subitem_id = request.GET.get("subitem_id")
    texto = request.GET.get("texto")
    editar = request.GET.get("editar")

    context = {
        "item_id": item_id,
        "subitem_id": subitem_id,
        "texto": texto,
        "editar": editar,
    }

    return render(
        request,
        "unidade/reuniao_comando/modals/modal_subitem.html",
        context
    )


@login_required
def unidade_reuniao_comando_ata_subitem_guardar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    item_id = request.POST.get("item_id")
    subitem = (request.POST.get("subitem") or "").strip()

    if not item_id or not subitem:
        return JsonResponse({"success": False, "erro": "Dados em falta"}, status=400)

    item = get_object_or_404(ReuniaoComandoAtaItem, id=item_id)

    ReuniaoComandoAtaSubitem.objects.create(
        item=item,
        subitem=subitem
    )

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_subitem_editar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    subitem_id = request.POST.get("subitem_id")
    texto = (request.POST.get("subitem") or "").strip()

    if not subitem_id or not texto:
        return JsonResponse({"success": False, "erro": "Dados em falta"}, status=400)

    subitem = get_object_or_404(ReuniaoComandoAtaSubitem, id=subitem_id)
    subitem.subitem = texto
    subitem.save(update_fields=["subitem"])

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_subitem_apagar(request, subitem_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido"}, status=400)

    subitem = get_object_or_404(ReuniaoComandoAtaSubitem, id=subitem_id)
    subitem.delete()

    return JsonResponse({"success": True})


@login_required
def unidade_reuniao_comando_ata_upload_modal(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)

    context = {
        "reuniao": reuniao
    }

    return render(
        request,
        "unidade/reuniao_comando/modals/modal_upload_ata.html",
        context
    )


@login_required
def unidade_reuniao_comando_ata_upload(request):
    reuniao_id = request.POST.get("reuniao_id")

    reuniao = get_object_or_404(
        ReuniaoComando,
        id=reuniao_id
    )

    if request.FILES.get("ata"):
        reuniao.ata = request.FILES["ata"]

    if request.POST.get("remover") == "1":
        reuniao.ata.delete(save=False)
        reuniao.ata = None

    reuniao.save()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_atividades_pendentes_modal(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)

    ano_atual = timezone.localdate().year
    anos = list(range(2026, ano_atual + 11))

    mostrar = request.GET.get("mostrar", "abertas")
    mostrar_planos = request.GET.get("mostrar_planos", "abertos")
    aba_ativa = request.GET.get("aba", "atividades")

    try:
        ano = int(request.GET.get("ano", ano_atual))
    except (TypeError, ValueError):
        ano = ano_atual

    atividades = AtividadesPendentes.objects.filter(
        data__year=ano
    ).select_related(
        "pessoa_atribuicao",
        "pessoa_atribuicao__user"
    ).prefetch_related(
        "grupo_atribuicao",
        Prefetch(
            "atualizacoes",
            queryset=AtividadesPendentesAtualizacoes.objects.order_by("-data", "-id")
        )
    ).order_by("-data", "-numero", "-id")

    if mostrar != "todas":
        atividades = atividades.filter(concluido=False)

    atividades_ids_reuniao = set(
        ReuniaoComandoAtividadePendente.objects.filter(
            reuniao=reuniao
        ).values_list("atividade_pendente_id", flat=True)
    )

    numeros_formatados = {}
    ultimas_atualizacoes = {}

    for atividade in atividades:
        numeros_formatados[atividade.id] = _formatar_numero_atividade(atividade)
        ultimas_atualizacoes[atividade.id] = _obter_ultima_atualizacao_atividade(atividade)

    # Planos de Manutenção
    planos_manutencao = PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
        ano=ano, cancelado=False
    ).select_related(
        "plano",
        "plano__criticidade",
        "plano__atribuicao"
    ).prefetch_related(
        "execucao_planeamento"
    ).annotate(
        data_ordenacao=Coalesce('execucao_planeamento__data_inicio', 'data_inicio')
    ).order_by("data_ordenacao", "plano__designacao")

    if mostrar_planos != "todos":
        planos_manutencao = planos_manutencao.exclude(execucao_planeamento__executado=True)

    planos_ids_reuniao = set(
        ReuniaoComandoPlanoManutencao.objects.filter(
            reuniao=reuniao
        ).values_list("plano_manutencao_id", flat=True)
    )

    context = {
        "reuniao": reuniao,
        "atividades": atividades,
        "atividades_ids_reuniao": atividades_ids_reuniao,
        "numeros_formatados": numeros_formatados,
        "ultimas_atualizacoes": ultimas_atualizacoes,
        "planos_manutencao": planos_manutencao,
        "planos_ids_reuniao": planos_ids_reuniao,
        "mostrar": mostrar,
        "mostrar_planos": mostrar_planos,
        "ano": ano,
        "anos": anos,
        "aba_ativa": aba_ativa,
    }

    if request.GET.get("apenas_lista") == "1":
        if aba_ativa == "plano":
            return render(
                request,
                "unidade/reuniao_comando/modals/partials/lista_planos_manutencao.html",
                context
            )
        return render(
            request,
            "unidade/reuniao_comando/modals/partials/lista_atividades_pendentes.html",
            context
        )

    return render(
        request,
        "unidade/reuniao_comando/modals/modal_atividades_pendentes.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_atividade_pendente_adicionar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    reuniao_id = request.POST.get("reuniao_id")
    atividade_id = request.POST.get("atividade_id")

    if not reuniao_id or not atividade_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    ReuniaoComandoAtividadePendente.objects.get_or_create(
        reuniao=reuniao,
        atividade_pendente=atividade
    )

    total = reuniao.atividades_pendentes_reuniao.count() + reuniao.planos_manutencao_reuniao.count()

    return JsonResponse({
        "success": True,
        "acao": "adicionada",
        "total": total,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_atividade_pendente_remover(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    reuniao_id = request.POST.get("reuniao_id")
    atividade_id = request.POST.get("atividade_id")

    if not reuniao_id or not atividade_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    rel = ReuniaoComandoAtividadePendente.objects.filter(
        reuniao_id=reuniao_id,
        atividade_pendente_id=atividade_id
    ).first()

    if rel:
        rel.delete()

    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    total = reuniao.atividades_pendentes_reuniao.count() + reuniao.planos_manutencao_reuniao.count()

    return JsonResponse({
        "success": True,
        "acao": "removida",
        "total": total,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_plano_manutencao_adicionar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    reuniao_id = request.POST.get("reuniao_id")
    plano_id = request.POST.get("plano_id")

    if not reuniao_id or not plano_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    plano = get_object_or_404(PlanoGeralManutencaoUnidadePlaneamento, id=plano_id)

    ReuniaoComandoPlanoManutencao.objects.get_or_create(
        reuniao=reuniao,
        plano_manutencao=plano
    )

    total = reuniao.atividades_pendentes_reuniao.count() + reuniao.planos_manutencao_reuniao.count()

    return JsonResponse({
        "success": True,
        "acao": "adicionado",
        "total": total,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_reuniao_comando_ata_administracao)
def unidade_reuniao_comando_plano_manutencao_remover(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    reuniao_id = request.POST.get("reuniao_id")
    plano_id = request.POST.get("plano_id")

    if not reuniao_id or not plano_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    rel = ReuniaoComandoPlanoManutencao.objects.filter(
        reuniao_id=reuniao_id,
        plano_manutencao_id=plano_id
    ).first()

    if rel:
        rel.delete()

    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    total = reuniao.atividades_pendentes_reuniao.count() + reuniao.planos_manutencao_reuniao.count()

    return JsonResponse({
        "success": True,
        "acao": "removido",
        "total": total,
    })


import os
from io import BytesIO
from datetime import timedelta

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required

from docx import Document

from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Cm, Pt


def _set_cell_background(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)


def _set_row_cant_split(row):
    """
    Impede que a linha da tabela seja partida entre páginas no Word.
    """
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()

    cant_split = tr_pr.find(qn('w:cantSplit'))
    if cant_split is None:
        cant_split = OxmlElement('w:cantSplit')
        tr_pr.append(cant_split)


def _set_run_shading(run, fill):
    """
    Aplica background ao próprio texto/run, tipo label.
    fill: cor hex sem #
    """
    r_pr = run._r.get_or_add_rPr()
    shd = r_pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        r_pr.append(shd)

    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)


def _set_run_font_color(run, color_hex):
    """
    Define a cor da fonte do run.
    color_hex sem #
    """
    r_pr = run._r.get_or_add_rPr()
    color = r_pr.find(qn('w:color'))
    if color is None:
        color = OxmlElement('w:color')
        r_pr.append(color)

    color.set(qn('w:val'), color_hex)


def _adicionar_tabela_datas_relevantes_word(doc, datas_relevantes):
    tabela = doc.add_table(rows=1, cols=2)
    tabela.style = "Table Grid"
    tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabela.autofit = False

    _set_table_fixed_layout(tabela)
    _set_table_width(tabela, 18.0)

    larguras = [2.8, 15.2]

    for row in tabela.rows:
        for idx, largura in enumerate(larguras):
            _set_cell_width(row.cells[idx], largura)
            row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    headers = ["Data", "Evento"]

    for i, header in enumerate(headers):
        cell = tabela.cell(0, i)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        _set_cell_background(cell, "D9D9D9")

        _set_cell_text(
            cell,
            header,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT,
            font_size=10
        )

    for data_rel in datas_relevantes:
        row = tabela.add_row().cells

        for idx, largura in enumerate(larguras):
            _set_cell_width(row[idx], largura)
            row[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        _set_cell_text(
            row[0],
            data_rel.data.strftime("%d/%m/%Y") if data_rel.data else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=9
        )

        _set_cell_text(
            row[1],
            data_rel.evento or "",
            align=WD_ALIGN_PARAGRAPH.LEFT,
            font_size=9
        )


def _adicionar_tabela_atividades_pendentes_word(doc, atividades_info):
    tabela = doc.add_table(rows=1, cols=7)
    tabela.style = "Table Grid"
    tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabela.autofit = False

    _set_table_fixed_layout(tabela)
    _set_table_width(tabela, 18.0)

    larguras = [1.3, 2.4, 1.8, 5.0, 2.3, 3.2, 2.0]

    for row in tabela.rows:
        _set_row_cant_split(row)
        for idx, largura in enumerate(larguras):
            _set_cell_width(row.cells[idx], largura)
            row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    headers = [
        "N. º",
        "Origem",
        "Data",
        "Designação",
        "Prioridade",
        "Responsável",
        "Data Conclusão",
    ]

    for i, header in enumerate(headers):
        cell = tabela.cell(0, i)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        _set_cell_background(cell, "D9D9D9")

        _set_cell_text(
            cell,
            header,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER if i in [0, 2, 4, 6] else WD_ALIGN_PARAGRAPH.LEFT,
            font_size=10
        )

    mapa_cores_prioridade = {
        1: "ED5565",
        2: "F8AC59",
        3: "1AB394",
    }

    for info in atividades_info:
        row = tabela.add_row()
        _set_row_cant_split(row)
        row.height = Mm(9)

        cells = row.cells

        for idx, largura in enumerate(larguras):
            _set_cell_width(cells[idx], largura)
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        _set_cell_text(
            cells[0],
            info.get("numero_formatado", "-"),
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=9
        )

        _set_cell_text(
            cells[1],
            info.get("origem", ""),
            align=WD_ALIGN_PARAGRAPH.LEFT,
            font_size=9
        )

        _set_cell_text(
            cells[2],
            info.get("data").strftime("%d/%m/%Y") if info.get("data") else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=9
        )

        cells[3].text = ""
        cells[3].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        p1 = cells[3].paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)

        r1 = p1.add_run(info.get("designacao", ""))
        _set_run_font(r1, size=9, bold=True)

        if info.get("ultima_atualizacao"):
            p2 = cells[3].add_paragraph()
            p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p2.paragraph_format.space_before = Pt(0)
            p2.paragraph_format.space_after = Pt(0)

            r2 = p2.add_run(info["ultima_atualizacao"])
            _set_run_font(r2, size=9, bold=False)

        prioridade = info.get("prioridade", 3)
        
        cells[4].text = ""
        cells[4].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p_prioridade = cells[4].paragraphs[0]
        p_prioridade.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_prioridade.paragraph_format.space_before = Pt(0)
        p_prioridade.paragraph_format.space_after = Pt(0)

        if info.get("tipo") == "ap":
            cor_prioridade = mapa_cores_prioridade.get(prioridade, "1AB394")
            r_prioridade = p_prioridade.add_run(str(prioridade))
            _set_run_font(r_prioridade, size=10, bold=True)
            _set_run_font_color(r_prioridade, cor_prioridade)
        else:
            r_prioridade = p_prioridade.add_run(str(prioridade))
            _set_run_font(r_prioridade, size=10, bold=True)


        _set_cell_text(
            cells[5],
            info.get("responsavel", ""),
            align=WD_ALIGN_PARAGRAPH.LEFT,
            font_size=9
        )

        _set_cell_text(
            cells[6],
            info.get("data_conclusao").strftime("%d/%m/%Y") if info.get("data_conclusao") else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=9
        )


def _alignment_para_subitem(texto, limite=85):
    """
    Evita justificar linhas curtas, porque no Word ficam esticadas.
    Só justifica quando o texto já tem comprimento suficiente
    para provavelmente ocupar mais do que uma linha.
    """
    texto = (texto or "").strip()
    if len(texto) <= limite:
        return WD_ALIGN_PARAGRAPH.LEFT
    return WD_ALIGN_PARAGRAPH.JUSTIFY


def _set_table_fixed_layout(table):
    """
    Força a tabela a usar layout fixo, para o Word respeitar melhor as larguras.
    """
    tbl = table._tbl
    tblPr = tbl.tblPr

    tblLayout = tblPr.find(qn("w:tblLayout"))
    if tblLayout is None:
        tblLayout = OxmlElement("w:tblLayout")
        tblPr.append(tblLayout)

    tblLayout.set(qn("w:type"), "fixed")


def _set_cell_width(cell, width_cm):
    """
    Define a largura da célula em centímetros.
    """
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()

    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)

    # valor em twips
    width_twips = int(width_cm * 567)
    tcW.set(qn("w:w"), str(width_twips))
    tcW.set(qn("w:type"), "dxa")


def _set_table_width(table, width_cm):
    """
    Define a largura total da tabela.
    """
    tbl = table._tbl
    tblPr = tbl.tblPr

    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)

    width_twips = int(width_cm * 567)
    tblW.set(qn("w:w"), str(width_twips))
    tblW.set(qn("w:type"), "dxa")


def _mes_extenso_pt(numero_mes: int) -> str:
    meses = {
        1: "janeiro",
        2: "fevereiro",
        3: "março",
        4: "abril",
        5: "maio",
        6: "junho",
        7: "julho",
        8: "agosto",
        9: "setembro",
        10: "outubro",
        11: "novembro",
        12: "dezembro",
    }
    return meses.get(numero_mes, "")


def _add_top_border_to_footer_paragraph(paragraph, color="666666", size="8", space="1"):
    """
    Adiciona uma linha superior ao parágrafo do rodapé.
    color: cor hex sem #
    size: espessura da linha em eighths of a point
    """
    p = paragraph._p
    pPr = p.get_or_add_pPr()

    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)

    top = pBdr.find(qn("w:top"))
    if top is None:
        top = OxmlElement("w:top")
        pBdr.append(top)

    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), size)
    top.set(qn("w:space"), space)
    top.set(qn("w:color"), color)


def _data_extenso_pt(dt, cidade="Porto") -> str:
    """
    Ex.: Porto, 06 de janeiro de 2026.
    """
    if not dt:
        return ""
    dt = _data_hora_local(dt)
    data = dt.date() if hasattr(dt, "date") else dt
    return f"{cidade}, {data.day:02d} de {_mes_extenso_pt(data.month)} de {data.year}."


def _obter_comandante_qop():
    """
    Vai buscar o comandante pela lógica pedida:
    QOPCargoPostoPessoal.numero_ordem = 1
    """
    comandante_qop = (
        QOPCargoPostoPessoal.objects
        .filter(
            qop__nome="REGIMENTO DE TRANSMISSÕES",
            numero_ordem=1,
            pessoa_vinculada__isnull=False
        )
        .select_related("pessoa_vinculada")
        .order_by("-id")
        .first()
    )
    return comandante_qop


def _mes_abrev_pt(numero_mes: int) -> str:
    meses = {
        1: "JAN", 2: "FEV", 3: "MAR", 4: "ABR",
        5: "MAI", 6: "JUN", 7: "JUL", 8: "AGO",
        9: "SET", 10: "OUT", 11: "NOV", 12: "DEZ",
    }
    return meses.get(numero_mes, "")


def _custom_date_format_pt(dt):
    """
    Ex.: 18NOV24
    """
    if not dt:
        return ""
    dt = _data_hora_local(dt)
    return f"{dt.day:02d}{_mes_abrev_pt(dt.month)}{str(dt.year)[-2:]}"


def _grupo_data_hora_pt(dt):
    """
    Ex.: 181430NOV24
    """
    if not dt:
        return ""
    dt = _data_hora_local(dt)
    return f"{dt.day:02d}{dt.hour:02d}{dt.minute:02d}{_mes_abrev_pt(dt.month)}{str(dt.year)[-2:]}"


def _set_keep_paragraph(paragraph, keep_with_next=False, keep_together=False):
    paragraph.paragraph_format.keep_with_next = keep_with_next
    paragraph.paragraph_format.keep_together = keep_together


def _to_alpha(numero: int) -> str:
    """
    1 -> a
    2 -> b
    27 -> aa
    """
    resultado = ""
    while numero > 0:
        numero -= 1
        resultado = chr(97 + (numero % 26)) + resultado
        numero //= 26
    return resultado or "a"


def _set_cell_text(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(str(text) if text is not None else "")
    run.bold = bold
    run.font.name = "Arial"
    run.font.size = Pt(font_size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def _set_run_font(run, size=11, bold=False):
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold


def _set_paragraph_format(
        paragraph,
        left_cm=0,
        space_after_pt=3,
        first_line_cm=0,
        alignment=None
):
    paragraph.paragraph_format.left_indent = Cm(left_cm)
    paragraph.paragraph_format.first_line_indent = Cm(first_line_cm)
    paragraph.paragraph_format.space_after = Pt(space_after_pt)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0

    if alignment is not None:
        paragraph.alignment = alignment


def _add_field_run(paragraph, field_code: str):
    run = paragraph.add_run()
    r = run._r

    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')

    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = field_code

    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')

    txt = OxmlElement('w:t')
    txt.text = "1"

    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')

    r.append(fld_begin)
    r.append(instr)
    r.append(fld_sep)
    r.append(txt)
    r.append(fld_end)


def _configurar_footer_paginado(sec, numero_ata):
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    _add_top_border_to_footer_paragraph(p, color="666666", size="8", space="2")

    run = p.add_run(f"Ata da Reunião de Coordenação n.º {numero_ata} ")
    _set_run_font(run, size=9)

    run = p.add_run("— Pág. ")
    _set_run_font(run, size=9)

    fld_char_1 = OxmlElement('w:fldChar')
    fld_char_1.set(qn('w:fldCharType'), 'begin')

    instr_text = OxmlElement('w:instrText')
    instr_text.set(qn('xml:space'), 'preserve')
    instr_text.text = "PAGE"

    fld_char_2 = OxmlElement('w:fldChar')
    fld_char_2.set(qn('w:fldCharType'), 'end')

    run_page = p.add_run()
    run_page._r.append(fld_char_1)
    run_page._r.append(instr_text)
    run_page._r.append(fld_char_2)

    run = p.add_run(" de ")
    _set_run_font(run, size=9)

    fld_char_1 = OxmlElement('w:fldChar')
    fld_char_1.set(qn('w:fldCharType'), 'begin')

    instr_text = OxmlElement('w:instrText')
    instr_text.set(qn('xml:space'), 'preserve')
    instr_text.text = "NUMPAGES"

    fld_char_2 = OxmlElement('w:fldChar')
    fld_char_2.set(qn('w:fldCharType'), 'end')

    run_numpages = p.add_run()
    run_numpages._r.append(fld_char_1)
    run_numpages._r.append(instr_text)
    run_numpages._r.append(fld_char_2)


def _obter_contexto_ata_reuniao(reuniao):
    participantes = ReuniaoComandoParticipante.objects.filter(
        reuniao=reuniao
    ).select_related(
        "grupo",
        "pessoa"
    ).order_by("grupo__ordem", "pessoa__nome")

    agenda = ReuniaoComandoAgenda.objects.filter(
        reuniao_comando=reuniao
    ).order_by("ordem", "id")

    grupos = ReuniaoComandoGrupos.objects.filter(
        reuniaocomandoparticipante__reuniao=reuniao
    ).distinct().order_by("ordem")

    itens = ReuniaoComandoAtaItem.objects.filter(
        reuniao_comando=reuniao
    ).select_related(
        "grupo"
    ).prefetch_related(
        "subitens"
    )

    itens_grupo = {}
    itens_cf = []
    itens_cmdt_cf = []

    for item in itens:
        if item.tipo == "grupo":
            if item.grupo_id not in itens_grupo:
                itens_grupo[item.grupo_id] = []
            itens_grupo[item.grupo_id].append(item)

        elif item.tipo == "cf":
            itens_cf.append(item)

        elif item.tipo == "cmdt_cf":
            itens_cmdt_cf.append(item)

    data_inicio = _data_hora_local(reuniao.data_hora_inicio).date()
    data_limite = data_inicio + timedelta(days=90)

    datas_relevantes = DatasRelevantes.objects.filter(
        data__gte=data_inicio,
        data__lte=data_limite
    ).order_by("data")

    # Unificar Atividades Pendentes e Planos de Manutenção
    itens_associados = []

    # Obter Atividades Pendentes associadas
    atividades_pendentes = reuniao.atividades_pendentes_reuniao.select_related(
        'atividade_pendente__pessoa_atribuicao'
    ).prefetch_related(
        Prefetch(
            'atividade_pendente__atualizacoes',
            queryset=AtividadesPendentesAtualizacoes.objects.order_by('-data', '-id')
        )
    )

    for rel in atividades_pendentes:
        ap = rel.atividade_pendente
        itens_associados.append({
            "tipo": "ap",
            "data": ap.data,
            "numero_formatado": _formatar_numero_atividade(ap),
            "origem": ap.origem,
            "designacao": ap.designacao,
            "prioridade": ap.prioridade,
            "responsavel": ap.pessoa_atribuicao.posto_forma_arma_primeiro_e_ultimo_nome if ap.pessoa_atribuicao else "",
            "data_conclusao": ap.data_limite,
            "ultima_atualizacao": _obter_ultima_atualizacao_atividade(ap),
        })

    # Obter Planos de Manutenção associados
    planos_manutencao = reuniao.planos_manutencao_reuniao.select_related(
        'plano_manutencao__plano__atribuicao',
        'plano_manutencao__plano__criticidade'
    ).prefetch_related(
        'plano_manutencao__execucao_planeamento'
    )

    for rel in planos_manutencao:
        plano = rel.plano_manutencao
        execucao = plano.execucao_planeamento.first()
        data_conclusao = execucao.data_fim if execucao and execucao.data_fim else plano.data_fim

        itens_associados.append({
            "tipo": "pgm",
            "data": execucao.data_inicio if execucao and execucao.data_inicio else plano.data_inicio,
            "numero_formatado": "-",
            "origem": "PGMUn",
            "designacao": plano.plano.designacao,
            "prioridade": plano.plano.criticidade.texto_curto if plano.plano.criticidade else None,
            "responsavel": plano.plano.atribuicao.nome if plano.plano.atribuicao else "",
            "data_conclusao": data_conclusao,
            "ultima_atualizacao": None,
        })

    # Ordenar a lista unificada por data
    itens_associados.sort(key=lambda x: x["data"] or date.min)

    comandante_qop = _obter_comandante_qop()
    comandante_nome = ""
    comandante_posto = ""

    if comandante_qop and comandante_qop.pessoa_vinculada:
        comandante_nome = comandante_qop.pessoa_vinculada.nome or ""
        comandante_posto = comandante_qop.pessoa_vinculada.forma_arma_ou_servico or ""

    return {
        "reuniao": reuniao,
        "participantes": participantes,
        "agenda": agenda,
        "grupos": grupos,
        "itens_grupo": itens_grupo,
        "itens_cf": itens_cf,
        "itens_cmdt_cf": itens_cmdt_cf,
        "datas_relevantes": datas_relevantes,
        "itens_associados": itens_associados,
        "cidade_data_assinatura": _data_extenso_pt(reuniao.data_hora_inicio, "Porto"),
        "comandante_nome": comandante_nome,
        "comandante_posto": comandante_posto,
    }


@login_required
def unidade_reuniao_comando_ata_exportar_word(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    contexto = _obter_contexto_ata_reuniao(reuniao)

    doc = Document()

    # Margens 15 mm
    sec = doc.sections[0]
    sec.top_margin = Mm(15)
    sec.bottom_margin = Mm(15)
    sec.left_margin = Mm(15)
    sec.right_margin = Mm(15)

    _configurar_footer_paginado(sec, f"{reuniao.numero:02d}")

    # Linha superior no rodapé
    if sec.footer.paragraphs:
        _add_top_border_to_footer_paragraph(
            sec.footer.paragraphs[0],
            color="666666",
            size="8",
            space="2"
        )

    # Fonte base
    estilo_normal = doc.styles["Normal"]
    estilo_normal.font.name = "Arial"
    estilo_normal.font.size = Pt(11)

    # ========= TABELA DE TÍTULO =========
    tabela_titulo = doc.add_table(rows=2, cols=2)
    tabela_titulo.style = "Table Grid"
    tabela_titulo.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabela_titulo.autofit = False

    # força layout fixo e largura total
    _set_table_fixed_layout(tabela_titulo)
    _set_table_width(tabela_titulo, 18.0)

    # 18 cm úteis: 25% = 4.5 cm | 75% = 13.5 cm
    largura_col_1 = 4.5
    largura_col_2 = 13.5

    cell_00 = tabela_titulo.cell(0, 0)
    cell_01 = tabela_titulo.cell(0, 1)
    cell_10 = tabela_titulo.cell(1, 0)
    cell_11 = tabela_titulo.cell(1, 1)

    # aplicar largura em cada célula
    _set_cell_width(cell_00, largura_col_1)
    _set_cell_width(cell_01, largura_col_2)
    _set_cell_width(cell_10, largura_col_1)
    _set_cell_width(cell_11, largura_col_2)

    # alinhamento vertical ao meio
    cell_00.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell_01.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell_10.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell_11.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    logo_path = os.path.join(settings.BASE_DIR, "static", "img", "logos", "brasao_rtm.png")
    if os.path.exists(logo_path):
        p_logo = cell_00.paragraphs[0]
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_logo = p_logo.add_run()
        run_logo.add_picture(logo_path, height=Mm(30))
    else:
        _set_cell_text(
            cell_00,
            "RTm",
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER
        )

    # Texto da célula direita da primeira linha
    p = cell_01.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("REGIMENTO DE TRANSMISSÕES")
    _set_run_font(run, size=16, bold=True)

    _set_cell_text(
        cell_10,
        _custom_date_format_pt(reuniao.data_hora_inicio).upper(),
        align=WD_ALIGN_PARAGRAPH.CENTER
    )
    _set_cell_text(
        cell_11,
        f"ATA Nº {reuniao.numero:02d} DA REUNIÃO DE COORDENAÇÃO DO RTm",
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER
    )

    doc.add_paragraph("")

    # ========= META =========
    p = doc.add_paragraph()
    r1 = p.add_run("GDH Início da reunião: ")
    _set_run_font(r1, bold=True)
    r2 = p.add_run(_grupo_data_hora_pt(reuniao.data_hora_inicio).upper())
    _set_run_font(r2)

    p = doc.add_paragraph()
    r1 = p.add_run("GDH Fim da reunião: ")
    _set_run_font(r1, bold=True)
    r2 = p.add_run(_grupo_data_hora_pt(reuniao.data_hora_fim).upper())
    _set_run_font(r2)

    p = doc.add_paragraph()
    r1 = p.add_run("Local: ")
    _set_run_font(r1, bold=True)
    r2 = p.add_run("Salão de Comandantes")
    _set_run_font(r2)

    doc.add_paragraph("")

    # ========= 1. PARTICIPANTES =========
    p = doc.add_paragraph()
    r = p.add_run("1. Participantes")
    _set_run_font(r, bold=True)

    if contexto["participantes"]:
        for participante in contexto["participantes"]:
            p = doc.add_paragraph()
            _set_paragraph_format(p, left_cm=0.6)
            r1 = p.add_run(f"{participante.grupo.abreviatura} — ")
            _set_run_font(r1, bold=True)
            r2 = p.add_run(participante.pessoa.posto_forma_arma_primeiro_e_ultimo_nome)
            _set_run_font(r2)
    else:
        p = doc.add_paragraph("Nada a referir.")
        _set_paragraph_format(p, left_cm=0.6)

    doc.add_paragraph("")

    # ========= 2. AGENDA =========
    p = doc.add_paragraph()
    r = p.add_run("2. Agenda")
    _set_run_font(r, bold=True)

    if contexto["agenda"]:
        for idx, item_agenda in enumerate(contexto["agenda"], start=1):
            p = doc.add_paragraph()
            _set_paragraph_format(p, left_cm=0.6)
            r = p.add_run(f"{_to_alpha(idx)}. {item_agenda.item}")
            _set_run_font(r)
    else:
        p = doc.add_paragraph("Nada a referir.")
        _set_paragraph_format(p, left_cm=0.6)

    doc.add_paragraph("")

    # ========= GRUPOS =========
    numero_secao = 3

    for grupo in contexto["grupos"]:
        p = doc.add_paragraph()
        r = p.add_run(f"{numero_secao}. {grupo.nome}")
        _set_run_font(r, bold=True)

        itens_grupo = contexto["itens_grupo"].get(grupo.id, [])

        if itens_grupo:
            for idx_item, item in enumerate(itens_grupo, start=1):
                p = doc.add_paragraph()
                _set_paragraph_format(p, left_cm=0.6)
                r = p.add_run(f"{_to_alpha(idx_item)}. {item.item}")
                _set_run_font(r)

                for idx_sub, sub in enumerate(item.subitens.all(), start=1):
                    texto_subitem = f"({idx_sub}) {sub.subitem}"

                    p = doc.add_paragraph()
                    _set_paragraph_format(
                        p,
                        left_cm=1.2,
                        alignment=_alignment_para_subitem(texto_subitem)
                    )
                    r = p.add_run(texto_subitem)
                    _set_run_font(r)
        else:
            p = doc.add_paragraph("Nada a referir.")
            _set_paragraph_format(p, left_cm=0.6)

        doc.add_paragraph("")
        numero_secao += 1

    # ========= CMDT CONSIDERAÇÕES FINAIS =========
    p = doc.add_paragraph()
    r = p.add_run(f"{numero_secao}. Comandante — Considerações Finais")
    _set_run_font(r, bold=True)

    if contexto["itens_cmdt_cf"]:
        for idx_item, item in enumerate(contexto["itens_cmdt_cf"], start=1):
            p = doc.add_paragraph()
            _set_paragraph_format(p, left_cm=0.6)
            r = p.add_run(f"{_to_alpha(idx_item)}. {item.item}")
            _set_run_font(r)

            for idx_sub, sub in enumerate(item.subitens.all(), start=1):
                texto_subitem = f"({idx_sub}) {sub.subitem}"

                p = doc.add_paragraph()
                _set_paragraph_format(
                    p,
                    left_cm=1.2,
                    alignment=_alignment_para_subitem(texto_subitem)
                )
                r = p.add_run(texto_subitem)
                _set_run_font(r)
    else:
        p = doc.add_paragraph("Nada a referir.")
        _set_paragraph_format(p, left_cm=0.6)

    doc.add_paragraph("")
    numero_secao += 1

    # ========= CONSIDERAÇÕES FINAIS =========
    p = doc.add_paragraph()
    r = p.add_run(f"{numero_secao}. Considerações Finais")
    _set_run_font(r, bold=True)

    if contexto["itens_cf"]:
        for idx_item, item in enumerate(contexto["itens_cf"], start=1):
            p = doc.add_paragraph()
            _set_paragraph_format(p, left_cm=0.6)
            r = p.add_run(f"{_to_alpha(idx_item)}. {item.item}")
            _set_run_font(r)

            for idx_sub, sub in enumerate(item.subitens.all(), start=1):
                texto_subitem = f"({idx_sub}) {sub.subitem}"

                p = doc.add_paragraph()
                _set_paragraph_format(
                    p,
                    left_cm=1.2,
                    alignment=_alignment_para_subitem(texto_subitem)
                )
                r = p.add_run(texto_subitem)
                _set_run_font(r)

    doc.add_paragraph("")
    numero_secao += 1

    # ========= DATAS RELEVANTES =========
    p = doc.add_paragraph()
    r = p.add_run(f"{numero_secao}. Datas Relevantes")
    _set_run_font(r, bold=True)

    if contexto["datas_relevantes"]:
        _adicionar_tabela_datas_relevantes_word(
            doc,
            contexto["datas_relevantes"]
        )
    else:
        p = doc.add_paragraph("Nada a referir.")
        _set_paragraph_format(p, left_cm=0.6)

    doc.add_paragraph("")
    numero_secao += 1

    # ========= ATIVIDADES PENDENTES =========
    p = doc.add_paragraph()
    r = p.add_run(f"{numero_secao}. Atividades Pendentes")
    _set_run_font(r, bold=True)

    if contexto["itens_associados"]:
        _adicionar_tabela_atividades_pendentes_word(
            doc,
            contexto["itens_associados"]
        )
    else:
        p = doc.add_paragraph("Nada a referir.")
        _set_paragraph_format(p, left_cm=0.6)

    doc.add_paragraph("")
    numero_secao += 1

    # ========= ASSINATURA =========
    doc.add_paragraph("")
    doc.add_paragraph("")

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p1.add_run(contexto["cidade_data_assinatura"])
    _set_run_font(r, size=11)
    _set_keep_paragraph(p1, keep_with_next=True)

    p_esp1 = doc.add_paragraph("")
    _set_keep_paragraph(p_esp1, keep_with_next=True)

    p_esp2 = doc.add_paragraph("")
    _set_keep_paragraph(p_esp2, keep_with_next=True)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run("O Comandante")
    _set_run_font(r, size=11, bold=True)
    _set_keep_paragraph(p2, keep_with_next=True)

    p_esp3 = doc.add_paragraph("")
    _set_keep_paragraph(p_esp3, keep_with_next=True)

    p_esp4 = doc.add_paragraph("")
    _set_keep_paragraph(p_esp4, keep_with_next=True)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p3.add_run(contexto["comandante_nome"])
    _set_run_font(r, size=11)
    _set_keep_paragraph(p3, keep_with_next=True)

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p4.add_run(contexto["comandante_posto"])
    _set_run_font(r, size=11)
    _set_keep_paragraph(p4, keep_together=True)

    # ========= OUTPUT =========
    output = BytesIO()
    doc.save(output)
    output.seek(0)

    nome_ficheiro = f"Ata_{reuniao.numero:02d}_{_data_hora_local(reuniao.data_hora_inicio).year}.docx"

    response = HttpResponse(
        output.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = f'attachment; filename="{nome_ficheiro}"'
    return response


@login_required
def unidade_reuniao_comando_ata_impressao(request, reuniao_id):
    reuniao = get_object_or_404(ReuniaoComando, id=reuniao_id)
    context = _obter_contexto_ata_reuniao(reuniao)

    return render(
        request,
        "unidade/reuniao_comando/ata_preview.html",
        context
    )
