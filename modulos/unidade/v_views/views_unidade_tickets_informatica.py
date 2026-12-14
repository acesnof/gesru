"""Tickets Informática: pedidos de apoio feitos pelo pessoal (Ativo/Adido com subunidade) e tratados pela SCSI.

O requerente acompanha o pedido passo a passo (Submetido → Atribuído → Em curso → Resolvido → Fechado) e troca
mensagens com a SCSI. A SCSI atribui, muda o estado, escreve notas internas, regista intervenções no material
(intervenções inopinadas ligadas ao ticket) e resolve. O requerente confirma a resolução (com avaliação) ou reabre.
"""
from __future__ import annotations

from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg, Count, F, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from ..forms import IntervencaoForm, TecnicoSCSIForm, TicketInformaticaForm, _campo_tecnico, tecnicos_scsi_em_funcoes
from ..models import IntervencaoMaterialInformatico, PessoaVinculada, TecnicoSCSI, TicketInformatica as Ticket, TicketInformaticaEvento as Evento
from .views_unidade_gestao_parque_informatico import joins_pessoa, ok

T = "unidade/tickets_informatica/"
GRUPOS_GESTAO = ("ADMIN Administradores", "CCS Secção de Comunicações e Sistemas de Informação", "CCS SCSI Equipa de Sistemas de Informação")
SITUACOES_ELEGIVEIS = ("Ativo", "Adido")


# ---------------------------------------------------------------------
# Permissões e auxiliares
# ---------------------------------------------------------------------
def gere_tickets(user):
    return user.is_authenticated and user.groups.filter(name__in=GRUPOS_GESTAO).exists()


def pessoa_do(user):
    try:
        return user.pessoa_vinculada
    except PessoaVinculada.DoesNotExist:
        return None


def motivo_sem_acesso(pessoa):
    """'' se a pessoa pode abrir tickets; senão o motivo."""
    if not pessoa:
        return "A sua conta não está associada a uma pessoa da Unidade."
    situacao = getattr(getattr(getattr(pessoa.user, "pessoa_vinculada_identificacao", None), "situacao_atual", None), "situacao_atual", "")
    if situacao not in SITUACOES_ELEGIVEIS:
        return "Só o pessoal na situação Ativo ou Adido pode abrir tickets."
    if not getattr(getattr(pessoa.user, "pessoa_vinculada_colocacao", None), "subunidade_id", None):
        return "Para abrir tickets tem de ter uma subunidade atribuída."
    return ""


def _modal(request, template, contexto):
    return JsonResponse({"success": False, "html": render_to_string(T + "modals/" + template, contexto, request=request)})


def _qs():
    return Ticket.objects.select_related(
        "material", "requerente", *joins_pessoa("requerente"), "tecnico", *joins_pessoa("tecnico"),
    )


def _ticket_visivel(request, pk):
    """Ticket do próprio (requerente ou quem criou) ou qualquer ticket, para quem gere."""
    ticket = get_object_or_404(_qs(), pk=pk)
    if gere_tickets(request.user) or ticket.criado_por_id == request.user.id or ticket.requerente.user_id == request.user.id:
        return ticket
    raise Http404


def _gestao(view):
    def envolvida(request, *args, **kwargs):
        if not gere_tickets(request.user):
            return redirect("/acesso_negado/")
        return view(request, *args, **kwargs)
    return login_required(login_url="/login/")(envolvida)


def registar_evento(ticket, user, tipo, texto="", estado=None, interno=False, intervencao=None):
    return Evento.objects.create(
        ticket=ticket, tipo=tipo, texto=texto, estado_novo=estado or "", interno=interno,
        da_scsi=gere_tickets(user) and ticket.requerente.user_id != user.id, autor=user, intervencao=intervencao,
    )


def mudar_estado(ticket, user, estado, texto="", interno=False):
    """Muda o estado (com as datas de cada passo) e regista o evento."""
    agora = timezone.now()
    ticket.estado = estado
    if estado == "ATRIBUIDO" and not ticket.atribuido_em:
        ticket.atribuido_em = agora
    if estado == "RESOLVIDO":
        ticket.resolvido_em = agora
    if estado == "FECHADO":
        ticket.fechado_em = agora
    if estado in Ticket.ESTADOS_ABERTOS:
        ticket.resolvido_em = ticket.fechado_em = None
    ticket.save()
    registar_evento(ticket, user, "ESTADO", texto, estado=estado, interno=interno)


