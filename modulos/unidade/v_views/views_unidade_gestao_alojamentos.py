from modulos.unidade.forms import *
from modulos.unidade.filters import *
from django.template.loader import render_to_string
from modulos.unidade.utils import *
from django.views.decorators.http import require_GET, require_POST
from django.http import HttpResponseBadRequest
from django.db import transaction
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from ..decorators import admin_gestao_alojamento
from ..utils import user_has_acesso_edificio
from datetime import datetime, timedelta, date
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.shortcuts import render

from ..models import (
    GestaoAlojamentoPiso,
    GestaoAlojamentoDependencia,
    GestaoAlojamentoRecursos,
    GestaoAlojamentoAtribuicao,
    GestaoAlojamentoPlantaMarcacao,
)


@login_required(login_url="/login/")
def unidade_gestao_alojamentos(request):
    return render(request, 'unidade/gestao_alojamento/unidade.html')


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes(request):
    return render(request, 'unidade/gestao_alojamento/messes/messes.html')


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas(request):
    return render(request, 'unidade/gestao_alojamento/casernas/casernas.html')


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_lista_alojamento(request):
    hoje = timezone.now().date()
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        Q(data_fim__gte=hoje)).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/alojamentos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_lista_alojamento_imprimir(request):
    hoje = timezone.now().date()
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        Q(data_fim__gte=hoje)).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_lista_alojamento_global(request):
    e_global = 1
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))).order_by('alojamento__andar',
                                                                                      'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "e_global": e_global,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/alojamentos.html', context)


# _____________________________________________________________ NOVA GESTÃO ALOJAMENTO __________________________________________________________________________________________ #


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamento_administracao(request):
    # Admin total vê tudo (tenente, sargento, etc.)
    if request.user.is_superuser or admin_gestao_alojamento_administracao(request.user):
        edificios = GestaoAlojamentoEdificios.objects.all()

    else:
        edificios = edificios_permitidos_para_user(request.user)

    edificios = edificios.prefetch_related(
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentorecursos_set"
    )

    context = {
        "edificios": edificios,
        "user_is_admin": request.user.is_superuser or admin_gestao_alojamento_administracao(request.user),
    }

    return render(
        request,
        "unidade/gestao_alojamento/administracao/alojamentos.html",
        context,
    )


def ajax_render_form(request, form, template):
    html = render_to_string(template, {"form": form}, request=request)
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
def ajax_edificio_form(request, id=None):
    obj = get_object_or_404(GestaoAlojamentoEdificios, id=id) if id else None

    if request.method == "POST":
        form = EdificioForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    form = EdificioForm(instance=obj)
    return ajax_render_form(
        request,
        form,
        "unidade/gestao_alojamento/administracao/ajax/form_edificio.html",
    )


@login_required(login_url="/login/")
def ajax_edificio_delete(request, id):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método não permitido."})

    obj = get_object_or_404(GestaoAlojamentoEdificios, id=id)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def ajax_piso_form(request, id=None):
    obj = get_object_or_404(GestaoAlojamentoPiso, id=id) if id else None

    if request.method == "POST":
        form = PisoForm(request.POST, request.FILES, instance=obj)  # ✅ AQUI
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    # GET -> podemos receber edificio via querystring ?edificio=ID
    initial = {}
    edificio_id = request.GET.get("edificio")
    if edificio_id and not obj:
        try:
            initial["edificio"] = GestaoAlojamentoEdificios.objects.get(id=edificio_id)
        except GestaoAlojamentoEdificios.DoesNotExist:
            pass

    form = PisoForm(instance=obj, initial=initial)
    return ajax_render_form(
        request,
        form,
        "unidade/gestao_alojamento/administracao/ajax/form_piso.html",
    )


@login_required(login_url="/login/")
def ajax_piso_delete(request, id):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método não permitido."})

    obj = get_object_or_404(GestaoAlojamentoPiso, id=id)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def ajax_dependencia_form(request, id=None):
    obj = get_object_or_404(GestaoAlojamentoDependencia, id=id) if id else None

    if request.method == "POST":
        form = DependenciaForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    # GET -> podemos receber piso via ?piso=ID
    initial = {}
    piso_id = request.GET.get("piso")
    if piso_id and not obj:
        try:
            initial["edificio_piso"] = GestaoAlojamentoPiso.objects.get(id=piso_id)
        except GestaoAlojamentoPiso.DoesNotExist:
            pass

    form = DependenciaForm(instance=obj, initial=initial)
    return ajax_render_form(
        request,
        form,
        "unidade/gestao_alojamento/administracao/ajax/form_dependencia.html",
    )


@login_required(login_url="/login/")
def ajax_dependencia_delete(request, id):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método não permitido."})

    obj = get_object_or_404(GestaoAlojamentoDependencia, id=id)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def ajax_recurso_form(request, id=None):
    user = request.user

    # Objeto se for edição
    obj = get_object_or_404(GestaoAlojamentoRecursos, id=id) if id else None

    # --------- PERMISSÃO PARA EDITAR RECURSO EXISTENTE ---------
    if obj is not None:
        edif_obj = obj.edificio_piso_dependencia.edificio_piso.edificio
        if not user_has_acesso_edificio(user, edif_obj):
            return JsonResponse({
                "success": False,
                "error": "Não tem permissão para gerir recursos nesta dependência."
            })

    # --------- QS DE DEPENDÊNCIAS PERMITIDAS PARA ESTE USER ---------
    # Admin global vê tudo
    if user.is_superuser or admin_gestao_alojamento_administracao(user):
        deps_qs = GestaoAlojamentoDependencia.objects.select_related(
            "edificio_piso__edificio"
        ).all()
    else:
        edificios_permitidos = edificios_permitidos_para_user(user)
        deps_qs = GestaoAlojamentoDependencia.objects.select_related(
            "edificio_piso__edificio"
        ).filter(edificio_piso__edificio__in=edificios_permitidos)

    # --------- INITIAL (quando vem via ?dependencia=ID) ---------
    initial = {}
    dep_id = request.GET.get("dependencia")
    if dep_id and not obj:
        try:
            dep = GestaoAlojamentoDependencia.objects.select_related(
                "edificio_piso__edificio"
            ).get(id=dep_id)

            # impedir que alguém passe uma dependencia à qual não tem acesso
            if not user_has_acesso_edificio(user, dep.edificio_piso.edificio):
                return JsonResponse({
                    "success": False,
                    "error": "Não tem permissão para gerir recursos nesta dependência."
                })

            initial["edificio_piso_dependencia"] = dep
        except GestaoAlojamentoDependencia.DoesNotExist:
            pass

    # --------- POST: GUARDAR ---------
    if request.method == "POST":
        form = RecursoForm(request.POST, instance=obj)
        # filtra o campo da dropdown
        form.fields["edificio_piso_dependencia"].queryset = deps_qs

        if form.is_valid():
            recurso = form.save(commit=False)

            # Segurança extra: garantir que a dependencia escolhida é permitida
            dep_escolhida = recurso.edificio_piso_dependencia
            if not user_has_acesso_edificio(
                    user,
                    dep_escolhida.edificio_piso.edificio
            ):
                return JsonResponse({
                    "success": False,
                    "error": "Não tem permissão para guardar recursos nesta dependência."
                })

            # buscar recursos do mesmo tipo na mesma dependência
            qs = GestaoAlojamentoRecursos.objects.filter(
                edificio_piso_dependencia=recurso.edificio_piso_dependencia,
                nome=recurso.nome
            ).order_by("numero")

            # definir número automaticamente se é novo recurso
            if obj is None:
                recurso.numero = (qs.last().numero + 1) if qs.exists() else 1

            recurso.save()
            return JsonResponse({"success": True})

        return JsonResponse({"success": False, "errors": form.errors})

    # --------- GET: MOSTRAR FORM ---------
    form = RecursoForm(instance=obj, initial=initial)
    form.fields["edificio_piso_dependencia"].queryset = deps_qs

    return ajax_render_form(
        request,
        form,
        "unidade/gestao_alojamento/administracao/ajax/form_recurso.html",
    )


