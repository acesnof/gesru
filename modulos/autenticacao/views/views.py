import os
from datetime import datetime
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from modulos.pessoas.vinculadas.models import PessoaVinculadaTemaAplicacao, SOISEstadoPameex, SOISEstadoAlerta, CadeiaComando, CadeiaComandoGestaoAusencias, PessoaVinculadaNaturalidade
from django.db.models import Q, Count, F, Max
from modulos.infoboard.models import *
from django.utils import timezone
from django.shortcuts import get_object_or_404, render
from modulos.gestao.forms import SOISEstadoPameexForm, SOISEstadoAlertaForm, CadeiaComandoForm, CadeiaComandoGestaoAusenciasForm
from django.contrib import messages
from modulos.permissoes import (
    admin_em_sois_sarg_ois,
    admin_secr_comando_sarg_pessoal,
    admin_secr_comando_sarg_pessoal_gestao_ausencias,
)
from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse, FileResponse, Http404
from django.utils.html import escape
from django.views.decorators.clickjacking import xframe_options_sameorigin
from modulos.infoboard.v_views.visualizacao_views import get_infoboard_escalas_servico_context
from modulos.unidade.models import ListaTelefonica



def _inicio_lista_telefonica_context():
    """
    Devolve a última lista telefónica carregada.
    É usada em todas as vistas que renderizam o template inicio.html,
    para o modal estar sempre disponível.
    """
    return {
        "lista_telefonica": ListaTelefonica.objects.order_by("-data", "-id").first()
    }

# Início

def autenticacao_index(request):
    return render(request, 'autenticacao/index.html')


# Autenticação

def autenticacao_acesso_negado(request):
    return render(request, "autenticacao/acesso_negado.html")



def _inicio_adicionar_contexto_escalas(context):
    """
    Adiciona ao contexto da página inicial as escalas que estão a ser
    usadas no Infoboard.

    A página inicial é renderizada por várias views. Como o modal das
    escalas existe sempre no template inicio.html, esta função garante
    que o modal fica preenchido em todas elas.
    """
    escalas_context = get_infoboard_escalas_servico_context()
    context.update(escalas_context)
    return context


def _inicio_adicionar_contexto_base(context):
    """
    Contexto comum necessário para o template inicio.html.
    Inclui escalas do Infoboard e a última lista telefónica.
    """
    context = _inicio_adicionar_contexto_escalas(context)
    context.update(_inicio_lista_telefonica_context())
    context["noticias_inicio"] = Noticias.objects.filter(atividade="1").order_by("-data", "-id")
    return context




def _inicio_user_admin_administradores(user):
    return user.groups.filter(name="ADMIN Administradores").exists()