# ---------------------------------------------------------------------
# Utilizador
# ---------------------------------------------------------------------
@login_required(login_url="/login/")
def tickets_informatica(request):
    pessoa = pessoa_do(request.user)
    tickets = _qs().filter(Q(requerente=pessoa) | Q(criado_por=request.user)) if pessoa else _qs().filter(criado_por=request.user)
    tickets = list(tickets.annotate(n_mensagens=Count("eventos", filter=Q(eventos__tipo="MENSAGEM", eventos__da_scsi=True))).order_by("-criado_em"))
    return render(request, T + "index.html", {
        "tickets": tickets,
        "abertos": [t for t in tickets if t.aberto or t.estado == "RESOLVIDO"],
        "fechados": [t for t in tickets if not (t.aberto or t.estado == "RESOLVIDO")],
        "sem_acesso": motivo_sem_acesso(pessoa),
        "gere": gere_tickets(request.user),
    })


@login_required(login_url="/login/")
def ticket_novo(request):
    pessoa = pessoa_do(request.user)
    motivo = motivo_sem_acesso(pessoa)
    if motivo:
        return _modal(request, "aviso.html", {"titulo": "Novo ticket", "mensagem": motivo})
    if request.method == "POST":
        form = TicketInformaticaForm(request.POST, pessoa=pessoa)
        if form.is_valid():
            with transaction.atomic():
                ticket = form.save(commit=False)
                ticket.requerente = pessoa
                ticket.criado_por = request.user
                ticket.save()
                registar_evento(ticket, request.user, "CRIACAO", "Pedido submetido.", estado="NOVO")
            return ok(abrir=reverse("ticket_informatica_detalhe", args=[ticket.pk]))
    else:
        form = TicketInformaticaForm(pessoa=pessoa, initial={"local": _local_da_pessoa(pessoa)})
    return _modal(request, "ticket_form.html", {"form": form})


def _local_da_pessoa(pessoa):
    from ..models import DistribuicaoMaterialInformatico
    d = DistribuicaoMaterialInformatico.objects.filter(pessoa_atribuicao=pessoa).exclude(local_atribuicao=None).select_related("local_atribuicao").first()
    return d.local_atribuicao.local if d else ""


@login_required(login_url="/login/")
def ticket_informatica_detalhe(request, pk):
    ticket = _ticket_visivel(request, pk)
    gere = gere_tickets(request.user)
    eventos = ticket.eventos.select_related("autor", "autor__pessoa_vinculada", "intervencao")
    if not gere:
        eventos = eventos.filter(interno=False)
    e_requerente = ticket.requerente.user_id == request.user.id or ticket.criado_por_id == request.user.id
    eventos = list(eventos)
    # data de cada passo: a última vez que o ticket lá chegou (reaberturas contam a partir da mais recente)
    datas = {"NOVO": ticket.criado_em}
    for e in eventos:
        if e.tipo == "ESTADO" and e.estado_novo:
            datas["EM_CURSO" if e.estado_novo == "PENDENTE" else e.estado_novo] = e.criado_em
    icones = {"NOVO": "ti-send", "ATRIBUIDO": "ti-user-check", "EM_CURSO": "ti-tool", "RESOLVIDO": "ti-circle-check", "FECHADO": "ti-lock"}
    atual = ticket.passo_atual
    passos_info = []
    for i, (chave, nome) in enumerate(Ticket.PASSOS):
        classe = "feito" if i < atual or (i == atual and chave == "FECHADO") else "atual" if i == atual else ""
        if classe == "atual" and ticket.estado == "PENDENTE":
            classe, nome = "atual aguarda", "A aguardar"
        passos_info.append({"nome": nome, "classe": classe, "icone": "ti-check" if classe == "feito" else icones[chave],
                            "data": datas.get(chave) if i <= atual else None})
    aguarda = next((e.texto for e in reversed(eventos) if e.tipo == "ESTADO" and e.estado_novo == "PENDENTE"), "")
    return render(request, T + "detalhe.html", {
        "passos_info": passos_info, "aguarda": aguarda,
        "ticket": ticket, "eventos": eventos, "gere": gere, "e_requerente": e_requerente,
        "passos": Ticket.PASSOS, "intervencoes": ticket.intervencoes.select_related("material") if gere else [],
        "outros_abertos": _qs().filter(requerente=ticket.requerente, estado__in=Ticket.ESTADOS_ABERTOS).exclude(pk=ticket.pk)[:5] if gere else [],
    })


