from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Prefetch
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from modulos.gestao.decorators import *
from modulos.gestao.filters import *
from modulos.gestao.forms import *
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada,
    PessoaVinculadaCarreiraJDCondecoracoes,
    PessoaVinculadaCarreiraJDLouvores,
)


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


SUBUNIDADES_JD = [
    ("get_ccs", "CCS", "CCS"),
    ("get_compge", "CompGE", "CompGE"),
    ("get_ccs_btm", "BTm/CCS", "CCS/BTm"),
    ("get_ctm", "BTm/CTm", "CTm"),
    ("get_ctmap", "BTm/CTmAp", "CTmAp"),
]


def _param_ativo(request, nome):
    valor = request.GET.get(nome)
    return valor is not None and valor != ""


def _cor_por_data(data):
    if not data:
        return "sem-data"

    hoje = timezone.now().date()
    diff = hoje - data

    if diff < timedelta(days=730):
        return "menos-2"
    if timedelta(days=730) < diff < timedelta(days=1095):
        return "entre-2-3"
    if diff > timedelta(days=1095):
        return "mais-3"

    return "menos-2"


def _data_pt(data):
    if not data:
        return ""
    return data.strftime("%d/%m/%Y")


from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.db.models import Q, Prefetch
from django.utils import timezone

from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares


def _normalizar_texto_jd(valor):
    """
    Normaliza texto para comparação:
    - remove espaços antes/depois;
    - coloca em minúsculas;
    - remove acentuação.

    Isto permite comparar "Praças" com "Pracas".
    """
    import unicodedata

    if valor in [None, ""]:
        return ""

    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return texto


def _obter_key_categoria_militar_jd(categoria):
    """
    Devolve a key interna do grupo com base no extenso/abreviatura
    da Categoria Militar.

    Categorias aceites:
    - Oficiais
    - Sargentos
    - Praças

    Tudo o que não pertencer a estas três categorias será tratado como Civil
    na função _obter_grupos_postos_jd_dinamicos.
    """
    texto = " ".join([
        _normalizar_texto_jd(getattr(categoria, "extenso", "")),
        _normalizar_texto_jd(getattr(categoria, "abreviatura", "")),
    ])

    if "oficial" in texto or "oficiais" in texto:
        return "oficiais"

    if "sargento" in texto or "sargentos" in texto:
        return "sargentos"

    if "praca" in texto or "pracas" in texto:
        return "pracas"

    return ""