def autenticacao_login(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if request.GET.get('next', None):
                return HttpResponseRedirect(request.GET['next'])
            return HttpResponseRedirect(reverse('autenticacao_inicio'))
        else:
            context['erro'] = 'As credênciais de acesso estão incorretas!'
            return render(request, "autenticacao/login.html", context)
    else:
        return render(request, "autenticacao/login.html", context)


@login_required(login_url="/login/")
def autenticacao_inicio(request):
    grupos = Group.objects.all()
    user = request.user
    hoje = timezone.now().date()

    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    nr_aniversarios = aniversarios.count()
    ementa_diaria = Ementa.objects.filter(data=hoje)

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")

    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "estado_alerta": estado_alerta,
        "pameex": pameex,

        "aniversarios": aniversarios,
        "nr_aniversarios": nr_aniversarios,
        "ementa_diaria": ementa_diaria,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
def autenticacao_noticia_detalhe(request, pk):
    noticias = list(Noticias.objects.filter(atividade="1").order_by("-id"))
    noticia = get_object_or_404(Noticias, pk=pk, atividade="1")
    indice_atual = next(indice for indice, item in enumerate(noticias) if item.pk == noticia.pk)

    return render(request, "autenticacao/noticia_detalhe.html", {
        "noticia": noticia,
        "fotos": [foto for foto in (noticia.foto1, noticia.foto2, noticia.foto3) if foto],
        "noticia_anterior": noticias[indice_atual - 1] if indice_atual else None,
        "noticia_seguinte": noticias[indice_atual + 1] if indice_atual + 1 < len(noticias) else None,
    })


@login_required(login_url="/login/")
def autenticacao_noticias(request):
    noticia = Noticias.objects.filter(atividade="1").order_by("-id").first()
    if not noticia:
        raise Http404("Não existem notícias ativas.")
    return HttpResponseRedirect(reverse("autenticacao_noticia_detalhe", args=[noticia.pk]))


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_lista(request):
    grupos = Group.objects.all()
    user = request.user
    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    gestao_ausencias = 1
    ausencias = CadeiaComandoGestaoAusencias.objects.filter(
        Q(data_hora_fim__gte=timezone.make_aware(datetime.combine(timezone.localdate(), datetime.min.time())))
    ).order_by('-data_hora_inicio')

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,

        "estado_alerta": estado_alerta,
        "pameex": pameex,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "ausencias": ausencias,
        "gestao_ausencias": gestao_ausencias,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_lista_global(request):
    ausencias_lista_global = 1
    grupos = Group.objects.all()
    user = request.user
    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    gestao_ausencias = 1
    ausencias = CadeiaComandoGestaoAusencias.objects.all().order_by('-data_hora_inicio')

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,

        "estado_alerta": estado_alerta,
        "pameex": pameex,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "ausencias": ausencias,
        "gestao_ausencias": gestao_ausencias,
        "aniversarios": aniversarios,
        "ausencias_lista_global": ausencias_lista_global,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    gestao_ausencias_adicionar = 1
    grupos = Group.objects.all()
    user = request.user
    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    form = CadeiaComandoGestaoAusenciasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Ausência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("autenticacao_inicio_gestao_ausencias_lista"))

    context = {
        "feriados_anuais": feriados_anuais,
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,
        "estado_alerta": estado_alerta,

        "gestao_ausencias_adicionar": gestao_ausencias_adicionar,
        "pameex": pameex,
        "form": form,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    gestao_ausencias_adicionar = 1
    grupos = Group.objects.all()
    user = request.user
    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    pameex = get_object_or_404(SOISEstadoPameex, id=1)
    ausencia = get_object_or_404(CadeiaComandoGestaoAusencias, id=pk)
    form = CadeiaComandoGestaoAusenciasForm(request.POST or None, request.FILES or None, instance=ausencia)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Ausência editada com sucesso!')
        return HttpResponseRedirect(reverse("autenticacao_inicio_gestao_ausencias_lista"))

    context = {
        "feriados_anuais": feriados_anuais,
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,
        "estado_alerta": estado_alerta,

        "gestao_ausencias_adicionar": gestao_ausencias_adicionar,
        "pameex": pameex,
        "form": form,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_apagar(request, pk=None):
    ausencia = get_object_or_404(CadeiaComandoGestaoAusencias, id=pk).delete()

    context = {
        'ausencia': ausencia,
    }

    return HttpResponseRedirect(reverse("autenticacao_inicio_gestao_ausencias_lista"))


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal, login_url='/acesso_negado/')
def autenticacao_inicio_cadeia_comando_editar(request, pk=None):
    cadeia_comando_editar = 1
    grupos = Group.objects.all()
    user = request.user
    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    pameex = get_object_or_404(SOISEstadoPameex, id=1)
    cadeia_comando = get_object_or_404(CadeiaComando, id=pk)
    form = CadeiaComandoForm(request.POST or None, request.FILES or None, instance=cadeia_comando)
    form = _inicio_configurar_form_cadeia_comando(form, request.user)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Cadeia de Comando alterada com sucesso!')
        return HttpResponseRedirect(reverse("autenticacao_inicio"))

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,
        "estado_alerta": estado_alerta,

        "cadeia_comando_editar": cadeia_comando_editar,
        "cadeia_comando": cadeia_comando,
        "pameex": pameex,
        "form": form,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_estado_alerta_editar(request, pk=None):
    estado_alerta_editar = 1
    grupos = Group.objects.all()
    user = request.user

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    entidades_manual = CadeiaComando.objects.all()

    ementa_diaria = Ementa.objects.filter(data=hoje)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    pameex = get_object_or_404(SOISEstadoPameex, id=1)
    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=pk)
    form = SOISEstadoAlertaForm(request.POST or None, request.FILES or None, instance=estado_alerta)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado de Alerta alterado com sucesso!')
        return HttpResponseRedirect(reverse("autenticacao_inicio"))

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,

        "estado_alerta_editar": estado_alerta_editar,
        "estado_alerta": estado_alerta,
        "pameex": pameex,
        "form": form,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_pameex_editar(request, pk=None):
    pameex_editar = 1
    grupos = Group.objects.all()
    user = request.user

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.filter(data=hoje)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    entidades_manual = CadeiaComando.objects.all()

    entidade_cmdt = CadeiaComando.objects.filter(abreviatura="Cmdt")
    entidades = CadeiaComando.objects.filter(militar__isnull=False)

    for entidade in entidades:
        ausencia = CadeiaComandoGestaoAusencias.objects.filter(
            entidade=entidade,
            data_hora_inicio__lte=timezone.now(),
            data_hora_fim__gte=timezone.now()
        ).first()

        if ausencia:
            entidade.militar = ausencia.substituto
            entidade.tipo_substituicao = ausencia.get_tipo_substituicao_display()

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=pk)
    form = SOISEstadoPameexForm(request.POST or None, request.FILES or None, instance=pameex)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado de Alerta/Nível de Prontidão alterado com sucesso!')
        return HttpResponseRedirect(reverse("autenticacao_inicio"))

    context = {
        "grupos": grupos,
        "user": user,
        "ementa": ementa,
        "ementa_diaria": ementa_diaria,

        "pameex_editar": pameex_editar,
        "estado_alerta": estado_alerta,
        "pameex": pameex,
        "form": form,

        "entidades_manual": entidades_manual,
        "entidades": entidades,
        "entidade_cmdt": entidade_cmdt,
        "aniversarios": aniversarios,
    }

    context = _inicio_adicionar_contexto_escalas(context)

    context.update(_inicio_lista_telefonica_context())

    context = _inicio_adicionar_contexto_base(context)

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
def lista_telefonica(request):
    """
    Rota antiga mantida por compatibilidade.
    A lista telefónica passou a abrir em modal na página inicial.
    """
    return HttpResponseRedirect(reverse("autenticacao_inicio"))