@login_required(login_url="/login/")
@require_POST
def ticket_mensagem(request, pk):
    ticket = _ticket_visivel(request, pk)
    texto = (request.POST.get("texto") or "").strip()
    gere = gere_tickets(request.user)
    if texto:
        interno = gere and request.POST.get("interno") == "on"
        with transaction.atomic():
            registar_evento(ticket, request.user, "NOTA" if interno else "MENSAGEM", texto, interno=interno)
            # o requerente responde a um pedido de informação: volta a «Em curso»
            if not gere and ticket.estado == "PENDENTE":
                mudar_estado(ticket, request.user, "EM_CURSO", "Resposta do requerente.")
            else:
                ticket.save(update_fields=["atualizado_em"])
    else:
        messages.error(request, "Escreva a mensagem antes de enviar.")
    return redirect(reverse("ticket_informatica_detalhe", args=[pk]) + "#pi-fim")


def _acao_requerente(request, pk, estados):
    ticket = _ticket_visivel(request, pk)
    if not (ticket.requerente.user_id == request.user.id or ticket.criado_por_id == request.user.id or gere_tickets(request.user)):
        raise Http404
    return ticket if ticket.estado in estados else None


@login_required(login_url="/login/")
def ticket_cancelar(request, pk):
    ticket = _acao_requerente(request, pk, ("NOVO", "ATRIBUIDO", "PENDENTE"))
    if not ticket:
        return _modal(request, "aviso.html", {"titulo": "Cancelar ticket", "mensagem": "Este ticket já não pode ser cancelado."})
    if request.method == "POST":
        mudar_estado(ticket, request.user, "CANCELADO", (request.POST.get("texto") or "").strip() or "Cancelado pelo requerente.")
        return ok()
    return _modal(request, "cancelar.html", {"ticket": ticket})


@login_required(login_url="/login/")
def ticket_confirmar(request, pk):
    """O requerente confirma que ficou resolvido (com avaliação) e o ticket fecha; ou diz que não ficou e reabre."""
    ticket = _acao_requerente(request, pk, ("RESOLVIDO",))
    if not ticket:
        return _modal(request, "aviso.html", {"titulo": "Confirmar resolução", "mensagem": "Este ticket não está à espera de confirmação."})
    if request.method == "POST":
        resolvido = request.POST.get("resolvido") != "nao"
        texto = (request.POST.get("texto") or "").strip()
        with transaction.atomic():
            if resolvido:
                nota = request.POST.get("avaliacao", "")
                ticket.avaliacao = int(nota) if nota.isdigit() and 1 <= int(nota) <= 5 else None
                ticket.avaliacao_comentario = texto[:255]
                mudar_estado(ticket, request.user, "FECHADO", "Resolução confirmada pelo requerente.")
                if ticket.avaliacao or texto:
                    registar_evento(ticket, request.user, "AVALIACAO", texto)
            else:
                if not texto:
                    return _modal(request, "confirmar.html", {"ticket": ticket, "erro": "Explique o que continua por resolver.", "resolvido": "nao"})
                mudar_estado(ticket, request.user, "EM_CURSO", texto)
        return ok()
    return _modal(request, "confirmar.html", {"ticket": ticket, "resolvido": request.GET.get("resolvido", "sim")})


