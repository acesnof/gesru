from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Max
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from datetime import datetime
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from django.db.models import Q, Prefetch


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo(request):
    return render(request, 'gestao/em/secpes/pessoal/controlo/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce(request):
    # Filtra as pessoas vinculadas conforme os critérios estabelecidos
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
         Q(user__pessoa_vinculada_identificacao__em_formacao=False))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    # Carregar condecorações e períodos de afastamento
    condecoracoes_prefetch = Prefetch(
        'user__pessoa_vinculada_condecoracoes_mce',
        queryset=PessoaVinculadaCondecoracoesMCE.objects.all(),
        to_attr='condecoracoes'
    )

    periodos_prefetch = Prefetch(
        'user__pessoa_vinculada_condecoracoes_periodos_descontar_mce',
        queryset=PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.all(),
        to_attr='periodos_descontar'
    )

    # Aplicar Prefetch para carregar os dados de condecorações e períodos
    pessoas_vinculadas = pessoas_vinculadas.prefetch_related(condecoracoes_prefetch, periodos_prefetch)

    hoje = date.today()

    # Adiciona dinamicamente as datas ao objeto pessoa considerando os períodos de afastamento
    for pessoa in pessoas_vinculadas:
        carreira = getattr(pessoa.user, 'pessoa_vinculada_carreira_geral', None)
        if carreira and carreira.data_incorporacao:
            data_incorporacao = carreira.data_incorporacao

            # Lista para armazenar os períodos e dias descontados
            pessoa.periodos_descontar_info = []

            # Calcular dias a descontar
            total_dias_descontar = 0
            for periodo in getattr(pessoa.user, 'periodos_descontar', []):
                if periodo.data_inicio and periodo.data_fim:
                    dias_desconto = (periodo.data_fim - periodo.data_inicio).days
                    total_dias_descontar += dias_desconto
                    pessoa.periodos_descontar_info.append({
                        "data_inicio": periodo.data_inicio,
                        "data_fim": periodo.data_fim,
                        "total_dias": dias_desconto
                    })

            # Verificar se há condecorações registradas para esse usuário
            pessoa.condecoracao = None
            pessoa.tem_condecoracao = False  # Inicializa como False
            if hasattr(pessoa.user, 'condecoracoes') and pessoa.user.condecoracoes:
                condecoracao = pessoa.user.condecoracoes[0]  # Assume que cada user tem apenas um registro
                pessoa.condecoracao = condecoracao
                pessoa.tem_condecoracao = True  # Define como True se existir um registro

            # Definir datas de recebimento das medalhas considerando os períodos de afastamento
            pessoa.data_cobre = data_incorporacao + relativedelta(years=6) + timedelta(days=total_dias_descontar)
            pessoa.data_prata = pessoa.data_cobre + relativedelta(years=9) + timedelta(days=total_dias_descontar)
            pessoa.data_ouro = pessoa.data_prata + relativedelta(years=15) + timedelta(days=total_dias_descontar)

            # 🚨 **Lógica de Alerta** 🚨
            pessoa.tem_alerta = (
                    (pessoa.data_cobre and pessoa.data_cobre <= hoje and (not pessoa.condecoracao or not pessoa.condecoracao.cobre)) or
                    (pessoa.data_prata and pessoa.data_prata <= hoje and (not pessoa.condecoracao or not pessoa.condecoracao.prata)) or
                    (pessoa.data_ouro and pessoa.data_ouro <= hoje and (not pessoa.condecoracao or not pessoa.condecoracao.ouro))
            )

        else:
            pessoa.data_cobre = None
            pessoa.data_prata = None
            pessoa.data_ouro = None
            pessoa.tem_alerta = False  # Sem informação, sem alerta
            pessoa.tem_condecoracao = False  # Sem condecoração

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "hoje": hoje,  # Para comparações no template
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/controlo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_adicionar(request, pk=None):
    adicionar = 1

    feriados_anuais = FeriadosGlobal.objects.all()

    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=pk)

    form = PessoaVinculadaCondecoracoesMCEForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_mce"))

    context = {
        "feriados_anuais": feriados_anuais,
        "adicionar": adicionar,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/controlo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_editar(request, pk=None, pkk=None):
    editar = 1

    feriados_anuais = FeriadosGlobal.objects.all()

    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=pk)

    pessoa_vinculada_mce = get_object_or_404(PessoaVinculadaCondecoracoesMCE, id=pkk)

    form = PessoaVinculadaCondecoracoesMCEForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_mce)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_mce"))

    context = {
        "feriados_anuais": feriados_anuais,
        "editar": editar,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_mce": pessoa_vinculada_mce,
        "form": form,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/controlo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo(request, pk=None):
    descontos_lista = 1

    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=pk)

    descontos_tempo = PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.filter(user=pk)

    context = {
        "descontos_lista": descontos_lista,
        "descontos_tempo": descontos_tempo,
        "pessoa_vinculada": pessoa_vinculada,

    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/descontos_tempo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_adicionar(request, pk=None):
    descontos_tempo_adicionar = 1

    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=pk)

    descontos_tempo = PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.filter(user=pk)

    form = PessoaVinculadaCondecoracoesDescontosTempoMCEForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Tempo de desconto adicinado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo", kwargs={'pk': pk}))

    context = {
        "descontos_tempo_adicionar": descontos_tempo_adicionar,
        "descontos_tempo": descontos_tempo,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,

    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/descontos_tempo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_editar(request, pk=None, pkk=None):
    descontos_tempo_editar = 1

    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=pk)

    descontos_tempo = PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.filter(user=pk)

    desconto = get_object_or_404(PessoaVinculadaCondecoracoesDescontosTempoMCE, id=pkk)

    form = PessoaVinculadaCondecoracoesDescontosTempoMCEForm(request.POST or None, request.FILES or None, instance=desconto)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Tempo de desconto editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo", kwargs={'pk': pk}))

    context = {
        "descontos_tempo_editar": descontos_tempo_editar,
        "descontos_tempo": descontos_tempo,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,

    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/descontos_tempo_mce.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_apagar(request, pk=None, pkk=None):
    desconto = get_object_or_404(PessoaVinculadaCondecoracoesDescontosTempoMCE, user=pk, id=pkk).delete()

    context = {
        'desconto': desconto,
    }

    return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_global(request):
    med_global = 1

    get_nome = request.GET.get('get_nome')
    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        if get_nome != '' and get_nome is not None:

            pesquisa_nim = get_nim
            pesquisa_nome = get_nome
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                Q(conta_administrativa=False) &
                (Q(nome__isnull=False) | ~Q(nome="")) &
                (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
                Q(user__username__icontains=get_nim) &
                Q(user__pessoa_vinculada__nome__icontains=get_nome)
            ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso', 'user__pessoa_vinculada__nome')

            nr_pessoas_vinculadas = pessoas_vinculadas.count()

            page = request.GET.get('page', 1)

            paginator = Paginator(pessoas_vinculadas, 500)

            try:
                pessoas = paginator.page(page)
            except PageNotAnInteger:
                pessoas = paginator.page(1)
            except EmptyPage:
                pessoas = paginator.page(paginator.num_pages)
        else:

            pesquisa_nim = get_nim
            pesquisa_nome = None
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                Q(conta_administrativa=False) &
                (Q(nome__isnull=False) | ~Q(nome="")) &
                (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
                Q(user__username__icontains=get_nim)
            ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso', 'user__pessoa_vinculada__nome')

            nr_pessoas_vinculadas = pessoas_vinculadas.count()

            page = request.GET.get('page', 1)

            paginator = Paginator(pessoas_vinculadas, 500)

            try:
                pessoas = paginator.page(page)
            except PageNotAnInteger:
                pessoas = paginator.page(1)
            except EmptyPage:
                pessoas = paginator.page(paginator.num_pages)

    else:
        if get_nome != '' and get_nome is not None:

            pesquisa_nim = None
            pesquisa_nome = get_nome
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                Q(conta_administrativa=False) &
                (Q(nome__isnull=False) | ~Q(nome="")) &
                (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
                Q(user__pessoa_vinculada__nome__icontains=get_nome)
            ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso', 'user__pessoa_vinculada__nome')

            nr_pessoas_vinculadas = pessoas_vinculadas.count()

            page = request.GET.get('page', 1)

            paginator = Paginator(pessoas_vinculadas, 500)

            try:
                pessoas = paginator.page(page)
            except PageNotAnInteger:
                pessoas = paginator.page(1)
            except EmptyPage:
                pessoas = paginator.page(paginator.num_pages)
        else:
            pesquisa_nim = None
            pesquisa_nome = None
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                Q(conta_administrativa=False) &
                (Q(nome__isnull=False) | ~Q(nome="")) &
                (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True))
            ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso', 'user__pessoa_vinculada__nome')

            nr_pessoas_vinculadas = pessoas_vinculadas.count()

            page = request.GET.get('page', 1)

            paginator = Paginator(pessoas_vinculadas, 500)

            try:
                pessoas = paginator.page(page)
            except PageNotAnInteger:
                pessoas = paginator.page(1)
            except EmptyPage:
                pessoas = paginator.page(paginator.num_pages)

    total_pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True))).count()
    context = {
        'med_global': med_global,
        'pessoas': pessoas,
        'nr_pessoas_vinculadas': nr_pessoas_vinculadas,
        'total_pessoas_vinculadas': total_pessoas_vinculadas,
        'pesquisa_nim': pesquisa_nim,
        'pesquisa_nome': pesquisa_nome,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_medalhas_1 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[:4]
    pessoa_vinculada_medalhas_2 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[4:8]
    pessoa_vinculada_medalhas_3 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[8:12]
    pessoa_vinculada_medalhas_4 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[12:16]
    pessoa_vinculada_medalhas_5 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[16:20]

    form = PessoaVinculadaCondecoracoesMedalhasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Medalha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas"))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_medalhas_1": pessoa_vinculada_medalhas_1,
        "pessoa_vinculada_medalhas_2": pessoa_vinculada_medalhas_2,
        "pessoa_vinculada_medalhas_3": pessoa_vinculada_medalhas_3,
        "pessoa_vinculada_medalhas_4": pessoa_vinculada_medalhas_4,
        "pessoa_vinculada_medalhas_5": pessoa_vinculada_medalhas_5,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_global_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_medalhas_1 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[:4]
    pessoa_vinculada_medalhas_2 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[4:8]
    pessoa_vinculada_medalhas_3 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[8:12]
    pessoa_vinculada_medalhas_4 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[12:16]
    pessoa_vinculada_medalhas_5 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[16:20]

    form = PessoaVinculadaCondecoracoesMedalhasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Medalha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_global"))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_medalhas_1": pessoa_vinculada_medalhas_1,
        "pessoa_vinculada_medalhas_2": pessoa_vinculada_medalhas_2,
        "pessoa_vinculada_medalhas_3": pessoa_vinculada_medalhas_3,
        "pessoa_vinculada_medalhas_4": pessoa_vinculada_medalhas_4,
        "pessoa_vinculada_medalhas_5": pessoa_vinculada_medalhas_5,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_medalha = get_object_or_404(PessoaVinculadaCondecoracoesMedalhas, id=pkk)
    pessoa_vinculada_medalhas_1 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[:4]
    pessoa_vinculada_medalhas_2 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[4:8]
    pessoa_vinculada_medalhas_3 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[8:12]
    pessoa_vinculada_medalhas_4 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[12:16]
    pessoa_vinculada_medalhas_5 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[16:20]

    form = PessoaVinculadaCondecoracoesMedalhasForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_medalha)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Medalha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas"))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_medalhas_1": pessoa_vinculada_medalhas_1,
        "pessoa_vinculada_medalhas_2": pessoa_vinculada_medalhas_2,
        "pessoa_vinculada_medalhas_3": pessoa_vinculada_medalhas_3,
        "pessoa_vinculada_medalhas_4": pessoa_vinculada_medalhas_4,
        "pessoa_vinculada_medalhas_5": pessoa_vinculada_medalhas_5,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_global_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_medalha = get_object_or_404(PessoaVinculadaCondecoracoesMedalhas, id=pkk)
    pessoa_vinculada_medalhas_1 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[:4]
    pessoa_vinculada_medalhas_2 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[4:8]
    pessoa_vinculada_medalhas_3 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[8:12]
    pessoa_vinculada_medalhas_4 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[12:16]
    pessoa_vinculada_medalhas_5 = PessoaVinculadaCondecoracoesMedalhas.objects.filter(Q(user=pk))[16:20]

    form = PessoaVinculadaCondecoracoesMedalhasForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_medalha)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Medalha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas_global"))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_medalhas_1": pessoa_vinculada_medalhas_1,
        "pessoa_vinculada_medalhas_2": pessoa_vinculada_medalhas_2,
        "pessoa_vinculada_medalhas_3": pessoa_vinculada_medalhas_3,
        "pessoa_vinculada_medalhas_4": pessoa_vinculada_medalhas_4,
        "pessoa_vinculada_medalhas_5": pessoa_vinculada_medalhas_5,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_apagar(request, pk=None, pkk=None):
    pessoa_vinculada_medalha = get_object_or_404(PessoaVinculadaCondecoracoesMedalhas, user=pk, id=pkk).delete()

    context = {
        'pessoa_vinculada_medalha': pessoa_vinculada_medalha,
    }

    return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_medalhas"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_medalhas_pesquisa_geral(request):
    pesquisa_geral = 1

    get_imposicao = request.GET.get('get_imposicao')
    get_nimposicao = request.GET.get('get_nimposicao')

    get_cerimonia = request.GET.get('get_cerimonia')
    get_ncerimonia = request.GET.get('get_ncerimonia')

    get_impor_dia_unidade = request.GET.get('impor_dia_unidade')
    get_notificacao = request.GET.get('notificacao')

    if get_impor_dia_unidade != '' and get_impor_dia_unidade is not None:
        DiaUn = 1
    else:
        DiaUn = 0

    if get_notificacao != '' and get_notificacao is not None:
        Not = 1
    else:
        Not = 0

    if get_imposicao != '' and get_imposicao is not None:
        if get_cerimonia != '' and get_cerimonia is not None:
            Imp = 1
            NImp = 0
            Cer = 1
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=False) &
                Q(data_cerimonia__isnull=False)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        elif get_ncerimonia != '' and get_ncerimonia is not None:
            Imp = 1
            NImp = 0
            Cer = 0
            NCer = 1

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=False) &
                Q(data_cerimonia__isnull=True)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        else:
            Imp = 1
            NImp = 0
            Cer = 0
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=False)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

    elif get_nimposicao != '' and get_nimposicao is not None:
        if get_cerimonia != '' and get_cerimonia is not None:
            Imp = 0
            NImp = 1
            Cer = 1
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=True) &
                Q(data_cerimonia__isnull=False)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        elif get_ncerimonia != '' and get_ncerimonia is not None:
            Imp = 0
            NImp = 1
            Cer = 0
            NCer = 1

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=True) &
                Q(data_cerimonia__isnull=True)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        else:
            Imp = 0
            NImp = 1
            Cer = 0
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_imposicao__isnull=True)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

    else:
        if get_cerimonia != '' and get_cerimonia is not None:
            Imp = 0
            NImp = 0
            Cer = 1
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_cerimonia__isnull=False)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        elif get_ncerimonia != '' and get_ncerimonia is not None:
            Imp = 0
            NImp = 0
            Cer = 0
            NCer = 1

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(data_cerimonia__isnull=True)
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

        else:
            Imp = 0
            NImp = 0
            Cer = 0
            NCer = 0

            pessoas_vinculadas_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
            )
            pessoas_vinculadas_medalhas_filter = PessoaVinculadaCondecoracoesMedalhasFilter(request.GET, queryset=pessoas_vinculadas_medalhas)

    context = {
        "pesquisa_geral": pesquisa_geral,
        "Imp": Imp,
        "NImp": NImp,
        "Cer": Cer,
        "NCer": NCer,
        "DiaUn": DiaUn,
        "Not": Not,

        "pessoas_vinculadas_medalhas_filter": pessoas_vinculadas_medalhas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/medalhas/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_justica_disciplina(request):
    # Obter todas as pessoas vinculadas
    get_cond = request.GET.get('get_cond')

    if get_cond != '' and get_cond is not None:
        show_cond = 1
    else:
        show_cond = 0

    get_louv = request.GET.get('get_louv')

    if get_louv != '' and get_louv is not None:
        show_louv = 1
    else:
        show_louv = 0

    get_cor = request.GET.get('get_cor')

    if get_cor != '' and get_cor is not None:
        cor = 'Cor'
    else:
        cor = 'NCor'

    get_tcor = request.GET.get('get_tcor')

    if get_tcor != '' and get_tcor is not None:
        tcor = 'TCor'
    else:
        tcor = 'NTCor'

    get_maj = request.GET.get('get_maj')

    if get_maj != '' and get_maj is not None:
        maj = 'Maj'
    else:
        maj = 'NMaj'

    get_cap = request.GET.get('get_cap')

    if get_cap != '' and get_cap is not None:
        cap = 'Cap'
    else:
        cap = 'NCap'

    get_ten = request.GET.get('get_ten')

    if get_ten != '' and get_ten is not None:
        ten = 'Ten'
    else:
        ten = 'NTen'

    get_alf = request.GET.get('get_alf')

    if get_alf != '' and get_alf is not None:
        alf = 'Alf'
    else:
        alf = 'NAlf'

    get_aspof = request.GET.get('get_aspof')

    if get_aspof != '' and get_aspof is not None:
        aspof = 'AspOf'
    else:
        aspof = 'NAspOf'

    get_smor = request.GET.get('get_smor')

    if get_smor != '' and get_smor is not None:
        smor = 'SMor'
    else:
        smor = 'NSMor'

    get_sch = request.GET.get('get_sch')

    if get_sch != '' and get_sch is not None:
        sch = 'SCh'
    else:
        sch = 'NSCh'

    get_saj = request.GET.get('get_saj')

    if get_saj != '' and get_saj is not None:
        saj = 'SAj'
    else:
        saj = 'NSAj'

    get_prsarg = request.GET.get('get_prsarg')

    if get_prsarg != '' and get_prsarg is not None:
        prsarg = '1Sarg'
    else:
        prsarg = 'N1Sarg'

    get_sesarg = request.GET.get('get_sesarg')

    if get_sesarg != '' and get_sesarg is not None:
        sesarg = '2Sarg'
    else:
        sesarg = 'N2Sarg'

    get_furr = request.GET.get('get_furr')

    if get_furr != '' and get_furr is not None:
        furr = 'Furr'
    else:
        furr = 'NFurr'

    get_sefurr = request.GET.get('get_sefurr')

    if get_sefurr != '' and get_sefurr is not None:
        sefurr = '2Furr'
    else:
        sefurr = 'N2Furr'

    get_cbmor = request.GET.get('get_cbmor')

    if get_cbmor != '' and get_cbmor is not None:
        cbmor = 'CbMor'
    else:
        cbmor = 'NCbMor'

    get_cbsec = request.GET.get('get_cbsec')

    if get_cbsec != '' and get_cbsec is not None:
        cbsec = 'CbSec'
    else:
        cbsec = 'NCbSec'

    get_cbadj = request.GET.get('get_cbadj')

    if get_cbadj != '' and get_cbadj is not None:
        cbadj = 'CbAdj'
    else:
        cbadj = 'NCbAdj'

    get_prcb = request.GET.get('get_prcb')

    if get_prcb != '' and get_prcb is not None:
        prcb = '1Cb'
    else:
        prcb = 'N1Cb'

    get_secb = request.GET.get('get_secb')

    if get_secb != '' and get_secb is not None:
        secb = '2Cb'
    else:
        secb = 'N2Cb'

    get_sold = request.GET.get('get_sold')

    if get_sold != '' and get_sold is not None:
        sold = 'Sold'
    else:
        sold = 'NSold'

    get_asstec = request.GET.get('get_asstec')

    if get_asstec != '' and get_asstec is not None:
        asstec = 'AssTec'
    else:
        asstec = 'NAssTec'

    get_assop = request.GET.get('get_assop')

    if get_assop != '' and get_assop is not None:
        assop = 'AssOp'
    else:
        assop = 'NAssOp'

    get_ccs = request.GET.get('get_ccs')

    if get_ccs != '' and get_ccs is not None:
        ccs = 'CCS'
    else:
        ccs = 'NCCS'

    get_compge = request.GET.get('get_compge')

    if get_compge != '' and get_compge is not None:
        compge = 'CompGE'
    else:
        compge = 'NCompGE'

    get_ccs_btm = request.GET.get('get_ccs_btm')

    if get_ccs_btm != '' and get_ccs_btm is not None:
        ccs_btm = 'BTm/CCS'
    else:
        ccs_btm = 'NBTm/CCS'

    get_ctm = request.GET.get('get_ctm')

    if get_ctm != '' and get_ctm is not None:
        ctm = 'BTm/CTm'
    else:
        ctm = 'NBTm/CTm'

    get_ctmap = request.GET.get('get_ctmap')

    if get_ctmap != '' and get_ctmap is not None:
        ctmap = 'BTm/CTmAp'
    else:
        ctmap = 'NBTm/CTmAp'

    if cor == 'Cor' or tcor == 'TCor' or maj == 'Maj' or cap == 'Cap' or ten == 'Ten' or alf == 'Alf' or aspof == 'AspOf':
        oficiais_ou = 1
    else:
        oficiais_ou = 0

    if cor == 'Cor' and tcor == 'TCor' and maj == 'Maj' and cap == 'Cap' and ten == 'Ten' and alf == 'Alf' and aspof == 'AspOf':
        oficiais_e = 1
    else:
        oficiais_e = 0

    if smor == 'SMor' or sch == 'SCh' or saj == 'SAj' or prsarg == '1Sarg' or sesarg == '2Sarg' or furr == 'Furr' or sefurr == '2Fur':
        sargentos_ou = 1
    else:
        sargentos_ou = 0

    if smor == 'SMor' and sch == 'SCh' and saj == 'SAj' and prsarg == '1Sarg' and sesarg == '2Sarg' and furr == 'Furr' and sefurr == '2Furr':
        sargentos_e = 1
    else:
        sargentos_e = 0

    if cbmor == 'CbMor' or cbsec == 'CbSec' or cbadj == 'CbAdj' or prcb == '1Cb' or secb == '2Cb' or sold == 'Sold':
        pracas_ou = 1
    else:
        pracas_ou = 0

    if cbadj == 'CbAdj' and prcb == '1Cb' and secb == '2Cb' and sold == 'Sold':
        pracas_e = 1
    else:
        pracas_e = 0

    if asstec == 'AssTec' or assop == 'AssOp':
        civis_ou = 1
    else:
        civis_ou = 0

    if asstec == 'AssTec' and assop == 'AssOp':
        civis_e = 1
    else:
        civis_e = 0

    if ccs == "CCS" or compge == "CompGE" or ccs_btm == "BTm/CCS" or ctm == "BTm/CTm" or ctmap == "CTmAp" or cor == "Cor" or tcor == "TCor" or maj == "Maj" or cap == "Cap" or ten == "Ten" or alf == "Alf" or aspof == "AspOf" or smor == "SMor" or sch == "SCh" or saj == "SAj" or prsarg == "1Sarg" or sesarg == "2Sarg" or furr == "Furr" or sefurr == "2Furr" or cbadj == "CbAdj" or prcb == "1Cb" or secb == "2Cb" or sold == "Sold" or asstec == "AssTec" or assop == "AssOp":
        pessoas = PessoaVinculada.objects.filter(
            Q(conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbmor) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbsec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
             Q(user__pessoa_vinculada_identificacao__em_formacao=False))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        pessoas = PessoaVinculada.objects.filter(user=0)

    # Obter todos os tipos de condecorações e entidades de louvores
    tipos_condecoracoes = TiposCondecoracoes.objects.all()
    entidades_louvores = EntidadesLouvores.objects.all()
    nr_tipos_condecoracoes = tipos_condecoracoes.count() + 1
    nr_entidades_louvores = entidades_louvores.count() + 2

    # Estrutura para armazenar os dados por pessoa
    dados = []

    for pessoa in pessoas:
        pessoa_data = {
            'id': pessoa.user.id,
            'nome': pessoa.nome_apelido_em_uso,
            'posto': pessoa.user.pessoa_vinculada_identificacao.posto_categoria_civil,
            'data_colocacao': None,
            'data_colocacao_btm': None,
            'condecoracoes': {tipo.id: [] for tipo in tipos_condecoracoes},
            'ultima_condecoracao': None,
            'louvores': {entidade.id: [] for entidade in entidades_louvores},
            'ultimo_louvor': None,
            'ultimo_louvor_unidade': None,
            'cores': {  # Cores para células com base em datas
                'ultima_condecoracao': '',
                'ultimo_louvor': '',
                'ultimo_louvor_unidade': ''
            },
            'louvores_mmm': False,  # Variável para indicar se tem louvores elegíveis para "MMM"
            'louvores_mmm_nao_cativos_count': 0  # Variável para contar louvores elegíveis para "MMM" não cativos
        }

        # Verificar data de colocação
        colocacao = PessoaVinculadaColocacaoGeral.objects.filter(user=pessoa.user).first()
        if colocacao:
            pessoa_data['data_colocacao'] = colocacao.data_colocacao_unidade_estabelecimento_orgao
            pessoa_data['data_colocacao_btm'] = colocacao.data_colocacao_btm

        # Verificar condecorações e louvores cativos associados
        condecoracoes = PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(user=pessoa.user)
        for condecoracao in condecoracoes:
            if condecoracao.condecoracao:
                # Agora, vamos acessar os louvores cativos da condecoração
                louvores_cativos = condecoracao.louvores_cativos.all()
                louvores_cativos_info = []
                for louvor in louvores_cativos:
                    louvores_cativos_info.append({
                        'data': louvor.data,
                        'elegivel_para': louvor.elegivel_para,
                        'entidade': louvor.entidade.abreviatura if louvor.entidade else 'Desconhecida'
                    })

                condecoracao_detalhada = {
                    'data': condecoracao.data,
                    'louvores_cativos': louvores_cativos_info  # Agora com as informações dos louvores cativos
                }
                pessoa_data['condecoracoes'][condecoracao.condecoracao.id].append(condecoracao_detalhada)

        pessoa_data['ultima_condecoracao'] = condecoracoes.aggregate(ultima=Max('data'))['ultima']

        # Adicionar cor para a última condecoração
        if pessoa_data['ultima_condecoracao']:
            hoje = timezone.now().date()
            diff = hoje - pessoa_data['ultima_condecoracao']
            if timedelta(days=730) < diff < timedelta(days=1095):  # Entre 2 e 3 anos
                pessoa_data['cores']['ultima_condecoracao'] = 'background-color: #f8ac59; color: white; font-weight: bold;'
            elif diff > timedelta(days=1095):  # Mais de 3 anos
                pessoa_data['cores']['ultima_condecoracao'] = 'background-color: #ed5565; color: white; font-weight: bold;'
            elif diff < timedelta(days=730):  # Menos de 2 anos
                pessoa_data['cores']['ultima_condecoracao'] = 'background-color: #1ab394; color: white; font-weight: bold;'
        else:
            # Caso não tenha condecoração, definir cor cinza translúcida
            pessoa_data['cores']['ultima_condecoracao'] = 'background-color: rgba(150, 150, 150, 0.2);'

        # Verificar louvores elegíveis para "MMM" que não estão cativos para nenhuma condecoração
        louvores_mmm = PessoaVinculadaCarreiraJDLouvores.objects.filter(user=pessoa.user, elegivel_para="MMM")
        louvores_mmm_nao_cativos = [louvor for louvor in louvores_mmm if not PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(louvores_cativos=louvor).exists()]

        # Atualizar o número de louvores elegíveis para "MMM" não cativos
        pessoa_data['louvores_mmm_nao_cativos_count'] = len(louvores_mmm_nao_cativos)

        # Marcar se a pessoa tem louvores elegíveis para "MMM"
        if pessoa_data['louvores_mmm_nao_cativos_count'] >= 3:  # Se tiver 3 ou mais louvores elegíveis para "MMM" que não estejam cativos
            pessoa_data['louvores_mmm'] = True

        # Verificar louvores
        louvores = PessoaVinculadaCarreiraJDLouvores.objects.filter(user=pessoa.user, verificacao=True)
        for louvor in louvores:
            louvor_detalhado = {
                'data': louvor.data,
                'elegivel_para': louvor.elegivel_para,
                'cativo_para': [
                    c.condecoracao.abreviatura
                    for c in PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(louvores_cativos=louvor)
                ]
            }
            if louvor.entidade:
                pessoa_data['louvores'][louvor.entidade.id].append(louvor_detalhado)

        pessoa_data['ultimo_louvor'] = louvores.aggregate(ultimo=Max('data'))['ultimo']

        # Adicionar cor para o último louvor
        if pessoa_data['ultimo_louvor']:
            hoje = timezone.now().date()
            diff = hoje - pessoa_data['ultimo_louvor']
            if timedelta(days=730) < diff < timedelta(days=1095):  # Entre 2 e 3 anos
                pessoa_data['cores']['ultimo_louvor'] = 'background-color: #f8ac59; color: white; font-weight: bold;'
            elif diff > timedelta(days=1095):  # Mais de 3 anos
                pessoa_data['cores']['ultimo_louvor'] = 'background-color: #ed5565; color: white; font-weight: bold;'
            elif diff < timedelta(days=730):  # Menos de 2 anos
                pessoa_data['cores']['ultimo_louvor'] = 'background-color: #1ab394; color: white; font-weight: bold;'
        else:
            # Caso não tenha condecoração, definir cor cinza translúcida
            pessoa_data['cores']['ultimo_louvor'] = 'background-color: rgba(150, 150, 150, 0.2);'

        # Verificar o último louvor da unidade
        louvores_unidade = louvores.filter(Q(louvor_fora_un=False) | Q(louvor_fora_un__isnull=True))
        pessoa_data['ultimo_louvor_unidade'] = louvores_unidade.aggregate(ultimo=Max('data'))['ultimo']

        # Adicionar cor para o último louvor da unidade
        if pessoa_data['ultimo_louvor_unidade']:
            hoje = timezone.now().date()
            diff = hoje - pessoa_data['ultimo_louvor_unidade']
            if timedelta(days=730) < diff < timedelta(days=1095):  # Entre 2 e 3 anos
                pessoa_data['cores']['ultimo_louvor_unidade'] = 'background-color: #f8ac59; color: white; font-weight: bold;'
            elif diff > timedelta(days=1095):  # Mais de 3 anos
                pessoa_data['cores']['ultimo_louvor_unidade'] = 'background-color: #ed5565; color: white; font-weight: bold;'
            elif diff < timedelta(days=730):  # Menos de 2 anos
                pessoa_data['cores']['ultimo_louvor_unidade'] = 'background-color: #1ab394; color: white; font-weight: bold;'
        else:
            # Caso não tenha condecoração, definir cor cinza translúcida
            pessoa_data['cores']['ultimo_louvor_unidade'] = 'background-color: rgba(150, 150, 150, 0.2);'

        dados.append(pessoa_data)

    context = {
        'dados': dados,
        'tipos_condecoracoes': tipos_condecoracoes,
        'entidades_louvores': entidades_louvores,
        'nr_tipos_condecoracoes': nr_tipos_condecoracoes,
        'nr_entidades_louvores': nr_entidades_louvores,

        'oficiais_ou': oficiais_ou,
        'oficiais_e': oficiais_e,
        'sargentos_ou': sargentos_ou,
        'sargentos_e': sargentos_e,
        'pracas_ou': pracas_ou,
        'pracas_e': pracas_e,
        'civis_ou': civis_ou,
        'civis_e': civis_e,

        'cor': cor,
        'tcor': tcor,
        'maj': maj,
        'cap': cap,
        'ten': ten,
        'alf': alf,
        'aspof': aspof,
        'smor': smor,
        'sch': sch,
        'saj': saj,
        'prsarg': prsarg,
        'sesarg': sesarg,
        'furr': furr,
        'sefurr': sefurr,
        'cbmor': cbmor,
        'cbsec': cbsec,
        'cbadj': cbadj,
        'prcb': prcb,
        'secb': secb,
        'sold': sold,
        'asstec': asstec,
        'assop': assop,

        'ccs': ccs,
        'compge': compge,
        'ccs_btm': ccs_btm,
        'ctm': ctm,
        'ctmap': ctmap,

        "show_cond": show_cond,
        "show_louv": show_louv,
    }
    return render(request, 'gestao/em/secpes/pessoal/controlo/justica_disciplina/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_aniversarios_mensais(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data_filtro = request.GET.get('data_filtro')
    incluir_mes_atual = request.GET.get('incluir_mes_atual') == 'on'  # Captura o estado da checkbox
    aniversariantes = []
    pessoas_disponiveis = 0

    if data_filtro:
        try:
            data_filtro = datetime.strptime(data_filtro, '%d/%m/%Y')
            mes_filtro = data_filtro.month  # Mês da festa
            mes_anterior = 12 if mes_filtro == 1 else mes_filtro - 1  # Mês anterior

            # Criar filtro para incluir apenas o mês correto
            filtro_mes = Q(user__pessoa_vinculada_naturalidade__data_nascimento__month=mes_anterior)
            if incluir_mes_atual:
                filtro_mes |= Q(user__pessoa_vinculada_naturalidade__data_nascimento__month=mes_filtro)

            # Buscar apenas pessoas ativas e sem repetições
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) | Q(user__pessoa_vinculada_identificacao__em_formacao=False)),
                filtro_mes,
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            ).distinct().order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

            MESES_PT = {
                1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
                5: "maio", 6: "junho", 7: "julho", 8: "agosto",
                9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro"
            }

            # Criar lista única de aniversariantes
            pessoas_processadas = set()
            for pessoa in pessoas_vinculadas:
                aniversario = pessoa.user.pessoa_vinculada_naturalidade.data_nascimento
                nome_mes = MESES_PT[aniversario.month]  # Nome do mês por extenso

                if pessoa.user.id not in pessoas_processadas:  # Evita duplicatas
                    pessoas_processadas.add(pessoa.user.id)  # Marca como processado

                    situacao_diaria = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
                        user=pessoa.user,
                        data_hora_inicio__lte=data_filtro,
                        data_hora_fim__gte=data_filtro,
                        anulado=False
                    ).first()

                    aniversariantes.append({
                        "identificacao": pessoa.nim_posto_nome_apelido_em_uso(),
                        "dia_aniversario": aniversario.day,
                        "mes_aniversario": nome_mes,  # Mês por extenso
                        "situacao": situacao_diaria.situacao_diaria.situacao if situacao_diaria else None,
                        "situacao_inicio": situacao_diaria.data_hora_inicio if situacao_diaria else None,
                        "situacao_fim": situacao_diaria.data_hora_fim if situacao_diaria else None,
                        "observacoes": situacao_diaria.observacoes if situacao_diaria else None
                    })

                    # Se não houver situação diária ativa, a pessoa está disponível
                    if not situacao_diaria:
                        pessoas_disponiveis += 1

        except ValueError:
            pass  # Caso a data seja inválida

    context = {
        'feriados_anuais': feriados_anuais,
        'aniversariantes': aniversariantes,
        'pessoas_disponiveis': pessoas_disponiveis,
        'data_filtro': data_filtro.strftime('%d/%m/%Y') if data_filtro else '',
        'incluir_mes_atual': 'checked' if incluir_mes_atual else '',
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/outros/aniversarios_mensais.html', context)