@login_required(login_url="/login/")
@xframe_options_sameorigin
def autenticacao_lista_telefonica_pdf(request):
    """
    Devolve o PDF da lista telefónica para ser apresentado dentro do modal.
    A resposta permite visualização em iframe na própria aplicação.
    """
    lista = ListaTelefonica.objects.order_by("-data", "-id").first()

    if not lista or not lista.lista:
        raise Http404("Lista telefónica não encontrada.")

    try:
        file_handle = lista.lista.open("rb")
    except Exception:
        raise Http404("Ficheiro da lista telefónica não encontrado.")

    filename = os.path.basename(lista.lista.name) or "lista_telefonica.pdf"

    response = FileResponse(
        file_handle,
        content_type="application/pdf",
        filename=filename,
        as_attachment=False,
    )
    response["X-Frame-Options"] = "SAMEORIGIN"
    return response


from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.decorators.http import require_POST


@require_POST
def autenticacao_logout(request):
    logout(request)
    return redirect('autenticacao_index')



@login_required(login_url="/login/")
@user_passes_test(_inicio_user_admin_administradores, login_url='/acesso_negado/')
def autenticacao_lista_telefonica_atualizar(request):
    """
    Substitui a lista telefónica da Unidade.
    Só permite upload de ficheiros PDF.
    Atualiza a data indicada no formulário.
    """
    if request.method != "POST":
        return HttpResponseRedirect(reverse("autenticacao_inicio"))

    destino = (
        "unidade_lista_telefonica_administracao"
        if request.POST.get("origem") == "gestao_lista_telefonica"
        else "autenticacao_inicio"
    )
    ficheiro = request.FILES.get("lista_telefonica")
    data_lista_str = (request.POST.get("data") or "").strip()

    if not ficheiro:
        messages.error(request, "Tem de selecionar um ficheiro PDF.")
        return HttpResponseRedirect(reverse(destino))

    if not ficheiro.name.lower().endswith(".pdf"):
        messages.error(request, "A lista telefónica tem de ser um ficheiro PDF.")
        return HttpResponseRedirect(reverse(destino))

    content_type = getattr(ficheiro, "content_type", "")
    content_types_pdf_aceites = ["", "application/pdf", "application/octet-stream", "binary/octet-stream"]
    if content_type not in content_types_pdf_aceites:
        messages.error(request, "O ficheiro selecionado não parece ser um PDF válido.")
        return HttpResponseRedirect(reverse(destino))

    if not data_lista_str:
        messages.error(request, "Tem de indicar a data da lista telefónica.")
        return HttpResponseRedirect(reverse(destino))

    data_lista = None
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            data_lista = datetime.strptime(data_lista_str, formato).date()
            break
        except ValueError:
            pass

    if data_lista is None:
        messages.error(request, "A data indicada não é válida. Use o formato dd/mm/aaaa.")
        return HttpResponseRedirect(reverse(destino))

    lista_telefonica = ListaTelefonica.objects.order_by("-data", "-id").first()

    if lista_telefonica:
        if lista_telefonica.lista:
            lista_telefonica.lista.delete(save=False)
    else:
        lista_telefonica = ListaTelefonica()

    lista_telefonica.lista = ficheiro
    lista_telefonica.data = data_lista
    lista_telefonica.save()

    messages.success(request, "Lista telefónica atualizada com sucesso.")
    return HttpResponseRedirect(reverse(destino))