# ---------------------------------------------------------------------
# Gestão (SCSI)
# ---------------------------------------------------------------------
def totais_tickets(hoje=None):
    hoje = hoje or timezone.localdate()
    qs = Ticket.objects.all()
    resolvidos = qs.exclude(resolvido_em=None).filter(resolvido_em__date__gte=hoje - timedelta(days=90))
    media = resolvidos.annotate(d=F("resolvido_em") - F("criado_em")).aggregate(m=Avg("d"))["m"]
    return {
        "novos": qs.filter(estado="NOVO").count(),
        "em_curso": qs.filter(estado__in=("ATRIBUIDO", "EM_CURSO")).count(),
        "pendentes": qs.filter(estado="PENDENTE").count(),
        "por_confirmar": qs.filter(estado="RESOLVIDO").count(),
        "abertos": qs.filter(estado__in=Ticket.ESTADOS_ABERTOS).count(),
        "fechados_mes": qs.filter(estado__in=("RESOLVIDO", "FECHADO"), resolvido_em__year=hoje.year, resolvido_em__month=hoje.month).count(),
        "tempo_medio_h": round(media.total_seconds() / 3600, 1) if media else None,
        "avaliacao": qs.exclude(avaliacao=None).aggregate(m=Avg("avaliacao"))["m"],
    }


@_gestao
def tickets_informatica_gestao(request):
    return render(request, "unidade/gestao_parque_informatico/tickets/index.html", {
        "totais": totais_tickets(), "estados": Ticket.ESTADOS, "categorias": Ticket.CATEGORIAS,
        "eu": pessoa_do(request.user), "tecnicos": tecnicos_scsi_em_funcoes(),
    })


@_gestao
@require_GET
def tickets_informatica_gestao_tabela(request):
    tickets = list(_qs().annotate(n_intervencoes=Count("intervencoes")).order_by("-criado_em"))
    ordem = {"NOVO": 0, "EM_CURSO": 1, "ATRIBUIDO": 1, "PENDENTE": 2, "RESOLVIDO": 3, "FECHADO": 4, "CANCELADO": 5}
    peso = {"URGENTE": 0, "ALTA": 1, "NORMAL": 2, "BAIXA": 3}
    tickets.sort(key=lambda t: (ordem[t.estado], peso[t.prioridade] if t.aberto else 0, -t.criado_em.timestamp()))
    eu = pessoa_do(request.user)
    html = render_to_string("unidade/gestao_parque_informatico/tickets/partials/tabela.html", {"tickets": tickets, "eu_id": eu.pk if eu else None, "agora": timezone.now()}, request=request)
    return JsonResponse({"html": html})


@_gestao
def ticket_atribuir(request, pk):
    ticket = get_object_or_404(_qs(), pk=pk)
    from django import forms as djforms

    class Atribuir(djforms.Form):
        tecnico = djforms.ModelChoiceField(label="Técnico", queryset=PessoaVinculada.objects.none(), required=True)
        prioridade = djforms.ChoiceField(label="Prioridade", choices=Ticket.PRIORIDADES, widget=djforms.Select(attrs={"class": "form-select"}))

    if request.method == "POST":
        form = Atribuir(request.POST)
        _campo_tecnico(form.fields["tecnico"], ticket.tecnico_id)
        if form.is_valid():
            with transaction.atomic():
                tecnico, prioridade = form.cleaned_data["tecnico"], form.cleaned_data["prioridade"]
                mudou_tecnico = tecnico.pk != ticket.tecnico_id
                if prioridade != ticket.prioridade:
                    registar_evento(ticket, request.user, "NOTA", f"Prioridade: {ticket.get_prioridade_display()} → {dict(Ticket.PRIORIDADES)[prioridade]}.", interno=True)
                ticket.tecnico, ticket.prioridade = tecnico, prioridade
                ticket.save()
                if mudou_tecnico:
                    registar_evento(ticket, request.user, "ATRIBUICAO", f"Atribuído a {tecnico.posto_forma_arma_primeiro_e_ultimo_nome}.")
                if ticket.estado == "NOVO":
                    mudar_estado(ticket, request.user, "ATRIBUIDO")
            return ok()
    else:
        eu = pessoa_do(request.user)
        form = Atribuir(initial={"tecnico": ticket.tecnico_id or (eu.pk if eu else None), "prioridade": ticket.prioridade})
        _campo_tecnico(form.fields["tecnico"], ticket.tecnico_id)
    return _modal(request, "atribuir.html", {"form": form, "ticket": ticket})