def _obter_grupos_postos_jd_dinamicos(request):
    """
    Cria os grupos de Postos/Categorias para os filtros do mapa de Justiça e Disciplina.

    Regras:
    1. Só aparecem postos escolhidos no model PostosCategoriasCivisFiltros.
    2. A abreviatura apresentada é PostosCategoriasCivis.abreviatura.
    3. A ordenação é PostosCategoriasCivis.ordem.
    4. Oficiais/Sargentos/Praças são obtidos pelo model CategoriasMilitares.
    5. Se não for Oficial, Sargento ou Praça, entra em Civis.
    6. Não existe grupo "Outros".
    """

    grupos_postos_dict = {
        "oficiais": {
            "key": "oficiais",
            "titulo": "Oficiais",
            "classe": "text-danger",
            "postos": [],
        },
        "sargentos": {
            "key": "sargentos",
            "titulo": "Sargentos",
            "classe": "text-navy",
            "postos": [],
        },
        "pracas": {
            "key": "pracas",
            "titulo": "Praças",
            "classe": "text-warning",
            "postos": [],
        },
        "civis": {
            "key": "civis",
            "titulo": "Civis",
            "classe": "text-success",
            "postos": [],
        },
    }

    postos_filtro_config = PostosCategoriasCivisFiltros.objects.first()

    if postos_filtro_config:
        postos_visiveis_filtro = (
            postos_filtro_config.postos_categorias_civis
            .filter(abreviatura__isnull=False)
            .exclude(abreviatura="")
            .order_by("ordem", "id")
        )
    else:
        postos_visiveis_filtro = []

    # Mapa: PostosCategoriasCivis.id -> grupo militar
    mapa_posto_para_grupo_militar = {}

    categorias_militares = (
        CategoriasMilitares.objects
        .prefetch_related("postos_categorias_civis")
        .order_by("ordem", "id")
    )

    for categoria in categorias_militares:
        grupo_key = _obter_key_categoria_militar_jd(categoria)

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            continue

        for posto_categoria_civil in categoria.postos_categorias_civis.all():
            mapa_posto_para_grupo_militar[posto_categoria_civil.id] = grupo_key

    postos_selecionados = []

    for posto in postos_visiveis_filtro:
        abreviatura = (posto.abreviatura or "").strip()

        if not abreviatura:
            continue

        # Regra pedida:
        # se o posto/categoria não estiver ligado a Oficiais, Sargentos ou Praças,
        # entra automaticamente em Civis.
        grupo_key = mapa_posto_para_grupo_militar.get(posto.id, "civis")

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            grupo_key = "civis"

        param = f"get_posto_{posto.id}"
        selecionado = _param_ativo(request, param)

        grupos_postos_dict[grupo_key]["postos"].append({
            "id": posto.id,
            "param": param,
            "abreviatura": abreviatura,
            "ordem": posto.ordem,
            "selecionado": selecionado,
        })

        if selecionado:
            postos_selecionados.append(abreviatura)

    grupos_postos = []

    for key in ["oficiais", "sargentos", "pracas", "civis"]:
        grupo = grupos_postos_dict[key]

        if not grupo["postos"]:
            continue

        grupo["algum"] = any(posto["selecionado"] for posto in grupo["postos"])
        grupo["todos"] = all(posto["selecionado"] for posto in grupo["postos"])
        grupos_postos.append(grupo)

    return grupos_postos, postos_selecionados


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores(request):
    em_secpes_pessoal = 1
    mostrar_condecoracoes = _param_ativo(request, "get_cond")
    mostrar_louvores = _param_ativo(request, "get_louv")

    # ============================================================
    # Postos / Categorias
    # ============================================================

    grupos_postos, postos_selecionados = _obter_grupos_postos_jd_dinamicos(request)

    # ============================================================
    # Subunidades
    # ============================================================
    subunidades_selecionadas = []
    subunidades = []

    for param, valor, label in SUBUNIDADES_JD:
        selecionado = _param_ativo(request, param)

        subunidades.append({
            "param": param,
            "valor": valor,
            "label": label,
            "selecionado": selecionado,
        })

        if selecionado:
            subunidades_selecionadas.append(valor)

    tem_filtros_base = bool(postos_selecionados and subunidades_selecionadas)

    tipos_condecoracoes = list(TiposCondecoracoes.objects.all().order_by("ordem", "abreviatura"))
    entidades_louvores = list(EntidadesLouvores.objects.all().order_by("ordem", "abreviatura"))

    dados = []

    if tem_filtros_base:
        pessoas = (
            PessoaVinculada.objects
            .filter(
                conta_administrativa=False,
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
                user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas,
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=postos_selecionados,
            )
            .filter(
                Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                Q(user__pessoa_vinculada_identificacao__em_formacao=False)
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__subunidade",
            )
            .prefetch_related(
                Prefetch(
                    "user__pessoa_vinculada_jd_condecoracoes",
                    queryset=PessoaVinculadaCarreiraJDCondecoracoes.objects
                    .select_related("condecoracao")
                    .prefetch_related(
                        Prefetch(
                            "louvores_cativos",
                            queryset=PessoaVinculadaCarreiraJDLouvores.objects.select_related("entidade"),
                        )
                    )
                    .order_by("-data"),
                    to_attr="jd_condecoracoes_prefetch",
                ),
                Prefetch(
                    "user__pessoa_vinculada_jd_louvores",
                    queryset=PessoaVinculadaCarreiraJDLouvores.objects
                    .select_related("entidade")
                    .filter(verificacao=True)
                    .order_by("-data"),
                    to_attr="jd_louvores_prefetch",
                ),
            )
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        for pessoa in pessoas:
            user = pessoa.user
            identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
            colocacao = getattr(user, "pessoa_vinculada_colocacao", None)

            condecoracoes_user = getattr(user, "jd_condecoracoes_prefetch", [])
            louvores_user = getattr(user, "jd_louvores_prefetch", [])

            condecoracoes_por_tipo = {tipo.id: [] for tipo in tipos_condecoracoes}
            louvores_por_entidade = {entidade.id: [] for entidade in entidades_louvores}

            louvores_cativos_ids = set()

            for condecoracao in condecoracoes_user:
                if not condecoracao.condecoracao:
                    continue

                louvores_cativos_info = []

                for louvor_cativo in condecoracao.louvores_cativos.all():
                    louvores_cativos_ids.add(louvor_cativo.id)

                    louvores_cativos_info.append({
                        "data": louvor_cativo.data,
                        "data_fmt": _data_pt(louvor_cativo.data),
                        "elegivel_para": louvor_cativo.elegivel_para,
                        "entidade": louvor_cativo.entidade.abreviatura if louvor_cativo.entidade else "Desconhecida",
                    })

                condecoracoes_por_tipo[condecoracao.condecoracao.id].append({
                    "data": condecoracao.data,
                    "data_fmt": _data_pt(condecoracao.data),
                    "louvores_cativos": louvores_cativos_info,
                })

            for louvor in louvores_user:
                if not louvor.entidade:
                    continue

                cativo_para = [
                    condecoracao.condecoracao.abreviatura
                    for condecoracao in condecoracoes_user
                    if condecoracao.condecoracao and louvor in list(condecoracao.louvores_cativos.all())
                ]

                louvores_por_entidade[louvor.entidade.id].append({
                    "data": louvor.data,
                    "data_fmt": _data_pt(louvor.data),
                    "elegivel_para": louvor.elegivel_para,
                    "cativo_para": cativo_para,
                })

            datas_condecoracoes = [c.data for c in condecoracoes_user if c.data]
            datas_louvores = [l.data for l in louvores_user if l.data]
            datas_louvores_unidade = [
                l.data for l in louvores_user
                if l.data and (l.louvor_fora_un is False or l.louvor_fora_un is None)
            ]

            ultima_condecoracao = max(datas_condecoracoes) if datas_condecoracoes else None
            ultimo_louvor = max(datas_louvores) if datas_louvores else None
            ultimo_louvor_unidade = max(datas_louvores_unidade) if datas_louvores_unidade else None

            louvores_mmm_nao_cativos = [
                louvor for louvor in louvores_user
                if louvor.elegivel_para == "MMM" and louvor.id not in louvores_cativos_ids
            ]

            dados.append({
                "id": user.id,
                "nome": pessoa.nome_apelido_em_uso(),
                "posto": identificacao.posto_categoria_civil if identificacao else "",
                "subunidade": colocacao.subunidade.abreviatura if colocacao and colocacao.subunidade else "",
                "data_colocacao": colocacao.data_colocacao_unidade_estabelecimento_orgao if colocacao else None,
                "data_colocacao_btm": colocacao.data_colocacao_btm if colocacao else None,

                "condecoracoes_colunas": [
                    condecoracoes_por_tipo.get(tipo.id, [])
                    for tipo in tipos_condecoracoes
                ],
                "louvores_colunas": [
                    louvores_por_entidade.get(entidade.id, [])
                    for entidade in entidades_louvores
                ],

                "ultima_condecoracao": ultima_condecoracao,
                "ultimo_louvor": ultimo_louvor,
                "ultimo_louvor_unidade": ultimo_louvor_unidade,

                "cor_ultima_condecoracao": _cor_por_data(ultima_condecoracao),
                "cor_ultimo_louvor": _cor_por_data(ultimo_louvor),
                "cor_ultimo_louvor_unidade": _cor_por_data(ultimo_louvor_unidade),

                "louvores_mmm": len(louvores_mmm_nao_cativos) >= 3,
                "louvores_mmm_nao_cativos_count": len(louvores_mmm_nao_cativos),
            })

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "mostrar_filtro_subunidades": True,

        "dados": dados,
        "tipos_condecoracoes": tipos_condecoracoes,
        "entidades_louvores": entidades_louvores,

        "grupos_postos": grupos_postos,
        "subunidades": subunidades,

        "mostrar_condecoracoes": mostrar_condecoracoes,
        "mostrar_louvores": mostrar_louvores,
        "tem_filtros_base": tem_filtros_base,
        "tem_resultado_visivel": tem_filtros_base and (mostrar_condecoracoes or mostrar_louvores),

        "total_pessoas": len(dados),
        "hoje": timezone.now().date(),
    }

    return render(
        request,
        "gestao/comum/controlo/justica_disciplina/condecoracoes_louvores.html",
        context
    )