# =========================================================
# INÍCIO - AJAX / MODAIS
# =========================================================

def _inicio_form_bootstrap(form):
    """
    Aplica classes premium aos campos dos formulários usados nos modais AJAX.
    Também identifica campos de data/hora para serem reinicializados
    pelo JavaScript depois do modal ser carregado via AJAX.
    """
    campos_data_hora = [
        "data_hora_inicio",
        "data_hora_fim",
        "data_inicio",
        "data_fim",
    ]

    for field_name, field in form.fields.items():
        widget = field.widget
        widget_name = widget.__class__.__name__
        current_class = widget.attrs.get("class", "")

        if widget_name == "CheckboxInput":
            widget.attrs["class"] = f"{current_class} inicio-check-input".strip()

        elif widget_name in ["ClearableFileInput", "FileInput"]:
            widget.attrs["class"] = f"{current_class} inicio-file-input".strip()

        else:
            widget.attrs["class"] = f"{current_class} form-control input-sm inicio-form-control".strip()

        if field_name in campos_data_hora:
            widget.attrs["class"] = (
                f"{widget.attrs.get('class', '')} "
                f"inicio-date-control js-inicio-datetimepicker"
            ).strip()

            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa hh:mm"
            widget.attrs["data-date-format"] = "d/m/Y H:i"

            # Evita conflitos com input type datetime-local quando o plugin usado é jQuery/Bootstrap.
            widget.input_type = "text"

    return form


def _inicio_get_field(form, field_name):
    """
    Devolve o BoundField se existir no form.
    """
    if field_name in form.fields:
        return form[field_name]
    return None


def _inicio_configurar_form_cadeia_comando(form, user):
    """
    O campo ``ativo`` só pode ser visto e alterado por utilizadores do grupo
    ADMIN Administradores. Para os restantes utilizadores, o campo é removido
    do formulário antes da validação, impedindo também alterações forjadas no POST.
    """
    if not _inicio_user_admin_administradores(user):
        form.fields.pop("ativo", None)

    return form