ESTADOS_GESTAO = (("EM_CURSO", "Em curso"), ("PENDENTE", "A aguardar (informação do requerente, peças, terceiros…)"), ("ATRIBUIDO", "Atribuído (por iniciar)"))


@_gestao
def ticket_estado(request, pk):
    ticket = get_object_or_404(_qs(), pk=pk)
    erro = ""
    if request.method == "POST":
        estado = request.POST.get("estado")
        texto = (request.POST.get("texto") or "").strip()
        if estado not in dict(ESTADOS_GESTAO):
            erro = "Escolha o estado."
        elif estado == "PENDENTE" and not texto:
            erro = "Diga ao requerente o que se aguarda."
        else:
            mudar_estado(ticket, request.user, estado, texto)
            return ok()
    return _modal(request, "estado.html", {"ticket": ticket, "estados": ESTADOS_GESTAO, "erro": erro, "post": request.POST})


@_gestao
def ticket_resolver(request, pk):
    ticket = get_object_or_404(_qs(), pk=pk)
    erro = ""
    if request.method == "POST":
        texto = (request.POST.get("texto") or "").strip()
        if not texto:
            erro = "Descreva a resolução: é o que o requerente vai ler."
        else:
            with transaction.atomic():
                ticket.resolucao = texto
                if not ticket.tecnico_id:
                    ticket.tecnico = pessoa_do(request.user)
                mudar_estado(ticket, request.user, "RESOLVIDO", texto)
            return ok()
    return _modal(request, "resolver.html", {"ticket": ticket, "erro": erro, "texto": request.POST.get("texto", ticket.resolucao)})


@_gestao
def ticket_fechar(request, pk):
    """Fechar sem confirmação do requerente (ex.: não respondeu) ou reabrir um ticket fechado/cancelado."""
    ticket = get_object_or_404(_qs(), pk=pk)
    reabrir = not (ticket.aberto or ticket.estado == "RESOLVIDO")
    if request.method == "POST":
        texto = (request.POST.get("texto") or "").strip()
        mudar_estado(ticket, request.user, "EM_CURSO" if reabrir else "FECHADO", texto or ("Reaberto pela SCSI." if reabrir else "Fechado pela SCSI."))
        return ok()
    return _modal(request, "fechar.html", {"ticket": ticket, "reabrir": reabrir})


@_gestao
def ticket_intervencao(request, pk):
    """Regista uma intervenção inopinada no material, ligada ao ticket (fica no histórico do equipamento)."""
    ticket = get_object_or_404(_qs(), pk=pk)
    action = reverse("ticket_informatica_intervencao", args=[pk])
    if request.method == "POST":
        form = IntervencaoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                for material in form.cleaned_data["materiais"]:
                    obj = form.save(commit=False)
                    obj.pk = None
                    obj._state.adding = True
                    obj.material, obj.ticket, obj.criado_por = material, ticket, request.user
                    obj.save()
                    texto = f"{obj.titulo} — {material.tipo} {material.sn or ''}".strip()
                    registar_evento(ticket, request.user, "INTERVENCAO", texto + (f"\n{obj.descricao}" if obj.descricao else ""),
                                    interno=request.POST.get("publica") != "on", intervencao=obj)
                form.atualizar_material(form.cleaned_data["materiais"])
                if ticket.estado in ("NOVO", "ATRIBUIDO"):
                    if not ticket.tecnico_id:
                        ticket.tecnico = pessoa_do(request.user)
                    mudar_estado(ticket, request.user, "EM_CURSO")
            return ok()
    else:
        form = IntervencaoForm(initial={
            "materiais": [ticket.material_id] if ticket.material_id else [], "titulo": ticket.assunto,
            "tecnico": ticket.tecnico_id, "tipo": "CORRETIVA",
        })
    return JsonResponse({"success": False, "html": render_to_string(
        "unidade/gestao_parque_informatico/manutencao/modals/intervencao_form.html",
        {"form": form, "titulo": f"Intervenção · {ticket.referencia}", "action": action, "ticket": ticket}, request=request)})