from datetime import date, datetime


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores_lista(request):
    em_secpes_pessoal = 1

    hoje = date.today()
    data_inicio_default = date(hoje.year, 1, 1)
    data_fim_default = hoje

    data_inicio_get = request.GET.get("data_inicio")
    data_fim_get = request.GET.get("data_fim")

    try:
        data_inicio = datetime.strptime(data_inicio_get, "%Y-%m-%d").date() if data_inicio_get else data_inicio_default
    except ValueError:
        data_inicio = data_inicio_default

    try:
        data_fim = datetime.strptime(data_fim_get, "%Y-%m-%d").date() if data_fim_get else data_fim_default
    except ValueError:
        data_fim = data_fim_default

    if data_inicio > data_fim:
        data_inicio, data_fim = data_fim, data_inicio

    louvores = (
        PessoaVinculadaCarreiraJDLouvores.objects
        .filter(data__gte=data_inicio, data__lte=data_fim, entidade__isnull=False, user__pessoa_vinculada__conta_administrativa=False)
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "entidade",
        )
        .order_by("-data", "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "louvores": louvores,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
    }

    return render(
        request,
        "gestao/comum/controlo/justica_disciplina/lista_louvores.html",
        context
    )


from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_lista(request):
    em_secpes_pessoal = 1
    hoje = timezone.localdate()

    mostrar_todos = request.GET.get("mostrar", "atuais") == "todos"

    civis = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
        ) &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_foto",
    ).prefetch_related(
        "user__pessoa_vinculada_horario_civis",
        "user__pessoa_vinculada_horario_civis__periodos",
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    linhas = []

    for pessoa in civis:
        user = pessoa.user

        horarios = list(
            user.pessoa_vinculada_horario_civis.all().order_by("-data_inicio", "-id")
        )

        horario_atual = None

        for horario in horarios:
            if horario.data_inicio <= hoje <= horario.data_fim:
                horario_atual = horario
                break

        if mostrar_todos:
            if horarios:
                for horario in horarios:
                    linhas.append({
                        "user": user,
                        "pessoa": pessoa,
                        "horario": horario,
                        "horario_atual": horario_atual,
                        "linha_atual": horario_atual and horario.id == horario_atual.id,
                        "mostrar_botao_adicionar": horario_atual and horario.id == horario_atual.id,
                    })
            else:
                linhas.append({
                    "user": user,
                    "pessoa": pessoa,
                    "horario": None,
                    "horario_atual": None,
                    "linha_atual": False,
                    "mostrar_botao_adicionar": True,
                })
        else:
            linhas.append({
                "user": user,
                "pessoa": pessoa,
                "horario": horario_atual,
                "horario_atual": horario_atual,
                "linha_atual": bool(horario_atual),
                "mostrar_botao_adicionar": True,
            })

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "linhas": linhas,
        "mostrar_todos": mostrar_todos,
        "hoje": hoje,

        "url_lista": "em_secpes_pessoal_controlo_horario_civis_lista",
        "url_adicionar": "em_secpes_pessoal_controlo_horario_civis_adicionar",
        "url_editar": "em_secpes_pessoal_controlo_horario_civis_editar",
        "url_apagar": "em_secpes_pessoal_controlo_horario_civis_apagar",
    }

    return render(
        request,
        "gestao/comum/controlo/horario_civis/lista.html",
        context
    )


def _user_civil_ou_404(user_id):
    return get_object_or_404(
        User.objects.select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_identificacao__situacao_geral",
        ),
        id=user_id,
        pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil"
    )


def _ajax_obrigatorio(request):
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        raise Http404


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_adicionar(request, user_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = PessoaVinculadaHorarioCivis(user=user_civil)

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario,
            prefix="periodos"
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.save()

            formset.instance = horario
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            instance=horario,
            prefix="periodos"
        )

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Adicionar Horário Civil",
            "url_submit": request.path,
            "horario": None,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_editar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis.objects.prefetch_related("periodos"),
        id=horario_id,
        user=user_civil
    )

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.full_clean()
            horario.save()
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(instance=horario)

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Editar Horário Civil",
            "url_submit": request.path,
            "horario": horario,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_apagar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis,
        id=horario_id,
        user=user_civil
    )

    horario.delete()

    return JsonResponse({"success": True})