def _inicio_render_field(field, span_class="inicio-modal-field-span-6"):
    """
    Renderiza um campo individual em HTML premium.
    """
    if not field:
        return ""

    required_html = ""
    if field.field.required:
        required_html = '<span class="inicio-required">*</span>'

    errors_html = ""
    if field.errors:
        errors_html = '<div class="inicio-modal-field-errors">'
        for error in field.errors:
            errors_html += f'<div><i class="fa fa-warning"></i> {escape(error)}</div>'
        errors_html += '</div>'

    help_text_html = ""
    if field.help_text:
        help_text_html = f'<div class="inicio-modal-help">{escape(field.help_text)}</div>'

    widget_name = field.field.widget.__class__.__name__
    checkbox_class = ""

    if widget_name == "CheckboxInput":
        checkbox_class = "inicio-modal-checkbox-field"

    return f"""
        <div class="inicio-modal-field {span_class} {checkbox_class}">
            <label class="inicio-modal-label" for="{escape(field.id_for_label)}">
                {escape(field.label)} {required_html}
            </label>

            <div class="inicio-modal-input">
                {field}
            </div>

            {help_text_html}
            {errors_html}
        </div>
    """


def _inicio_render_hidden_fields(form):
    html = ""

    for hidden in form.hidden_fields():
        html += str(hidden)

    return html


def _inicio_render_non_field_errors(form):
    if not form.non_field_errors():
        return ""

    html = '<div class="inicio-modal-non-field-errors">'

    for error in form.non_field_errors():
        html += f'<div><i class="fa fa-warning"></i> {escape(error)}</div>'

    html += '</div>'

    return html


def _inicio_render_form_default(form):
    """
    Renderização genérica quando não há layout específico.
    """
    html = _inicio_render_hidden_fields(form)
    html += _inicio_render_non_field_errors(form)
    html += '<div class="inicio-modal-grid">'

    for field in form.visible_fields():
        html += _inicio_render_field(field, "inicio-modal-field-span-6")

    html += '</div>'

    return html


def _inicio_render_form_cadeia_comando(form):
    """
    Layout premium da Cadeia de Comando.
    Mantém a disposição lógica que o utilizador tinha:
    Ordem/Função, Abreviatura/Militar, Ativo/Interino.
    """
    html = _inicio_render_hidden_fields(form)
    html += _inicio_render_non_field_errors(form)
    html += '<div class="inicio-modal-grid">'

    html += _inicio_render_field(_inicio_get_field(form, "ordem"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "entidade"), "inicio-modal-field-span-9")

    html += _inicio_render_field(_inicio_get_field(form, "abreviatura"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "militar"), "inicio-modal-field-span-9")

    html += _inicio_render_field(_inicio_get_field(form, "ativo"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "interino"), "inicio-modal-field-span-3")

    html += '</div>'

    return html


def _inicio_render_form_ausencia(form):
    """
    Layout premium para adicionar/editar ausências.
    """
    html = _inicio_render_hidden_fields(form)
    html += _inicio_render_non_field_errors(form)
    html += '<div class="inicio-modal-grid">'

    html += _inicio_render_field(_inicio_get_field(form, "entidade"), "inicio-modal-field-span-12")

    html += _inicio_render_field(_inicio_get_field(form, "data_hora_inicio"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "data_hora_fim"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "motivo"), "inicio-modal-field-span-6")

    html += _inicio_render_field(_inicio_get_field(form, "substituto"), "inicio-modal-field-span-8")
    html += _inicio_render_field(_inicio_get_field(form, "tipo_substituicao"), "inicio-modal-field-span-4")

    html += '</div>'

    return html


