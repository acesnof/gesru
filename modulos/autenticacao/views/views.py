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
from modulos.gestao.decorators import *


# Início

def autenticacao_index(request):
    return render(request, 'autenticacao/index.html')


# Autenticação

def autenticacao_acesso_negado(request):
    return render(request, "autenticacao/acesso_negado.html")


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
    )

    nr_aniversarios = aniversarios.count()
    ementa_diaria = Ementa.objects.all()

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

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_lista(request):
    grupos = Group.objects.all()
    user = request.user
    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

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
    )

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
        Q(data_hora_fim__gte=hoje)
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

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_secr_comando_sarg_pessoal_gestao_ausencias, login_url='/acesso_negado/')
def autenticacao_inicio_gestao_ausencias_lista_global(request):
    ausencias_lista_global = 1
    grupos = Group.objects.all()
    user = request.user
    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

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
    )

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
    )

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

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
    )

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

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
    )

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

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

    ementa_diaria = Ementa.objects.all()

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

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

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def autenticacao_inicio_pameex_editar(request, pk=None):
    pameex_editar = 1
    grupos = Group.objects.all()
    user = request.user

    hoje = timezone.now().date()
    ementa = Ementa.objects.filter(data__gte=hoje).order_by("data")

    ementa_diaria = Ementa.objects.all()

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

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

    return render(request, "autenticacao/inicio.html", context)


@login_required(login_url="/login/")
def lista_telefonica(request):
    context = {}
    return render(request, "autenticacao/lista_telefonica.html", context)


from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

@require_POST
def autenticacao_logout(request):
    logout(request)
    return redirect('autenticacao_index')