@login_required(login_url="/login/")
def ajax_recurso_delete(request, id):
    if request.method != "POST":
        return JsonResponse({"success": False})

    obj = get_object_or_404(GestaoAlojamentoRecursos, id=id)

    dependencia = obj.edificio_piso_dependencia
    tipo = obj.nome

    obj.delete()

    # renumerar automaticamente
    qs = GestaoAlojamentoRecursos.objects.filter(
        edificio_piso_dependencia=dependencia,
        nome=tipo
    ).order_by("numero")

    n = 1
    for r in qs:
        r.numero = n
        r.save()
        n += 1

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url="/acesso_negado/")
def unidade_gestao_alojamento_atribuicao(request):
    """
    View principal da página de Atribuição.
    - Monta a árvore (Edifício -> Piso -> Dependência -> Recurso)
    - Para cada recurso:
        - atrib_ativa: atribuição ativa hoje (inclui permanente)
        - future_atribs: atribuições futuras (data_inicio > hoje)
    - Monta também a tabela de relatório (tabela_recursos) com multi-linha
      (atual + futuras) para exportações Word/Excel.
    - ✅ NOVO: inclui campo "responsavel" (Sim/vazio) por linha (atual + futuras)
      baseado em GestaoAlojamentoAtribuicao.responsavel_dependencia
    """
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = date.today()

    # ---------------------------------------------
    # 1) Edifícios visíveis conforme permissões
    # ---------------------------------------------
    if request.user.is_superuser or admin_gestao_alojamento_administracao(request.user):
        edificios = GestaoAlojamentoEdificios.objects.all()
    else:
        edificios = edificios_permitidos_para_user(request.user)

    # ---------------------------------------------
    # 2) Prefetch para evitar N+1 queries
    # ---------------------------------------------
    edificios = edificios.prefetch_related(
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentorecursos_set",
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentorecursos_set__atribuicoes",
    )

    pessoas = pessoas_elegiveis_para_alojamento()

    # ---------------------------------------------
    # 3) Construção da tabela de relatório
    # ---------------------------------------------
    tabela = []

    for edif in edificios:
        for piso in edif.gestaoalojamentopiso_set.all():
            for dep in piso.gestaoalojamentodependencia_set.all():
                for rec in dep.gestaoalojamentorecursos_set.all():

                    # -----------------------------
                    # A) Atribuição ativa HOJE
                    # -----------------------------
                    atrib_ativa = None
                    for a in rec.atribuicoes.all():
                        if a.data_inicio and a.data_inicio <= hoje:
                            if a.permanente or (a.data_fim and a.data_fim >= hoje):
                                atrib_ativa = a
                                break

                    # -----------------------------
                    # B) Atribuições futuras
                    # -----------------------------
                    future_atribs = [
                        a for a in rec.atribuicoes.all()
                        if a.data_inicio and a.data_inicio > hoje
                    ]
                    future_atribs.sort(key=lambda x: x.data_inicio)

                    # Anexar ao recurso para uso na árvore no template
                    rec.atrib_ativa = atrib_ativa
                    rec.future_atribs = future_atribs

                    # -----------------------------
                    # C) Multi-linhas para relatório
                    # -----------------------------
                    linhas_inicio = []
                    linhas_fim = []
                    linhas_resp = []
                    linhas_ident = []
                    linhas_obs = []

                    # --- Atual ---
                    if atrib_ativa:
                        # Início
                        linhas_inicio.append(
                            atrib_ativa.data_inicio.strftime("%d/%m/%Y")
                            if atrib_ativa.data_inicio else ""
                        )

                        # Fim (----- se permanente)
                        if atrib_ativa.permanente:
                            linhas_fim.append("-----")
                        else:
                            linhas_fim.append(
                                atrib_ativa.data_fim.strftime("%d/%m/%Y")
                                if atrib_ativa.data_fim else ""
                            )

                        # Responsável
                        linhas_resp.append("Sim" if atrib_ativa.responsavel_dependencia else "")

                        # Identificação
                        linhas_ident.append(atrib_ativa.pessoa_identificacao or "")

                        # Observações
                        if atrib_ativa.observacoes:
                            linhas_obs.append(atrib_ativa.observacoes)
                        else:
                            linhas_obs.append("")  # manter alinhamento com as outras colunas

                    # --- Futuras ---
                    for f in future_atribs:
                        # Início futura
                        linhas_inicio.append(
                            f.data_inicio.strftime("%d/%m/%Y") if f.data_inicio else ""
                        )

                        # Fim futura
                        if f.permanente:
                            linhas_fim.append("-----")
                        else:
                            linhas_fim.append(
                                f.data_fim.strftime("%d/%m/%Y") if f.data_fim else ""
                            )

                        # Responsável futura
                        linhas_resp.append("Sim" if f.responsavel_dependencia else "")

                        # Identificação futura COM [F]
                        linhas_ident.append(f"[F] {f.pessoa_identificacao}")

                        # Observações futuras
                        if f.observacoes:
                            linhas_obs.append(f"[F] {f.observacoes}")
                        else:
                            linhas_obs.append("")

                    # joins HTML
                    data_inicio_str = "<br>".join(linhas_inicio)
                    data_fim_str = "<br>".join(linhas_fim)
                    responsavel_str = "<br>".join(linhas_resp)
                    identificacao_str = "<br>".join(linhas_ident)
                    observacoes_str = "<br>".join(linhas_obs)

                    # Linha final para tabela
                    tabela.append({
                        "edificio": edif.nome,
                        "piso": piso.nome,
                        "dependencia": dep.nome,
                        "recurso": f"{rec.nome} {rec.numero}",
                        "estado": "Ocupado" if atrib_ativa else "Livre",
                        "tipo": "P" if atrib_ativa and atrib_ativa.permanente else "",
                        "data_inicio": data_inicio_str,
                        "data_fim": data_fim_str,
                        "responsavel": responsavel_str,
                        "identificacao": identificacao_str,
                        "observacoes": observacoes_str,
                    })

    return render(
        request,
        "unidade/gestao_alojamento/atribuicao/alojamentos.html",
        {
            "feriados_anuais": feriados_anuais,
            "edificios": edificios,
            "pessoas": pessoas,
            "today": hoje,
            "tabela_recursos": tabela,
        },
    )