def _inicio_render_form_estado_alerta(form):
    """
    Layout premium para Estado de Alerta.
    """
    html = _inicio_render_hidden_fields(form)
    html += _inicio_render_non_field_errors(form)
    html += '<div class="inicio-modal-grid">'

    html += _inicio_render_field(_inicio_get_field(form, "estado_alerta"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "data_hora_inicio"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "medidas"), "inicio-modal-field-span-6")

    html += _inicio_render_field(_inicio_get_field(form, "observacoes"), "inicio-modal-field-span-12")

    html += '</div>'

    return html


def _inicio_render_form_pameex(form):
    """
    Layout premium para PAMEEX.
    """
    html = _inicio_render_hidden_fields(form)
    html += _inicio_render_non_field_errors(form)
    html += '<div class="inicio-modal-grid">'

    html += _inicio_render_field(_inicio_get_field(form, "grau_prontidao"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "data_hora_inicio"), "inicio-modal-field-span-3")
    html += _inicio_render_field(_inicio_get_field(form, "observacoes"), "inicio-modal-field-span-12")

    html += '</div>'

    return html


def _inicio_render_form_by_type(form, form_type):
    """
    Escolhe o layout certo para cada modal.
    """
    if form_type == "cadeia_comando":
        return _inicio_render_form_cadeia_comando(form)

    if form_type == "ausencia":
        return _inicio_render_form_ausencia(form)

    if form_type == "estado_alerta":
        return _inicio_render_form_estado_alerta(form)

    if form_type == "pameex":
        return _inicio_render_form_pameex(form)

    return _inicio_render_form_default(form)


def _inicio_modal_form_html(
        *,
        titulo,
        subtitulo,
        icon,
        form,
        action_url,
        form_type="default",
        submit_text="Gravar",
        submit_class="inicio-btn inicio-btn-green"
):
    """
    Gera o HTML premium compacto do modal AJAX.
    O cabeçalho fica sempre com ícone, título e subtítulo.
    """
    form = _inicio_form_bootstrap(form)
    form_html = _inicio_render_form_by_type(form, form_type)

    html = f"""
        <form method="post"
              action="{escape(action_url)}"
              class="js-inicio-ajax-form">

            <div class="modal-header">
                <div class="inicio-modal-title-wrap">
                    <div class="inicio-modal-title-icon">
                        <i class="{escape(icon)}"></i>
                    </div>

                    <div>
                        <h4 class="modal-title">
                            {escape(titulo)}
                        </h4>

                        <small class="fw-bold">
                            {escape(subtitulo)}
                        </small>
                    </div>
                </div>
                <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Fechar"></button>
            </div>

            <div class="modal-body inicio-modal-body">
                {form_html}
            </div>

            <div class="modal-footer inicio-modal-footer">
                <button type="button"
                        class="inicio-btn inicio-btn-light"
                        data-bs-dismiss="modal">
                    <i class="ti ti-x"></i> Fechar
                </button>

                <button type="submit"
                        class="{escape(submit_class)}">
                    <i class="ti ti-device-floppy"></i> {escape(submit_text)}
                </button>
            </div>
        </form>
    """

    return html