# ---------------------------------------------------------------------
# Gestão Técnicos (lista de técnicos da SCSI, com início e fim de funções)
# ---------------------------------------------------------------------
TT = "unidade/gestao_parque_informatico/tickets/tecnicos/"


def _modal_tecnico(request, template, contexto):
    return JsonResponse({"success": False, "html": render_to_string(TT + "modals/" + template, contexto, request=request)})


@_gestao
def tecnicos_scsi(request):
    periodos = TecnicoSCSI.objects.all()
    hoje = timezone.localdate()
    return render(request, TT + "index.html", {
        "em_funcoes": periodos.filter(TecnicoSCSI.filtro_em_funcoes(hoje)).values("pessoa").distinct().count(),
        "a_iniciar": periodos.filter(data_inicio__gt=hoje).count(),
        "terminados": periodos.filter(data_fim__lt=hoje).count(),
    })


@_gestao
@require_GET
def tecnicos_scsi_tabela(request):
    periodos = list(TecnicoSCSI.objects.select_related("pessoa", *joins_pessoa("pessoa")))
    contagens = {
        linha["tecnico"]: linha for linha in Ticket.objects.exclude(tecnico=None).values("tecnico").annotate(
            abertos=Count("id", filter=Q(estado__in=Ticket.ESTADOS_ABERTOS)),
            resolvidos=Count("id", filter=Q(estado__in=("RESOLVIDO", "FECHADO"))),
        )
    }
    ordem = {"em_funcoes": 0, "a_iniciar": 1, "terminado": 2}
    for p in periodos:
        c = contagens.get(p.pessoa_id, {})
        p.abertos, p.resolvidos = c.get("abertos", 0), c.get("resolvidos", 0)
        identificacao = getattr(p.pessoa.user, "pessoa_vinculada_identificacao", None)
        p.antiguidade = getattr(identificacao, "codigo_antiguidade_relativa", None) or 10 ** 9
    periodos.sort(key=lambda p: (ordem[p.situacao], p.antiguidade, -p.data_inicio.toordinal()))
    html = render_to_string(TT + "partials/tabela.html", {"periodos": periodos}, request=request)
    return JsonResponse({"html": html})


@_gestao
def tecnico_scsi_adicionar(request):
    form = TecnicoSCSIForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        tecnico = form.save(commit=False)
        tecnico.criado_por = request.user
        tecnico.save()
        return ok()
    return _modal_tecnico(request, "form.html", {"form": form, "titulo": "Novo técnico", "action": reverse("tecnico_scsi_adicionar")})


@_gestao
def tecnico_scsi_editar(request, pk):
    tecnico = get_object_or_404(TecnicoSCSI.objects.select_related("pessoa", *joins_pessoa("pessoa")), pk=pk)
    form = TecnicoSCSIForm(request.POST or None, instance=tecnico)
    if request.method == "POST" and form.is_valid():
        form.save()
        return ok()
    return _modal_tecnico(request, "form.html", {"form": form, "tecnico": tecnico, "titulo": "Editar técnico", "action": reverse("tecnico_scsi_editar", args=[pk])})


@_gestao
def tecnico_scsi_apagar(request, pk):
    tecnico = get_object_or_404(TecnicoSCSI.objects.select_related("pessoa", *joins_pessoa("pessoa")), pk=pk)
    if request.method == "POST":
        tecnico.delete()
        return ok()
    return JsonResponse({"success": False, "html": render_to_string("unidade/gestao_parque_informatico/modals/apagar.html", {
        "titulo": "Apagar técnico",
        "action": reverse("tecnico_scsi_apagar", args=[pk]),
        "pergunta": "Apagar este registo da lista de técnicos?",
        "detalhes": [tecnico.pessoa.posto_forma_arma_primeiro_e_ultimo_nome,
                     f"Início: {tecnico.data_inicio:%d/%m/%Y}" + (f" · Fim: {tecnico.data_fim:%d/%m/%Y}" if tecnico.data_fim else "")],
        "aviso": "Os tickets e as intervenções já atribuídos mantêm-se. Se deixou de ser técnico, prefira indicar o fim de funções: fica o histórico.",
    }, request=request)})