@login_required(login_url="/login/")
def ajax_atribuicao_form(request, recurso_id, atrib_id=None):
    recurso = get_object_or_404(GestaoAlojamentoRecursos, id=recurso_id)

    # ❗ Validar permissão
    edificio = recurso.edificio_piso_dependencia.edificio_piso.edificio
    if not user_has_acesso_edificio(request.user, edificio):
        return JsonResponse({"success": False, "error": "Não tem permissão neste edifício."})

    atrib = None

    # --- edição ---
    if atrib_id:
        atrib = get_object_or_404(GestaoAlojamentoAtribuicao, id=atrib_id)
        edificio_atrib = atrib.recurso.edificio_piso_dependencia.edificio_piso.edificio
        if not user_has_acesso_edificio(request.user, edificio_atrib):
            return JsonResponse({"success": False, "error": "Não pode editar esta atribuição."})

    # --- POST: gravar ---
    if request.method == "POST":
        form = AtribuicaoForm(request.POST, instance=atrib)
        if form.is_valid():
            novo = form.save(commit=False)
            novo.recurso = recurso

            # chamar o validador INTELIGENTE
            try:
                novo.full_clean()
            except ValidationError as e:
                return JsonResponse({"success": False, "errors": e.message_dict})

            novo.save()
            return JsonResponse({"success": True})

        return JsonResponse({"success": False, "errors": form.errors})

    # --- GET: devolver o html ---
    pessoas = pessoas_elegiveis_para_alojamento()
    form = AtribuicaoForm(instance=atrib)

    html = render_to_string(
        "unidade/gestao_alojamento/atribuicao/ajax/form_atribuicao.html",
        {"form": form, "recurso": recurso, "pessoas": pessoas, "atrib": atrib},
        request=request
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@require_POST
def ajax_atribuicao_delete(request, atrib_id):
    atrib = get_object_or_404(GestaoAlojamentoAtribuicao, id=atrib_id)

    recurso = atrib.recurso
    edificio = recurso.edificio_piso_dependencia.edificio_piso.edificio
    if not user_has_acesso_edificio(request.user, edificio):
        return JsonResponse({"success": False, "error": "Sem permissão."}, status=403)

    atrib.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_administracao, login_url="/acesso_negado/")
def unidade_gestao_alojamento_privilegios_atribuicao(request):
    grupos = GestaoAlojamentoPrivilegio.objects.all().prefetch_related("edificios")
    grupos_pessoas = GestaoAlojamentoPrivilegioPessoas.objects.all().prefetch_related("pessoas", "privilegio")

    grupos_com_pessoas = []
    for g in grupos:
        reg_pessoas = grupos_pessoas.filter(privilegio=g).first()
        grupos_com_pessoas.append({
            "grupo": g,
            "pessoas": reg_pessoas.pessoas.all() if reg_pessoas else [],
        })

    return render(
        request,
        "unidade/gestao_alojamento/administracao/privilegios_atribuicao.html",
        {"grupos": grupos_com_pessoas},
    )


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_administracao, login_url="/acesso_negado/")
def ajax_privilegio_create(request):
    grupo = None
    form = PrivilegioForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    html = render_to_string(
        "unidade/gestao_alojamento/administracao/ajax/form_privilegio.html",
        {"form": form, "grupo": grupo},
        request=request
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_administracao, login_url="/acesso_negado/")
def ajax_privilegio_form(request, id):
    grupo = get_object_or_404(GestaoAlojamentoPrivilegio, id=id)
    form = PrivilegioForm(request.POST or None, instance=grupo)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    html = render_to_string(
        "unidade/gestao_alojamento/administracao/ajax/form_privilegio.html",
        {"form": form, "grupo": grupo},
        request=request
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_administracao, login_url="/acesso_negado/")
def ajax_privilegio_delete(request, id):
    grupo = get_object_or_404(GestaoAlojamentoPrivilegio, id=id)
    grupo.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_administracao, login_url="/acesso_negado/")
def ajax_privilegio_pessoas(request, id):
    # um registo por privilégio (ou cria-se em branco)
    reg = GestaoAlojamentoPrivilegioPessoas.objects.filter(privilegio_id=id).first()
    if reg is None:
        reg = GestaoAlojamentoPrivilegioPessoas(privilegio_id=id)

    form = PrivilegioPessoasForm(request.POST or None, instance=reg)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    html = render_to_string(
        "unidade/gestao_alojamento/administracao/ajax/form_privilegio_pessoas.html",
        {"form": form, "grupo_id": id},
        request=request
    )
    return JsonResponse({"success": True, "html": html})