# =========================================================
# ESTADO DE ALERTA - MODAL / GUARDAR
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_estado_alerta_modal(request, pk):
    estado_alerta = get_object_or_404(SOISEstadoAlerta, pk=pk)

    form = SOISEstadoAlertaForm(instance=estado_alerta)

    html_form = _inicio_modal_form_html(
        titulo="Editar Estado de Alerta",
        subtitulo="Atualização do estado de alerta da Unidade.",
        icon="ti ti-shield",
        form=form,
        form_type="estado_alerta",
        action_url=reverse("autenticacao_inicio_estado_alerta_guardar", args=[estado_alerta.pk]),
        submit_text="Gravar Estado",
        submit_class="inicio-btn inicio-btn-green"
    )

    return JsonResponse({
        "ok": True,
        "html_form": html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_estado_alerta_guardar(request, pk):
    estado_alerta = get_object_or_404(SOISEstadoAlerta, pk=pk)

    if request.method != "POST":
        return JsonResponse({"ok": False, "erro": "Pedido inválido."})

    form = SOISEstadoAlertaForm(
        request.POST,
        request.FILES,
        instance=estado_alerta
    )

    if form.is_valid():
        form.save()
        return JsonResponse({
            "ok": True,
            "mensagem": "Estado de Alerta alterado com sucesso.",
        })

    html_form = _inicio_modal_form_html(
        titulo="Editar Estado de Alerta",
        subtitulo="Corrija os campos assinalados e volte a gravar.",
        icon="ti ti-shield",
        form=form,
        form_type="estado_alerta",
        action_url=reverse("autenticacao_inicio_estado_alerta_guardar", args=[estado_alerta.pk]),
        submit_text="Gravar Estado",
        submit_class="inicio-btn inicio-btn-green"
    )

    return JsonResponse({
        "ok": False,
        "html_form": html_form,
    })


# =========================================================
# PAMEEX - MODAL / GUARDAR
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_pameex_modal(request, pk):
    pameex = get_object_or_404(SOISEstadoPameex, pk=pk)

    form = SOISEstadoPameexForm(instance=pameex)

    html_form = _inicio_modal_form_html(
        titulo="Editar Grau de Prontidão",
        subtitulo="Atualização do grau de prontidão PAMEEX.",
        icon="ti ti-antenna-bars-5",
        form=form,
        form_type="pameex",
        action_url=reverse("autenticacao_inicio_pameex_guardar", args=[pameex.pk]),
        submit_text="Gravar PAMEEX",
        submit_class="inicio-btn inicio-btn-warning"
    )

    return JsonResponse({
        "ok": True,
        "html_form": html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_pameex_guardar(request, pk):
    pameex = get_object_or_404(SOISEstadoPameex, pk=pk)

    if request.method != "POST":
        return JsonResponse({"ok": False, "erro": "Pedido inválido."})

    form = SOISEstadoPameexForm(
        request.POST,
        request.FILES,
        instance=pameex
    )

    if form.is_valid():
        form.save()
        return JsonResponse({
            "ok": True,
            "mensagem": "Grau de Prontidão PAMEEX alterado com sucesso.",
        })

    html_form = _inicio_modal_form_html(
        titulo="Editar Grau de Prontidão",
        subtitulo="Corrija os campos assinalados e volte a gravar.",
        icon="ti ti-antenna-bars-5",
        form=form,
        form_type="pameex",
        action_url=reverse("autenticacao_inicio_pameex_guardar", args=[pameex.pk]),
        submit_text="Gravar PAMEEX",
        submit_class="inicio-btn inicio-btn-warning"
    )

    return JsonResponse({
        "ok": False,
        "html_form": html_form,
    })


# =========================================================
# CADEIA DE COMANDO - MODAL / GUARDAR
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal, login_url='/acesso_negado/')
def autenticacao_inicio_cadeia_comando_modal(request, pk):
    cadeia_comando = get_object_or_404(CadeiaComando, pk=pk)

    form = CadeiaComandoForm(instance=cadeia_comando)
    form = _inicio_configurar_form_cadeia_comando(form, request.user)

    titulo = f"Editar {cadeia_comando.abreviatura}"
    subtitulo = "Atualização da função e militar associado na Cadeia de Comando."

    html_form = _inicio_modal_form_html(
        titulo=titulo,
        subtitulo=subtitulo,
        icon="ti ti-sitemap",
        form=form,
        form_type="cadeia_comando",
        action_url=reverse("autenticacao_inicio_cadeia_comando_guardar", args=[cadeia_comando.pk]),
        submit_text="Gravar Alteração",
        submit_class="inicio-btn inicio-btn-blue"
    )

    return JsonResponse({
        "ok": True,
        "html_form": html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal, login_url='/acesso_negado/')
def autenticacao_inicio_cadeia_comando_guardar(request, pk):
    cadeia_comando = get_object_or_404(CadeiaComando, pk=pk)

    if request.method != "POST":
        return JsonResponse({"ok": False, "erro": "Pedido inválido."})

    form = CadeiaComandoForm(
        request.POST,
        request.FILES,
        instance=cadeia_comando
    )
    form = _inicio_configurar_form_cadeia_comando(form, request.user)

    if form.is_valid():
        form.save()
        return JsonResponse({
            "ok": True,
            "mensagem": "Cadeia de Comando alterada com sucesso.",
        })

    html_form = _inicio_modal_form_html(
        titulo=f"Editar {cadeia_comando.abreviatura}",
        subtitulo="Corrija os campos assinalados e volte a gravar.",
        icon="ti ti-sitemap",
        form=form,
        form_type="cadeia_comando",
        action_url=reverse("autenticacao_inicio_cadeia_comando_guardar", args=[cadeia_comando.pk]),
        submit_text="Gravar Alteração",
        submit_class="inicio-btn inicio-btn-blue"
    )

    return JsonResponse({
        "ok": False,
        "html_form": html_form,
    })


# =========================================================
# GESTÃO DE AUSÊNCIAS - MODAL / GUARDAR / APAGAR
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_ausencia_modal(request, pk=None):
    if pk:
        ausencia = get_object_or_404(CadeiaComandoGestaoAusencias, pk=pk)
        titulo = "Editar Ausência"
        subtitulo = "Alteração de uma ausência registada na Cadeia de Comando."
        action_url = reverse("autenticacao_inicio_ausencia_editar_guardar", args=[ausencia.pk])
    else:
        ausencia = None
        titulo = "Adicionar Ausência"
        subtitulo = "Registo de uma nova ausência na Cadeia de Comando."
        action_url = reverse("autenticacao_inicio_ausencia_guardar")

    form = CadeiaComandoGestaoAusenciasForm(instance=ausencia)

    html_form = _inicio_modal_form_html(
        titulo=titulo,
        subtitulo=subtitulo,
        icon="ti ti-calendar-week",
        form=form,
        form_type="ausencia",
        action_url=action_url,
        submit_text="Gravar Ausência",
        submit_class="inicio-btn inicio-btn-green"
    )

    return JsonResponse({
        "ok": True,
        "html_form": html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_ausencia_guardar(request, pk=None):
    if pk:
        ausencia = get_object_or_404(CadeiaComandoGestaoAusencias, pk=pk)
        action_url = reverse("autenticacao_inicio_ausencia_editar_guardar", args=[ausencia.pk])
        titulo = "Editar Ausência"
        mensagem = "Ausência editada com sucesso."
    else:
        ausencia = None
        action_url = reverse("autenticacao_inicio_ausencia_guardar")
        titulo = "Adicionar Ausência"
        mensagem = "Ausência adicionada com sucesso."

    if request.method != "POST":
        return JsonResponse({"ok": False, "erro": "Pedido inválido."})

    form = CadeiaComandoGestaoAusenciasForm(
        request.POST,
        request.FILES,
        instance=ausencia
    )

    if form.is_valid():
        form.save()
        return JsonResponse({
            "ok": True,
            "mensagem": mensagem,
        })

    html_form = _inicio_modal_form_html(
        titulo=titulo,
        subtitulo="Corrija os campos assinalados e volte a gravar.",
        icon="ti ti-calendar-week",
        form=form,
        form_type="ausencia",
        action_url=action_url,
        submit_text="Gravar Ausência",
        submit_class="inicio-btn inicio-btn-green"
    )

    return JsonResponse({
        "ok": False,
        "html_form": html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_ausencia_apagar_ajax(request, pk):
    ausencia = get_object_or_404(CadeiaComandoGestaoAusencias, pk=pk)

    if request.method != "POST":
        return JsonResponse({
            "ok": False,
            "erro": "Pedido inválido.",
        })

    ausencia.delete()

    return JsonResponse({
        "ok": True,
        "mensagem": "Ausência apagada com sucesso.",
    })