@login_required
def ajax_privilegio_remove_pessoa(request, grupo_id, pessoa_id):
    reg = GestaoAlojamentoPrivilegioPessoas.objects.filter(privilegio_id=grupo_id).first()
    if not reg:
        return JsonResponse({"success": False, "error": "Registo não encontrado."})

    reg.pessoas.remove(pessoa_id)
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamento_relatorio(request):
    # ----------------------------------------------
    # FERiados
    # ----------------------------------------------
    feriados_anuais = FeriadosGlobal.objects.all()
    lista_feriados = {f.data for f in feriados_anuais}

    # ----------------------------------------------
    # 1) PARÂMETROS DO FILTRO
    #    Por defeito → de HOJE até HOJE+30
    # ----------------------------------------------
    hoje = date.today()
    default_inicio = hoje
    default_fim = hoje + timedelta(days=30)

    data_inicio_str = request.GET.get("inicio")
    data_fim_str = request.GET.get("fim")
    edificios_filtrados = request.GET.getlist("edificios")

    erro = None
    dias = []
    tabela = {}

    # Se não enviaram datas (primeiro carregamento)
    if not data_inicio_str or not data_fim_str:
        data_inicio = default_inicio
        data_fim = default_fim
        data_inicio_str = data_inicio.strftime("%d/%m/%Y")
        data_fim_str = data_fim.strftime("%d/%m/%Y")
    else:
        try:
            data_inicio = datetime.strptime(data_inicio_str, "%d/%m/%Y").date()
            data_fim = datetime.strptime(data_fim_str, "%d/%m/%Y").date()
        except Exception:
            erro = "Datas inválidas."
            data_inicio = default_inicio
            data_fim = default_fim
            data_inicio_str = data_inicio.strftime("%d/%m/%Y")
            data_fim_str = data_fim.strftime("%d/%m/%Y")

    # Validações
    if data_inicio > data_fim:
        erro = "A data de início não pode ser posterior à data de fim."
    elif (data_fim - data_inicio).days > 60:
        erro = "O intervalo máximo permitido é 60 dias."

    # ----------------------------------------------
    # 2) LISTA COMPLETA DE EDIFÍCIOS → sempre para dropdown
    # ----------------------------------------------
    lista_edificios = GestaoAlojamentoEdificios.objects.all().order_by("nome")

    if not edificios_filtrados:
        edificios_filtrados_ids = list(lista_edificios.values_list("id", flat=True))
    else:
        edificios_filtrados_ids = [int(e) for e in edificios_filtrados]

    # ----------------------------------------------
    # 3) TOTAIS GLOBAIS (SEM FILTRO)
    #    → estes são os que aparecem nos toasts!
    # ----------------------------------------------
    recursos_globais = (
        GestaoAlojamentoRecursos.objects
        .select_related(
            "edificio_piso_dependencia",
            "edificio_piso_dependencia__edificio_piso",
            "edificio_piso_dependencia__edificio_piso__edificio"
        )
    )

    categorias_global = {"Cama": 0, "Armário": 0, "Outro": 0}
    totais_edificio_global = {"Cama": {}, "Armário": {}, "Outro": {}}

    for rec in recursos_globais:
        # total global categoria
        categorias_global[rec.nome] += 1

        # total global edifício
        epd = rec.edificio_piso_dependencia
        if not epd:
            continue
        piso = epd.edificio_piso
        if not piso:
            continue
        edificio = piso.edificio
        if not edificio:
            continue

        nome_ed = edificio.nome
        if nome_ed not in totais_edificio_global[rec.nome]:
            totais_edificio_global[rec.nome][nome_ed] = 0
        totais_edificio_global[rec.nome][nome_ed] += 1

    # ----------------------------------------------
    # 4) RECURSOS FILTRADOS (APENAS PARA TABELA!)
    # ----------------------------------------------
    recursos_filtrados = (
        recursos_globais
        .filter(edificio_piso_dependencia__edificio_piso__edificio__id__in=edificios_filtrados_ids)
        .prefetch_related("atribuicoes")
    )

    # categorias filtradas (tabela)
    categorias_filtradas = {"Cama": 0, "Armário": 0, "Outro": 0}
    for r in recursos_filtrados:
        categorias_filtradas[r.nome] += 1

    # ----------------------------------------------
    # 5) GERAÇÃO DO RELATÓRIO
    # ----------------------------------------------
    dias_info = {}

    if not erro:
        # lista de dias
        dias = [data_inicio + timedelta(days=i) for i in range((data_fim - data_inicio).days + 1)]

        # informação de feriados / fim de semana
        for d in dias:
            dias_info[d] = {
                "feriado": d in lista_feriados,
                "fim_de_semana": d.weekday() >= 5,
            }

        # inicializar tabela
        tabela = {
            "Cama": {d: {"disp": categorias_filtradas["Cama"], "total": categorias_filtradas["Cama"], "cor": "white"} for d in dias},
            "Armário": {d: {"disp": categorias_filtradas["Armário"], "total": categorias_filtradas["Armário"], "cor": "white"} for d in dias},
            "Outro": {d: {"disp": categorias_filtradas["Outro"], "total": categorias_filtradas["Outro"], "cor": "white"} for d in dias},
        }

        # descontar ocupações
        for rec in recursos_filtrados:
            for a in rec.atribuicoes.all():
                inicio = a.data_inicio
                fim = a.data_fim if a.data_fim else (data_fim if a.permanente else a.data_inicio)

                for d in dias:
                    if inicio <= d <= fim:
                        tabela[rec.nome][d]["disp"] -= 1

        # heatmap
        for categoria in tabela:
            max_cat = categorias_filtradas[categoria]

            if max_cat == 0:
                for d in dias:
                    tabela[categoria][d]["cor"] = "white"
                continue

            for d in dias:
                disp = tabela[categoria][d]["disp"]

                if disp == max_cat:
                    cor = "#ddfbf4"
                elif disp >= max_cat / 2:
                    cor = "#fcf5e2"
                elif disp > 0:
                    cor = "#fcebed"
                else:
                    cor = "#f5c2c9"

                tabela[categoria][d]["cor"] = cor

    # ----------------------------------------------
    # CONTEXTO
    # ----------------------------------------------
    context = {
        # datas e feriados
        "feriados_anuais": feriados_anuais,
        "erro": erro,
        "data_inicio": data_inicio_str,
        "data_fim": data_fim_str,
        "dias": dias,
        "dias_info": dias_info,

        # tabela filtrada
        "tabela": tabela,
        "categorias": categorias_filtradas,

        # totais filtrados (se quiseres usar noutro lado)
        # "totais_edificio": totais_edificio_filtrado,  # neste caso não precisas

        # totais globais (ESTES APARECEM NO TOPO!)
        "categorias_global": categorias_global,
        "totais_edificio_global": totais_edificio_global,

        # dropdown
        "lista_edificios": lista_edificios,
        "edificios_filtrados": edificios_filtrados_ids,
    }

    return render(request, "unidade/gestao_alojamento/relatorio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamento_informacoes_ordens_trabalho(request):
    if request.user.is_superuser or admin_gestao_alojamento_administracao(request.user):
        edificios = GestaoAlojamentoEdificios.objects.all()
    else:
        edificios = edificios_permitidos_para_user(request.user)

    edificios = edificios.prefetch_related(
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set",
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentodependenciaordemtrabalho_set"
    )

    mostrar = request.GET.get("mostrar")
    ot_todas = GestaoAlojamentoDependenciaOrdemTrabalho.objects.all().order_by("-data_abertura")
    ot_abertas = ot_todas.filter(fechado=False)

    context = {
        "edificios": edificios,
        "ot_todas": ot_todas,
        "ot_abertas": ot_abertas,
        "mostrar_todas": mostrar == "todas",
    }
    return render(
        request, "unidade/gestao_alojamento/administracao/informacoes_ordens_trabalho.html", context)


@login_required(login_url="/login/")
def ajax_ordem_trabalho_form(request, dependencia_id):
    dep = get_object_or_404(GestaoAlojamentoDependencia, id=dependencia_id)
    obj = None

    if request.method == "POST":
        form = DependenciaOrdemTrabalhoForm(request.POST)
        if form.is_valid():
            novo = form.save(commit=False)
            novo.dependencia = dep
            novo.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    form = DependenciaOrdemTrabalhoForm()
    html = render_to_string(
        "unidade/gestao_alojamento/administracao/ajax/form_ordem_trabalho.html",
        {"form": form, "dep": dep, "obj": obj},
        request=request
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
def ajax_ordem_trabalho_edit(request, dependencia_id, ot_id):
    dep = get_object_or_404(GestaoAlojamentoDependencia, id=dependencia_id)
    obj = get_object_or_404(GestaoAlojamentoDependenciaOrdemTrabalho, id=ot_id)

    if request.method == "POST":
        form = DependenciaOrdemTrabalhoForm(request.POST, instance=obj)
        if form.is_valid():
            ot = form.save(commit=False)
            ot.dependencia = dep
            ot.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})

    form = DependenciaOrdemTrabalhoForm(instance=obj)
    html = render_to_string(
        "unidade/gestao_alojamento/administracao/ajax/form_ordem_trabalho.html",
        {"form": form, "dep": dep, "obj": obj},
        request=request
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
def ajax_ordem_trabalho_delete(request, ot_id):
    obj = get_object_or_404(GestaoAlojamentoDependenciaOrdemTrabalho, id=ot_id)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def unidade_gestao_alojamento_consulta(request):
    hoje = date.today()

    # TODOS os utilizadores autenticados podem ver tudo
    edificios = GestaoAlojamentoEdificios.objects.all().prefetch_related(
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentorecursos_set",
        "gestaoalojamentopiso_set__gestaoalojamentodependencia_set__gestaoalojamentorecursos_set__atribuicoes",
    )

    tabela = []

    for edif in edificios:
        for piso in edif.gestaoalojamentopiso_set.all():
            for dep in piso.gestaoalojamentodependencia_set.all():
                for rec in dep.gestaoalojamentorecursos_set.all():

                    atrib_ativa = None
                    futuras = []
                    for a in rec.atribuicoes.all():
                        if a.data_inicio and a.data_inicio <= hoje:
                            if a.permanente or (a.data_fim and a.data_fim >= hoje):
                                atrib_ativa = a
                        elif a.data_inicio and a.data_inicio > hoje:
                            futuras.append(a)

                    futuras.sort(key=lambda x: x.data_inicio)

                    linhas_inicio, linhas_fim, linhas_ident, linhas_obs = [], [], [], []

                    # Atual
                    if atrib_ativa:
                        linhas_inicio.append(atrib_ativa.data_inicio.strftime("%d/%m/%Y"))
                        linhas_fim.append("-----" if atrib_ativa.permanente else (
                            atrib_ativa.data_fim.strftime("%d/%m/%Y") if atrib_ativa.data_fim else ""
                        ))
                        linhas_ident.append(atrib_ativa.pessoa_identificacao or "")
                        if atrib_ativa.observacoes:
                            linhas_obs.append(atrib_ativa.observacoes)

                    # Futuras
                    for f in futuras:
                        linhas_inicio.append(f.data_inicio.strftime("%d/%m/%Y"))
                        linhas_fim.append("-----" if f.permanente else (
                            f.data_fim.strftime("%d/%m/%Y") if f.data_fim else ""
                        ))
                        linhas_ident.append(f"[F] " + f.pessoa_identificacao)
                        if f.observacoes:
                            linhas_obs.append("[F] " + f.observacoes)

                    tabela.append({
                        "edificio": edif.nome,
                        "piso": piso.nome,
                        "dependencia": dep.nome,
                        "recurso": f"{rec.nome} {rec.numero}",
                        "estado": "Ocupado" if atrib_ativa else "Livre",
                        "tipo": "P" if atrib_ativa and atrib_ativa.permanente else "",
                        "data_inicio": "<br>".join(linhas_inicio),
                        "data_fim": "<br>".join(linhas_fim),
                        "identificacao": "<br>".join(linhas_ident),
                        "observacoes": "<br>".join(linhas_obs),
                    })

    return render(
        request,
        "unidade/gestao_alojamento/consulta.html",
        {
            "tabela_recursos": tabela,
        },
    )


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamento_planta_piso(request, piso_id):
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    # permissão por edifício (igual ao teu padrão)
    edificio = piso.edificio
    if not user_has_acesso_edificio(request.user, edificio):
        return render(request, "acesso_negado.html", status=403)

    if not piso.planta:
        return render(
            request,
            "unidade/gestao_alojamento/administracao/planta_piso.html",
            {"piso": piso, "erro": "Este piso não tem planta carregada."},
        )

    return render(
        request,
        "unidade/gestao_alojamento/administracao/planta_piso.html",
        {"piso": piso},
    )


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
@require_GET
def ajax_planta_get_data(request, piso_id):
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    # permissão por edifício
    if not user_has_acesso_edificio(request.user, piso.edificio):
        return JsonResponse({"success": False, "error": "Sem permissão."}, status=403)

    dependencias = (
        GestaoAlojamentoDependencia.objects
        .filter(edificio_piso=piso)
        .order_by("nome")
        .prefetch_related("gestaoalojamentorecursos_set")
    )

    # marcações existentes
    marcacoes = GestaoAlojamentoPlantaMarcacao.objects.filter(piso=piso).select_related("dependencia", "recurso")

    # montar payload
    deps_payload = []
    recs_payload = []

    for dep in dependencias:
        deps_payload.append({
            "id": dep.id,
            "nome": dep.nome,
        })
        for rec in dep.gestaoalojamentorecursos_set.all().order_by("nome", "numero"):
            recs_payload.append({
                "id": rec.id,
                "nome": rec.nome,
                "numero": rec.numero,
                "label": f"{rec.nome} {rec.numero}",
                "dep_id": dep.id,
                "dep_nome": dep.nome,
            })

    marc_payload = []
    for m in marcacoes:
        if m.tipo_item == "DEP" and m.dependencia:
            marc_payload.append({
                "id": str(m.id),
                "tipo": "DEP",
                "item_id": m.dependencia.id,
                "label": m.dependencia.nome,
                "x": m.x,
                "y": m.y,
                "z": m.z,
            })
        elif m.tipo_item == "REC" and m.recurso:
            marc_payload.append({
                "id": str(m.id),
                "tipo": "REC",
                "item_id": m.recurso.id,
                "label": f"{m.recurso.nome} {m.recurso.numero}",
                "x": m.x,
                "y": m.y,
                "z": m.z,
            })

    return JsonResponse({
        "success": True,
        "piso": {"id": piso.id, "nome": piso.nome, "planta_url": piso.planta.url},
        "dependencias": deps_payload,
        "recursos": recs_payload,
        "marcacoes": marc_payload,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def ajax_planta_save_marker(request, piso_id):
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    if not user_has_acesso_edificio(request.user, piso.edificio):
        return JsonResponse({"success": False, "error": "Sem permissão."}, status=403)

    tipo = request.POST.get("tipo")  # DEP ou REC
    item_id = request.POST.get("item_id")
    x = request.POST.get("x")
    y = request.POST.get("y")

    if not tipo or not item_id or x is None or y is None:
        return HttpResponseBadRequest("Dados incompletos.")

    try:
        x = float(x)
        y = float(y)
    except ValueError:
        return HttpResponseBadRequest("Coordenadas inválidas.")

    # upsert: se já existe marcação para aquele item naquele piso, atualiza; senão cria
    if tipo == "DEP":
        dep = get_object_or_404(GestaoAlojamentoDependencia, id=item_id)
        if dep.edificio_piso_id != piso.id:
            return JsonResponse({"success": False, "error": "Dependência não pertence ao piso."}, status=400)

        obj, _created = GestaoAlojamentoPlantaMarcacao.objects.get_or_create(
            piso=piso,
            tipo_item="DEP",
            dependencia=dep,
            recurso=None,
            defaults={"x": x, "y": y}
        )
        obj.x = x
        obj.y = y
        obj.full_clean()
        obj.save()
        return JsonResponse({"success": True, "marker_id": str(obj.id)})

    if tipo == "REC":
        rec = get_object_or_404(GestaoAlojamentoRecursos, id=item_id)
        if not rec.edificio_piso_dependencia or rec.edificio_piso_dependencia.edificio_piso_id != piso.id:
            return JsonResponse({"success": False, "error": "Recurso não pertence ao piso."}, status=400)

        obj, _created = GestaoAlojamentoPlantaMarcacao.objects.get_or_create(
            piso=piso,
            tipo_item="REC",
            dependencia=None,
            recurso=rec,
            defaults={"x": x, "y": y}
        )
        obj.x = x
        obj.y = y
        obj.full_clean()
        obj.save()
        return JsonResponse({"success": True, "marker_id": str(obj.id)})

    return JsonResponse({"success": False, "error": "Tipo inválido."}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
@require_POST
def ajax_planta_remove_marker(request, piso_id):
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    if not user_has_acesso_edificio(request.user, piso.edificio):
        return JsonResponse({"success": False, "error": "Sem permissão."}, status=403)

    marker_id = request.POST.get("marker_id")
    if not marker_id:
        return HttpResponseBadRequest("marker_id em falta.")

    GestaoAlojamentoPlantaMarcacao.objects.filter(id=marker_id, piso=piso).delete()
    return JsonResponse({"success": True})


def _atribuicao_ativa_hoje(atribs, hoje):
    """
    Recebe iterable de atribuições (já prefetched) e devolve a atribuição ativa em 'hoje' ou None.
    Regra:
      - permanente => ativa se data_inicio <= hoje
      - não permanente => ativa se data_inicio <= hoje <= data_fim
    """
    for a in atribs:
        if not a.data_inicio:
            continue
        if a.data_inicio <= hoje:
            if a.permanente:
                return a
            if a.data_fim and a.data_fim >= hoje:
                return a
    return None


def _dependencia_status_hoje(dep, hoje):
    """
    Pela regra de ouro, se houver ocupação na dependência, o género é único (M ou F).
    Retorna dict com genero + lista ocupantes.
    """
    ocupantes = []
    genero = ""
    for rec in dep.gestaoalojamentorecursos_set.all():
        a = _atribuicao_ativa_hoje(getattr(rec, "_atribs_prefetched", rec.atribuicoes.all()), hoje)
        if a:
            if not genero:
                genero = (a.genero or "").strip()
            if a.pessoa_identificacao:
                ocupantes.append(a.pessoa_identificacao)

    # compactar texto
    if not ocupantes:
        ocupante_txt = ""
    elif len(ocupantes) == 1:
        ocupante_txt = ocupantes[0]
    else:
        ocupante_txt = f"{ocupantes[0]} (+{len(ocupantes) - 1})"

    return {"genero": genero, "ocupante": ocupante_txt, "ocupantes": ocupantes}


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url="/acesso_negado/")
def unidade_gestao_alojamento_planta_piso_consulta(request, piso_id):
    """
    Planta em modo consulta (Atribuição): sem arrastar, sem editar.
    """
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    # permissão por edifício (igual ao teu padrão)
    if not user_has_acesso_edificio(request.user, piso.edificio):
        return render(request, "acesso_negado.html", status=403)

    if not piso.planta:
        return render(
            request,
            "unidade/gestao_alojamento/atribuicao/planta_piso_consulta.html",
            {"piso": piso, "erro": "Este piso não tem planta carregada."},
        )

    return render(
        request,
        "unidade/gestao_alojamento/atribuicao/planta_piso_consulta.html",
        {"piso": piso},
    )


def _atribuicao_ativa_hoje(atribs, hoje):
    for a in atribs:
        if not a.data_inicio:
            continue
        if a.data_inicio <= hoje:
            if a.permanente:
                return a
            if a.data_fim and a.data_fim >= hoje:
                return a
    return None


def _atribuicoes_futuras(atribs, hoje):
    fut = [a for a in atribs if a.data_inicio and a.data_inicio > hoje]
    fut.sort(key=lambda x: x.data_inicio)
    return fut


def _fmt(d):
    return d.strftime("%d/%m/%Y") if d else ""


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url="/acesso_negado/")
@require_GET
def ajax_planta_get_data_consulta(request, piso_id):
    """
    Devolve dados para a planta (consulta):
      - dependências + genero atual (sem nomes)
      - recursos + ocupação atual + futuras (com IDs para editar/apagar)
      - marcações + title com ocupante atual (para markers)
      - ✅ inclui responsavel_dependencia (atual + futuras)
    """
    hoje = date.today()
    piso = get_object_or_404(GestaoAlojamentoPiso, id=piso_id)

    # Nota: no teu modelo Piso, o FK é "edificio" para GestaoAlojamentoEdificios.
    # Se user_has_acesso_edificio espera um edificio (GestaoAlojamentoEdificios), está ok.
    if not user_has_acesso_edificio(request.user, piso.edificio):
        return JsonResponse({"success": False, "error": "Sem permissão."}, status=403)

    atribuicoes_qs = GestaoAlojamentoAtribuicao.objects.order_by("data_inicio", "id")
    recursos_qs = GestaoAlojamentoRecursos.objects.prefetch_related(
        Prefetch("atribuicoes", queryset=atribuicoes_qs, to_attr="_atribs_prefetched")
    ).order_by("nome", "numero")

    dependencias = (
        GestaoAlojamentoDependencia.objects
        .filter(edificio_piso=piso)
        .order_by("nome")
        .prefetch_related(Prefetch("gestaoalojamentorecursos_set", queryset=recursos_qs))
    )

    marcacoes = (
        GestaoAlojamentoPlantaMarcacao.objects
        .filter(piso=piso)
        .select_related("dependencia", "recurso")
    )

    # DEP payload (SEM pessoas)
    deps_payload = []
    dep_genero_map = {}  # dep_id -> "M"/"F"/""

    for dep in dependencias:
        genero_dep = ""
        for rec in dep.gestaoalojamentorecursos_set.all():
            a = _atribuicao_ativa_hoje(rec._atribs_prefetched, hoje)
            if a:
                genero_dep = (a.genero or "").strip()
                break

        dep_genero_map[dep.id] = genero_dep
        deps_payload.append({
            "id": dep.id,
            "nome": dep.nome,
            "genero": genero_dep,
        })

    # REC payload (OCUPANTE ATUAL + FUTURAS)
    recs_payload = []
    rec_status_map = {}  # rec_id -> {genero, ocupante, atrib_id}

    for dep in dependencias:
        for rec in dep.gestaoalojamentorecursos_set.all():
            a_atual = _atribuicao_ativa_hoje(rec._atribs_prefetched, hoje)
            futuras = _atribuicoes_futuras(rec._atribs_prefetched, hoje)

            genero = (a_atual.genero or "").strip() if a_atual else ""
            ocupante = (a_atual.pessoa_identificacao or "").strip() if a_atual else ""

            rec_status_map[rec.id] = {
                "genero": genero,
                "ocupante": ocupante,
                "atrib_id": a_atual.id if a_atual else None,
            }

            futuras_payload = []
            for f in futuras:
                futuras_payload.append({
                    "id": f.id,
                    "pessoa": (f.pessoa_identificacao or "").strip(),
                    "genero": (f.genero or "").strip(),
                    "permanente": bool(f.permanente),
                    "data_inicio": _fmt(f.data_inicio),
                    "data_fim": "" if f.permanente else _fmt(f.data_fim),
                    "observacoes": (f.observacoes or "").strip(),
                    "responsavel_dependencia": bool(getattr(f, "responsavel_dependencia", False)),
                })

            recs_payload.append({
                "id": rec.id,
                "nome": rec.nome,
                "numero": rec.numero,
                "label": f"{rec.nome} {rec.numero}",
                "dep_id": dep.id,
                "dep_nome": dep.nome,

                "genero": genero,
                "ocupante": ocupante,
                "atrib_id": a_atual.id if a_atual else None,
                "permanente": bool(a_atual.permanente) if a_atual else False,
                "data_inicio": _fmt(a_atual.data_inicio) if a_atual else "",
                "data_fim": ("-----" if (a_atual and a_atual.permanente) else _fmt(a_atual.data_fim) if a_atual else ""),
                "observacoes": (a_atual.observacoes or "").strip() if a_atual else "",
                "responsavel_dependencia": bool(getattr(a_atual, "responsavel_dependencia", False)) if a_atual else False,
                "futuras": futuras_payload,
            })

    # MARCAÇÕES payload (title no marker = ocupante atual)
    marc_payload = []
    for m in marcacoes:
        if m.tipo_item == "DEP" and m.dependencia_id:
            marc_payload.append({
                "id": str(m.id),
                "tipo": "DEP",
                "item_id": m.dependencia_id,
                "label": m.dependencia.nome if m.dependencia else "",
                "x": m.x,
                "y": m.y,
                "z": m.z,
                "genero": dep_genero_map.get(m.dependencia_id, ""),
                "ocupante": "",
            })

        elif m.tipo_item == "REC" and m.recurso_id:
            st = rec_status_map.get(m.recurso_id, {})
            label = f"{m.recurso.nome} {m.recurso.numero}" if m.recurso else ""
            marc_payload.append({
                "id": str(m.id),
                "tipo": "REC",
                "item_id": m.recurso_id,
                "label": label,
                "x": m.x,
                "y": m.y,
                "z": m.z,
                "genero": st.get("genero", ""),
                "ocupante": st.get("ocupante", ""),
            })

    return JsonResponse({
        "success": True,
        "piso": {"id": piso.id, "nome": piso.nome, "planta_url": piso.planta.url},
        "dependencias": deps_payload,
        "recursos": recs_payload,
        "marcacoes": marc_payload,
        "hoje": hoje.strftime("%d/%m/%Y"),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento, login_url='/acesso_negado/')
def unidade_gestao_alojamento_relatorio(request):
    """
    RELATÓRIO (novo) com Género + Regra de Ouro por Dependência.

    - DIA (filtrável): Total Global + Totais por Edifício
      para cada tipo: Livre(H/M) e Ocupado(H/M)

    - INTERVALO: 15 dias (data_filtrada ... +14)
      para cada tipo: Livres(H/M) por dia (respeitando Regra de Ouro)
      + cores feriado/fim-de-semana
    """

    # ---------------------------------------------------------
    # 0) Feriados
    # ---------------------------------------------------------
    feriados_anuais = FeriadosGlobal.objects.all()
    lista_feriados = {f.data for f in feriados_anuais}

    # ---------------------------------------------------------
    # 1) Parâmetros: data (dia) + edifícios
    # ---------------------------------------------------------
    hoje = date.today()

    data_str = request.GET.get("data")  # formato "dd/mm/YYYY"
    edificios_filtrados = request.GET.getlist("edificios")

    erro = None

    if not data_str:
        data_ref = hoje
        data_str = data_ref.strftime("%d/%m/%Y")
    else:
        try:
            data_ref = datetime.strptime(data_str, "%d/%m/%Y").date()
        except Exception:
            erro = "Data inválida."
            data_ref = hoje
            data_str = data_ref.strftime("%d/%m/%Y")

    # lista edifícios (dropdown)
    lista_edificios = GestaoAlojamentoEdificios.objects.all().order_by("nome")

    if not edificios_filtrados:
        edificios_filtrados_ids = list(lista_edificios.values_list("id", flat=True))
    else:
        try:
            edificios_filtrados_ids = [int(x) for x in edificios_filtrados]
        except Exception:
            edificios_filtrados_ids = list(lista_edificios.values_list("id", flat=True))

    # ---------------------------------------------------------
    # 2) Intervalo (15 dias)
    # ---------------------------------------------------------
    data_inicio_15 = data_ref
    data_fim_15 = data_ref + timedelta(days=14)
    dias_15 = [data_inicio_15 + timedelta(days=i) for i in range(15)]

    dias_info = {}
    for d in dias_15:
        dias_info[d] = {
            "feriado": d in lista_feriados,
            "fim_de_semana": d.weekday() >= 5,
        }

    # ---------------------------------------------------------
    # 3) Recursos (filtrados por edifícios)
    # ---------------------------------------------------------
    recursos_qs = (
        GestaoAlojamentoRecursos.objects
        .select_related(
            "edificio_piso_dependencia",
            "edificio_piso_dependencia__edificio_piso",
            "edificio_piso_dependencia__edificio_piso__edificio",
        )
        .filter(edificio_piso_dependencia__edificio_piso__edificio__id__in=edificios_filtrados_ids)
    )

    # ---------------------------------------------------------
    # 4) Totais base por Dependência e Tipo
    #    (para calcular livres = total - ocupados)
    # ---------------------------------------------------------
    # totals_por_dep_tipo[dep_id][tipo] = total
    totals_por_dep_tipo = {}
    dep_to_edificio = {}  # dep_id -> nome_edificio

    rows_total = (
        recursos_qs
        .values(
            "edificio_piso_dependencia_id",
            "nome",
            "edificio_piso_dependencia__edificio_piso__edificio__nome",
        )
        .annotate(total=Count("id"))
    )

    for r in rows_total:
        dep_id = r["edificio_piso_dependencia_id"]
        tipo = r["nome"]  # "Cama" / "Armário" / "Outro"
        total = r["total"]
        nome_ed = r["edificio_piso_dependencia__edificio_piso__edificio__nome"]

        if dep_id not in totals_por_dep_tipo:
            totals_por_dep_tipo[dep_id] = {"Cama": 0, "Armário": 0, "Outro": 0}
        totals_por_dep_tipo[dep_id][tipo] = total
        dep_to_edificio[dep_id] = nome_ed

    dep_ids = list(totals_por_dep_tipo.keys())

    # ---------------------------------------------------------
    # 5) Buscar atribuições que podem afetar o intervalo (15 dias)
    #    (1 query) e depois avaliamos por dia em Python.
    # ---------------------------------------------------------
    atribuicoes_qs = (
        GestaoAlojamentoAtribuicao.objects
        .filter(recurso__edificio_piso_dependencia_id__in=dep_ids)
        .filter(data_inicio__isnull=False, data_inicio__lte=data_fim_15)
        .filter(
            Q(permanente=True) |
            Q(data_fim__isnull=True) |
            Q(data_fim__gte=data_inicio_15)
        )
        .select_related(
            "recurso",
            "recurso__edificio_piso_dependencia",
            "recurso__edificio_piso_dependencia__edificio_piso__edificio",
        )
    )

    # Normalizar intervalos (ini, fim) por atribuição
    atribs_norm = []
    for a in atribuicoes_qs:
        ini = a.data_inicio
        if not ini:
            continue

        if a.permanente:
            fim = date.max
        else:
            fim = a.data_fim or ini

        genero = (a.genero or "").strip()
        if genero not in ("M", "F"):
            continue

        dep_id = a.recurso.edificio_piso_dependencia_id
        if not dep_id:
            continue

        atribs_norm.append({
            "dep_id": dep_id,
            "tipo": a.recurso.nome,  # "Cama"/"Armário"/"Outro"
            "genero": genero,  # "M"/"F"
            "ini": ini,
            "fim": fim,
        })

    # ---------------------------------------------------------
    # Helpers: estrutura de contagem
    # ---------------------------------------------------------
    def init_totais():
        """
        Estrutura:
        {
          "Cama":   {"livre": {"M":0,"F":0}, "ocup": {"M":0,"F":0}},
          "Armário":{"livre": {"M":0,"F":0}, "ocup": {"M":0,"F":0}},
          "Outro":  {"livre": {"M":0,"F":0}, "ocup": {"M":0,"F":0}},
        }
        """
        return {
            "Cama": {"livre": {"M": 0, "F": 0}, "ocup": {"M": 0, "F": 0}},
            "Armário": {"livre": {"M": 0, "F": 0}, "ocup": {"M": 0, "F": 0}},
            "Outro": {"livre": {"M": 0, "F": 0}, "ocup": {"M": 0, "F": 0}},
        }

    def init_livres_por_genero():
        """
        Para tabela 15 dias (só livres):
        {"Cama":{"M":0,"F":0}, ...}
        """
        return {
            "Cama": {"M": 0, "F": 0},
            "Armário": {"M": 0, "F": 0},
            "Outro": {"M": 0, "F": 0},
        }

    # ---------------------------------------------------------
    # 6) Função núcleo: calcula (DIA) totais global + por edifício
    # ---------------------------------------------------------
    def calcular_totais_para_dia(dia: date):
        """
        Aplica Regra de Ouro por dependência:
        - Se dependência NÃO tem ocupação ativa no dia => livres contam para M e F
        - Se dependência tem ocupação ativa (M ou F) => livres contam só para esse género
        Ocupados contam sempre para o género real da atribuição.
        """
        totais_global = init_totais()
        totais_por_edificio = {}  # nome_ed -> estrutura init_totais()

        # 1) Ocupações ativas por dependência
        # occ[dep_id][tipo]["M"/"F"] = count
        occ = {}

        # dep_genero[dep_id] = "M" ou "F" se houver alguém ativo na dependência
        dep_genero = {}

        for a in atribs_norm:
            if a["ini"] <= dia <= a["fim"]:
                dep_id = a["dep_id"]
                tipo = a["tipo"]
                gen = a["genero"]

                if dep_id not in occ:
                    occ[dep_id] = {
                        "Cama": {"M": 0, "F": 0},
                        "Armário": {"M": 0, "F": 0},
                        "Outro": {"M": 0, "F": 0},
                    }
                occ[dep_id][tipo][gen] += 1

                # Regra de Ouro: basta 1 ativo para "marcar" a dependência
                if dep_id not in dep_genero:
                    dep_genero[dep_id] = gen

        # 2) Para cada dependência, calcular livres/ocupados por tipo, e somar
        for dep_id, totals_tipo in totals_por_dep_tipo.items():
            nome_ed = dep_to_edificio.get(dep_id, "—")
            if nome_ed not in totais_por_edificio:
                totais_por_edificio[nome_ed] = init_totais()

            genero_dependencia = dep_genero.get(dep_id)  # None / "M" / "F"

            for tipo in ("Cama", "Armário", "Outro"):
                total_tipo = totals_tipo.get(tipo, 0)
                occ_m = occ.get(dep_id, {}).get(tipo, {}).get("M", 0)
                occ_f = occ.get(dep_id, {}).get(tipo, {}).get("F", 0)

                livres_total = max(0, total_tipo - (occ_m + occ_f))

                # Ocupados (sempre por género real)
                totais_global[tipo]["ocup"]["M"] += occ_m
                totais_global[tipo]["ocup"]["F"] += occ_f

                totais_por_edificio[nome_ed][tipo]["ocup"]["M"] += occ_m
                totais_por_edificio[nome_ed][tipo]["ocup"]["F"] += occ_f

                # Livres (Regra de Ouro)
                if livres_total > 0:
                    if genero_dependencia is None:
                        # sem ninguém => disponíveis para ambos
                        totais_global[tipo]["livre"]["M"] += livres_total
                        totais_global[tipo]["livre"]["F"] += livres_total

                        totais_por_edificio[nome_ed][tipo]["livre"]["M"] += livres_total
                        totais_por_edificio[nome_ed][tipo]["livre"]["F"] += livres_total
                    else:
                        # com alguém => só para o género do quarto
                        totais_global[tipo]["livre"][genero_dependencia] += livres_total
                        totais_por_edificio[nome_ed][tipo]["livre"][genero_dependencia] += livres_total

        # ordenar edifícios por nome
        totais_por_edificio_sorted = dict(sorted(totais_por_edificio.items(), key=lambda x: x[0].lower()))

        return totais_global, totais_por_edificio_sorted

    # ---------------------------------------------------------
    # 7) DIA: totals (global + por edifício)
    # ---------------------------------------------------------
    totais_global_dia = init_totais()
    totais_por_edificio_dia = {}

    if not erro:
        totais_global_dia, totais_por_edificio_dia = calcular_totais_para_dia(data_ref)

    # ---------------------------------------------------------
    # 8) TABELA 15 DIAS: livres por género por dia e tipo
    # ---------------------------------------------------------
    tabela_15 = {
        "Cama": {},
        "Armário": {},
        "Outro": {},
    }

    if not erro:
        for d in dias_15:
            # Para 15 dias só precisamos de LIVRES (H/M) por tipo no dia.
            # Reutilizamos a função do dia e extraímos só livres.
            tg, _ = calcular_totais_para_dia(d)
            for tipo in ("Cama", "Armário", "Outro"):
                tabela_15[tipo][d] = {
                    "M": tg[tipo]["livre"]["M"],
                    "F": tg[tipo]["livre"]["F"],
                }

    # ---------------------------------------------------------
    # CONTEXTO
    # ---------------------------------------------------------
    context = {
        "erro": erro,
        "feriados_anuais": feriados_anuais,

        # filtros
        "data_ref": data_str,
        "lista_edificios": lista_edificios,
        "edificios_filtrados": edificios_filtrados_ids,

        # topo (dia)
        "totais_global_dia": totais_global_dia,
        "totais_por_edificio_dia": totais_por_edificio_dia,

        # 15 dias
        "dias_15": dias_15,
        "dias_info": dias_info,
        "tabela_15": tabela_15,
    }

    return render(request, "unidade/gestao_alojamento/relatorio.html", context)
