from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.unidade.models import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


# INÍCIO
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois, login_url='/acesso_negado/')
def em_sois(request):
    return render(request, 'gestao/em/sois/index.html')


# Secção

@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao(request):
    return render(request, 'gestao/em/sois/seccao/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_funcoes(request):
    funcoes = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "funcoes": funcoes,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_funcoes_global(request):
    funcoes = 1
    funcoes_global = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "funcoes": funcoes,
        "funcoes_global": funcoes_global,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_credenciados_funcoes_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_funcao = get_object_or_404(PessoaVinculadaFuncoes, id=pk)

    form = PessoaVinculadaFuncoesForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_funcao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Função editada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_funcoes"))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_funcao": pessoa_vinculada_funcao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/editar_funcoes.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_credenciados(request):
    credenciados = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(Q(data_fim__gte=hoje)).values_list(
        'user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "credenciados": credenciados,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_credenciados_imprimir(request):
    credenciados = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(Q(data_fim__gte=hoje)).values_list(
        'user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "credenciados": credenciados,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_em_processo(request):
    em_processo = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
        Q(aguardar_despacho=True)).values_list('user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "em_processo": em_processo,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/em_processo.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_em_processo_imprimir(request):
    em_processo = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
        Q(aguardar_despacho=True)).values_list('user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "em_processo": em_processo,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_credenciados_global(request):
    credenciados_global = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
        Q(data_fim__gte=hoje) | Q(data_fim__lte=hoje)).values_list('user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "credenciados_global": credenciados_global,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_efetivo_atual(request):
    cre_efetivo_atual = 1
    hoje = timezone.now().date()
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
        "cre_efetivo_atual": cre_efetivo_atual,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_efetivo_global(request):
    cre_efetivo_global = 1
    hoje = timezone.now().date()
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    ).order_by('user__pessoa_vinculada_identificacao__cposto_categoria_civil__ordem')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    nr_total_pessoas_vinculadas = pessoas_vinculadas.count()

    page = request.GET.get('page', 1)

    paginator = Paginator(pessoas_vinculadas, 500)

    try:
        pessoas = paginator.page(page)
    except PageNotAnInteger:
        pessoas = paginator.page(1)
    except EmptyPage:
        pessoas = paginator.page(paginator.num_pages)

    context = {
        "cre_efetivo_global": cre_efetivo_global,
        "hoje": hoje,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
        "pessoas": pessoas,
        "nr_total_pessoas_vinculadas": nr_total_pessoas_vinculadas,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_gerir(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(Q(user=pk))

    form = PessoaVinculadaCredenciacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Credenciação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_gerir", kwargs={'pk': pk}))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacoes": pessoa_vinculada_credenciacoes,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/gerir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_editar(request, pk=None, pkk=None):
    editar = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    pessoa_vinculada_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(Q(user=pk))

    form = PessoaVinculadaCredenciacoesForm(request.POST or None, request.FILES or None,
                                            instance=pessoa_vinculada_credenciacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Credenciação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_gerir", kwargs={'pk': pk}))

    context = {
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "pessoa_vinculada_credenciacoes": pessoa_vinculada_credenciacoes,
        "feriados_anuais": feriados_anuais,
        "editar": editar,

    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/gerir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_drc(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_drc"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/drc.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_dch(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_dch"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/dch.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_ddc(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_dch"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/ddc.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_decl_conhecimento_cp_cjm(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_dch"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/decl_conhecimento_cp_cjm.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_decl_responsabilidade(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_dch"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/decl_responsabilidade.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_info_rgpd(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, id=pkk)
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_dch"))

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/info_rgpd.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_apagar(request, pk=None, pkk=None):
    credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, user=pk, id=pkk).delete()

    context = {
        'em_sois_seccao_credenciacoes_credenciados': em_sois_seccao_credenciacoes_credenciados,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_credenciados"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_apagar2(request, pk=None, pkk=None):
    credenciacao = get_object_or_404(PessoaVinculadaCredenciacoes, user=pk, id=pkk).delete()

    context = {
        'em_sois_seccao_credenciacoes_credenciados': em_sois_seccao_credenciacoes_credenciados,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_gerir", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_pesquisas_relacao(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()

    data = request.GET.get('data')
    get_nac = request.GET.get('get_nac')
    get_nato = request.GET.get('get_nato')
    get_ue = request.GET.get('get_ue')

    if data != '' and data is not None:
        data_x = datetime.datetime.strptime(data, "%d/%m/%Y")
        data_c = data_x.date()
    else:
        data_c = timezone.now().date()

    if get_nac != '' and get_nac is not None:
        Nac = 1
        NN = "N"
    else:
        Nac = 0
        NN = "NN"

    if get_nato != '' and get_nato is not None:
        Nato = 1
        OO = "O"
    else:
        Nato = 0
        OO = "OO"

    if get_ue != '' and get_ue is not None:
        Ue = 1
        EE = "E"
    else:
        Ue = 0
        EE = "EE"

    pessoas_vinculadas_1 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[:20]

    pessoas_vinculadas_2 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[20:40]

    pessoas_vinculadas_3 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[40:60]

    pessoas_vinculadas_4 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[60:80]

    pessoas_vinculadas_5 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[80:100]

    pessoas_vinculadas_6 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[100:120]

    pessoas_vinculadas_7 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[120:140]

    pessoas_vinculadas_8 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[140:160]

    pessoas_vinculadas_9 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[160:180]

    pessoas_vinculadas_10 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[180:200]

    pessoas_vinculadas_11 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[200:220]

    pessoas_vinculadas_12 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[220:240]

    pessoas_vinculadas_13 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[240:260]

    pessoas_vinculadas_14 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[260:280]

    pessoas_vinculadas_15 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[280:300]

    nr_pessoas_vinculadas_1 = pessoas_vinculadas_1.count()
    nr_pessoas_vinculadas_2 = pessoas_vinculadas_2.count()
    nr_pessoas_vinculadas_3 = pessoas_vinculadas_3.count()
    nr_pessoas_vinculadas_4 = pessoas_vinculadas_4.count()
    nr_pessoas_vinculadas_5 = pessoas_vinculadas_5.count()
    nr_pessoas_vinculadas_6 = pessoas_vinculadas_6.count()
    nr_pessoas_vinculadas_7 = pessoas_vinculadas_7.count()
    nr_pessoas_vinculadas_8 = pessoas_vinculadas_8.count()
    nr_pessoas_vinculadas_9 = pessoas_vinculadas_9.count()
    nr_pessoas_vinculadas_10 = pessoas_vinculadas_10.count()
    nr_pessoas_vinculadas_11 = pessoas_vinculadas_11.count()
    nr_pessoas_vinculadas_12 = pessoas_vinculadas_12.count()
    nr_pessoas_vinculadas_13 = pessoas_vinculadas_13.count()
    nr_pessoas_vinculadas_14 = pessoas_vinculadas_14.count()
    nr_pessoas_vinculadas_15 = pessoas_vinculadas_15.count()
    nr_pessoas_vinculadas = nr_pessoas_vinculadas_1 + nr_pessoas_vinculadas_2 + nr_pessoas_vinculadas_3 + nr_pessoas_vinculadas_4 + nr_pessoas_vinculadas_5 + nr_pessoas_vinculadas_6 + nr_pessoas_vinculadas_7 + nr_pessoas_vinculadas_8 + nr_pessoas_vinculadas_9 + nr_pessoas_vinculadas_10 + nr_pessoas_vinculadas_11 + nr_pessoas_vinculadas_12 + nr_pessoas_vinculadas_13 + nr_pessoas_vinculadas_14 + nr_pessoas_vinculadas_15

    linhas_extra_pag_1 = 20 - nr_pessoas_vinculadas_1
    loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
    linhas_extra_pag_2 = 20 - nr_pessoas_vinculadas_2
    loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
    linhas_extra_pag_3 = 20 - nr_pessoas_vinculadas_3
    loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
    linhas_extra_pag_4 = 20 - nr_pessoas_vinculadas_4
    loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
    linhas_extra_pag_5 = 20 - nr_pessoas_vinculadas_5
    loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
    linhas_extra_pag_6 = 20 - nr_pessoas_vinculadas_6
    loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)
    linhas_extra_pag_7 = 20 - nr_pessoas_vinculadas_7
    loop_linhas_extra_pag_7 = range(1, linhas_extra_pag_7)
    linhas_extra_pag_8 = 20 - nr_pessoas_vinculadas_8
    loop_linhas_extra_pag_8 = range(1, linhas_extra_pag_8)
    linhas_extra_pag_9 = 20 - nr_pessoas_vinculadas_9
    loop_linhas_extra_pag_9 = range(1, linhas_extra_pag_9)
    linhas_extra_pag_10 = 20 - nr_pessoas_vinculadas_10
    loop_linhas_extra_pag_10 = range(1, linhas_extra_pag_10)
    linhas_extra_pag_11 = 20 - nr_pessoas_vinculadas_11
    loop_linhas_extra_pag_11 = range(1, linhas_extra_pag_11)
    linhas_extra_pag_12 = 20 - nr_pessoas_vinculadas_12
    loop_linhas_extra_pag_12 = range(1, linhas_extra_pag_12)
    linhas_extra_pag_13 = 20 - nr_pessoas_vinculadas_13
    loop_linhas_extra_pag_13 = range(1, linhas_extra_pag_13)
    linhas_extra_pag_14 = 20 - nr_pessoas_vinculadas_14
    loop_linhas_extra_pag_14 = range(1, linhas_extra_pag_14)
    linhas_extra_pag_15 = 20 - nr_pessoas_vinculadas_15
    loop_linhas_extra_pag_15 = range(1, linhas_extra_pag_15)

    if nr_pessoas_vinculadas <= 20:
        F1 = 1
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 1
    elif nr_pessoas_vinculadas > 20 and nr_pessoas_vinculadas <= 40:
        F1 = 1
        F2 = 1
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 2
    elif nr_pessoas_vinculadas > 40 and nr_pessoas_vinculadas <= 60:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 3
    elif nr_pessoas_vinculadas > 60 and nr_pessoas_vinculadas <= 80:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 4
    elif nr_pessoas_vinculadas > 80 and nr_pessoas_vinculadas <= 100:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 5
    elif nr_pessoas_vinculadas > 100 and nr_pessoas_vinculadas <= 120:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 6
    elif nr_pessoas_vinculadas > 120 and nr_pessoas_vinculadas <= 140:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 7
    elif nr_pessoas_vinculadas > 140 and nr_pessoas_vinculadas <= 160:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 8
    elif nr_pessoas_vinculadas > 160 and nr_pessoas_vinculadas <= 180:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 9
    elif nr_pessoas_vinculadas > 180 and nr_pessoas_vinculadas <= 200:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 10
    elif nr_pessoas_vinculadas > 200 and nr_pessoas_vinculadas <= 220:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 11
    elif nr_pessoas_vinculadas > 220 and nr_pessoas_vinculadas <= 240:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 12
    elif nr_pessoas_vinculadas > 240 and nr_pessoas_vinculadas <= 260:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 0
        F15 = 0
        total_pag = 13
    elif nr_pessoas_vinculadas > 260 and nr_pessoas_vinculadas <= 280:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 0
        total_pag = 14
    elif nr_pessoas_vinculadas > 280 and nr_pessoas_vinculadas <= 300:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 1
        total_pag = 15
    else:
        F1 = 0
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 0

    graus = GrausCredenciacoes.objects.all()

    dados = SOISDadosCredenciacao.objects.get(id=1)

    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_pesquisas_geral"))

    context = {
        "graus": graus,
        "Nac": Nac,
        "Nato": Nato,
        "Ue": Ue,
        "form": form,
        "dados": dados,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "data_c": data_c,
        "NN": NN,
        "OO": OO,
        "EE": EE,
        "pessoas_vinculadas_1": pessoas_vinculadas_1,
        "pessoas_vinculadas_2": pessoas_vinculadas_2,
        "pessoas_vinculadas_3": pessoas_vinculadas_3,
        "pessoas_vinculadas_4": pessoas_vinculadas_4,
        "pessoas_vinculadas_5": pessoas_vinculadas_5,
        "pessoas_vinculadas_6": pessoas_vinculadas_6,
        "pessoas_vinculadas_7": pessoas_vinculadas_7,
        "pessoas_vinculadas_8": pessoas_vinculadas_8,
        "pessoas_vinculadas_9": pessoas_vinculadas_9,
        "pessoas_vinculadas_10": pessoas_vinculadas_10,
        "nr_pessoas_vinculadas": nr_pessoas_vinculadas,
        "F1": F1,
        "F2": F2,
        "F3": F3,
        "F4": F4,
        "F5": F5,
        "F6": F6,
        "F7": F7,
        "F8": F8,
        "F9": F9,
        "F10": F10,
        "F11": F11,
        "F12": F12,
        "F13": F13,
        "F14": F14,
        "F15": F15,
        "total_pag": total_pag,
        "loop_linhas_extra_pag_1": loop_linhas_extra_pag_1,
        "loop_linhas_extra_pag_2": loop_linhas_extra_pag_2,
        "loop_linhas_extra_pag_3": loop_linhas_extra_pag_3,
        "loop_linhas_extra_pag_4": loop_linhas_extra_pag_4,
        "loop_linhas_extra_pag_5": loop_linhas_extra_pag_5,
        "loop_linhas_extra_pag_6": loop_linhas_extra_pag_6,
        "loop_linhas_extra_pag_7": loop_linhas_extra_pag_7,
        "loop_linhas_extra_pag_8": loop_linhas_extra_pag_8,
        "loop_linhas_extra_pag_9": loop_linhas_extra_pag_9,
        "loop_linhas_extra_pag_10": loop_linhas_extra_pag_10,
        "loop_linhas_extra_pag_11": loop_linhas_extra_pag_11,
        "loop_linhas_extra_pag_12": loop_linhas_extra_pag_12,
        "loop_linhas_extra_pag_13": loop_linhas_extra_pag_13,
        "loop_linhas_extra_pag_14": loop_linhas_extra_pag_14,
        "loop_linhas_extra_pag_15": loop_linhas_extra_pag_15,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_credenciacoes_pesquisas_lista(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()

    data = request.GET.get('data')
    get_nac = request.GET.get('get_nac')
    get_nato = request.GET.get('get_nato')
    get_ue = request.GET.get('get_ue')

    if data != '' and data is not None:
        data_x = datetime.datetime.strptime(data, "%d/%m/%Y")
        data_c = data_x.date()
    else:
        data_c = timezone.now().date()

    if get_nac != '' and get_nac is not None:
        Nac = 1
        NN = "N"
        Nato = 0
        OO = "X"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    elif get_nato != '' and get_nato is not None:
        Nac = 0
        NN = "X"
        Nato = 1
        OO = "O"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    elif get_ue != '' and get_ue is not None:
        Nac = 0
        NN = "X"
        Nato = 0
        OO = "X"
        Ue = 1
        EE = "E"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')
    else:
        Nac = 0
        NN = "X"
        Nato = 0
        OO = "X"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    pessoas_vinculadas_1 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[:20]

    pessoas_vinculadas_2 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[20:40]

    pessoas_vinculadas_3 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[40:60]

    pessoas_vinculadas_4 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[60:80]

    pessoas_vinculadas_5 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[80:100]

    pessoas_vinculadas_6 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[100:120]

    pessoas_vinculadas_7 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[120:140]

    pessoas_vinculadas_8 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[140:160]

    pessoas_vinculadas_9 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[160:180]

    pessoas_vinculadas_10 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[180:200]

    pessoas_vinculadas_11 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[200:220]

    pessoas_vinculadas_12 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[220:240]

    pessoas_vinculadas_13 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[240:260]

    pessoas_vinculadas_14 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[260:280]

    pessoas_vinculadas_15 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[280:300]

    nr_pessoas_vinculadas_1 = pessoas_vinculadas_1.count()
    nr_pessoas_vinculadas_2 = pessoas_vinculadas_2.count()
    nr_pessoas_vinculadas_3 = pessoas_vinculadas_3.count()
    nr_pessoas_vinculadas_4 = pessoas_vinculadas_4.count()
    nr_pessoas_vinculadas_5 = pessoas_vinculadas_5.count()
    nr_pessoas_vinculadas_6 = pessoas_vinculadas_6.count()
    nr_pessoas_vinculadas_7 = pessoas_vinculadas_7.count()
    nr_pessoas_vinculadas_8 = pessoas_vinculadas_8.count()
    nr_pessoas_vinculadas_9 = pessoas_vinculadas_9.count()
    nr_pessoas_vinculadas_10 = pessoas_vinculadas_10.count()
    nr_pessoas_vinculadas_11 = pessoas_vinculadas_11.count()
    nr_pessoas_vinculadas_12 = pessoas_vinculadas_12.count()
    nr_pessoas_vinculadas_13 = pessoas_vinculadas_13.count()
    nr_pessoas_vinculadas_14 = pessoas_vinculadas_14.count()
    nr_pessoas_vinculadas_15 = pessoas_vinculadas_15.count()
    nr_pessoas_vinculadas = nr_pessoas_vinculadas_1 + nr_pessoas_vinculadas_2 + nr_pessoas_vinculadas_3 + nr_pessoas_vinculadas_4 + nr_pessoas_vinculadas_5 + nr_pessoas_vinculadas_6 + nr_pessoas_vinculadas_7 + nr_pessoas_vinculadas_8 + nr_pessoas_vinculadas_9 + nr_pessoas_vinculadas_10 + nr_pessoas_vinculadas_11 + nr_pessoas_vinculadas_12 + nr_pessoas_vinculadas_13 + nr_pessoas_vinculadas_14 + nr_pessoas_vinculadas_15

    linhas_extra_pag_1 = 20 - nr_pessoas_vinculadas_1
    loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
    linhas_extra_pag_2 = 20 - nr_pessoas_vinculadas_2
    loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
    linhas_extra_pag_3 = 20 - nr_pessoas_vinculadas_3
    loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
    linhas_extra_pag_4 = 20 - nr_pessoas_vinculadas_4
    loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
    linhas_extra_pag_5 = 20 - nr_pessoas_vinculadas_5
    loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
    linhas_extra_pag_6 = 20 - nr_pessoas_vinculadas_6
    loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)
    linhas_extra_pag_7 = 20 - nr_pessoas_vinculadas_7
    loop_linhas_extra_pag_7 = range(1, linhas_extra_pag_7)
    linhas_extra_pag_8 = 20 - nr_pessoas_vinculadas_8
    loop_linhas_extra_pag_8 = range(1, linhas_extra_pag_8)
    linhas_extra_pag_9 = 20 - nr_pessoas_vinculadas_9
    loop_linhas_extra_pag_9 = range(1, linhas_extra_pag_9)
    linhas_extra_pag_10 = 20 - nr_pessoas_vinculadas_10
    loop_linhas_extra_pag_10 = range(1, linhas_extra_pag_10)
    linhas_extra_pag_11 = 20 - nr_pessoas_vinculadas_11
    loop_linhas_extra_pag_11 = range(1, linhas_extra_pag_11)
    linhas_extra_pag_12 = 20 - nr_pessoas_vinculadas_12
    loop_linhas_extra_pag_12 = range(1, linhas_extra_pag_12)
    linhas_extra_pag_13 = 20 - nr_pessoas_vinculadas_13
    loop_linhas_extra_pag_13 = range(1, linhas_extra_pag_13)
    linhas_extra_pag_14 = 20 - nr_pessoas_vinculadas_14
    loop_linhas_extra_pag_14 = range(1, linhas_extra_pag_14)
    linhas_extra_pag_15 = 20 - nr_pessoas_vinculadas_15
    loop_linhas_extra_pag_15 = range(1, linhas_extra_pag_15)

    if nr_pessoas_vinculadas <= 20:
        F1 = 1
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 1
    elif nr_pessoas_vinculadas > 20 and nr_pessoas_vinculadas <= 40:
        F1 = 1
        F2 = 1
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 2
    elif nr_pessoas_vinculadas > 40 and nr_pessoas_vinculadas <= 60:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 3
    elif nr_pessoas_vinculadas > 60 and nr_pessoas_vinculadas <= 80:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 4
    elif nr_pessoas_vinculadas > 80 and nr_pessoas_vinculadas <= 100:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 5
    elif nr_pessoas_vinculadas > 100 and nr_pessoas_vinculadas <= 120:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 6
    elif nr_pessoas_vinculadas > 120 and nr_pessoas_vinculadas <= 140:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 7
    elif nr_pessoas_vinculadas > 140 and nr_pessoas_vinculadas <= 160:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 8
    elif nr_pessoas_vinculadas > 160 and nr_pessoas_vinculadas <= 180:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 9
    elif nr_pessoas_vinculadas > 180 and nr_pessoas_vinculadas <= 200:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 10
    elif nr_pessoas_vinculadas > 200 and nr_pessoas_vinculadas <= 220:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 11
    elif nr_pessoas_vinculadas > 220 and nr_pessoas_vinculadas <= 240:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 12
    elif nr_pessoas_vinculadas > 240 and nr_pessoas_vinculadas <= 260:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 0
        F15 = 0
        total_pag = 13
    elif nr_pessoas_vinculadas > 260 and nr_pessoas_vinculadas <= 280:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 0
        total_pag = 14
    elif nr_pessoas_vinculadas > 280 and nr_pessoas_vinculadas <= 300:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 1
        total_pag = 15
    else:
        F1 = 0
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 0

    graus = GrausCredenciacoes.objects.all()

    dados = SOISDadosCredenciacao.objects.get(id=1)

    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_credenciacoes_pesquisas_geral"))

    context = {
        "graus": graus,
        "Nac": Nac,
        "Nato": Nato,
        "Ue": Ue,
        "form": form,
        "dados": dados,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "data_c": data_c,
        "NN": NN,
        "OO": OO,
        "EE": EE,
        "pessoas_vinculadas_credenciacoes": pessoas_vinculadas_credenciacoes,
        "pessoas_vinculadas_1": pessoas_vinculadas_1,
        "pessoas_vinculadas_2": pessoas_vinculadas_2,
        "pessoas_vinculadas_3": pessoas_vinculadas_3,
        "pessoas_vinculadas_4": pessoas_vinculadas_4,
        "pessoas_vinculadas_5": pessoas_vinculadas_5,
        "pessoas_vinculadas_6": pessoas_vinculadas_6,
        "pessoas_vinculadas_7": pessoas_vinculadas_7,
        "pessoas_vinculadas_8": pessoas_vinculadas_8,
        "pessoas_vinculadas_9": pessoas_vinculadas_9,
        "pessoas_vinculadas_10": pessoas_vinculadas_10,
        "nr_pessoas_vinculadas": nr_pessoas_vinculadas,
        "F1": F1,
        "F2": F2,
        "F3": F3,
        "F4": F4,
        "F5": F5,
        "F6": F6,
        "F7": F7,
        "F8": F8,
        "F9": F9,
        "F10": F10,
        "F11": F11,
        "F12": F12,
        "F13": F13,
        "F14": F14,
        "F15": F15,
        "total_pag": total_pag,
        "loop_linhas_extra_pag_1": loop_linhas_extra_pag_1,
        "loop_linhas_extra_pag_2": loop_linhas_extra_pag_2,
        "loop_linhas_extra_pag_3": loop_linhas_extra_pag_3,
        "loop_linhas_extra_pag_4": loop_linhas_extra_pag_4,
        "loop_linhas_extra_pag_5": loop_linhas_extra_pag_5,
        "loop_linhas_extra_pag_6": loop_linhas_extra_pag_6,
        "loop_linhas_extra_pag_7": loop_linhas_extra_pag_7,
        "loop_linhas_extra_pag_8": loop_linhas_extra_pag_8,
        "loop_linhas_extra_pag_9": loop_linhas_extra_pag_9,
        "loop_linhas_extra_pag_10": loop_linhas_extra_pag_10,
        "loop_linhas_extra_pag_11": loop_linhas_extra_pag_11,
        "loop_linhas_extra_pag_12": loop_linhas_extra_pag_12,
        "loop_linhas_extra_pag_13": loop_linhas_extra_pag_13,
        "loop_linhas_extra_pag_14": loop_linhas_extra_pag_14,
        "loop_linhas_extra_pag_15": loop_linhas_extra_pag_15,
    }

    return render(request, 'gestao/em/sois/seccao/credenciacoes/lista.html', context)


# Secção - Pedido de Parqueamento

@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    pedidos = SOISPedidoParqueamento.objects.all()

    pedidos_vinculados = SOISPedidoParqueamento.objects.filter(user_interno__isnull=False)

    pedidos_nao_vinculados = SOISPedidoParqueamento.objects.filter(user_externo__isnull=False)

    context = {
        "hoje": hoje,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,
        "pedidos": pedidos,
        "pedidos_vinculados": pedidos_vinculados,
        "pedidos_nao_vinculados": pedidos_nao_vinculados,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_vinculados(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    pedidos = SOISPedidoParqueamento.objects.filter(user_interno__isnull=False)

    context = {
        "hoje": hoje,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,
        "pedidos": pedidos,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/index_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_nao_vinculados(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    pedidos = SOISPedidoParqueamento.objects.filter(user_externo__isnull=False)

    context = {
        "hoje": hoje,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,
        "pedidos": pedidos,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/index_nao_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_seccao_formacao(request):
    hoje = timezone.now().date()

    formandos = FormandosPerfil.objects.filter(
        Q(cartao_parqueamento=True) & Q(cp_devolvido=False)
    ).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "hoje": hoje,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/index_sec_formacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_vinculado_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vinculado = 1
    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, initial={'user_interno': pk})
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Parqueamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))

    numeros_cartao = SOISPedidoParqueamento.objects.all()

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "numeros_cartao": numeros_cartao,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_vinculado_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vinculado = 1
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pkk, user_interno_id=pk)
    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, instance=pedido)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Parqueamento editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))

    numeros_cartao = SOISPedidoParqueamento.objects.all()

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "numeros_cartao": numeros_cartao,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_vinculado_apagar(request, pk=None):
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pk).delete()
    context = {
        'pedido': pedido,
    }
    return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_nao_vinculado_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    nao_vinculado = 1
    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, initial={'user_externo': pk})
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Parqueamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))

    numeros_cartao = SOISPedidoParqueamento.objects.all()

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "form": form,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "numeros_cartao": numeros_cartao,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_nao_vinculado_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    nao_vinculado = 1
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pkk)
    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, instance=pedido)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Parqueamento editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))

    numeros_cartao = SOISPedidoParqueamento.objects.all()

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "form": form,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "numeros_cartao": numeros_cartao,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_nao_vinculado_apagar(request, pk=None):
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pk).delete()
    context = {
        'pedido': pedido,
    }
    return HttpResponseRedirect(reverse("em_sois_seccao_pedido_parqueamento"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_vinculado_imprimir(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()
    vinculado = 1
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pkk, user_interno_id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, instance=pedido)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Atualizado!')
        return HttpResponseRedirect(
            reverse("em_sois_seccao_pedido_parqueamento_vinculado_imprimir", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "pedido": pedido,
        "pessoa_vinculada": pessoa_vinculada,
        "hoje": hoje,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/pedido_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_parqueamento_nao_vinculado_imprimir(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()
    nao_vinculado = 1
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pkk, user_externo_id=pk)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, instance=pedido)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Atualizado!')
        return HttpResponseRedirect(
            reverse("em_sois_seccao_pedido_parqueamento_nao_vinculado_imprimir", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "pedido": pedido,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "hoje": hoje,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_parqueamento/pedido_nao_vinculados.html', context)


# Secção - Registo de Correspondência

@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_registo_correspondencia(request):
    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    correspondencia_entradas = SOISRegistoCorrespondencia.objects.filter(
        Q(tipo="Entrada") &
        Q(data__year=ano_escolhido)
    ).order_by("-data")
    correspondencia_saidas = SOISRegistoCorrespondencia.objects.filter(
        Q(tipo="Saída") &
        Q(data__year=ano_escolhido)).order_by("-data")

    context = {
        "correspondencia_entradas": correspondencia_entradas,
        "correspondencia_saidas": correspondencia_saidas,
        "ano_escolhido": ano_escolhido,
    }

    return render(request, 'gestao/em/sois/seccao/registo_correspondencia/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_registo_correspondencia_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    form = SOISRegistoCorrespondenciaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Registo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_registo_correspondencia"))

    context = {
        "feriados_anuais": feriados_anuais,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/registo_correspondencia/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_registo_correspondencia_editar(request, pk=None):
    correspondencia = get_object_or_404(SOISRegistoCorrespondencia, id=pk)
    feriados_anuais = FeriadosGlobal.objects.all()
    form = SOISRegistoCorrespondenciaForm(request.POST or None, request.FILES or None, instance=correspondencia)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Registo editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_registo_correspondencia"))

    context = {
        "feriados_anuais": feriados_anuais,
        "form": form,
    }

    return render(request, 'gestao/em/sois/seccao/registo_correspondencia/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_registo_correspondencia_apagar(request, pk=None):
    correspondencia = get_object_or_404(SOISRegistoCorrespondencia, id=pk).delete()
    context = {
        'correspondencia': correspondencia,
    }
    return HttpResponseRedirect(reverse("em_sois_seccao_registo_correspondencia"))


# EFM
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm(request):
    return render(request, 'gestao/em/sois/efm/index.html')


# COLETIVO

# EFM - PAFs - Lista - Ano Atual

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.contrib.auth.models import User
from django.db.models import Exists, OuterRef
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from types import SimpleNamespace
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render


def _get_ano_semestre(request):
    ano_raw = (request.GET.get("ano") or "").strip()
    semestre_raw = (request.GET.get("semestre") or "").strip()

    ano_atual = timezone.now().year
    ano_default = ano_atual
    semestre_default = "1"

    try:
        ano = int(ano_raw) if ano_raw.isdigit() else ano_default
    except Exception:
        ano = ano_default

    if semestre_raw not in ("1", "2"):
        semestre = semestre_default
    else:
        semestre = semestre_raw

    # guardamos como string no filtro porque o model é CharField
    return str(ano), semestre


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_verificacao(request):
    # ano/semestre vêm do filtro atual da página
    ano = (request.GET.get("ano") or "").strip()
    semestre = (request.GET.get("semestre") or "").strip()

    if not ano.isdigit():
        ano = str(timezone.now().year)
    if semestre not in ("1", "2"):
        semestre = "1"

    # ✅ Subquery Exists: diz se há PAF para este user no ano/semestre
    paf_exists = PessoaVinculadaGestaoPAF.objects.filter(
        user_id=OuterRef("pk"),
        ano=ano,
        semestre=semestre,
    )

    # ✅ MESMOS FILTROS DO FORM
    militares = (
        User.objects
        .filter(
            pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar",
            pessoa_vinculada_identificacao__em_formacao=False,
            pessoa_vinculada_colocacao__subunidade__isnull=False,
            pessoa_vinculada__conta_administrativa=False,
        )
        .select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_foto",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_colocacao__subunidade",
        )
        .annotate(tem_paf=Exists(paf_exists))
        .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        .distinct()
    )

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_verificacao.html",
        {
            "militares": militares,
            "ano": ano,
            "semestre": semestre,
        },
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


def _map_situacao_diaria_atual(user_ids, ref_dt=None):
    """
    Devolve dict {user_id: SimpleNamespace(...)} com a situação diária ATUAL de cada user.
    1 query, sem loops pesados no template.
    """
    if not user_ids:
        return {}

    if ref_dt is None:
        ref_dt = timezone.now()

    # Nota: usei anulado/transitar porque é o que usas noutros pontos.
    qs = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id__in=user_ids,
            data_hora_inicio__lte=ref_dt,
            data_hora_fim__gte=ref_dt,
            anulado=False,
            transitar=False,
        )
        .select_related("situacao_diaria")
        .order_by("user_id", "-data_hora_inicio")  # mais recente primeiro por user
    )

    mapa = {}
    for s in qs:
        # como está ordenado por user e depois -data_hora_inicio,
        # a primeira ocorrência por user é a "mais recente"
        if s.user_id in mapa:
            continue

        sd = s.situacao_diaria
        mapa[s.user_id] = SimpleNamespace(
            situacao=getattr(sd, "situacao", "") or "",
            tipo=getattr(sd, "tipo", "") or "",
            abreviatura=getattr(sd, "abreviatura", "") or "",
            presente=bool(getattr(sd, "presente", False)),
            periodo=f"De: {timezone.localtime(s.data_hora_inicio).strftime('%d/%m/%Y %H:%M')} "
                    f"até {timezone.localtime(s.data_hora_fim).strftime('%d/%m/%Y %H:%M')}",
            observacoes=getattr(s, "observacoes", "") or "",
        )

    return mapa


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm_paf(request):
    # filtros ano/semestre (mantém o teu padrão)
    ano = request.GET.get("ano")
    semestre = request.GET.get("semestre")

    ano_atual = timezone.now().year
    anos = list(range(2020, ano_atual + 10 + 1))

    if not ano or not str(ano).isdigit():
        ano = ano_atual
    else:
        ano = int(ano)

    if semestre not in ["1", "2"]:
        semestre = "1"

    # lista PAFs para aquele ano/semestre
    pafs = (
        PessoaVinculadaGestaoPAF.objects
        .filter(ano=str(ano), semestre=str(semestre))
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    # ✅ mapa de situação diária atual para os users desta lista
    user_ids = list(pafs.values_list("user_id", flat=True))
    situacoes_map = _map_situacao_diaria_atual(user_ids=user_ids, ref_dt=timezone.now())

    # ✅ attach direto ao objeto (template fica simples e rápido)
    for paf in pafs:
        paf.situacao_diaria_atual = situacoes_map.get(paf.user_id)

    context = {
        "anos": anos,
        "ano": ano,
        "semestre": semestre,
        "pafs": pafs,
    }
    return render(request, "gestao/em/sois/efm/paf/lista.html", context)


# -------- MODAL: CRIAR (GET form) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_criar(request):
    ano = (request.GET.get("ano") or "").strip()
    semestre = (request.GET.get("semestre") or "").strip()
    user_id = (request.GET.get("user_id") or "").strip()

    if not ano.isdigit():
        ano = str(timezone.now().year)
    if semestre not in ("1", "2"):
        semestre = "1"

    initial = {"ano": ano, "semestre": semestre}

    if user_id.isdigit():
        initial["user"] = int(user_id)

    form = PessoaVinculadaGestaoPAFForm(initial=initial)

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_form.html",
        {
            "form": form,
            "titulo": "Adicionar PAF",
            "submit_url": reverse("em_sois_efm_paf_modal_criar_post"),
        },
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


# -------- MODAL: CRIAR (POST) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def em_sois_efm_paf_modal_criar_post(request):
    form = PessoaVinculadaGestaoPAFForm(request.POST)

    if not form.is_valid():
        html = render_to_string(
            "gestao/em/sois/efm/paf/partials/_modal_form.html",
            {"form": form, "titulo": "Adicionar PAF", "submit_url": reverse("em_sois_efm_paf_modal_criar_post")},
            request=request
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    paf = form.save()

    # Recarregar com select_related para render do row (evitar hits extra)
    paf = (
        PessoaVinculadaGestaoPAF.objects
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        )
        .get(pk=paf.pk)
    )

    row_html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_row.html",
        {"paf": paf},
        request=request
    )

    return JsonResponse({"ok": True, "message": "PAF adicionada com sucesso!", "row_html": row_html})


# -------- MODAL: EDITAR (GET form) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_editar(request, pk):
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, pk=pk)
    form = PessoaVinculadaGestaoPAFForm(instance=paf)

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_form.html",
        {"form": form, "titulo": "Editar PAF", "submit_url": reverse("em_sois_efm_paf_modal_editar_post", args=[pk])},
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


# -------- MODAL: EDITAR (POST) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def em_sois_efm_paf_modal_editar_post(request, pk):
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, pk=pk)
    form = PessoaVinculadaGestaoPAFForm(request.POST, instance=paf)

    if not form.is_valid():
        html = render_to_string(
            "gestao/em/sois/efm/paf/partials/_modal_form.html",
            {"form": form, "titulo": "Editar PAF", "submit_url": reverse("em_sois_efm_paf_modal_editar_post", args=[pk])},
            request=request
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    paf = form.save()

    paf = (
        PessoaVinculadaGestaoPAF.objects
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        )
        .get(pk=paf.pk)
    )

    row_html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_row.html",
        {"paf": paf},
        request=request
    )

    return JsonResponse({"ok": True, "message": "PAF editada com sucesso!", "row_html": row_html, "id": paf.id})


# EFM - PAFs - Lista - Ano Atual - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm_paf_imprimir(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None and ano.isdigit():
        ano = int(ano)
    else:
        ano = int(timezone.now().year)

    semestre = request.GET.get('semestre')

    if semestre != '' and semestre is not None and semestre.isdigit():
        semestre = int(semestre)
    else:
        semestre = 1

    pessoas_vinculadas = PessoaVinculadaGestaoPAF.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")) &
        Q(ano=ano) & Q(semestre=semestre)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        'ano': ano,
        'semestre': semestre,
        'pessoas_vinculadas': pessoas_vinculadas,
    }

    return render(request, 'gestao/em/sois/efm/paf/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requerimentos(request):
    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    requerimentos = SOISRequerimentos.objects.filter(ano=ano_escolhido)

    context = {
        "ano_escolhido": ano_escolhido,
        "requerimentos": requerimentos,
    }

    return render(request, 'gestao/em/sois/seccao/requerimentos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requerimentos_termo_responsabilidade(request, pk=None):
    requerimento = get_object_or_404(SOISRequerimentos, id=pk)

    context = {
        "requerimento": requerimento,
    }

    return render(request, 'gestao/em/sois/seccao/requerimentos/termo_responsabilidade.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requerimentos_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    last = SOISRequerimentos.objects.order_by('-id').first()
    hoje = timezone.now().date()
    nr_requerimento = SOISRequerimentos.objects.all().count()

    if nr_requerimento > 0:
        field_name_numero = 'numero'
        obj_numero = SOISRequerimentos.objects.all().order_by('-ano', '-numero').first()
        field_object_numero = SOISRequerimentos._meta.get_field(field_name_numero)
        numero = field_object_numero.value_from_object(obj_numero)
        numero_plus_one = numero + 1
    else:
        numero_plus_one = 0 + 1

    form = SOISRequerimentosForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requerimento/Autorização adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_requerimentos"))

    context = {
        'form': form,
        'numero_plus_one': numero_plus_one,
        'feriados_anuais': feriados_anuais,
        'last': last,
        'hoje': hoje,
    }

    return render(request, 'gestao/em/sois/seccao/requerimentos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requerimentos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    requerimento = get_object_or_404(SOISRequerimentos, id=pk)
    form = SOISRequerimentosForm(request.POST or None, request.FILES or None, instance=requerimento)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requerimento/Autorização editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_requerimentos"))

    context = {
        'form': form,
        'feriados_anuais': feriados_anuais,
    }

    return render(request, 'gestao/em/sois/seccao/requerimentos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requerimentos_apagar(request, pk=None):
    requerimentos = get_object_or_404(SOISRequerimentos, id=pk).delete()

    context = {
        'requerimentos': requerimentos,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_requerimentos"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_material(request):
    material = SOISMaterial.objects.all()

    context = {
        "material": material,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_material(request):
    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()
    material_requisicoes_por_receber = SOISRequisicaoMaterial.objects.filter(quantidade_recebida__isnull=True)

    context = {
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
        "material_requisicoes_por_receber": material_requisicoes_por_receber,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_material_adicionar(request):
    material_adicionar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    form = SOISMaterialForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))

    context = {
        "material_adicionar": material_adicionar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/material.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_material_editar(request, pk=None):
    material_editar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    material_a_editar = get_object_or_404(SOISMaterial, id=pk)
    form = SOISMaterialForm(request.POST or None, request.FILES or None, instance=material_a_editar)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))

    context = {
        "material_editar": material_editar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/material.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_material_apagar(request, pk=None):
    material_a_apagar = get_object_or_404(SOISMaterial, id=pk).delete()

    context = {
        'material_a_apagar': material_a_apagar,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_material_requisicoes_global(request):
    requisicoes_global = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()
    material_requisicoes_por_receber = SOISRequisicaoMaterial.objects.all()

    form = SOISMaterialForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))

    context = {
        "requisicoes_global": requisicoes_global,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
        "material_requisicoes_por_receber": material_requisicoes_por_receber,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requisicoes_adicionar(request):
    requisicoes_adicionar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    form = SOISRequisicaoMaterialForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requisição adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))

    context = {
        "requisicoes_adicionar": requisicoes_adicionar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requisicoes_editar(request, pk=None):
    requisicoes_editar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    reuisicao_a_editar = get_object_or_404(SOISRequisicaoMaterial, id=pk)
    form = SOISRequisicaoMaterialForm(request.POST or None, request.FILES or None, instance=reuisicao_a_editar)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requisição editada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))

    context = {
        "requisicoes_editar": requisicoes_editar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_requisicoes_apagar(request, pk=None):
    requisicao_a_apagar = get_object_or_404(SOISRequisicaoMaterial, id=pk).delete()

    context = {
        'requisicao_a_apagar': requisicao_a_apagar,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_material_entregas(request):
    entregas = 1

    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()
    entregue_ano_corrente = SOISEntregaMaterial.objects.filter(data__year=ano_escolhido)

    context = {
        "entregas": entregas,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
        "entregue_ano_corrente": entregue_ano_corrente,
        "ano_escolhido": ano_escolhido,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/entregas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_material_entregas_adicionar(request):
    entregas_adicionar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    form = SOISEntregaMaterialForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrega adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material_entregas"))

    context = {
        "entregas_adicionar": entregas_adicionar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/entregas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_material_entregas_editar(request, pk=None):
    entregas_editar = 1

    material = SOISMaterial.objects.all()
    material_requisicoes = SOISRequisicaoMaterial.objects.all()
    material_entregues = SOISEntregaMaterial.objects.all()

    entregue_a = get_object_or_404(SOISEntregaMaterial, id=pk)
    form = SOISEntregaMaterialForm(request.POST or None, request.FILES or None, instance=entregue_a)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrega editada com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material_entregas"))

    context = {
        "entregas_editar": entregas_editar,
        "form": form,
        "material": material,
        "material_requisicoes": material_requisicoes,
        "material_entregues": material_entregues,
    }

    return render(request, 'gestao/em/sois/seccao/controlo_material/entregas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_material_entregas_apagar(request, pk=None):
    entrega = get_object_or_404(SOISEntregaMaterial, id=pk).delete()

    context = {
        'entrega': entrega,
    }

    return HttpResponseRedirect(reverse("em_sois_seccao_controlo_material_entregas"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico(request):
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999)

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    pedidos = SOISCartoesMagneticos.objects.all()

    pedidos_vinculados = SOISCartoesMagneticos.objects.filter(user_interno__isnull=False)

    pedidos_nao_vinculados = SOISCartoesMagneticos.objects.filter(user_externo__isnull=False)

    hoje = timezone.now().date()

    context = {
        "hoje": hoje,

        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,

        "pedidos_vinculados": pedidos_vinculados,
        "pedidos_nao_vinculados": pedidos_nao_vinculados,

        "pedidos": pedidos,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculados(request):
    vinculados = 1
    pedidos = SOISCartoesMagneticos.objects.filter(user_externo__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1, user_externo__isnull=True)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2, user_externo__isnull=True)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3, user_externo__isnull=True)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4, user_externo__isnull=True)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5, user_externo__isnull=True)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6, user_externo__isnull=True)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7, user_externo__isnull=True)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8, user_externo__isnull=True)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9, user_externo__isnull=True)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10, user_externo__isnull=True)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11, user_externo__isnull=True)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12, user_externo__isnull=True)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13, user_externo__isnull=True)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14, user_externo__isnull=True)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15, user_externo__isnull=True)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16, user_externo__isnull=True)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17, user_externo__isnull=True)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18, user_externo__isnull=True)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19, user_externo__isnull=True)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20, user_externo__isnull=True)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21, user_externo__isnull=True)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22, user_externo__isnull=True)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23, user_externo__isnull=True)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24, user_externo__isnull=True)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25, user_externo__isnull=True)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26, user_externo__isnull=True)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27, user_externo__isnull=True)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28, user_externo__isnull=True)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29, user_externo__isnull=True)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30, user_externo__isnull=True)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31, user_externo__isnull=True)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32, user_externo__isnull=True)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33, user_externo__isnull=True)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34, user_externo__isnull=True)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35, user_externo__isnull=True)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36, user_externo__isnull=True)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37, user_externo__isnull=True)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38, user_externo__isnull=True)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39, user_externo__isnull=True)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40, user_externo__isnull=True)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41, user_externo__isnull=True)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42, user_externo__isnull=True)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43, user_externo__isnull=True)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44, user_externo__isnull=True)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45, user_externo__isnull=True)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46, user_externo__isnull=True)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47, user_externo__isnull=True)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48, user_externo__isnull=True)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49, user_externo__isnull=True)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50, user_externo__isnull=True)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51, user_externo__isnull=True)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52, user_externo__isnull=True)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53, user_externo__isnull=True)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54, user_externo__isnull=True)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55, user_externo__isnull=True)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56, user_externo__isnull=True)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57, user_externo__isnull=True)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58, user_externo__isnull=True)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59, user_externo__isnull=True)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60, user_externo__isnull=True)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61, user_externo__isnull=True)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62, user_externo__isnull=True)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63, user_externo__isnull=True)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64, user_externo__isnull=True)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65, user_externo__isnull=True)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66, user_externo__isnull=True)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67, user_externo__isnull=True)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68, user_externo__isnull=True)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69, user_externo__isnull=True)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70, user_externo__isnull=True)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71, user_externo__isnull=True)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72, user_externo__isnull=True)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73, user_externo__isnull=True)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74, user_externo__isnull=True)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75, user_externo__isnull=True)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76, user_externo__isnull=True)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77, user_externo__isnull=True)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78, user_externo__isnull=True)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79, user_externo__isnull=True)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80, user_externo__isnull=True)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81, user_externo__isnull=True)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82, user_externo__isnull=True)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83, user_externo__isnull=True)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84, user_externo__isnull=True)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85, user_externo__isnull=True)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86, user_externo__isnull=True)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87, user_externo__isnull=True)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88, user_externo__isnull=True)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89, user_externo__isnull=True)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90, user_externo__isnull=True)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91, user_externo__isnull=True)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92, user_externo__isnull=True)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93, user_externo__isnull=True)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94, user_externo__isnull=True)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95, user_externo__isnull=True)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96, user_externo__isnull=True)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97, user_externo__isnull=True)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98, user_externo__isnull=True)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99, user_externo__isnull=True)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100, user_externo__isnull=True)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101, user_externo__isnull=True)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102, user_externo__isnull=True)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103, user_externo__isnull=True)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104, user_externo__isnull=True)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105, user_externo__isnull=True)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106, user_externo__isnull=True)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107, user_externo__isnull=True)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108, user_externo__isnull=True)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109, user_externo__isnull=True)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110, user_externo__isnull=True)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111, user_externo__isnull=True)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112, user_externo__isnull=True)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113, user_externo__isnull=True)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114, user_externo__isnull=True)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115, user_externo__isnull=True)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116, user_externo__isnull=True)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117, user_externo__isnull=True)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118, user_externo__isnull=True)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119, user_externo__isnull=True)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120, user_externo__isnull=True)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121, user_externo__isnull=True)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122, user_externo__isnull=True)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123, user_externo__isnull=True)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124, user_externo__isnull=True)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125, user_externo__isnull=True)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126, user_externo__isnull=True)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127, user_externo__isnull=True)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128, user_externo__isnull=True)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129, user_externo__isnull=True)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130, user_externo__isnull=True)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131, user_externo__isnull=True)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132, user_externo__isnull=True)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133, user_externo__isnull=True)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134, user_externo__isnull=True)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135, user_externo__isnull=True)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136, user_externo__isnull=True)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137, user_externo__isnull=True)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138, user_externo__isnull=True)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139, user_externo__isnull=True)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140, user_externo__isnull=True)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141, user_externo__isnull=True)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142, user_externo__isnull=True)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143, user_externo__isnull=True)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144, user_externo__isnull=True)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145, user_externo__isnull=True)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146, user_externo__isnull=True)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147, user_externo__isnull=True)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148, user_externo__isnull=True)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149, user_externo__isnull=True)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150, user_externo__isnull=True)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151, user_externo__isnull=True)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152, user_externo__isnull=True)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153, user_externo__isnull=True)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154, user_externo__isnull=True)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155, user_externo__isnull=True)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156, user_externo__isnull=True)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157, user_externo__isnull=True)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158, user_externo__isnull=True)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159, user_externo__isnull=True)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160, user_externo__isnull=True)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161, user_externo__isnull=True)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162, user_externo__isnull=True)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163, user_externo__isnull=True)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164, user_externo__isnull=True)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165, user_externo__isnull=True)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166, user_externo__isnull=True)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167, user_externo__isnull=True)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168, user_externo__isnull=True)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169, user_externo__isnull=True)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170, user_externo__isnull=True)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171, user_externo__isnull=True)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172, user_externo__isnull=True)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173, user_externo__isnull=True)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174, user_externo__isnull=True)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175, user_externo__isnull=True)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176, user_externo__isnull=True)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177, user_externo__isnull=True)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178, user_externo__isnull=True)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179, user_externo__isnull=True)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180, user_externo__isnull=True)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181, user_externo__isnull=True)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182, user_externo__isnull=True)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183, user_externo__isnull=True)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184, user_externo__isnull=True)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185, user_externo__isnull=True)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186, user_externo__isnull=True)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187, user_externo__isnull=True)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188, user_externo__isnull=True)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189, user_externo__isnull=True)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190, user_externo__isnull=True)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191, user_externo__isnull=True)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192, user_externo__isnull=True)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193, user_externo__isnull=True)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194, user_externo__isnull=True)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195, user_externo__isnull=True)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196, user_externo__isnull=True)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197, user_externo__isnull=True)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198, user_externo__isnull=True)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199, user_externo__isnull=True)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200, user_externo__isnull=True)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201, user_externo__isnull=True)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202, user_externo__isnull=True)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203, user_externo__isnull=True)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204, user_externo__isnull=True)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205, user_externo__isnull=True)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206, user_externo__isnull=True)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207, user_externo__isnull=True)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208, user_externo__isnull=True)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209, user_externo__isnull=True)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210, user_externo__isnull=True)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211, user_externo__isnull=True)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212, user_externo__isnull=True)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213, user_externo__isnull=True)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214, user_externo__isnull=True)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215, user_externo__isnull=True)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216, user_externo__isnull=True)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217, user_externo__isnull=True)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218, user_externo__isnull=True)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219, user_externo__isnull=True)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220, user_externo__isnull=True)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221, user_externo__isnull=True)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222, user_externo__isnull=True)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223, user_externo__isnull=True)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224, user_externo__isnull=True)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225, user_externo__isnull=True)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226, user_externo__isnull=True)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227, user_externo__isnull=True)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228, user_externo__isnull=True)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229, user_externo__isnull=True)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230, user_externo__isnull=True)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231, user_externo__isnull=True)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232, user_externo__isnull=True)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233, user_externo__isnull=True)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234, user_externo__isnull=True)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235, user_externo__isnull=True)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236, user_externo__isnull=True)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237, user_externo__isnull=True)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238, user_externo__isnull=True)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239, user_externo__isnull=True)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240, user_externo__isnull=True)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241, user_externo__isnull=True)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242, user_externo__isnull=True)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243, user_externo__isnull=True)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244, user_externo__isnull=True)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245, user_externo__isnull=True)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246, user_externo__isnull=True)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247, user_externo__isnull=True)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248, user_externo__isnull=True)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249, user_externo__isnull=True)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250, user_externo__isnull=True)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251, user_externo__isnull=True)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252, user_externo__isnull=True)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253, user_externo__isnull=True)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254, user_externo__isnull=True)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255, user_externo__isnull=True)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256, user_externo__isnull=True)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257, user_externo__isnull=True)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258, user_externo__isnull=True)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259, user_externo__isnull=True)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260, user_externo__isnull=True)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261, user_externo__isnull=True)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262, user_externo__isnull=True)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263, user_externo__isnull=True)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264, user_externo__isnull=True)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265, user_externo__isnull=True)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266, user_externo__isnull=True)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267, user_externo__isnull=True)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268, user_externo__isnull=True)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269, user_externo__isnull=True)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270, user_externo__isnull=True)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271, user_externo__isnull=True)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272, user_externo__isnull=True)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273, user_externo__isnull=True)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274, user_externo__isnull=True)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275, user_externo__isnull=True)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276, user_externo__isnull=True)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277, user_externo__isnull=True)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278, user_externo__isnull=True)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279, user_externo__isnull=True)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280, user_externo__isnull=True)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281, user_externo__isnull=True)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282, user_externo__isnull=True)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283, user_externo__isnull=True)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284, user_externo__isnull=True)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285, user_externo__isnull=True)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286, user_externo__isnull=True)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287, user_externo__isnull=True)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288, user_externo__isnull=True)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289, user_externo__isnull=True)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290, user_externo__isnull=True)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291, user_externo__isnull=True)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292, user_externo__isnull=True)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293, user_externo__isnull=True)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294, user_externo__isnull=True)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295, user_externo__isnull=True)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296, user_externo__isnull=True)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297, user_externo__isnull=True)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298, user_externo__isnull=True)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299, user_externo__isnull=True)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300, user_externo__isnull=True)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301, user_externo__isnull=True)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302, user_externo__isnull=True)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303, user_externo__isnull=True)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304, user_externo__isnull=True)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305, user_externo__isnull=True)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306, user_externo__isnull=True)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307, user_externo__isnull=True)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308, user_externo__isnull=True)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309, user_externo__isnull=True)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310, user_externo__isnull=True)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311, user_externo__isnull=True)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312, user_externo__isnull=True)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313, user_externo__isnull=True)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314, user_externo__isnull=True)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315, user_externo__isnull=True)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316, user_externo__isnull=True)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317, user_externo__isnull=True)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318, user_externo__isnull=True)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319, user_externo__isnull=True)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320, user_externo__isnull=True)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321, user_externo__isnull=True)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322, user_externo__isnull=True)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323, user_externo__isnull=True)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324, user_externo__isnull=True)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325, user_externo__isnull=True)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326, user_externo__isnull=True)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327, user_externo__isnull=True)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328, user_externo__isnull=True)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329, user_externo__isnull=True)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330, user_externo__isnull=True)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331, user_externo__isnull=True)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332, user_externo__isnull=True)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333, user_externo__isnull=True)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334, user_externo__isnull=True)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335, user_externo__isnull=True)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336, user_externo__isnull=True)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337, user_externo__isnull=True)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338, user_externo__isnull=True)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339, user_externo__isnull=True)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340, user_externo__isnull=True)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341, user_externo__isnull=True)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342, user_externo__isnull=True)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343, user_externo__isnull=True)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344, user_externo__isnull=True)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345, user_externo__isnull=True)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346, user_externo__isnull=True)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347, user_externo__isnull=True)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348, user_externo__isnull=True)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349, user_externo__isnull=True)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350, user_externo__isnull=True)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351, user_externo__isnull=True)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352, user_externo__isnull=True)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353, user_externo__isnull=True)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354, user_externo__isnull=True)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355, user_externo__isnull=True)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356, user_externo__isnull=True)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357, user_externo__isnull=True)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358, user_externo__isnull=True)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359, user_externo__isnull=True)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360, user_externo__isnull=True)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361, user_externo__isnull=True)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362, user_externo__isnull=True)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363, user_externo__isnull=True)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364, user_externo__isnull=True)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365, user_externo__isnull=True)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366, user_externo__isnull=True)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367, user_externo__isnull=True)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368, user_externo__isnull=True)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369, user_externo__isnull=True)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370, user_externo__isnull=True)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371, user_externo__isnull=True)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372, user_externo__isnull=True)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373, user_externo__isnull=True)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374, user_externo__isnull=True)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375, user_externo__isnull=True)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376, user_externo__isnull=True)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377, user_externo__isnull=True)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378, user_externo__isnull=True)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379, user_externo__isnull=True)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380, user_externo__isnull=True)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381, user_externo__isnull=True)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382, user_externo__isnull=True)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383, user_externo__isnull=True)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384, user_externo__isnull=True)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385, user_externo__isnull=True)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386, user_externo__isnull=True)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387, user_externo__isnull=True)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388, user_externo__isnull=True)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389, user_externo__isnull=True)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390, user_externo__isnull=True)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391, user_externo__isnull=True)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392, user_externo__isnull=True)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393, user_externo__isnull=True)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394, user_externo__isnull=True)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395, user_externo__isnull=True)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396, user_externo__isnull=True)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397, user_externo__isnull=True)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398, user_externo__isnull=True)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399, user_externo__isnull=True)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400, user_externo__isnull=True)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401, user_externo__isnull=True)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402, user_externo__isnull=True)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403, user_externo__isnull=True)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404, user_externo__isnull=True)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405, user_externo__isnull=True)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406, user_externo__isnull=True)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407, user_externo__isnull=True)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408, user_externo__isnull=True)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409, user_externo__isnull=True)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410, user_externo__isnull=True)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411, user_externo__isnull=True)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412, user_externo__isnull=True)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413, user_externo__isnull=True)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414, user_externo__isnull=True)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415, user_externo__isnull=True)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416, user_externo__isnull=True)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417, user_externo__isnull=True)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418, user_externo__isnull=True)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419, user_externo__isnull=True)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420, user_externo__isnull=True)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421, user_externo__isnull=True)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422, user_externo__isnull=True)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423, user_externo__isnull=True)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424, user_externo__isnull=True)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425, user_externo__isnull=True)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426, user_externo__isnull=True)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427, user_externo__isnull=True)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428, user_externo__isnull=True)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429, user_externo__isnull=True)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430, user_externo__isnull=True)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431, user_externo__isnull=True)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432, user_externo__isnull=True)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433, user_externo__isnull=True)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434, user_externo__isnull=True)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435, user_externo__isnull=True)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436, user_externo__isnull=True)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437, user_externo__isnull=True)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438, user_externo__isnull=True)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439, user_externo__isnull=True)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440, user_externo__isnull=True)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441, user_externo__isnull=True)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442, user_externo__isnull=True)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443, user_externo__isnull=True)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444, user_externo__isnull=True)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445, user_externo__isnull=True)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446, user_externo__isnull=True)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447, user_externo__isnull=True)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448, user_externo__isnull=True)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449, user_externo__isnull=True)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450, user_externo__isnull=True)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451, user_externo__isnull=True)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452, user_externo__isnull=True)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453, user_externo__isnull=True)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454, user_externo__isnull=True)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455, user_externo__isnull=True)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456, user_externo__isnull=True)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457, user_externo__isnull=True)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458, user_externo__isnull=True)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459, user_externo__isnull=True)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460, user_externo__isnull=True)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461, user_externo__isnull=True)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462, user_externo__isnull=True)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463, user_externo__isnull=True)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464, user_externo__isnull=True)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465, user_externo__isnull=True)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466, user_externo__isnull=True)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467, user_externo__isnull=True)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468, user_externo__isnull=True)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469, user_externo__isnull=True)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470, user_externo__isnull=True)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471, user_externo__isnull=True)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472, user_externo__isnull=True)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473, user_externo__isnull=True)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474, user_externo__isnull=True)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475, user_externo__isnull=True)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476, user_externo__isnull=True)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477, user_externo__isnull=True)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478, user_externo__isnull=True)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479, user_externo__isnull=True)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480, user_externo__isnull=True)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481, user_externo__isnull=True)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482, user_externo__isnull=True)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483, user_externo__isnull=True)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484, user_externo__isnull=True)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485, user_externo__isnull=True)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486, user_externo__isnull=True)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487, user_externo__isnull=True)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488, user_externo__isnull=True)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489, user_externo__isnull=True)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490, user_externo__isnull=True)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491, user_externo__isnull=True)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492, user_externo__isnull=True)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493, user_externo__isnull=True)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494, user_externo__isnull=True)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495, user_externo__isnull=True)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496, user_externo__isnull=True)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497, user_externo__isnull=True)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498, user_externo__isnull=True)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499, user_externo__isnull=True)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500, user_externo__isnull=True)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501, user_externo__isnull=True)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502, user_externo__isnull=True)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503, user_externo__isnull=True)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504, user_externo__isnull=True)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505, user_externo__isnull=True)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506, user_externo__isnull=True)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507, user_externo__isnull=True)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508, user_externo__isnull=True)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509, user_externo__isnull=True)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510, user_externo__isnull=True)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511, user_externo__isnull=True)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512, user_externo__isnull=True)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513, user_externo__isnull=True)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514, user_externo__isnull=True)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515, user_externo__isnull=True)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516, user_externo__isnull=True)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517, user_externo__isnull=True)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518, user_externo__isnull=True)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519, user_externo__isnull=True)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520, user_externo__isnull=True)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521, user_externo__isnull=True)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522, user_externo__isnull=True)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523, user_externo__isnull=True)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524, user_externo__isnull=True)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525, user_externo__isnull=True)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526, user_externo__isnull=True)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527, user_externo__isnull=True)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528, user_externo__isnull=True)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529, user_externo__isnull=True)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530, user_externo__isnull=True)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531, user_externo__isnull=True)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532, user_externo__isnull=True)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533, user_externo__isnull=True)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534, user_externo__isnull=True)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535, user_externo__isnull=True)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536, user_externo__isnull=True)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537, user_externo__isnull=True)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538, user_externo__isnull=True)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539, user_externo__isnull=True)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540, user_externo__isnull=True)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541, user_externo__isnull=True)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542, user_externo__isnull=True)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543, user_externo__isnull=True)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544, user_externo__isnull=True)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545, user_externo__isnull=True)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546, user_externo__isnull=True)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547, user_externo__isnull=True)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548, user_externo__isnull=True)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549, user_externo__isnull=True)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550, user_externo__isnull=True)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551, user_externo__isnull=True)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552, user_externo__isnull=True)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553, user_externo__isnull=True)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554, user_externo__isnull=True)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555, user_externo__isnull=True)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556, user_externo__isnull=True)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557, user_externo__isnull=True)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558, user_externo__isnull=True)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559, user_externo__isnull=True)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560, user_externo__isnull=True)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561, user_externo__isnull=True)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562, user_externo__isnull=True)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563, user_externo__isnull=True)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564, user_externo__isnull=True)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565, user_externo__isnull=True)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566, user_externo__isnull=True)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567, user_externo__isnull=True)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568, user_externo__isnull=True)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569, user_externo__isnull=True)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570, user_externo__isnull=True)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571, user_externo__isnull=True)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572, user_externo__isnull=True)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573, user_externo__isnull=True)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574, user_externo__isnull=True)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575, user_externo__isnull=True)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576, user_externo__isnull=True)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577, user_externo__isnull=True)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578, user_externo__isnull=True)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579, user_externo__isnull=True)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580, user_externo__isnull=True)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581, user_externo__isnull=True)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582, user_externo__isnull=True)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583, user_externo__isnull=True)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584, user_externo__isnull=True)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585, user_externo__isnull=True)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586, user_externo__isnull=True)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587, user_externo__isnull=True)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588, user_externo__isnull=True)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589, user_externo__isnull=True)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590, user_externo__isnull=True)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591, user_externo__isnull=True)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592, user_externo__isnull=True)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593, user_externo__isnull=True)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594, user_externo__isnull=True)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595, user_externo__isnull=True)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596, user_externo__isnull=True)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597, user_externo__isnull=True)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598, user_externo__isnull=True)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599, user_externo__isnull=True)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600, user_externo__isnull=True)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601, user_externo__isnull=True)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602, user_externo__isnull=True)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603, user_externo__isnull=True)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604, user_externo__isnull=True)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605, user_externo__isnull=True)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606, user_externo__isnull=True)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607, user_externo__isnull=True)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608, user_externo__isnull=True)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609, user_externo__isnull=True)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610, user_externo__isnull=True)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611, user_externo__isnull=True)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612, user_externo__isnull=True)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613, user_externo__isnull=True)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614, user_externo__isnull=True)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615, user_externo__isnull=True)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616, user_externo__isnull=True)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617, user_externo__isnull=True)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618, user_externo__isnull=True)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619, user_externo__isnull=True)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620, user_externo__isnull=True)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621, user_externo__isnull=True)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622, user_externo__isnull=True)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623, user_externo__isnull=True)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624, user_externo__isnull=True)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625, user_externo__isnull=True)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626, user_externo__isnull=True)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627, user_externo__isnull=True)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628, user_externo__isnull=True)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629, user_externo__isnull=True)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630, user_externo__isnull=True)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631, user_externo__isnull=True)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632, user_externo__isnull=True)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633, user_externo__isnull=True)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634, user_externo__isnull=True)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635, user_externo__isnull=True)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636, user_externo__isnull=True)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637, user_externo__isnull=True)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638, user_externo__isnull=True)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639, user_externo__isnull=True)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640, user_externo__isnull=True)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641, user_externo__isnull=True)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642, user_externo__isnull=True)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643, user_externo__isnull=True)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644, user_externo__isnull=True)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645, user_externo__isnull=True)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646, user_externo__isnull=True)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647, user_externo__isnull=True)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648, user_externo__isnull=True)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649, user_externo__isnull=True)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650, user_externo__isnull=True)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651, user_externo__isnull=True)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652, user_externo__isnull=True)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653, user_externo__isnull=True)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654, user_externo__isnull=True)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655, user_externo__isnull=True)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656, user_externo__isnull=True)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657, user_externo__isnull=True)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658, user_externo__isnull=True)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659, user_externo__isnull=True)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660, user_externo__isnull=True)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661, user_externo__isnull=True)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662, user_externo__isnull=True)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663, user_externo__isnull=True)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664, user_externo__isnull=True)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665, user_externo__isnull=True)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666, user_externo__isnull=True)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667, user_externo__isnull=True)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668, user_externo__isnull=True)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669, user_externo__isnull=True)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670, user_externo__isnull=True)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671, user_externo__isnull=True)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672, user_externo__isnull=True)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673, user_externo__isnull=True)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674, user_externo__isnull=True)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675, user_externo__isnull=True)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676, user_externo__isnull=True)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677, user_externo__isnull=True)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678, user_externo__isnull=True)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679, user_externo__isnull=True)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680, user_externo__isnull=True)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681, user_externo__isnull=True)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682, user_externo__isnull=True)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683, user_externo__isnull=True)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684, user_externo__isnull=True)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685, user_externo__isnull=True)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686, user_externo__isnull=True)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687, user_externo__isnull=True)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688, user_externo__isnull=True)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689, user_externo__isnull=True)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690, user_externo__isnull=True)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691, user_externo__isnull=True)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692, user_externo__isnull=True)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693, user_externo__isnull=True)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694, user_externo__isnull=True)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695, user_externo__isnull=True)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696, user_externo__isnull=True)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697, user_externo__isnull=True)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698, user_externo__isnull=True)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699, user_externo__isnull=True)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700, user_externo__isnull=True)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701, user_externo__isnull=True)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702, user_externo__isnull=True)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703, user_externo__isnull=True)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704, user_externo__isnull=True)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705, user_externo__isnull=True)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706, user_externo__isnull=True)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707, user_externo__isnull=True)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708, user_externo__isnull=True)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709, user_externo__isnull=True)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710, user_externo__isnull=True)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711, user_externo__isnull=True)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712, user_externo__isnull=True)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713, user_externo__isnull=True)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714, user_externo__isnull=True)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715, user_externo__isnull=True)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716, user_externo__isnull=True)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717, user_externo__isnull=True)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718, user_externo__isnull=True)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719, user_externo__isnull=True)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720, user_externo__isnull=True)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721, user_externo__isnull=True)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722, user_externo__isnull=True)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723, user_externo__isnull=True)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724, user_externo__isnull=True)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725, user_externo__isnull=True)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726, user_externo__isnull=True)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727, user_externo__isnull=True)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728, user_externo__isnull=True)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729, user_externo__isnull=True)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730, user_externo__isnull=True)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731, user_externo__isnull=True)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732, user_externo__isnull=True)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733, user_externo__isnull=True)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734, user_externo__isnull=True)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735, user_externo__isnull=True)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736, user_externo__isnull=True)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737, user_externo__isnull=True)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738, user_externo__isnull=True)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739, user_externo__isnull=True)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740, user_externo__isnull=True)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741, user_externo__isnull=True)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742, user_externo__isnull=True)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743, user_externo__isnull=True)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744, user_externo__isnull=True)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745, user_externo__isnull=True)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746, user_externo__isnull=True)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747, user_externo__isnull=True)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748, user_externo__isnull=True)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749, user_externo__isnull=True)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750, user_externo__isnull=True)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751, user_externo__isnull=True)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752, user_externo__isnull=True)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753, user_externo__isnull=True)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754, user_externo__isnull=True)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755, user_externo__isnull=True)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756, user_externo__isnull=True)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757, user_externo__isnull=True)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758, user_externo__isnull=True)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759, user_externo__isnull=True)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760, user_externo__isnull=True)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761, user_externo__isnull=True)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762, user_externo__isnull=True)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763, user_externo__isnull=True)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764, user_externo__isnull=True)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765, user_externo__isnull=True)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766, user_externo__isnull=True)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767, user_externo__isnull=True)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768, user_externo__isnull=True)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769, user_externo__isnull=True)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770, user_externo__isnull=True)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771, user_externo__isnull=True)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772, user_externo__isnull=True)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773, user_externo__isnull=True)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774, user_externo__isnull=True)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775, user_externo__isnull=True)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776, user_externo__isnull=True)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777, user_externo__isnull=True)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778, user_externo__isnull=True)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779, user_externo__isnull=True)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780, user_externo__isnull=True)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781, user_externo__isnull=True)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782, user_externo__isnull=True)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783, user_externo__isnull=True)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784, user_externo__isnull=True)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785, user_externo__isnull=True)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786, user_externo__isnull=True)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787, user_externo__isnull=True)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788, user_externo__isnull=True)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789, user_externo__isnull=True)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790, user_externo__isnull=True)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791, user_externo__isnull=True)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792, user_externo__isnull=True)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793, user_externo__isnull=True)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794, user_externo__isnull=True)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795, user_externo__isnull=True)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796, user_externo__isnull=True)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797, user_externo__isnull=True)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798, user_externo__isnull=True)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799, user_externo__isnull=True)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800, user_externo__isnull=True)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801, user_externo__isnull=True)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802, user_externo__isnull=True)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803, user_externo__isnull=True)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804, user_externo__isnull=True)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805, user_externo__isnull=True)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806, user_externo__isnull=True)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807, user_externo__isnull=True)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808, user_externo__isnull=True)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809, user_externo__isnull=True)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810, user_externo__isnull=True)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811, user_externo__isnull=True)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812, user_externo__isnull=True)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813, user_externo__isnull=True)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814, user_externo__isnull=True)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815, user_externo__isnull=True)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816, user_externo__isnull=True)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817, user_externo__isnull=True)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818, user_externo__isnull=True)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819, user_externo__isnull=True)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820, user_externo__isnull=True)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821, user_externo__isnull=True)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822, user_externo__isnull=True)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823, user_externo__isnull=True)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824, user_externo__isnull=True)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825, user_externo__isnull=True)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826, user_externo__isnull=True)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827, user_externo__isnull=True)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828, user_externo__isnull=True)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829, user_externo__isnull=True)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830, user_externo__isnull=True)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831, user_externo__isnull=True)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832, user_externo__isnull=True)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833, user_externo__isnull=True)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834, user_externo__isnull=True)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835, user_externo__isnull=True)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836, user_externo__isnull=True)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837, user_externo__isnull=True)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838, user_externo__isnull=True)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839, user_externo__isnull=True)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840, user_externo__isnull=True)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841, user_externo__isnull=True)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842, user_externo__isnull=True)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843, user_externo__isnull=True)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844, user_externo__isnull=True)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845, user_externo__isnull=True)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846, user_externo__isnull=True)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847, user_externo__isnull=True)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848, user_externo__isnull=True)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849, user_externo__isnull=True)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850, user_externo__isnull=True)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851, user_externo__isnull=True)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852, user_externo__isnull=True)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853, user_externo__isnull=True)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854, user_externo__isnull=True)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855, user_externo__isnull=True)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856, user_externo__isnull=True)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857, user_externo__isnull=True)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858, user_externo__isnull=True)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859, user_externo__isnull=True)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860, user_externo__isnull=True)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861, user_externo__isnull=True)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862, user_externo__isnull=True)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863, user_externo__isnull=True)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864, user_externo__isnull=True)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865, user_externo__isnull=True)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866, user_externo__isnull=True)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867, user_externo__isnull=True)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868, user_externo__isnull=True)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869, user_externo__isnull=True)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870, user_externo__isnull=True)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871, user_externo__isnull=True)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872, user_externo__isnull=True)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873, user_externo__isnull=True)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874, user_externo__isnull=True)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875, user_externo__isnull=True)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876, user_externo__isnull=True)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877, user_externo__isnull=True)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878, user_externo__isnull=True)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879, user_externo__isnull=True)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880, user_externo__isnull=True)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881, user_externo__isnull=True)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882, user_externo__isnull=True)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883, user_externo__isnull=True)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884, user_externo__isnull=True)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885, user_externo__isnull=True)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886, user_externo__isnull=True)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887, user_externo__isnull=True)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888, user_externo__isnull=True)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889, user_externo__isnull=True)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890, user_externo__isnull=True)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891, user_externo__isnull=True)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892, user_externo__isnull=True)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893, user_externo__isnull=True)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894, user_externo__isnull=True)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895, user_externo__isnull=True)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896, user_externo__isnull=True)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897, user_externo__isnull=True)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898, user_externo__isnull=True)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899, user_externo__isnull=True)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900, user_externo__isnull=True)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901, user_externo__isnull=True)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902, user_externo__isnull=True)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903, user_externo__isnull=True)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904, user_externo__isnull=True)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905, user_externo__isnull=True)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906, user_externo__isnull=True)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907, user_externo__isnull=True)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908, user_externo__isnull=True)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909, user_externo__isnull=True)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910, user_externo__isnull=True)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911, user_externo__isnull=True)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912, user_externo__isnull=True)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913, user_externo__isnull=True)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914, user_externo__isnull=True)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915, user_externo__isnull=True)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916, user_externo__isnull=True)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917, user_externo__isnull=True)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918, user_externo__isnull=True)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919, user_externo__isnull=True)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920, user_externo__isnull=True)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921, user_externo__isnull=True)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922, user_externo__isnull=True)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923, user_externo__isnull=True)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924, user_externo__isnull=True)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925, user_externo__isnull=True)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926, user_externo__isnull=True)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927, user_externo__isnull=True)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928, user_externo__isnull=True)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929, user_externo__isnull=True)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930, user_externo__isnull=True)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931, user_externo__isnull=True)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932, user_externo__isnull=True)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933, user_externo__isnull=True)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934, user_externo__isnull=True)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935, user_externo__isnull=True)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936, user_externo__isnull=True)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937, user_externo__isnull=True)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938, user_externo__isnull=True)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939, user_externo__isnull=True)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940, user_externo__isnull=True)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941, user_externo__isnull=True)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942, user_externo__isnull=True)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943, user_externo__isnull=True)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944, user_externo__isnull=True)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945, user_externo__isnull=True)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946, user_externo__isnull=True)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947, user_externo__isnull=True)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948, user_externo__isnull=True)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949, user_externo__isnull=True)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950, user_externo__isnull=True)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951, user_externo__isnull=True)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952, user_externo__isnull=True)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953, user_externo__isnull=True)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954, user_externo__isnull=True)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955, user_externo__isnull=True)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956, user_externo__isnull=True)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957, user_externo__isnull=True)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958, user_externo__isnull=True)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959, user_externo__isnull=True)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960, user_externo__isnull=True)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961, user_externo__isnull=True)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962, user_externo__isnull=True)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963, user_externo__isnull=True)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964, user_externo__isnull=True)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965, user_externo__isnull=True)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966, user_externo__isnull=True)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967, user_externo__isnull=True)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968, user_externo__isnull=True)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969, user_externo__isnull=True)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970, user_externo__isnull=True)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971, user_externo__isnull=True)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972, user_externo__isnull=True)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973, user_externo__isnull=True)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974, user_externo__isnull=True)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975, user_externo__isnull=True)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976, user_externo__isnull=True)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977, user_externo__isnull=True)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978, user_externo__isnull=True)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979, user_externo__isnull=True)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980, user_externo__isnull=True)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981, user_externo__isnull=True)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982, user_externo__isnull=True)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983, user_externo__isnull=True)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984, user_externo__isnull=True)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985, user_externo__isnull=True)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986, user_externo__isnull=True)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987, user_externo__isnull=True)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988, user_externo__isnull=True)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989, user_externo__isnull=True)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990, user_externo__isnull=True)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991, user_externo__isnull=True)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992, user_externo__isnull=True)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993, user_externo__isnull=True)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994, user_externo__isnull=True)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995, user_externo__isnull=True)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996, user_externo__isnull=True)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997, user_externo__isnull=True)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998, user_externo__isnull=True)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999, user_externo__isnull=True)

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    hoje = timezone.now().date()

    context = {
        "hoje": hoje,
        "vinculados": vinculados,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,

        "pedidos": pedidos,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/index_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculados(request):
    nao_vinculados = 1
    pedidos = SOISCartoesMagneticos.objects.filter(user_interno__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1, user_interno__isnull=True)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2, user_interno__isnull=True)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3, user_interno__isnull=True)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4, user_interno__isnull=True)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5, user_interno__isnull=True)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6, user_interno__isnull=True)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7, user_interno__isnull=True)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8, user_interno__isnull=True)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9, user_interno__isnull=True)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10, user_interno__isnull=True)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11, user_interno__isnull=True)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12, user_interno__isnull=True)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13, user_interno__isnull=True)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14, user_interno__isnull=True)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15, user_interno__isnull=True)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16, user_interno__isnull=True)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17, user_interno__isnull=True)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18, user_interno__isnull=True)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19, user_interno__isnull=True)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20, user_interno__isnull=True)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21, user_interno__isnull=True)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22, user_interno__isnull=True)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23, user_interno__isnull=True)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24, user_interno__isnull=True)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25, user_interno__isnull=True)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26, user_interno__isnull=True)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27, user_interno__isnull=True)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28, user_interno__isnull=True)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29, user_interno__isnull=True)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30, user_interno__isnull=True)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31, user_interno__isnull=True)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32, user_interno__isnull=True)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33, user_interno__isnull=True)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34, user_interno__isnull=True)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35, user_interno__isnull=True)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36, user_interno__isnull=True)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37, user_interno__isnull=True)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38, user_interno__isnull=True)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39, user_interno__isnull=True)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40, user_interno__isnull=True)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41, user_interno__isnull=True)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42, user_interno__isnull=True)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43, user_interno__isnull=True)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44, user_interno__isnull=True)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45, user_interno__isnull=True)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46, user_interno__isnull=True)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47, user_interno__isnull=True)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48, user_interno__isnull=True)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49, user_interno__isnull=True)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50, user_interno__isnull=True)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51, user_interno__isnull=True)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52, user_interno__isnull=True)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53, user_interno__isnull=True)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54, user_interno__isnull=True)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55, user_interno__isnull=True)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56, user_interno__isnull=True)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57, user_interno__isnull=True)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58, user_interno__isnull=True)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59, user_interno__isnull=True)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60, user_interno__isnull=True)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61, user_interno__isnull=True)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62, user_interno__isnull=True)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63, user_interno__isnull=True)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64, user_interno__isnull=True)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65, user_interno__isnull=True)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66, user_interno__isnull=True)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67, user_interno__isnull=True)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68, user_interno__isnull=True)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69, user_interno__isnull=True)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70, user_interno__isnull=True)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71, user_interno__isnull=True)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72, user_interno__isnull=True)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73, user_interno__isnull=True)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74, user_interno__isnull=True)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75, user_interno__isnull=True)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76, user_interno__isnull=True)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77, user_interno__isnull=True)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78, user_interno__isnull=True)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79, user_interno__isnull=True)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80, user_interno__isnull=True)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81, user_interno__isnull=True)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82, user_interno__isnull=True)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83, user_interno__isnull=True)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84, user_interno__isnull=True)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85, user_interno__isnull=True)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86, user_interno__isnull=True)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87, user_interno__isnull=True)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88, user_interno__isnull=True)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89, user_interno__isnull=True)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90, user_interno__isnull=True)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91, user_interno__isnull=True)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92, user_interno__isnull=True)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93, user_interno__isnull=True)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94, user_interno__isnull=True)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95, user_interno__isnull=True)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96, user_interno__isnull=True)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97, user_interno__isnull=True)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98, user_interno__isnull=True)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99, user_interno__isnull=True)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100, user_interno__isnull=True)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101, user_interno__isnull=True)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102, user_interno__isnull=True)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103, user_interno__isnull=True)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104, user_interno__isnull=True)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105, user_interno__isnull=True)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106, user_interno__isnull=True)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107, user_interno__isnull=True)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108, user_interno__isnull=True)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109, user_interno__isnull=True)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110, user_interno__isnull=True)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111, user_interno__isnull=True)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112, user_interno__isnull=True)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113, user_interno__isnull=True)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114, user_interno__isnull=True)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115, user_interno__isnull=True)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116, user_interno__isnull=True)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117, user_interno__isnull=True)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118, user_interno__isnull=True)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119, user_interno__isnull=True)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120, user_interno__isnull=True)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121, user_interno__isnull=True)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122, user_interno__isnull=True)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123, user_interno__isnull=True)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124, user_interno__isnull=True)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125, user_interno__isnull=True)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126, user_interno__isnull=True)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127, user_interno__isnull=True)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128, user_interno__isnull=True)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129, user_interno__isnull=True)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130, user_interno__isnull=True)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131, user_interno__isnull=True)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132, user_interno__isnull=True)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133, user_interno__isnull=True)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134, user_interno__isnull=True)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135, user_interno__isnull=True)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136, user_interno__isnull=True)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137, user_interno__isnull=True)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138, user_interno__isnull=True)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139, user_interno__isnull=True)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140, user_interno__isnull=True)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141, user_interno__isnull=True)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142, user_interno__isnull=True)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143, user_interno__isnull=True)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144, user_interno__isnull=True)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145, user_interno__isnull=True)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146, user_interno__isnull=True)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147, user_interno__isnull=True)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148, user_interno__isnull=True)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149, user_interno__isnull=True)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150, user_interno__isnull=True)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151, user_interno__isnull=True)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152, user_interno__isnull=True)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153, user_interno__isnull=True)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154, user_interno__isnull=True)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155, user_interno__isnull=True)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156, user_interno__isnull=True)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157, user_interno__isnull=True)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158, user_interno__isnull=True)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159, user_interno__isnull=True)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160, user_interno__isnull=True)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161, user_interno__isnull=True)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162, user_interno__isnull=True)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163, user_interno__isnull=True)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164, user_interno__isnull=True)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165, user_interno__isnull=True)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166, user_interno__isnull=True)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167, user_interno__isnull=True)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168, user_interno__isnull=True)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169, user_interno__isnull=True)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170, user_interno__isnull=True)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171, user_interno__isnull=True)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172, user_interno__isnull=True)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173, user_interno__isnull=True)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174, user_interno__isnull=True)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175, user_interno__isnull=True)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176, user_interno__isnull=True)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177, user_interno__isnull=True)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178, user_interno__isnull=True)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179, user_interno__isnull=True)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180, user_interno__isnull=True)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181, user_interno__isnull=True)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182, user_interno__isnull=True)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183, user_interno__isnull=True)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184, user_interno__isnull=True)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185, user_interno__isnull=True)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186, user_interno__isnull=True)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187, user_interno__isnull=True)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188, user_interno__isnull=True)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189, user_interno__isnull=True)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190, user_interno__isnull=True)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191, user_interno__isnull=True)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192, user_interno__isnull=True)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193, user_interno__isnull=True)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194, user_interno__isnull=True)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195, user_interno__isnull=True)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196, user_interno__isnull=True)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197, user_interno__isnull=True)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198, user_interno__isnull=True)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199, user_interno__isnull=True)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200, user_interno__isnull=True)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201, user_interno__isnull=True)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202, user_interno__isnull=True)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203, user_interno__isnull=True)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204, user_interno__isnull=True)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205, user_interno__isnull=True)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206, user_interno__isnull=True)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207, user_interno__isnull=True)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208, user_interno__isnull=True)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209, user_interno__isnull=True)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210, user_interno__isnull=True)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211, user_interno__isnull=True)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212, user_interno__isnull=True)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213, user_interno__isnull=True)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214, user_interno__isnull=True)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215, user_interno__isnull=True)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216, user_interno__isnull=True)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217, user_interno__isnull=True)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218, user_interno__isnull=True)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219, user_interno__isnull=True)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220, user_interno__isnull=True)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221, user_interno__isnull=True)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222, user_interno__isnull=True)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223, user_interno__isnull=True)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224, user_interno__isnull=True)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225, user_interno__isnull=True)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226, user_interno__isnull=True)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227, user_interno__isnull=True)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228, user_interno__isnull=True)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229, user_interno__isnull=True)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230, user_interno__isnull=True)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231, user_interno__isnull=True)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232, user_interno__isnull=True)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233, user_interno__isnull=True)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234, user_interno__isnull=True)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235, user_interno__isnull=True)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236, user_interno__isnull=True)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237, user_interno__isnull=True)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238, user_interno__isnull=True)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239, user_interno__isnull=True)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240, user_interno__isnull=True)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241, user_interno__isnull=True)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242, user_interno__isnull=True)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243, user_interno__isnull=True)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244, user_interno__isnull=True)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245, user_interno__isnull=True)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246, user_interno__isnull=True)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247, user_interno__isnull=True)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248, user_interno__isnull=True)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249, user_interno__isnull=True)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250, user_interno__isnull=True)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251, user_interno__isnull=True)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252, user_interno__isnull=True)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253, user_interno__isnull=True)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254, user_interno__isnull=True)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255, user_interno__isnull=True)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256, user_interno__isnull=True)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257, user_interno__isnull=True)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258, user_interno__isnull=True)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259, user_interno__isnull=True)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260, user_interno__isnull=True)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261, user_interno__isnull=True)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262, user_interno__isnull=True)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263, user_interno__isnull=True)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264, user_interno__isnull=True)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265, user_interno__isnull=True)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266, user_interno__isnull=True)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267, user_interno__isnull=True)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268, user_interno__isnull=True)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269, user_interno__isnull=True)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270, user_interno__isnull=True)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271, user_interno__isnull=True)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272, user_interno__isnull=True)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273, user_interno__isnull=True)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274, user_interno__isnull=True)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275, user_interno__isnull=True)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276, user_interno__isnull=True)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277, user_interno__isnull=True)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278, user_interno__isnull=True)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279, user_interno__isnull=True)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280, user_interno__isnull=True)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281, user_interno__isnull=True)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282, user_interno__isnull=True)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283, user_interno__isnull=True)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284, user_interno__isnull=True)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285, user_interno__isnull=True)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286, user_interno__isnull=True)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287, user_interno__isnull=True)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288, user_interno__isnull=True)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289, user_interno__isnull=True)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290, user_interno__isnull=True)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291, user_interno__isnull=True)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292, user_interno__isnull=True)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293, user_interno__isnull=True)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294, user_interno__isnull=True)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295, user_interno__isnull=True)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296, user_interno__isnull=True)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297, user_interno__isnull=True)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298, user_interno__isnull=True)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299, user_interno__isnull=True)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300, user_interno__isnull=True)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301, user_interno__isnull=True)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302, user_interno__isnull=True)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303, user_interno__isnull=True)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304, user_interno__isnull=True)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305, user_interno__isnull=True)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306, user_interno__isnull=True)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307, user_interno__isnull=True)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308, user_interno__isnull=True)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309, user_interno__isnull=True)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310, user_interno__isnull=True)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311, user_interno__isnull=True)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312, user_interno__isnull=True)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313, user_interno__isnull=True)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314, user_interno__isnull=True)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315, user_interno__isnull=True)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316, user_interno__isnull=True)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317, user_interno__isnull=True)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318, user_interno__isnull=True)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319, user_interno__isnull=True)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320, user_interno__isnull=True)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321, user_interno__isnull=True)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322, user_interno__isnull=True)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323, user_interno__isnull=True)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324, user_interno__isnull=True)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325, user_interno__isnull=True)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326, user_interno__isnull=True)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327, user_interno__isnull=True)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328, user_interno__isnull=True)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329, user_interno__isnull=True)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330, user_interno__isnull=True)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331, user_interno__isnull=True)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332, user_interno__isnull=True)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333, user_interno__isnull=True)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334, user_interno__isnull=True)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335, user_interno__isnull=True)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336, user_interno__isnull=True)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337, user_interno__isnull=True)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338, user_interno__isnull=True)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339, user_interno__isnull=True)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340, user_interno__isnull=True)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341, user_interno__isnull=True)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342, user_interno__isnull=True)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343, user_interno__isnull=True)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344, user_interno__isnull=True)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345, user_interno__isnull=True)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346, user_interno__isnull=True)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347, user_interno__isnull=True)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348, user_interno__isnull=True)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349, user_interno__isnull=True)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350, user_interno__isnull=True)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351, user_interno__isnull=True)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352, user_interno__isnull=True)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353, user_interno__isnull=True)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354, user_interno__isnull=True)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355, user_interno__isnull=True)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356, user_interno__isnull=True)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357, user_interno__isnull=True)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358, user_interno__isnull=True)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359, user_interno__isnull=True)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360, user_interno__isnull=True)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361, user_interno__isnull=True)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362, user_interno__isnull=True)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363, user_interno__isnull=True)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364, user_interno__isnull=True)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365, user_interno__isnull=True)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366, user_interno__isnull=True)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367, user_interno__isnull=True)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368, user_interno__isnull=True)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369, user_interno__isnull=True)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370, user_interno__isnull=True)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371, user_interno__isnull=True)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372, user_interno__isnull=True)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373, user_interno__isnull=True)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374, user_interno__isnull=True)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375, user_interno__isnull=True)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376, user_interno__isnull=True)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377, user_interno__isnull=True)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378, user_interno__isnull=True)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379, user_interno__isnull=True)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380, user_interno__isnull=True)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381, user_interno__isnull=True)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382, user_interno__isnull=True)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383, user_interno__isnull=True)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384, user_interno__isnull=True)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385, user_interno__isnull=True)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386, user_interno__isnull=True)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387, user_interno__isnull=True)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388, user_interno__isnull=True)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389, user_interno__isnull=True)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390, user_interno__isnull=True)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391, user_interno__isnull=True)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392, user_interno__isnull=True)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393, user_interno__isnull=True)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394, user_interno__isnull=True)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395, user_interno__isnull=True)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396, user_interno__isnull=True)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397, user_interno__isnull=True)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398, user_interno__isnull=True)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399, user_interno__isnull=True)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400, user_interno__isnull=True)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401, user_interno__isnull=True)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402, user_interno__isnull=True)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403, user_interno__isnull=True)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404, user_interno__isnull=True)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405, user_interno__isnull=True)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406, user_interno__isnull=True)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407, user_interno__isnull=True)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408, user_interno__isnull=True)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409, user_interno__isnull=True)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410, user_interno__isnull=True)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411, user_interno__isnull=True)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412, user_interno__isnull=True)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413, user_interno__isnull=True)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414, user_interno__isnull=True)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415, user_interno__isnull=True)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416, user_interno__isnull=True)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417, user_interno__isnull=True)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418, user_interno__isnull=True)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419, user_interno__isnull=True)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420, user_interno__isnull=True)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421, user_interno__isnull=True)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422, user_interno__isnull=True)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423, user_interno__isnull=True)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424, user_interno__isnull=True)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425, user_interno__isnull=True)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426, user_interno__isnull=True)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427, user_interno__isnull=True)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428, user_interno__isnull=True)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429, user_interno__isnull=True)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430, user_interno__isnull=True)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431, user_interno__isnull=True)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432, user_interno__isnull=True)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433, user_interno__isnull=True)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434, user_interno__isnull=True)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435, user_interno__isnull=True)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436, user_interno__isnull=True)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437, user_interno__isnull=True)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438, user_interno__isnull=True)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439, user_interno__isnull=True)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440, user_interno__isnull=True)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441, user_interno__isnull=True)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442, user_interno__isnull=True)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443, user_interno__isnull=True)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444, user_interno__isnull=True)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445, user_interno__isnull=True)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446, user_interno__isnull=True)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447, user_interno__isnull=True)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448, user_interno__isnull=True)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449, user_interno__isnull=True)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450, user_interno__isnull=True)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451, user_interno__isnull=True)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452, user_interno__isnull=True)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453, user_interno__isnull=True)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454, user_interno__isnull=True)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455, user_interno__isnull=True)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456, user_interno__isnull=True)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457, user_interno__isnull=True)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458, user_interno__isnull=True)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459, user_interno__isnull=True)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460, user_interno__isnull=True)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461, user_interno__isnull=True)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462, user_interno__isnull=True)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463, user_interno__isnull=True)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464, user_interno__isnull=True)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465, user_interno__isnull=True)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466, user_interno__isnull=True)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467, user_interno__isnull=True)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468, user_interno__isnull=True)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469, user_interno__isnull=True)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470, user_interno__isnull=True)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471, user_interno__isnull=True)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472, user_interno__isnull=True)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473, user_interno__isnull=True)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474, user_interno__isnull=True)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475, user_interno__isnull=True)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476, user_interno__isnull=True)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477, user_interno__isnull=True)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478, user_interno__isnull=True)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479, user_interno__isnull=True)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480, user_interno__isnull=True)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481, user_interno__isnull=True)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482, user_interno__isnull=True)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483, user_interno__isnull=True)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484, user_interno__isnull=True)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485, user_interno__isnull=True)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486, user_interno__isnull=True)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487, user_interno__isnull=True)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488, user_interno__isnull=True)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489, user_interno__isnull=True)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490, user_interno__isnull=True)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491, user_interno__isnull=True)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492, user_interno__isnull=True)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493, user_interno__isnull=True)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494, user_interno__isnull=True)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495, user_interno__isnull=True)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496, user_interno__isnull=True)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497, user_interno__isnull=True)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498, user_interno__isnull=True)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499, user_interno__isnull=True)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500, user_interno__isnull=True)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501, user_interno__isnull=True)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502, user_interno__isnull=True)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503, user_interno__isnull=True)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504, user_interno__isnull=True)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505, user_interno__isnull=True)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506, user_interno__isnull=True)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507, user_interno__isnull=True)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508, user_interno__isnull=True)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509, user_interno__isnull=True)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510, user_interno__isnull=True)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511, user_interno__isnull=True)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512, user_interno__isnull=True)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513, user_interno__isnull=True)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514, user_interno__isnull=True)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515, user_interno__isnull=True)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516, user_interno__isnull=True)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517, user_interno__isnull=True)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518, user_interno__isnull=True)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519, user_interno__isnull=True)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520, user_interno__isnull=True)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521, user_interno__isnull=True)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522, user_interno__isnull=True)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523, user_interno__isnull=True)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524, user_interno__isnull=True)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525, user_interno__isnull=True)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526, user_interno__isnull=True)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527, user_interno__isnull=True)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528, user_interno__isnull=True)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529, user_interno__isnull=True)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530, user_interno__isnull=True)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531, user_interno__isnull=True)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532, user_interno__isnull=True)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533, user_interno__isnull=True)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534, user_interno__isnull=True)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535, user_interno__isnull=True)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536, user_interno__isnull=True)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537, user_interno__isnull=True)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538, user_interno__isnull=True)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539, user_interno__isnull=True)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540, user_interno__isnull=True)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541, user_interno__isnull=True)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542, user_interno__isnull=True)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543, user_interno__isnull=True)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544, user_interno__isnull=True)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545, user_interno__isnull=True)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546, user_interno__isnull=True)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547, user_interno__isnull=True)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548, user_interno__isnull=True)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549, user_interno__isnull=True)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550, user_interno__isnull=True)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551, user_interno__isnull=True)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552, user_interno__isnull=True)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553, user_interno__isnull=True)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554, user_interno__isnull=True)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555, user_interno__isnull=True)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556, user_interno__isnull=True)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557, user_interno__isnull=True)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558, user_interno__isnull=True)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559, user_interno__isnull=True)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560, user_interno__isnull=True)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561, user_interno__isnull=True)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562, user_interno__isnull=True)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563, user_interno__isnull=True)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564, user_interno__isnull=True)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565, user_interno__isnull=True)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566, user_interno__isnull=True)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567, user_interno__isnull=True)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568, user_interno__isnull=True)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569, user_interno__isnull=True)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570, user_interno__isnull=True)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571, user_interno__isnull=True)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572, user_interno__isnull=True)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573, user_interno__isnull=True)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574, user_interno__isnull=True)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575, user_interno__isnull=True)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576, user_interno__isnull=True)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577, user_interno__isnull=True)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578, user_interno__isnull=True)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579, user_interno__isnull=True)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580, user_interno__isnull=True)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581, user_interno__isnull=True)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582, user_interno__isnull=True)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583, user_interno__isnull=True)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584, user_interno__isnull=True)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585, user_interno__isnull=True)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586, user_interno__isnull=True)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587, user_interno__isnull=True)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588, user_interno__isnull=True)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589, user_interno__isnull=True)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590, user_interno__isnull=True)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591, user_interno__isnull=True)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592, user_interno__isnull=True)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593, user_interno__isnull=True)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594, user_interno__isnull=True)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595, user_interno__isnull=True)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596, user_interno__isnull=True)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597, user_interno__isnull=True)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598, user_interno__isnull=True)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599, user_interno__isnull=True)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600, user_interno__isnull=True)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601, user_interno__isnull=True)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602, user_interno__isnull=True)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603, user_interno__isnull=True)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604, user_interno__isnull=True)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605, user_interno__isnull=True)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606, user_interno__isnull=True)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607, user_interno__isnull=True)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608, user_interno__isnull=True)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609, user_interno__isnull=True)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610, user_interno__isnull=True)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611, user_interno__isnull=True)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612, user_interno__isnull=True)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613, user_interno__isnull=True)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614, user_interno__isnull=True)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615, user_interno__isnull=True)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616, user_interno__isnull=True)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617, user_interno__isnull=True)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618, user_interno__isnull=True)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619, user_interno__isnull=True)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620, user_interno__isnull=True)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621, user_interno__isnull=True)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622, user_interno__isnull=True)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623, user_interno__isnull=True)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624, user_interno__isnull=True)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625, user_interno__isnull=True)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626, user_interno__isnull=True)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627, user_interno__isnull=True)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628, user_interno__isnull=True)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629, user_interno__isnull=True)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630, user_interno__isnull=True)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631, user_interno__isnull=True)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632, user_interno__isnull=True)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633, user_interno__isnull=True)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634, user_interno__isnull=True)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635, user_interno__isnull=True)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636, user_interno__isnull=True)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637, user_interno__isnull=True)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638, user_interno__isnull=True)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639, user_interno__isnull=True)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640, user_interno__isnull=True)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641, user_interno__isnull=True)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642, user_interno__isnull=True)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643, user_interno__isnull=True)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644, user_interno__isnull=True)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645, user_interno__isnull=True)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646, user_interno__isnull=True)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647, user_interno__isnull=True)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648, user_interno__isnull=True)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649, user_interno__isnull=True)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650, user_interno__isnull=True)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651, user_interno__isnull=True)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652, user_interno__isnull=True)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653, user_interno__isnull=True)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654, user_interno__isnull=True)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655, user_interno__isnull=True)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656, user_interno__isnull=True)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657, user_interno__isnull=True)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658, user_interno__isnull=True)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659, user_interno__isnull=True)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660, user_interno__isnull=True)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661, user_interno__isnull=True)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662, user_interno__isnull=True)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663, user_interno__isnull=True)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664, user_interno__isnull=True)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665, user_interno__isnull=True)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666, user_interno__isnull=True)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667, user_interno__isnull=True)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668, user_interno__isnull=True)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669, user_interno__isnull=True)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670, user_interno__isnull=True)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671, user_interno__isnull=True)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672, user_interno__isnull=True)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673, user_interno__isnull=True)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674, user_interno__isnull=True)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675, user_interno__isnull=True)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676, user_interno__isnull=True)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677, user_interno__isnull=True)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678, user_interno__isnull=True)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679, user_interno__isnull=True)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680, user_interno__isnull=True)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681, user_interno__isnull=True)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682, user_interno__isnull=True)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683, user_interno__isnull=True)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684, user_interno__isnull=True)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685, user_interno__isnull=True)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686, user_interno__isnull=True)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687, user_interno__isnull=True)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688, user_interno__isnull=True)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689, user_interno__isnull=True)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690, user_interno__isnull=True)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691, user_interno__isnull=True)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692, user_interno__isnull=True)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693, user_interno__isnull=True)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694, user_interno__isnull=True)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695, user_interno__isnull=True)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696, user_interno__isnull=True)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697, user_interno__isnull=True)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698, user_interno__isnull=True)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699, user_interno__isnull=True)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700, user_interno__isnull=True)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701, user_interno__isnull=True)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702, user_interno__isnull=True)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703, user_interno__isnull=True)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704, user_interno__isnull=True)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705, user_interno__isnull=True)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706, user_interno__isnull=True)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707, user_interno__isnull=True)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708, user_interno__isnull=True)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709, user_interno__isnull=True)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710, user_interno__isnull=True)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711, user_interno__isnull=True)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712, user_interno__isnull=True)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713, user_interno__isnull=True)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714, user_interno__isnull=True)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715, user_interno__isnull=True)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716, user_interno__isnull=True)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717, user_interno__isnull=True)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718, user_interno__isnull=True)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719, user_interno__isnull=True)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720, user_interno__isnull=True)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721, user_interno__isnull=True)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722, user_interno__isnull=True)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723, user_interno__isnull=True)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724, user_interno__isnull=True)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725, user_interno__isnull=True)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726, user_interno__isnull=True)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727, user_interno__isnull=True)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728, user_interno__isnull=True)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729, user_interno__isnull=True)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730, user_interno__isnull=True)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731, user_interno__isnull=True)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732, user_interno__isnull=True)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733, user_interno__isnull=True)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734, user_interno__isnull=True)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735, user_interno__isnull=True)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736, user_interno__isnull=True)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737, user_interno__isnull=True)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738, user_interno__isnull=True)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739, user_interno__isnull=True)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740, user_interno__isnull=True)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741, user_interno__isnull=True)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742, user_interno__isnull=True)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743, user_interno__isnull=True)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744, user_interno__isnull=True)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745, user_interno__isnull=True)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746, user_interno__isnull=True)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747, user_interno__isnull=True)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748, user_interno__isnull=True)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749, user_interno__isnull=True)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750, user_interno__isnull=True)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751, user_interno__isnull=True)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752, user_interno__isnull=True)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753, user_interno__isnull=True)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754, user_interno__isnull=True)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755, user_interno__isnull=True)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756, user_interno__isnull=True)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757, user_interno__isnull=True)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758, user_interno__isnull=True)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759, user_interno__isnull=True)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760, user_interno__isnull=True)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761, user_interno__isnull=True)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762, user_interno__isnull=True)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763, user_interno__isnull=True)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764, user_interno__isnull=True)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765, user_interno__isnull=True)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766, user_interno__isnull=True)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767, user_interno__isnull=True)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768, user_interno__isnull=True)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769, user_interno__isnull=True)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770, user_interno__isnull=True)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771, user_interno__isnull=True)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772, user_interno__isnull=True)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773, user_interno__isnull=True)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774, user_interno__isnull=True)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775, user_interno__isnull=True)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776, user_interno__isnull=True)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777, user_interno__isnull=True)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778, user_interno__isnull=True)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779, user_interno__isnull=True)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780, user_interno__isnull=True)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781, user_interno__isnull=True)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782, user_interno__isnull=True)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783, user_interno__isnull=True)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784, user_interno__isnull=True)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785, user_interno__isnull=True)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786, user_interno__isnull=True)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787, user_interno__isnull=True)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788, user_interno__isnull=True)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789, user_interno__isnull=True)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790, user_interno__isnull=True)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791, user_interno__isnull=True)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792, user_interno__isnull=True)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793, user_interno__isnull=True)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794, user_interno__isnull=True)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795, user_interno__isnull=True)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796, user_interno__isnull=True)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797, user_interno__isnull=True)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798, user_interno__isnull=True)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799, user_interno__isnull=True)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800, user_interno__isnull=True)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801, user_interno__isnull=True)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802, user_interno__isnull=True)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803, user_interno__isnull=True)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804, user_interno__isnull=True)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805, user_interno__isnull=True)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806, user_interno__isnull=True)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807, user_interno__isnull=True)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808, user_interno__isnull=True)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809, user_interno__isnull=True)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810, user_interno__isnull=True)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811, user_interno__isnull=True)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812, user_interno__isnull=True)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813, user_interno__isnull=True)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814, user_interno__isnull=True)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815, user_interno__isnull=True)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816, user_interno__isnull=True)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817, user_interno__isnull=True)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818, user_interno__isnull=True)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819, user_interno__isnull=True)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820, user_interno__isnull=True)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821, user_interno__isnull=True)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822, user_interno__isnull=True)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823, user_interno__isnull=True)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824, user_interno__isnull=True)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825, user_interno__isnull=True)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826, user_interno__isnull=True)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827, user_interno__isnull=True)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828, user_interno__isnull=True)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829, user_interno__isnull=True)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830, user_interno__isnull=True)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831, user_interno__isnull=True)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832, user_interno__isnull=True)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833, user_interno__isnull=True)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834, user_interno__isnull=True)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835, user_interno__isnull=True)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836, user_interno__isnull=True)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837, user_interno__isnull=True)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838, user_interno__isnull=True)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839, user_interno__isnull=True)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840, user_interno__isnull=True)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841, user_interno__isnull=True)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842, user_interno__isnull=True)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843, user_interno__isnull=True)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844, user_interno__isnull=True)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845, user_interno__isnull=True)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846, user_interno__isnull=True)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847, user_interno__isnull=True)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848, user_interno__isnull=True)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849, user_interno__isnull=True)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850, user_interno__isnull=True)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851, user_interno__isnull=True)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852, user_interno__isnull=True)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853, user_interno__isnull=True)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854, user_interno__isnull=True)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855, user_interno__isnull=True)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856, user_interno__isnull=True)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857, user_interno__isnull=True)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858, user_interno__isnull=True)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859, user_interno__isnull=True)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860, user_interno__isnull=True)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861, user_interno__isnull=True)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862, user_interno__isnull=True)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863, user_interno__isnull=True)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864, user_interno__isnull=True)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865, user_interno__isnull=True)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866, user_interno__isnull=True)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867, user_interno__isnull=True)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868, user_interno__isnull=True)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869, user_interno__isnull=True)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870, user_interno__isnull=True)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871, user_interno__isnull=True)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872, user_interno__isnull=True)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873, user_interno__isnull=True)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874, user_interno__isnull=True)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875, user_interno__isnull=True)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876, user_interno__isnull=True)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877, user_interno__isnull=True)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878, user_interno__isnull=True)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879, user_interno__isnull=True)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880, user_interno__isnull=True)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881, user_interno__isnull=True)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882, user_interno__isnull=True)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883, user_interno__isnull=True)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884, user_interno__isnull=True)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885, user_interno__isnull=True)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886, user_interno__isnull=True)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887, user_interno__isnull=True)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888, user_interno__isnull=True)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889, user_interno__isnull=True)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890, user_interno__isnull=True)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891, user_interno__isnull=True)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892, user_interno__isnull=True)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893, user_interno__isnull=True)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894, user_interno__isnull=True)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895, user_interno__isnull=True)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896, user_interno__isnull=True)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897, user_interno__isnull=True)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898, user_interno__isnull=True)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899, user_interno__isnull=True)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900, user_interno__isnull=True)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901, user_interno__isnull=True)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902, user_interno__isnull=True)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903, user_interno__isnull=True)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904, user_interno__isnull=True)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905, user_interno__isnull=True)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906, user_interno__isnull=True)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907, user_interno__isnull=True)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908, user_interno__isnull=True)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909, user_interno__isnull=True)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910, user_interno__isnull=True)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911, user_interno__isnull=True)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912, user_interno__isnull=True)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913, user_interno__isnull=True)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914, user_interno__isnull=True)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915, user_interno__isnull=True)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916, user_interno__isnull=True)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917, user_interno__isnull=True)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918, user_interno__isnull=True)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919, user_interno__isnull=True)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920, user_interno__isnull=True)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921, user_interno__isnull=True)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922, user_interno__isnull=True)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923, user_interno__isnull=True)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924, user_interno__isnull=True)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925, user_interno__isnull=True)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926, user_interno__isnull=True)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927, user_interno__isnull=True)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928, user_interno__isnull=True)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929, user_interno__isnull=True)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930, user_interno__isnull=True)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931, user_interno__isnull=True)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932, user_interno__isnull=True)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933, user_interno__isnull=True)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934, user_interno__isnull=True)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935, user_interno__isnull=True)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936, user_interno__isnull=True)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937, user_interno__isnull=True)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938, user_interno__isnull=True)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939, user_interno__isnull=True)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940, user_interno__isnull=True)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941, user_interno__isnull=True)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942, user_interno__isnull=True)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943, user_interno__isnull=True)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944, user_interno__isnull=True)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945, user_interno__isnull=True)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946, user_interno__isnull=True)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947, user_interno__isnull=True)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948, user_interno__isnull=True)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949, user_interno__isnull=True)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950, user_interno__isnull=True)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951, user_interno__isnull=True)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952, user_interno__isnull=True)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953, user_interno__isnull=True)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954, user_interno__isnull=True)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955, user_interno__isnull=True)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956, user_interno__isnull=True)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957, user_interno__isnull=True)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958, user_interno__isnull=True)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959, user_interno__isnull=True)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960, user_interno__isnull=True)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961, user_interno__isnull=True)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962, user_interno__isnull=True)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963, user_interno__isnull=True)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964, user_interno__isnull=True)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965, user_interno__isnull=True)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966, user_interno__isnull=True)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967, user_interno__isnull=True)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968, user_interno__isnull=True)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969, user_interno__isnull=True)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970, user_interno__isnull=True)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971, user_interno__isnull=True)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972, user_interno__isnull=True)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973, user_interno__isnull=True)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974, user_interno__isnull=True)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975, user_interno__isnull=True)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976, user_interno__isnull=True)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977, user_interno__isnull=True)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978, user_interno__isnull=True)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979, user_interno__isnull=True)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980, user_interno__isnull=True)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981, user_interno__isnull=True)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982, user_interno__isnull=True)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983, user_interno__isnull=True)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984, user_interno__isnull=True)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985, user_interno__isnull=True)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986, user_interno__isnull=True)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987, user_interno__isnull=True)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988, user_interno__isnull=True)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989, user_interno__isnull=True)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990, user_interno__isnull=True)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991, user_interno__isnull=True)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992, user_interno__isnull=True)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993, user_interno__isnull=True)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994, user_interno__isnull=True)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995, user_interno__isnull=True)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996, user_interno__isnull=True)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997, user_interno__isnull=True)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998, user_interno__isnull=True)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999, user_interno__isnull=True)

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    hoje = timezone.now().date()

    context = {
        "hoje": hoje,
        "nao_vinculados": nao_vinculados,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_nao_vinculadas": pessoas_nao_vinculadas,

        "pedidos": pedidos,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/index_nao_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_seccao_formacao(request):
    hoje = timezone.now().date()

    formandos = FormandosPerfil.objects.filter(
        Q(cartao_acesso=True) & Q(ca_devolvido=False)
    ).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "hoje": hoje,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/index_sec_formacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vinculado = 1
    form = SOISCartoesMagneticosForm(request.POST or None, request.FILES or None, initial={'user_interno': pk})
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Cartão Acesso Magnético adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))

    cartoes = SOISCartoesMagneticos.objects.filter(user_interno__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999)

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "cartoes": cartoes,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vinculado = 1
    cartao_acesso_magnetico = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_interno=pk)
    form = SOISCartoesMagneticosForm(request.POST or None, request.FILES or None, instance=cartao_acesso_magnetico)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Cartão Acesso Magnético editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))

    cartoes = SOISCartoesMagneticos.objects.filter(user_interno__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999)

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "form": form,
        "pessoa_vinculada": pessoa_vinculada,
        "cartoes": cartoes,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_apagar(request, pk=None):
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pk).delete()
    context = {
        'pedido': pedido,
    }
    return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    nao_vinculado = 1
    form = SOISCartoesMagneticosForm(request.POST or None, request.FILES or None, initial={'user_externo': pk})
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Cartão Acesso Magnético adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))

    cartoes = SOISCartoesMagneticos.objects.filter(user_interno__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999)

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "form": form,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "cartoes": cartoes,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    nao_vinculado = 1
    cartao_acesso_magnetico = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_externo=pk)
    form = SOISCartoesMagneticosForm(request.POST or None, request.FILES or None, instance=cartao_acesso_magnetico)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de Cartão Acesso Magnético editado com sucesso!')
        return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))

    cartoes = SOISCartoesMagneticos.objects.filter(user_interno__isnull=True)
    cartao_1 = SOISCartoesMagneticos.objects.filter(numero=1)
    cartao_2 = SOISCartoesMagneticos.objects.filter(numero=2)
    cartao_3 = SOISCartoesMagneticos.objects.filter(numero=3)
    cartao_4 = SOISCartoesMagneticos.objects.filter(numero=4)
    cartao_5 = SOISCartoesMagneticos.objects.filter(numero=5)
    cartao_6 = SOISCartoesMagneticos.objects.filter(numero=6)
    cartao_7 = SOISCartoesMagneticos.objects.filter(numero=7)
    cartao_8 = SOISCartoesMagneticos.objects.filter(numero=8)
    cartao_9 = SOISCartoesMagneticos.objects.filter(numero=9)
    cartao_10 = SOISCartoesMagneticos.objects.filter(numero=10)
    cartao_11 = SOISCartoesMagneticos.objects.filter(numero=11)
    cartao_12 = SOISCartoesMagneticos.objects.filter(numero=12)
    cartao_13 = SOISCartoesMagneticos.objects.filter(numero=13)
    cartao_14 = SOISCartoesMagneticos.objects.filter(numero=14)
    cartao_15 = SOISCartoesMagneticos.objects.filter(numero=15)
    cartao_16 = SOISCartoesMagneticos.objects.filter(numero=16)
    cartao_17 = SOISCartoesMagneticos.objects.filter(numero=17)
    cartao_18 = SOISCartoesMagneticos.objects.filter(numero=18)
    cartao_19 = SOISCartoesMagneticos.objects.filter(numero=19)
    cartao_20 = SOISCartoesMagneticos.objects.filter(numero=20)
    cartao_21 = SOISCartoesMagneticos.objects.filter(numero=21)
    cartao_22 = SOISCartoesMagneticos.objects.filter(numero=22)
    cartao_23 = SOISCartoesMagneticos.objects.filter(numero=23)
    cartao_24 = SOISCartoesMagneticos.objects.filter(numero=24)
    cartao_25 = SOISCartoesMagneticos.objects.filter(numero=25)
    cartao_26 = SOISCartoesMagneticos.objects.filter(numero=26)
    cartao_27 = SOISCartoesMagneticos.objects.filter(numero=27)
    cartao_28 = SOISCartoesMagneticos.objects.filter(numero=28)
    cartao_29 = SOISCartoesMagneticos.objects.filter(numero=29)
    cartao_30 = SOISCartoesMagneticos.objects.filter(numero=30)
    cartao_31 = SOISCartoesMagneticos.objects.filter(numero=31)
    cartao_32 = SOISCartoesMagneticos.objects.filter(numero=32)
    cartao_33 = SOISCartoesMagneticos.objects.filter(numero=33)
    cartao_34 = SOISCartoesMagneticos.objects.filter(numero=34)
    cartao_35 = SOISCartoesMagneticos.objects.filter(numero=35)
    cartao_36 = SOISCartoesMagneticos.objects.filter(numero=36)
    cartao_37 = SOISCartoesMagneticos.objects.filter(numero=37)
    cartao_38 = SOISCartoesMagneticos.objects.filter(numero=38)
    cartao_39 = SOISCartoesMagneticos.objects.filter(numero=39)
    cartao_40 = SOISCartoesMagneticos.objects.filter(numero=40)
    cartao_41 = SOISCartoesMagneticos.objects.filter(numero=41)
    cartao_42 = SOISCartoesMagneticos.objects.filter(numero=42)
    cartao_43 = SOISCartoesMagneticos.objects.filter(numero=43)
    cartao_44 = SOISCartoesMagneticos.objects.filter(numero=44)
    cartao_45 = SOISCartoesMagneticos.objects.filter(numero=45)
    cartao_46 = SOISCartoesMagneticos.objects.filter(numero=46)
    cartao_47 = SOISCartoesMagneticos.objects.filter(numero=47)
    cartao_48 = SOISCartoesMagneticos.objects.filter(numero=48)
    cartao_49 = SOISCartoesMagneticos.objects.filter(numero=49)
    cartao_50 = SOISCartoesMagneticos.objects.filter(numero=50)
    cartao_51 = SOISCartoesMagneticos.objects.filter(numero=51)
    cartao_52 = SOISCartoesMagneticos.objects.filter(numero=52)
    cartao_53 = SOISCartoesMagneticos.objects.filter(numero=53)
    cartao_54 = SOISCartoesMagneticos.objects.filter(numero=54)
    cartao_55 = SOISCartoesMagneticos.objects.filter(numero=55)
    cartao_56 = SOISCartoesMagneticos.objects.filter(numero=56)
    cartao_57 = SOISCartoesMagneticos.objects.filter(numero=57)
    cartao_58 = SOISCartoesMagneticos.objects.filter(numero=58)
    cartao_59 = SOISCartoesMagneticos.objects.filter(numero=59)
    cartao_60 = SOISCartoesMagneticos.objects.filter(numero=60)
    cartao_61 = SOISCartoesMagneticos.objects.filter(numero=61)
    cartao_62 = SOISCartoesMagneticos.objects.filter(numero=62)
    cartao_63 = SOISCartoesMagneticos.objects.filter(numero=63)
    cartao_64 = SOISCartoesMagneticos.objects.filter(numero=64)
    cartao_65 = SOISCartoesMagneticos.objects.filter(numero=65)
    cartao_66 = SOISCartoesMagneticos.objects.filter(numero=66)
    cartao_67 = SOISCartoesMagneticos.objects.filter(numero=67)
    cartao_68 = SOISCartoesMagneticos.objects.filter(numero=68)
    cartao_69 = SOISCartoesMagneticos.objects.filter(numero=69)
    cartao_70 = SOISCartoesMagneticos.objects.filter(numero=70)
    cartao_71 = SOISCartoesMagneticos.objects.filter(numero=71)
    cartao_72 = SOISCartoesMagneticos.objects.filter(numero=72)
    cartao_73 = SOISCartoesMagneticos.objects.filter(numero=73)
    cartao_74 = SOISCartoesMagneticos.objects.filter(numero=74)
    cartao_75 = SOISCartoesMagneticos.objects.filter(numero=75)
    cartao_76 = SOISCartoesMagneticos.objects.filter(numero=76)
    cartao_77 = SOISCartoesMagneticos.objects.filter(numero=77)
    cartao_78 = SOISCartoesMagneticos.objects.filter(numero=78)
    cartao_79 = SOISCartoesMagneticos.objects.filter(numero=79)
    cartao_80 = SOISCartoesMagneticos.objects.filter(numero=80)
    cartao_81 = SOISCartoesMagneticos.objects.filter(numero=81)
    cartao_82 = SOISCartoesMagneticos.objects.filter(numero=82)
    cartao_83 = SOISCartoesMagneticos.objects.filter(numero=83)
    cartao_84 = SOISCartoesMagneticos.objects.filter(numero=84)
    cartao_85 = SOISCartoesMagneticos.objects.filter(numero=85)
    cartao_86 = SOISCartoesMagneticos.objects.filter(numero=86)
    cartao_87 = SOISCartoesMagneticos.objects.filter(numero=87)
    cartao_88 = SOISCartoesMagneticos.objects.filter(numero=88)
    cartao_89 = SOISCartoesMagneticos.objects.filter(numero=89)
    cartao_90 = SOISCartoesMagneticos.objects.filter(numero=90)
    cartao_91 = SOISCartoesMagneticos.objects.filter(numero=91)
    cartao_92 = SOISCartoesMagneticos.objects.filter(numero=92)
    cartao_93 = SOISCartoesMagneticos.objects.filter(numero=93)
    cartao_94 = SOISCartoesMagneticos.objects.filter(numero=94)
    cartao_95 = SOISCartoesMagneticos.objects.filter(numero=95)
    cartao_96 = SOISCartoesMagneticos.objects.filter(numero=96)
    cartao_97 = SOISCartoesMagneticos.objects.filter(numero=97)
    cartao_98 = SOISCartoesMagneticos.objects.filter(numero=98)
    cartao_99 = SOISCartoesMagneticos.objects.filter(numero=99)
    cartao_100 = SOISCartoesMagneticos.objects.filter(numero=100)
    cartao_101 = SOISCartoesMagneticos.objects.filter(numero=101)
    cartao_102 = SOISCartoesMagneticos.objects.filter(numero=102)
    cartao_103 = SOISCartoesMagneticos.objects.filter(numero=103)
    cartao_104 = SOISCartoesMagneticos.objects.filter(numero=104)
    cartao_105 = SOISCartoesMagneticos.objects.filter(numero=105)
    cartao_106 = SOISCartoesMagneticos.objects.filter(numero=106)
    cartao_107 = SOISCartoesMagneticos.objects.filter(numero=107)
    cartao_108 = SOISCartoesMagneticos.objects.filter(numero=108)
    cartao_109 = SOISCartoesMagneticos.objects.filter(numero=109)
    cartao_110 = SOISCartoesMagneticos.objects.filter(numero=110)
    cartao_111 = SOISCartoesMagneticos.objects.filter(numero=111)
    cartao_112 = SOISCartoesMagneticos.objects.filter(numero=112)
    cartao_113 = SOISCartoesMagneticos.objects.filter(numero=113)
    cartao_114 = SOISCartoesMagneticos.objects.filter(numero=114)
    cartao_115 = SOISCartoesMagneticos.objects.filter(numero=115)
    cartao_116 = SOISCartoesMagneticos.objects.filter(numero=116)
    cartao_117 = SOISCartoesMagneticos.objects.filter(numero=117)
    cartao_118 = SOISCartoesMagneticos.objects.filter(numero=118)
    cartao_119 = SOISCartoesMagneticos.objects.filter(numero=119)
    cartao_120 = SOISCartoesMagneticos.objects.filter(numero=120)
    cartao_121 = SOISCartoesMagneticos.objects.filter(numero=121)
    cartao_122 = SOISCartoesMagneticos.objects.filter(numero=122)
    cartao_123 = SOISCartoesMagneticos.objects.filter(numero=123)
    cartao_124 = SOISCartoesMagneticos.objects.filter(numero=124)
    cartao_125 = SOISCartoesMagneticos.objects.filter(numero=125)
    cartao_126 = SOISCartoesMagneticos.objects.filter(numero=126)
    cartao_127 = SOISCartoesMagneticos.objects.filter(numero=127)
    cartao_128 = SOISCartoesMagneticos.objects.filter(numero=128)
    cartao_129 = SOISCartoesMagneticos.objects.filter(numero=129)
    cartao_130 = SOISCartoesMagneticos.objects.filter(numero=130)
    cartao_131 = SOISCartoesMagneticos.objects.filter(numero=131)
    cartao_132 = SOISCartoesMagneticos.objects.filter(numero=132)
    cartao_133 = SOISCartoesMagneticos.objects.filter(numero=133)
    cartao_134 = SOISCartoesMagneticos.objects.filter(numero=134)
    cartao_135 = SOISCartoesMagneticos.objects.filter(numero=135)
    cartao_136 = SOISCartoesMagneticos.objects.filter(numero=136)
    cartao_137 = SOISCartoesMagneticos.objects.filter(numero=137)
    cartao_138 = SOISCartoesMagneticos.objects.filter(numero=138)
    cartao_139 = SOISCartoesMagneticos.objects.filter(numero=139)
    cartao_140 = SOISCartoesMagneticos.objects.filter(numero=140)
    cartao_141 = SOISCartoesMagneticos.objects.filter(numero=141)
    cartao_142 = SOISCartoesMagneticos.objects.filter(numero=142)
    cartao_143 = SOISCartoesMagneticos.objects.filter(numero=143)
    cartao_144 = SOISCartoesMagneticos.objects.filter(numero=144)
    cartao_145 = SOISCartoesMagneticos.objects.filter(numero=145)
    cartao_146 = SOISCartoesMagneticos.objects.filter(numero=146)
    cartao_147 = SOISCartoesMagneticos.objects.filter(numero=147)
    cartao_148 = SOISCartoesMagneticos.objects.filter(numero=148)
    cartao_149 = SOISCartoesMagneticos.objects.filter(numero=149)
    cartao_150 = SOISCartoesMagneticos.objects.filter(numero=150)
    cartao_151 = SOISCartoesMagneticos.objects.filter(numero=151)
    cartao_152 = SOISCartoesMagneticos.objects.filter(numero=152)
    cartao_153 = SOISCartoesMagneticos.objects.filter(numero=153)
    cartao_154 = SOISCartoesMagneticos.objects.filter(numero=154)
    cartao_155 = SOISCartoesMagneticos.objects.filter(numero=155)
    cartao_156 = SOISCartoesMagneticos.objects.filter(numero=156)
    cartao_157 = SOISCartoesMagneticos.objects.filter(numero=157)
    cartao_158 = SOISCartoesMagneticos.objects.filter(numero=158)
    cartao_159 = SOISCartoesMagneticos.objects.filter(numero=159)
    cartao_160 = SOISCartoesMagneticos.objects.filter(numero=160)
    cartao_161 = SOISCartoesMagneticos.objects.filter(numero=161)
    cartao_162 = SOISCartoesMagneticos.objects.filter(numero=162)
    cartao_163 = SOISCartoesMagneticos.objects.filter(numero=163)
    cartao_164 = SOISCartoesMagneticos.objects.filter(numero=164)
    cartao_165 = SOISCartoesMagneticos.objects.filter(numero=165)
    cartao_166 = SOISCartoesMagneticos.objects.filter(numero=166)
    cartao_167 = SOISCartoesMagneticos.objects.filter(numero=167)
    cartao_168 = SOISCartoesMagneticos.objects.filter(numero=168)
    cartao_169 = SOISCartoesMagneticos.objects.filter(numero=169)
    cartao_170 = SOISCartoesMagneticos.objects.filter(numero=170)
    cartao_171 = SOISCartoesMagneticos.objects.filter(numero=171)
    cartao_172 = SOISCartoesMagneticos.objects.filter(numero=172)
    cartao_173 = SOISCartoesMagneticos.objects.filter(numero=173)
    cartao_174 = SOISCartoesMagneticos.objects.filter(numero=174)
    cartao_175 = SOISCartoesMagneticos.objects.filter(numero=175)
    cartao_176 = SOISCartoesMagneticos.objects.filter(numero=176)
    cartao_177 = SOISCartoesMagneticos.objects.filter(numero=177)
    cartao_178 = SOISCartoesMagneticos.objects.filter(numero=178)
    cartao_179 = SOISCartoesMagneticos.objects.filter(numero=179)
    cartao_180 = SOISCartoesMagneticos.objects.filter(numero=180)
    cartao_181 = SOISCartoesMagneticos.objects.filter(numero=181)
    cartao_182 = SOISCartoesMagneticos.objects.filter(numero=182)
    cartao_183 = SOISCartoesMagneticos.objects.filter(numero=183)
    cartao_184 = SOISCartoesMagneticos.objects.filter(numero=184)
    cartao_185 = SOISCartoesMagneticos.objects.filter(numero=185)
    cartao_186 = SOISCartoesMagneticos.objects.filter(numero=186)
    cartao_187 = SOISCartoesMagneticos.objects.filter(numero=187)
    cartao_188 = SOISCartoesMagneticos.objects.filter(numero=188)
    cartao_189 = SOISCartoesMagneticos.objects.filter(numero=189)
    cartao_190 = SOISCartoesMagneticos.objects.filter(numero=190)
    cartao_191 = SOISCartoesMagneticos.objects.filter(numero=191)
    cartao_192 = SOISCartoesMagneticos.objects.filter(numero=192)
    cartao_193 = SOISCartoesMagneticos.objects.filter(numero=193)
    cartao_194 = SOISCartoesMagneticos.objects.filter(numero=194)
    cartao_195 = SOISCartoesMagneticos.objects.filter(numero=195)
    cartao_196 = SOISCartoesMagneticos.objects.filter(numero=196)
    cartao_197 = SOISCartoesMagneticos.objects.filter(numero=197)
    cartao_198 = SOISCartoesMagneticos.objects.filter(numero=198)
    cartao_199 = SOISCartoesMagneticos.objects.filter(numero=199)
    cartao_200 = SOISCartoesMagneticos.objects.filter(numero=200)
    cartao_201 = SOISCartoesMagneticos.objects.filter(numero=201)
    cartao_202 = SOISCartoesMagneticos.objects.filter(numero=202)
    cartao_203 = SOISCartoesMagneticos.objects.filter(numero=203)
    cartao_204 = SOISCartoesMagneticos.objects.filter(numero=204)
    cartao_205 = SOISCartoesMagneticos.objects.filter(numero=205)
    cartao_206 = SOISCartoesMagneticos.objects.filter(numero=206)
    cartao_207 = SOISCartoesMagneticos.objects.filter(numero=207)
    cartao_208 = SOISCartoesMagneticos.objects.filter(numero=208)
    cartao_209 = SOISCartoesMagneticos.objects.filter(numero=209)
    cartao_210 = SOISCartoesMagneticos.objects.filter(numero=210)
    cartao_211 = SOISCartoesMagneticos.objects.filter(numero=211)
    cartao_212 = SOISCartoesMagneticos.objects.filter(numero=212)
    cartao_213 = SOISCartoesMagneticos.objects.filter(numero=213)
    cartao_214 = SOISCartoesMagneticos.objects.filter(numero=214)
    cartao_215 = SOISCartoesMagneticos.objects.filter(numero=215)
    cartao_216 = SOISCartoesMagneticos.objects.filter(numero=216)
    cartao_217 = SOISCartoesMagneticos.objects.filter(numero=217)
    cartao_218 = SOISCartoesMagneticos.objects.filter(numero=218)
    cartao_219 = SOISCartoesMagneticos.objects.filter(numero=219)
    cartao_220 = SOISCartoesMagneticos.objects.filter(numero=220)
    cartao_221 = SOISCartoesMagneticos.objects.filter(numero=221)
    cartao_222 = SOISCartoesMagneticos.objects.filter(numero=222)
    cartao_223 = SOISCartoesMagneticos.objects.filter(numero=223)
    cartao_224 = SOISCartoesMagneticos.objects.filter(numero=224)
    cartao_225 = SOISCartoesMagneticos.objects.filter(numero=225)
    cartao_226 = SOISCartoesMagneticos.objects.filter(numero=226)
    cartao_227 = SOISCartoesMagneticos.objects.filter(numero=227)
    cartao_228 = SOISCartoesMagneticos.objects.filter(numero=228)
    cartao_229 = SOISCartoesMagneticos.objects.filter(numero=229)
    cartao_230 = SOISCartoesMagneticos.objects.filter(numero=230)
    cartao_231 = SOISCartoesMagneticos.objects.filter(numero=231)
    cartao_232 = SOISCartoesMagneticos.objects.filter(numero=232)
    cartao_233 = SOISCartoesMagneticos.objects.filter(numero=233)
    cartao_234 = SOISCartoesMagneticos.objects.filter(numero=234)
    cartao_235 = SOISCartoesMagneticos.objects.filter(numero=235)
    cartao_236 = SOISCartoesMagneticos.objects.filter(numero=236)
    cartao_237 = SOISCartoesMagneticos.objects.filter(numero=237)
    cartao_238 = SOISCartoesMagneticos.objects.filter(numero=238)
    cartao_239 = SOISCartoesMagneticos.objects.filter(numero=239)
    cartao_240 = SOISCartoesMagneticos.objects.filter(numero=240)
    cartao_241 = SOISCartoesMagneticos.objects.filter(numero=241)
    cartao_242 = SOISCartoesMagneticos.objects.filter(numero=242)
    cartao_243 = SOISCartoesMagneticos.objects.filter(numero=243)
    cartao_244 = SOISCartoesMagneticos.objects.filter(numero=244)
    cartao_245 = SOISCartoesMagneticos.objects.filter(numero=245)
    cartao_246 = SOISCartoesMagneticos.objects.filter(numero=246)
    cartao_247 = SOISCartoesMagneticos.objects.filter(numero=247)
    cartao_248 = SOISCartoesMagneticos.objects.filter(numero=248)
    cartao_249 = SOISCartoesMagneticos.objects.filter(numero=249)
    cartao_250 = SOISCartoesMagneticos.objects.filter(numero=250)
    cartao_251 = SOISCartoesMagneticos.objects.filter(numero=251)
    cartao_252 = SOISCartoesMagneticos.objects.filter(numero=252)
    cartao_253 = SOISCartoesMagneticos.objects.filter(numero=253)
    cartao_254 = SOISCartoesMagneticos.objects.filter(numero=254)
    cartao_255 = SOISCartoesMagneticos.objects.filter(numero=255)
    cartao_256 = SOISCartoesMagneticos.objects.filter(numero=256)
    cartao_257 = SOISCartoesMagneticos.objects.filter(numero=257)
    cartao_258 = SOISCartoesMagneticos.objects.filter(numero=258)
    cartao_259 = SOISCartoesMagneticos.objects.filter(numero=259)
    cartao_260 = SOISCartoesMagneticos.objects.filter(numero=260)
    cartao_261 = SOISCartoesMagneticos.objects.filter(numero=261)
    cartao_262 = SOISCartoesMagneticos.objects.filter(numero=262)
    cartao_263 = SOISCartoesMagneticos.objects.filter(numero=263)
    cartao_264 = SOISCartoesMagneticos.objects.filter(numero=264)
    cartao_265 = SOISCartoesMagneticos.objects.filter(numero=265)
    cartao_266 = SOISCartoesMagneticos.objects.filter(numero=266)
    cartao_267 = SOISCartoesMagneticos.objects.filter(numero=267)
    cartao_268 = SOISCartoesMagneticos.objects.filter(numero=268)
    cartao_269 = SOISCartoesMagneticos.objects.filter(numero=269)
    cartao_270 = SOISCartoesMagneticos.objects.filter(numero=270)
    cartao_271 = SOISCartoesMagneticos.objects.filter(numero=271)
    cartao_272 = SOISCartoesMagneticos.objects.filter(numero=272)
    cartao_273 = SOISCartoesMagneticos.objects.filter(numero=273)
    cartao_274 = SOISCartoesMagneticos.objects.filter(numero=274)
    cartao_275 = SOISCartoesMagneticos.objects.filter(numero=275)
    cartao_276 = SOISCartoesMagneticos.objects.filter(numero=276)
    cartao_277 = SOISCartoesMagneticos.objects.filter(numero=277)
    cartao_278 = SOISCartoesMagneticos.objects.filter(numero=278)
    cartao_279 = SOISCartoesMagneticos.objects.filter(numero=279)
    cartao_280 = SOISCartoesMagneticos.objects.filter(numero=280)
    cartao_281 = SOISCartoesMagneticos.objects.filter(numero=281)
    cartao_282 = SOISCartoesMagneticos.objects.filter(numero=282)
    cartao_283 = SOISCartoesMagneticos.objects.filter(numero=283)
    cartao_284 = SOISCartoesMagneticos.objects.filter(numero=284)
    cartao_285 = SOISCartoesMagneticos.objects.filter(numero=285)
    cartao_286 = SOISCartoesMagneticos.objects.filter(numero=286)
    cartao_287 = SOISCartoesMagneticos.objects.filter(numero=287)
    cartao_288 = SOISCartoesMagneticos.objects.filter(numero=288)
    cartao_289 = SOISCartoesMagneticos.objects.filter(numero=289)
    cartao_290 = SOISCartoesMagneticos.objects.filter(numero=290)
    cartao_291 = SOISCartoesMagneticos.objects.filter(numero=291)
    cartao_292 = SOISCartoesMagneticos.objects.filter(numero=292)
    cartao_293 = SOISCartoesMagneticos.objects.filter(numero=293)
    cartao_294 = SOISCartoesMagneticos.objects.filter(numero=294)
    cartao_295 = SOISCartoesMagneticos.objects.filter(numero=295)
    cartao_296 = SOISCartoesMagneticos.objects.filter(numero=296)
    cartao_297 = SOISCartoesMagneticos.objects.filter(numero=297)
    cartao_298 = SOISCartoesMagneticos.objects.filter(numero=298)
    cartao_299 = SOISCartoesMagneticos.objects.filter(numero=299)
    cartao_300 = SOISCartoesMagneticos.objects.filter(numero=300)
    cartao_301 = SOISCartoesMagneticos.objects.filter(numero=301)
    cartao_302 = SOISCartoesMagneticos.objects.filter(numero=302)
    cartao_303 = SOISCartoesMagneticos.objects.filter(numero=303)
    cartao_304 = SOISCartoesMagneticos.objects.filter(numero=304)
    cartao_305 = SOISCartoesMagneticos.objects.filter(numero=305)
    cartao_306 = SOISCartoesMagneticos.objects.filter(numero=306)
    cartao_307 = SOISCartoesMagneticos.objects.filter(numero=307)
    cartao_308 = SOISCartoesMagneticos.objects.filter(numero=308)
    cartao_309 = SOISCartoesMagneticos.objects.filter(numero=309)
    cartao_310 = SOISCartoesMagneticos.objects.filter(numero=310)
    cartao_311 = SOISCartoesMagneticos.objects.filter(numero=311)
    cartao_312 = SOISCartoesMagneticos.objects.filter(numero=312)
    cartao_313 = SOISCartoesMagneticos.objects.filter(numero=313)
    cartao_314 = SOISCartoesMagneticos.objects.filter(numero=314)
    cartao_315 = SOISCartoesMagneticos.objects.filter(numero=315)
    cartao_316 = SOISCartoesMagneticos.objects.filter(numero=316)
    cartao_317 = SOISCartoesMagneticos.objects.filter(numero=317)
    cartao_318 = SOISCartoesMagneticos.objects.filter(numero=318)
    cartao_319 = SOISCartoesMagneticos.objects.filter(numero=319)
    cartao_320 = SOISCartoesMagneticos.objects.filter(numero=320)
    cartao_321 = SOISCartoesMagneticos.objects.filter(numero=321)
    cartao_322 = SOISCartoesMagneticos.objects.filter(numero=322)
    cartao_323 = SOISCartoesMagneticos.objects.filter(numero=323)
    cartao_324 = SOISCartoesMagneticos.objects.filter(numero=324)
    cartao_325 = SOISCartoesMagneticos.objects.filter(numero=325)
    cartao_326 = SOISCartoesMagneticos.objects.filter(numero=326)
    cartao_327 = SOISCartoesMagneticos.objects.filter(numero=327)
    cartao_328 = SOISCartoesMagneticos.objects.filter(numero=328)
    cartao_329 = SOISCartoesMagneticos.objects.filter(numero=329)
    cartao_330 = SOISCartoesMagneticos.objects.filter(numero=330)
    cartao_331 = SOISCartoesMagneticos.objects.filter(numero=331)
    cartao_332 = SOISCartoesMagneticos.objects.filter(numero=332)
    cartao_333 = SOISCartoesMagneticos.objects.filter(numero=333)
    cartao_334 = SOISCartoesMagneticos.objects.filter(numero=334)
    cartao_335 = SOISCartoesMagneticos.objects.filter(numero=335)
    cartao_336 = SOISCartoesMagneticos.objects.filter(numero=336)
    cartao_337 = SOISCartoesMagneticos.objects.filter(numero=337)
    cartao_338 = SOISCartoesMagneticos.objects.filter(numero=338)
    cartao_339 = SOISCartoesMagneticos.objects.filter(numero=339)
    cartao_340 = SOISCartoesMagneticos.objects.filter(numero=340)
    cartao_341 = SOISCartoesMagneticos.objects.filter(numero=341)
    cartao_342 = SOISCartoesMagneticos.objects.filter(numero=342)
    cartao_343 = SOISCartoesMagneticos.objects.filter(numero=343)
    cartao_344 = SOISCartoesMagneticos.objects.filter(numero=344)
    cartao_345 = SOISCartoesMagneticos.objects.filter(numero=345)
    cartao_346 = SOISCartoesMagneticos.objects.filter(numero=346)
    cartao_347 = SOISCartoesMagneticos.objects.filter(numero=347)
    cartao_348 = SOISCartoesMagneticos.objects.filter(numero=348)
    cartao_349 = SOISCartoesMagneticos.objects.filter(numero=349)
    cartao_350 = SOISCartoesMagneticos.objects.filter(numero=350)
    cartao_351 = SOISCartoesMagneticos.objects.filter(numero=351)
    cartao_352 = SOISCartoesMagneticos.objects.filter(numero=352)
    cartao_353 = SOISCartoesMagneticos.objects.filter(numero=353)
    cartao_354 = SOISCartoesMagneticos.objects.filter(numero=354)
    cartao_355 = SOISCartoesMagneticos.objects.filter(numero=355)
    cartao_356 = SOISCartoesMagneticos.objects.filter(numero=356)
    cartao_357 = SOISCartoesMagneticos.objects.filter(numero=357)
    cartao_358 = SOISCartoesMagneticos.objects.filter(numero=358)
    cartao_359 = SOISCartoesMagneticos.objects.filter(numero=359)
    cartao_360 = SOISCartoesMagneticos.objects.filter(numero=360)
    cartao_361 = SOISCartoesMagneticos.objects.filter(numero=361)
    cartao_362 = SOISCartoesMagneticos.objects.filter(numero=362)
    cartao_363 = SOISCartoesMagneticos.objects.filter(numero=363)
    cartao_364 = SOISCartoesMagneticos.objects.filter(numero=364)
    cartao_365 = SOISCartoesMagneticos.objects.filter(numero=365)
    cartao_366 = SOISCartoesMagneticos.objects.filter(numero=366)
    cartao_367 = SOISCartoesMagneticos.objects.filter(numero=367)
    cartao_368 = SOISCartoesMagneticos.objects.filter(numero=368)
    cartao_369 = SOISCartoesMagneticos.objects.filter(numero=369)
    cartao_370 = SOISCartoesMagneticos.objects.filter(numero=370)
    cartao_371 = SOISCartoesMagneticos.objects.filter(numero=371)
    cartao_372 = SOISCartoesMagneticos.objects.filter(numero=372)
    cartao_373 = SOISCartoesMagneticos.objects.filter(numero=373)
    cartao_374 = SOISCartoesMagneticos.objects.filter(numero=374)
    cartao_375 = SOISCartoesMagneticos.objects.filter(numero=375)
    cartao_376 = SOISCartoesMagneticos.objects.filter(numero=376)
    cartao_377 = SOISCartoesMagneticos.objects.filter(numero=377)
    cartao_378 = SOISCartoesMagneticos.objects.filter(numero=378)
    cartao_379 = SOISCartoesMagneticos.objects.filter(numero=379)
    cartao_380 = SOISCartoesMagneticos.objects.filter(numero=380)
    cartao_381 = SOISCartoesMagneticos.objects.filter(numero=381)
    cartao_382 = SOISCartoesMagneticos.objects.filter(numero=382)
    cartao_383 = SOISCartoesMagneticos.objects.filter(numero=383)
    cartao_384 = SOISCartoesMagneticos.objects.filter(numero=384)
    cartao_385 = SOISCartoesMagneticos.objects.filter(numero=385)
    cartao_386 = SOISCartoesMagneticos.objects.filter(numero=386)
    cartao_387 = SOISCartoesMagneticos.objects.filter(numero=387)
    cartao_388 = SOISCartoesMagneticos.objects.filter(numero=388)
    cartao_389 = SOISCartoesMagneticos.objects.filter(numero=389)
    cartao_390 = SOISCartoesMagneticos.objects.filter(numero=390)
    cartao_391 = SOISCartoesMagneticos.objects.filter(numero=391)
    cartao_392 = SOISCartoesMagneticos.objects.filter(numero=392)
    cartao_393 = SOISCartoesMagneticos.objects.filter(numero=393)
    cartao_394 = SOISCartoesMagneticos.objects.filter(numero=394)
    cartao_395 = SOISCartoesMagneticos.objects.filter(numero=395)
    cartao_396 = SOISCartoesMagneticos.objects.filter(numero=396)
    cartao_397 = SOISCartoesMagneticos.objects.filter(numero=397)
    cartao_398 = SOISCartoesMagneticos.objects.filter(numero=398)
    cartao_399 = SOISCartoesMagneticos.objects.filter(numero=399)
    cartao_400 = SOISCartoesMagneticos.objects.filter(numero=400)
    cartao_401 = SOISCartoesMagneticos.objects.filter(numero=401)
    cartao_402 = SOISCartoesMagneticos.objects.filter(numero=402)
    cartao_403 = SOISCartoesMagneticos.objects.filter(numero=403)
    cartao_404 = SOISCartoesMagneticos.objects.filter(numero=404)
    cartao_405 = SOISCartoesMagneticos.objects.filter(numero=405)
    cartao_406 = SOISCartoesMagneticos.objects.filter(numero=406)
    cartao_407 = SOISCartoesMagneticos.objects.filter(numero=407)
    cartao_408 = SOISCartoesMagneticos.objects.filter(numero=408)
    cartao_409 = SOISCartoesMagneticos.objects.filter(numero=409)
    cartao_410 = SOISCartoesMagneticos.objects.filter(numero=410)
    cartao_411 = SOISCartoesMagneticos.objects.filter(numero=411)
    cartao_412 = SOISCartoesMagneticos.objects.filter(numero=412)
    cartao_413 = SOISCartoesMagneticos.objects.filter(numero=413)
    cartao_414 = SOISCartoesMagneticos.objects.filter(numero=414)
    cartao_415 = SOISCartoesMagneticos.objects.filter(numero=415)
    cartao_416 = SOISCartoesMagneticos.objects.filter(numero=416)
    cartao_417 = SOISCartoesMagneticos.objects.filter(numero=417)
    cartao_418 = SOISCartoesMagneticos.objects.filter(numero=418)
    cartao_419 = SOISCartoesMagneticos.objects.filter(numero=419)
    cartao_420 = SOISCartoesMagneticos.objects.filter(numero=420)
    cartao_421 = SOISCartoesMagneticos.objects.filter(numero=421)
    cartao_422 = SOISCartoesMagneticos.objects.filter(numero=422)
    cartao_423 = SOISCartoesMagneticos.objects.filter(numero=423)
    cartao_424 = SOISCartoesMagneticos.objects.filter(numero=424)
    cartao_425 = SOISCartoesMagneticos.objects.filter(numero=425)
    cartao_426 = SOISCartoesMagneticos.objects.filter(numero=426)
    cartao_427 = SOISCartoesMagneticos.objects.filter(numero=427)
    cartao_428 = SOISCartoesMagneticos.objects.filter(numero=428)
    cartao_429 = SOISCartoesMagneticos.objects.filter(numero=429)
    cartao_430 = SOISCartoesMagneticos.objects.filter(numero=430)
    cartao_431 = SOISCartoesMagneticos.objects.filter(numero=431)
    cartao_432 = SOISCartoesMagneticos.objects.filter(numero=432)
    cartao_433 = SOISCartoesMagneticos.objects.filter(numero=433)
    cartao_434 = SOISCartoesMagneticos.objects.filter(numero=434)
    cartao_435 = SOISCartoesMagneticos.objects.filter(numero=435)
    cartao_436 = SOISCartoesMagneticos.objects.filter(numero=436)
    cartao_437 = SOISCartoesMagneticos.objects.filter(numero=437)
    cartao_438 = SOISCartoesMagneticos.objects.filter(numero=438)
    cartao_439 = SOISCartoesMagneticos.objects.filter(numero=439)
    cartao_440 = SOISCartoesMagneticos.objects.filter(numero=440)
    cartao_441 = SOISCartoesMagneticos.objects.filter(numero=441)
    cartao_442 = SOISCartoesMagneticos.objects.filter(numero=442)
    cartao_443 = SOISCartoesMagneticos.objects.filter(numero=443)
    cartao_444 = SOISCartoesMagneticos.objects.filter(numero=444)
    cartao_445 = SOISCartoesMagneticos.objects.filter(numero=445)
    cartao_446 = SOISCartoesMagneticos.objects.filter(numero=446)
    cartao_447 = SOISCartoesMagneticos.objects.filter(numero=447)
    cartao_448 = SOISCartoesMagneticos.objects.filter(numero=448)
    cartao_449 = SOISCartoesMagneticos.objects.filter(numero=449)
    cartao_450 = SOISCartoesMagneticos.objects.filter(numero=450)
    cartao_451 = SOISCartoesMagneticos.objects.filter(numero=451)
    cartao_452 = SOISCartoesMagneticos.objects.filter(numero=452)
    cartao_453 = SOISCartoesMagneticos.objects.filter(numero=453)
    cartao_454 = SOISCartoesMagneticos.objects.filter(numero=454)
    cartao_455 = SOISCartoesMagneticos.objects.filter(numero=455)
    cartao_456 = SOISCartoesMagneticos.objects.filter(numero=456)
    cartao_457 = SOISCartoesMagneticos.objects.filter(numero=457)
    cartao_458 = SOISCartoesMagneticos.objects.filter(numero=458)
    cartao_459 = SOISCartoesMagneticos.objects.filter(numero=459)
    cartao_460 = SOISCartoesMagneticos.objects.filter(numero=460)
    cartao_461 = SOISCartoesMagneticos.objects.filter(numero=461)
    cartao_462 = SOISCartoesMagneticos.objects.filter(numero=462)
    cartao_463 = SOISCartoesMagneticos.objects.filter(numero=463)
    cartao_464 = SOISCartoesMagneticos.objects.filter(numero=464)
    cartao_465 = SOISCartoesMagneticos.objects.filter(numero=465)
    cartao_466 = SOISCartoesMagneticos.objects.filter(numero=466)
    cartao_467 = SOISCartoesMagneticos.objects.filter(numero=467)
    cartao_468 = SOISCartoesMagneticos.objects.filter(numero=468)
    cartao_469 = SOISCartoesMagneticos.objects.filter(numero=469)
    cartao_470 = SOISCartoesMagneticos.objects.filter(numero=470)
    cartao_471 = SOISCartoesMagneticos.objects.filter(numero=471)
    cartao_472 = SOISCartoesMagneticos.objects.filter(numero=472)
    cartao_473 = SOISCartoesMagneticos.objects.filter(numero=473)
    cartao_474 = SOISCartoesMagneticos.objects.filter(numero=474)
    cartao_475 = SOISCartoesMagneticos.objects.filter(numero=475)
    cartao_476 = SOISCartoesMagneticos.objects.filter(numero=476)
    cartao_477 = SOISCartoesMagneticos.objects.filter(numero=477)
    cartao_478 = SOISCartoesMagneticos.objects.filter(numero=478)
    cartao_479 = SOISCartoesMagneticos.objects.filter(numero=479)
    cartao_480 = SOISCartoesMagneticos.objects.filter(numero=480)
    cartao_481 = SOISCartoesMagneticos.objects.filter(numero=481)
    cartao_482 = SOISCartoesMagneticos.objects.filter(numero=482)
    cartao_483 = SOISCartoesMagneticos.objects.filter(numero=483)
    cartao_484 = SOISCartoesMagneticos.objects.filter(numero=484)
    cartao_485 = SOISCartoesMagneticos.objects.filter(numero=485)
    cartao_486 = SOISCartoesMagneticos.objects.filter(numero=486)
    cartao_487 = SOISCartoesMagneticos.objects.filter(numero=487)
    cartao_488 = SOISCartoesMagneticos.objects.filter(numero=488)
    cartao_489 = SOISCartoesMagneticos.objects.filter(numero=489)
    cartao_490 = SOISCartoesMagneticos.objects.filter(numero=490)
    cartao_491 = SOISCartoesMagneticos.objects.filter(numero=491)
    cartao_492 = SOISCartoesMagneticos.objects.filter(numero=492)
    cartao_493 = SOISCartoesMagneticos.objects.filter(numero=493)
    cartao_494 = SOISCartoesMagneticos.objects.filter(numero=494)
    cartao_495 = SOISCartoesMagneticos.objects.filter(numero=495)
    cartao_496 = SOISCartoesMagneticos.objects.filter(numero=496)
    cartao_497 = SOISCartoesMagneticos.objects.filter(numero=497)
    cartao_498 = SOISCartoesMagneticos.objects.filter(numero=498)
    cartao_499 = SOISCartoesMagneticos.objects.filter(numero=499)
    cartao_500 = SOISCartoesMagneticos.objects.filter(numero=500)
    cartao_501 = SOISCartoesMagneticos.objects.filter(numero=501)
    cartao_502 = SOISCartoesMagneticos.objects.filter(numero=502)
    cartao_503 = SOISCartoesMagneticos.objects.filter(numero=503)
    cartao_504 = SOISCartoesMagneticos.objects.filter(numero=504)
    cartao_505 = SOISCartoesMagneticos.objects.filter(numero=505)
    cartao_506 = SOISCartoesMagneticos.objects.filter(numero=506)
    cartao_507 = SOISCartoesMagneticos.objects.filter(numero=507)
    cartao_508 = SOISCartoesMagneticos.objects.filter(numero=508)
    cartao_509 = SOISCartoesMagneticos.objects.filter(numero=509)
    cartao_510 = SOISCartoesMagneticos.objects.filter(numero=510)
    cartao_511 = SOISCartoesMagneticos.objects.filter(numero=511)
    cartao_512 = SOISCartoesMagneticos.objects.filter(numero=512)
    cartao_513 = SOISCartoesMagneticos.objects.filter(numero=513)
    cartao_514 = SOISCartoesMagneticos.objects.filter(numero=514)
    cartao_515 = SOISCartoesMagneticos.objects.filter(numero=515)
    cartao_516 = SOISCartoesMagneticos.objects.filter(numero=516)
    cartao_517 = SOISCartoesMagneticos.objects.filter(numero=517)
    cartao_518 = SOISCartoesMagneticos.objects.filter(numero=518)
    cartao_519 = SOISCartoesMagneticos.objects.filter(numero=519)
    cartao_520 = SOISCartoesMagneticos.objects.filter(numero=520)
    cartao_521 = SOISCartoesMagneticos.objects.filter(numero=521)
    cartao_522 = SOISCartoesMagneticos.objects.filter(numero=522)
    cartao_523 = SOISCartoesMagneticos.objects.filter(numero=523)
    cartao_524 = SOISCartoesMagneticos.objects.filter(numero=524)
    cartao_525 = SOISCartoesMagneticos.objects.filter(numero=525)
    cartao_526 = SOISCartoesMagneticos.objects.filter(numero=526)
    cartao_527 = SOISCartoesMagneticos.objects.filter(numero=527)
    cartao_528 = SOISCartoesMagneticos.objects.filter(numero=528)
    cartao_529 = SOISCartoesMagneticos.objects.filter(numero=529)
    cartao_530 = SOISCartoesMagneticos.objects.filter(numero=530)
    cartao_531 = SOISCartoesMagneticos.objects.filter(numero=531)
    cartao_532 = SOISCartoesMagneticos.objects.filter(numero=532)
    cartao_533 = SOISCartoesMagneticos.objects.filter(numero=533)
    cartao_534 = SOISCartoesMagneticos.objects.filter(numero=534)
    cartao_535 = SOISCartoesMagneticos.objects.filter(numero=535)
    cartao_536 = SOISCartoesMagneticos.objects.filter(numero=536)
    cartao_537 = SOISCartoesMagneticos.objects.filter(numero=537)
    cartao_538 = SOISCartoesMagneticos.objects.filter(numero=538)
    cartao_539 = SOISCartoesMagneticos.objects.filter(numero=539)
    cartao_540 = SOISCartoesMagneticos.objects.filter(numero=540)
    cartao_541 = SOISCartoesMagneticos.objects.filter(numero=541)
    cartao_542 = SOISCartoesMagneticos.objects.filter(numero=542)
    cartao_543 = SOISCartoesMagneticos.objects.filter(numero=543)
    cartao_544 = SOISCartoesMagneticos.objects.filter(numero=544)
    cartao_545 = SOISCartoesMagneticos.objects.filter(numero=545)
    cartao_546 = SOISCartoesMagneticos.objects.filter(numero=546)
    cartao_547 = SOISCartoesMagneticos.objects.filter(numero=547)
    cartao_548 = SOISCartoesMagneticos.objects.filter(numero=548)
    cartao_549 = SOISCartoesMagneticos.objects.filter(numero=549)
    cartao_550 = SOISCartoesMagneticos.objects.filter(numero=550)
    cartao_551 = SOISCartoesMagneticos.objects.filter(numero=551)
    cartao_552 = SOISCartoesMagneticos.objects.filter(numero=552)
    cartao_553 = SOISCartoesMagneticos.objects.filter(numero=553)
    cartao_554 = SOISCartoesMagneticos.objects.filter(numero=554)
    cartao_555 = SOISCartoesMagneticos.objects.filter(numero=555)
    cartao_556 = SOISCartoesMagneticos.objects.filter(numero=556)
    cartao_557 = SOISCartoesMagneticos.objects.filter(numero=557)
    cartao_558 = SOISCartoesMagneticos.objects.filter(numero=558)
    cartao_559 = SOISCartoesMagneticos.objects.filter(numero=559)
    cartao_560 = SOISCartoesMagneticos.objects.filter(numero=560)
    cartao_561 = SOISCartoesMagneticos.objects.filter(numero=561)
    cartao_562 = SOISCartoesMagneticos.objects.filter(numero=562)
    cartao_563 = SOISCartoesMagneticos.objects.filter(numero=563)
    cartao_564 = SOISCartoesMagneticos.objects.filter(numero=564)
    cartao_565 = SOISCartoesMagneticos.objects.filter(numero=565)
    cartao_566 = SOISCartoesMagneticos.objects.filter(numero=566)
    cartao_567 = SOISCartoesMagneticos.objects.filter(numero=567)
    cartao_568 = SOISCartoesMagneticos.objects.filter(numero=568)
    cartao_569 = SOISCartoesMagneticos.objects.filter(numero=569)
    cartao_570 = SOISCartoesMagneticos.objects.filter(numero=570)
    cartao_571 = SOISCartoesMagneticos.objects.filter(numero=571)
    cartao_572 = SOISCartoesMagneticos.objects.filter(numero=572)
    cartao_573 = SOISCartoesMagneticos.objects.filter(numero=573)
    cartao_574 = SOISCartoesMagneticos.objects.filter(numero=574)
    cartao_575 = SOISCartoesMagneticos.objects.filter(numero=575)
    cartao_576 = SOISCartoesMagneticos.objects.filter(numero=576)
    cartao_577 = SOISCartoesMagneticos.objects.filter(numero=577)
    cartao_578 = SOISCartoesMagneticos.objects.filter(numero=578)
    cartao_579 = SOISCartoesMagneticos.objects.filter(numero=579)
    cartao_580 = SOISCartoesMagneticos.objects.filter(numero=580)
    cartao_581 = SOISCartoesMagneticos.objects.filter(numero=581)
    cartao_582 = SOISCartoesMagneticos.objects.filter(numero=582)
    cartao_583 = SOISCartoesMagneticos.objects.filter(numero=583)
    cartao_584 = SOISCartoesMagneticos.objects.filter(numero=584)
    cartao_585 = SOISCartoesMagneticos.objects.filter(numero=585)
    cartao_586 = SOISCartoesMagneticos.objects.filter(numero=586)
    cartao_587 = SOISCartoesMagneticos.objects.filter(numero=587)
    cartao_588 = SOISCartoesMagneticos.objects.filter(numero=588)
    cartao_589 = SOISCartoesMagneticos.objects.filter(numero=589)
    cartao_590 = SOISCartoesMagneticos.objects.filter(numero=590)
    cartao_591 = SOISCartoesMagneticos.objects.filter(numero=591)
    cartao_592 = SOISCartoesMagneticos.objects.filter(numero=592)
    cartao_593 = SOISCartoesMagneticos.objects.filter(numero=593)
    cartao_594 = SOISCartoesMagneticos.objects.filter(numero=594)
    cartao_595 = SOISCartoesMagneticos.objects.filter(numero=595)
    cartao_596 = SOISCartoesMagneticos.objects.filter(numero=596)
    cartao_597 = SOISCartoesMagneticos.objects.filter(numero=597)
    cartao_598 = SOISCartoesMagneticos.objects.filter(numero=598)
    cartao_599 = SOISCartoesMagneticos.objects.filter(numero=599)
    cartao_600 = SOISCartoesMagneticos.objects.filter(numero=600)
    cartao_601 = SOISCartoesMagneticos.objects.filter(numero=601)
    cartao_602 = SOISCartoesMagneticos.objects.filter(numero=602)
    cartao_603 = SOISCartoesMagneticos.objects.filter(numero=603)
    cartao_604 = SOISCartoesMagneticos.objects.filter(numero=604)
    cartao_605 = SOISCartoesMagneticos.objects.filter(numero=605)
    cartao_606 = SOISCartoesMagneticos.objects.filter(numero=606)
    cartao_607 = SOISCartoesMagneticos.objects.filter(numero=607)
    cartao_608 = SOISCartoesMagneticos.objects.filter(numero=608)
    cartao_609 = SOISCartoesMagneticos.objects.filter(numero=609)
    cartao_610 = SOISCartoesMagneticos.objects.filter(numero=610)
    cartao_611 = SOISCartoesMagneticos.objects.filter(numero=611)
    cartao_612 = SOISCartoesMagneticos.objects.filter(numero=612)
    cartao_613 = SOISCartoesMagneticos.objects.filter(numero=613)
    cartao_614 = SOISCartoesMagneticos.objects.filter(numero=614)
    cartao_615 = SOISCartoesMagneticos.objects.filter(numero=615)
    cartao_616 = SOISCartoesMagneticos.objects.filter(numero=616)
    cartao_617 = SOISCartoesMagneticos.objects.filter(numero=617)
    cartao_618 = SOISCartoesMagneticos.objects.filter(numero=618)
    cartao_619 = SOISCartoesMagneticos.objects.filter(numero=619)
    cartao_620 = SOISCartoesMagneticos.objects.filter(numero=620)
    cartao_621 = SOISCartoesMagneticos.objects.filter(numero=621)
    cartao_622 = SOISCartoesMagneticos.objects.filter(numero=622)
    cartao_623 = SOISCartoesMagneticos.objects.filter(numero=623)
    cartao_624 = SOISCartoesMagneticos.objects.filter(numero=624)
    cartao_625 = SOISCartoesMagneticos.objects.filter(numero=625)
    cartao_626 = SOISCartoesMagneticos.objects.filter(numero=626)
    cartao_627 = SOISCartoesMagneticos.objects.filter(numero=627)
    cartao_628 = SOISCartoesMagneticos.objects.filter(numero=628)
    cartao_629 = SOISCartoesMagneticos.objects.filter(numero=629)
    cartao_630 = SOISCartoesMagneticos.objects.filter(numero=630)
    cartao_631 = SOISCartoesMagneticos.objects.filter(numero=631)
    cartao_632 = SOISCartoesMagneticos.objects.filter(numero=632)
    cartao_633 = SOISCartoesMagneticos.objects.filter(numero=633)
    cartao_634 = SOISCartoesMagneticos.objects.filter(numero=634)
    cartao_635 = SOISCartoesMagneticos.objects.filter(numero=635)
    cartao_636 = SOISCartoesMagneticos.objects.filter(numero=636)
    cartao_637 = SOISCartoesMagneticos.objects.filter(numero=637)
    cartao_638 = SOISCartoesMagneticos.objects.filter(numero=638)
    cartao_639 = SOISCartoesMagneticos.objects.filter(numero=639)
    cartao_640 = SOISCartoesMagneticos.objects.filter(numero=640)
    cartao_641 = SOISCartoesMagneticos.objects.filter(numero=641)
    cartao_642 = SOISCartoesMagneticos.objects.filter(numero=642)
    cartao_643 = SOISCartoesMagneticos.objects.filter(numero=643)
    cartao_644 = SOISCartoesMagneticos.objects.filter(numero=644)
    cartao_645 = SOISCartoesMagneticos.objects.filter(numero=645)
    cartao_646 = SOISCartoesMagneticos.objects.filter(numero=646)
    cartao_647 = SOISCartoesMagneticos.objects.filter(numero=647)
    cartao_648 = SOISCartoesMagneticos.objects.filter(numero=648)
    cartao_649 = SOISCartoesMagneticos.objects.filter(numero=649)
    cartao_650 = SOISCartoesMagneticos.objects.filter(numero=650)
    cartao_651 = SOISCartoesMagneticos.objects.filter(numero=651)
    cartao_652 = SOISCartoesMagneticos.objects.filter(numero=652)
    cartao_653 = SOISCartoesMagneticos.objects.filter(numero=653)
    cartao_654 = SOISCartoesMagneticos.objects.filter(numero=654)
    cartao_655 = SOISCartoesMagneticos.objects.filter(numero=655)
    cartao_656 = SOISCartoesMagneticos.objects.filter(numero=656)
    cartao_657 = SOISCartoesMagneticos.objects.filter(numero=657)
    cartao_658 = SOISCartoesMagneticos.objects.filter(numero=658)
    cartao_659 = SOISCartoesMagneticos.objects.filter(numero=659)
    cartao_660 = SOISCartoesMagneticos.objects.filter(numero=660)
    cartao_661 = SOISCartoesMagneticos.objects.filter(numero=661)
    cartao_662 = SOISCartoesMagneticos.objects.filter(numero=662)
    cartao_663 = SOISCartoesMagneticos.objects.filter(numero=663)
    cartao_664 = SOISCartoesMagneticos.objects.filter(numero=664)
    cartao_665 = SOISCartoesMagneticos.objects.filter(numero=665)
    cartao_666 = SOISCartoesMagneticos.objects.filter(numero=666)
    cartao_667 = SOISCartoesMagneticos.objects.filter(numero=667)
    cartao_668 = SOISCartoesMagneticos.objects.filter(numero=668)
    cartao_669 = SOISCartoesMagneticos.objects.filter(numero=669)
    cartao_670 = SOISCartoesMagneticos.objects.filter(numero=670)
    cartao_671 = SOISCartoesMagneticos.objects.filter(numero=671)
    cartao_672 = SOISCartoesMagneticos.objects.filter(numero=672)
    cartao_673 = SOISCartoesMagneticos.objects.filter(numero=673)
    cartao_674 = SOISCartoesMagneticos.objects.filter(numero=674)
    cartao_675 = SOISCartoesMagneticos.objects.filter(numero=675)
    cartao_676 = SOISCartoesMagneticos.objects.filter(numero=676)
    cartao_677 = SOISCartoesMagneticos.objects.filter(numero=677)
    cartao_678 = SOISCartoesMagneticos.objects.filter(numero=678)
    cartao_679 = SOISCartoesMagneticos.objects.filter(numero=679)
    cartao_680 = SOISCartoesMagneticos.objects.filter(numero=680)
    cartao_681 = SOISCartoesMagneticos.objects.filter(numero=681)
    cartao_682 = SOISCartoesMagneticos.objects.filter(numero=682)
    cartao_683 = SOISCartoesMagneticos.objects.filter(numero=683)
    cartao_684 = SOISCartoesMagneticos.objects.filter(numero=684)
    cartao_685 = SOISCartoesMagneticos.objects.filter(numero=685)
    cartao_686 = SOISCartoesMagneticos.objects.filter(numero=686)
    cartao_687 = SOISCartoesMagneticos.objects.filter(numero=687)
    cartao_688 = SOISCartoesMagneticos.objects.filter(numero=688)
    cartao_689 = SOISCartoesMagneticos.objects.filter(numero=689)
    cartao_690 = SOISCartoesMagneticos.objects.filter(numero=690)
    cartao_691 = SOISCartoesMagneticos.objects.filter(numero=691)
    cartao_692 = SOISCartoesMagneticos.objects.filter(numero=692)
    cartao_693 = SOISCartoesMagneticos.objects.filter(numero=693)
    cartao_694 = SOISCartoesMagneticos.objects.filter(numero=694)
    cartao_695 = SOISCartoesMagneticos.objects.filter(numero=695)
    cartao_696 = SOISCartoesMagneticos.objects.filter(numero=696)
    cartao_697 = SOISCartoesMagneticos.objects.filter(numero=697)
    cartao_698 = SOISCartoesMagneticos.objects.filter(numero=698)
    cartao_699 = SOISCartoesMagneticos.objects.filter(numero=699)
    cartao_700 = SOISCartoesMagneticos.objects.filter(numero=700)
    cartao_701 = SOISCartoesMagneticos.objects.filter(numero=701)
    cartao_702 = SOISCartoesMagneticos.objects.filter(numero=702)
    cartao_703 = SOISCartoesMagneticos.objects.filter(numero=703)
    cartao_704 = SOISCartoesMagneticos.objects.filter(numero=704)
    cartao_705 = SOISCartoesMagneticos.objects.filter(numero=705)
    cartao_706 = SOISCartoesMagneticos.objects.filter(numero=706)
    cartao_707 = SOISCartoesMagneticos.objects.filter(numero=707)
    cartao_708 = SOISCartoesMagneticos.objects.filter(numero=708)
    cartao_709 = SOISCartoesMagneticos.objects.filter(numero=709)
    cartao_710 = SOISCartoesMagneticos.objects.filter(numero=710)
    cartao_711 = SOISCartoesMagneticos.objects.filter(numero=711)
    cartao_712 = SOISCartoesMagneticos.objects.filter(numero=712)
    cartao_713 = SOISCartoesMagneticos.objects.filter(numero=713)
    cartao_714 = SOISCartoesMagneticos.objects.filter(numero=714)
    cartao_715 = SOISCartoesMagneticos.objects.filter(numero=715)
    cartao_716 = SOISCartoesMagneticos.objects.filter(numero=716)
    cartao_717 = SOISCartoesMagneticos.objects.filter(numero=717)
    cartao_718 = SOISCartoesMagneticos.objects.filter(numero=718)
    cartao_719 = SOISCartoesMagneticos.objects.filter(numero=719)
    cartao_720 = SOISCartoesMagneticos.objects.filter(numero=720)
    cartao_721 = SOISCartoesMagneticos.objects.filter(numero=721)
    cartao_722 = SOISCartoesMagneticos.objects.filter(numero=722)
    cartao_723 = SOISCartoesMagneticos.objects.filter(numero=723)
    cartao_724 = SOISCartoesMagneticos.objects.filter(numero=724)
    cartao_725 = SOISCartoesMagneticos.objects.filter(numero=725)
    cartao_726 = SOISCartoesMagneticos.objects.filter(numero=726)
    cartao_727 = SOISCartoesMagneticos.objects.filter(numero=727)
    cartao_728 = SOISCartoesMagneticos.objects.filter(numero=728)
    cartao_729 = SOISCartoesMagneticos.objects.filter(numero=729)
    cartao_730 = SOISCartoesMagneticos.objects.filter(numero=730)
    cartao_731 = SOISCartoesMagneticos.objects.filter(numero=731)
    cartao_732 = SOISCartoesMagneticos.objects.filter(numero=732)
    cartao_733 = SOISCartoesMagneticos.objects.filter(numero=733)
    cartao_734 = SOISCartoesMagneticos.objects.filter(numero=734)
    cartao_735 = SOISCartoesMagneticos.objects.filter(numero=735)
    cartao_736 = SOISCartoesMagneticos.objects.filter(numero=736)
    cartao_737 = SOISCartoesMagneticos.objects.filter(numero=737)
    cartao_738 = SOISCartoesMagneticos.objects.filter(numero=738)
    cartao_739 = SOISCartoesMagneticos.objects.filter(numero=739)
    cartao_740 = SOISCartoesMagneticos.objects.filter(numero=740)
    cartao_741 = SOISCartoesMagneticos.objects.filter(numero=741)
    cartao_742 = SOISCartoesMagneticos.objects.filter(numero=742)
    cartao_743 = SOISCartoesMagneticos.objects.filter(numero=743)
    cartao_744 = SOISCartoesMagneticos.objects.filter(numero=744)
    cartao_745 = SOISCartoesMagneticos.objects.filter(numero=745)
    cartao_746 = SOISCartoesMagneticos.objects.filter(numero=746)
    cartao_747 = SOISCartoesMagneticos.objects.filter(numero=747)
    cartao_748 = SOISCartoesMagneticos.objects.filter(numero=748)
    cartao_749 = SOISCartoesMagneticos.objects.filter(numero=749)
    cartao_750 = SOISCartoesMagneticos.objects.filter(numero=750)
    cartao_751 = SOISCartoesMagneticos.objects.filter(numero=751)
    cartao_752 = SOISCartoesMagneticos.objects.filter(numero=752)
    cartao_753 = SOISCartoesMagneticos.objects.filter(numero=753)
    cartao_754 = SOISCartoesMagneticos.objects.filter(numero=754)
    cartao_755 = SOISCartoesMagneticos.objects.filter(numero=755)
    cartao_756 = SOISCartoesMagneticos.objects.filter(numero=756)
    cartao_757 = SOISCartoesMagneticos.objects.filter(numero=757)
    cartao_758 = SOISCartoesMagneticos.objects.filter(numero=758)
    cartao_759 = SOISCartoesMagneticos.objects.filter(numero=759)
    cartao_760 = SOISCartoesMagneticos.objects.filter(numero=760)
    cartao_761 = SOISCartoesMagneticos.objects.filter(numero=761)
    cartao_762 = SOISCartoesMagneticos.objects.filter(numero=762)
    cartao_763 = SOISCartoesMagneticos.objects.filter(numero=763)
    cartao_764 = SOISCartoesMagneticos.objects.filter(numero=764)
    cartao_765 = SOISCartoesMagneticos.objects.filter(numero=765)
    cartao_766 = SOISCartoesMagneticos.objects.filter(numero=766)
    cartao_767 = SOISCartoesMagneticos.objects.filter(numero=767)
    cartao_768 = SOISCartoesMagneticos.objects.filter(numero=768)
    cartao_769 = SOISCartoesMagneticos.objects.filter(numero=769)
    cartao_770 = SOISCartoesMagneticos.objects.filter(numero=770)
    cartao_771 = SOISCartoesMagneticos.objects.filter(numero=771)
    cartao_772 = SOISCartoesMagneticos.objects.filter(numero=772)
    cartao_773 = SOISCartoesMagneticos.objects.filter(numero=773)
    cartao_774 = SOISCartoesMagneticos.objects.filter(numero=774)
    cartao_775 = SOISCartoesMagneticos.objects.filter(numero=775)
    cartao_776 = SOISCartoesMagneticos.objects.filter(numero=776)
    cartao_777 = SOISCartoesMagneticos.objects.filter(numero=777)
    cartao_778 = SOISCartoesMagneticos.objects.filter(numero=778)
    cartao_779 = SOISCartoesMagneticos.objects.filter(numero=779)
    cartao_780 = SOISCartoesMagneticos.objects.filter(numero=780)
    cartao_781 = SOISCartoesMagneticos.objects.filter(numero=781)
    cartao_782 = SOISCartoesMagneticos.objects.filter(numero=782)
    cartao_783 = SOISCartoesMagneticos.objects.filter(numero=783)
    cartao_784 = SOISCartoesMagneticos.objects.filter(numero=784)
    cartao_785 = SOISCartoesMagneticos.objects.filter(numero=785)
    cartao_786 = SOISCartoesMagneticos.objects.filter(numero=786)
    cartao_787 = SOISCartoesMagneticos.objects.filter(numero=787)
    cartao_788 = SOISCartoesMagneticos.objects.filter(numero=788)
    cartao_789 = SOISCartoesMagneticos.objects.filter(numero=789)
    cartao_790 = SOISCartoesMagneticos.objects.filter(numero=790)
    cartao_791 = SOISCartoesMagneticos.objects.filter(numero=791)
    cartao_792 = SOISCartoesMagneticos.objects.filter(numero=792)
    cartao_793 = SOISCartoesMagneticos.objects.filter(numero=793)
    cartao_794 = SOISCartoesMagneticos.objects.filter(numero=794)
    cartao_795 = SOISCartoesMagneticos.objects.filter(numero=795)
    cartao_796 = SOISCartoesMagneticos.objects.filter(numero=796)
    cartao_797 = SOISCartoesMagneticos.objects.filter(numero=797)
    cartao_798 = SOISCartoesMagneticos.objects.filter(numero=798)
    cartao_799 = SOISCartoesMagneticos.objects.filter(numero=799)
    cartao_800 = SOISCartoesMagneticos.objects.filter(numero=800)
    cartao_801 = SOISCartoesMagneticos.objects.filter(numero=801)
    cartao_802 = SOISCartoesMagneticos.objects.filter(numero=802)
    cartao_803 = SOISCartoesMagneticos.objects.filter(numero=803)
    cartao_804 = SOISCartoesMagneticos.objects.filter(numero=804)
    cartao_805 = SOISCartoesMagneticos.objects.filter(numero=805)
    cartao_806 = SOISCartoesMagneticos.objects.filter(numero=806)
    cartao_807 = SOISCartoesMagneticos.objects.filter(numero=807)
    cartao_808 = SOISCartoesMagneticos.objects.filter(numero=808)
    cartao_809 = SOISCartoesMagneticos.objects.filter(numero=809)
    cartao_810 = SOISCartoesMagneticos.objects.filter(numero=810)
    cartao_811 = SOISCartoesMagneticos.objects.filter(numero=811)
    cartao_812 = SOISCartoesMagneticos.objects.filter(numero=812)
    cartao_813 = SOISCartoesMagneticos.objects.filter(numero=813)
    cartao_814 = SOISCartoesMagneticos.objects.filter(numero=814)
    cartao_815 = SOISCartoesMagneticos.objects.filter(numero=815)
    cartao_816 = SOISCartoesMagneticos.objects.filter(numero=816)
    cartao_817 = SOISCartoesMagneticos.objects.filter(numero=817)
    cartao_818 = SOISCartoesMagneticos.objects.filter(numero=818)
    cartao_819 = SOISCartoesMagneticos.objects.filter(numero=819)
    cartao_820 = SOISCartoesMagneticos.objects.filter(numero=820)
    cartao_821 = SOISCartoesMagneticos.objects.filter(numero=821)
    cartao_822 = SOISCartoesMagneticos.objects.filter(numero=822)
    cartao_823 = SOISCartoesMagneticos.objects.filter(numero=823)
    cartao_824 = SOISCartoesMagneticos.objects.filter(numero=824)
    cartao_825 = SOISCartoesMagneticos.objects.filter(numero=825)
    cartao_826 = SOISCartoesMagneticos.objects.filter(numero=826)
    cartao_827 = SOISCartoesMagneticos.objects.filter(numero=827)
    cartao_828 = SOISCartoesMagneticos.objects.filter(numero=828)
    cartao_829 = SOISCartoesMagneticos.objects.filter(numero=829)
    cartao_830 = SOISCartoesMagneticos.objects.filter(numero=830)
    cartao_831 = SOISCartoesMagneticos.objects.filter(numero=831)
    cartao_832 = SOISCartoesMagneticos.objects.filter(numero=832)
    cartao_833 = SOISCartoesMagneticos.objects.filter(numero=833)
    cartao_834 = SOISCartoesMagneticos.objects.filter(numero=834)
    cartao_835 = SOISCartoesMagneticos.objects.filter(numero=835)
    cartao_836 = SOISCartoesMagneticos.objects.filter(numero=836)
    cartao_837 = SOISCartoesMagneticos.objects.filter(numero=837)
    cartao_838 = SOISCartoesMagneticos.objects.filter(numero=838)
    cartao_839 = SOISCartoesMagneticos.objects.filter(numero=839)
    cartao_840 = SOISCartoesMagneticos.objects.filter(numero=840)
    cartao_841 = SOISCartoesMagneticos.objects.filter(numero=841)
    cartao_842 = SOISCartoesMagneticos.objects.filter(numero=842)
    cartao_843 = SOISCartoesMagneticos.objects.filter(numero=843)
    cartao_844 = SOISCartoesMagneticos.objects.filter(numero=844)
    cartao_845 = SOISCartoesMagneticos.objects.filter(numero=845)
    cartao_846 = SOISCartoesMagneticos.objects.filter(numero=846)
    cartao_847 = SOISCartoesMagneticos.objects.filter(numero=847)
    cartao_848 = SOISCartoesMagneticos.objects.filter(numero=848)
    cartao_849 = SOISCartoesMagneticos.objects.filter(numero=849)
    cartao_850 = SOISCartoesMagneticos.objects.filter(numero=850)
    cartao_851 = SOISCartoesMagneticos.objects.filter(numero=851)
    cartao_852 = SOISCartoesMagneticos.objects.filter(numero=852)
    cartao_853 = SOISCartoesMagneticos.objects.filter(numero=853)
    cartao_854 = SOISCartoesMagneticos.objects.filter(numero=854)
    cartao_855 = SOISCartoesMagneticos.objects.filter(numero=855)
    cartao_856 = SOISCartoesMagneticos.objects.filter(numero=856)
    cartao_857 = SOISCartoesMagneticos.objects.filter(numero=857)
    cartao_858 = SOISCartoesMagneticos.objects.filter(numero=858)
    cartao_859 = SOISCartoesMagneticos.objects.filter(numero=859)
    cartao_860 = SOISCartoesMagneticos.objects.filter(numero=860)
    cartao_861 = SOISCartoesMagneticos.objects.filter(numero=861)
    cartao_862 = SOISCartoesMagneticos.objects.filter(numero=862)
    cartao_863 = SOISCartoesMagneticos.objects.filter(numero=863)
    cartao_864 = SOISCartoesMagneticos.objects.filter(numero=864)
    cartao_865 = SOISCartoesMagneticos.objects.filter(numero=865)
    cartao_866 = SOISCartoesMagneticos.objects.filter(numero=866)
    cartao_867 = SOISCartoesMagneticos.objects.filter(numero=867)
    cartao_868 = SOISCartoesMagneticos.objects.filter(numero=868)
    cartao_869 = SOISCartoesMagneticos.objects.filter(numero=869)
    cartao_870 = SOISCartoesMagneticos.objects.filter(numero=870)
    cartao_871 = SOISCartoesMagneticos.objects.filter(numero=871)
    cartao_872 = SOISCartoesMagneticos.objects.filter(numero=872)
    cartao_873 = SOISCartoesMagneticos.objects.filter(numero=873)
    cartao_874 = SOISCartoesMagneticos.objects.filter(numero=874)
    cartao_875 = SOISCartoesMagneticos.objects.filter(numero=875)
    cartao_876 = SOISCartoesMagneticos.objects.filter(numero=876)
    cartao_877 = SOISCartoesMagneticos.objects.filter(numero=877)
    cartao_878 = SOISCartoesMagneticos.objects.filter(numero=878)
    cartao_879 = SOISCartoesMagneticos.objects.filter(numero=879)
    cartao_880 = SOISCartoesMagneticos.objects.filter(numero=880)
    cartao_881 = SOISCartoesMagneticos.objects.filter(numero=881)
    cartao_882 = SOISCartoesMagneticos.objects.filter(numero=882)
    cartao_883 = SOISCartoesMagneticos.objects.filter(numero=883)
    cartao_884 = SOISCartoesMagneticos.objects.filter(numero=884)
    cartao_885 = SOISCartoesMagneticos.objects.filter(numero=885)
    cartao_886 = SOISCartoesMagneticos.objects.filter(numero=886)
    cartao_887 = SOISCartoesMagneticos.objects.filter(numero=887)
    cartao_888 = SOISCartoesMagneticos.objects.filter(numero=888)
    cartao_889 = SOISCartoesMagneticos.objects.filter(numero=889)
    cartao_890 = SOISCartoesMagneticos.objects.filter(numero=890)
    cartao_891 = SOISCartoesMagneticos.objects.filter(numero=891)
    cartao_892 = SOISCartoesMagneticos.objects.filter(numero=892)
    cartao_893 = SOISCartoesMagneticos.objects.filter(numero=893)
    cartao_894 = SOISCartoesMagneticos.objects.filter(numero=894)
    cartao_895 = SOISCartoesMagneticos.objects.filter(numero=895)
    cartao_896 = SOISCartoesMagneticos.objects.filter(numero=896)
    cartao_897 = SOISCartoesMagneticos.objects.filter(numero=897)
    cartao_898 = SOISCartoesMagneticos.objects.filter(numero=898)
    cartao_899 = SOISCartoesMagneticos.objects.filter(numero=899)
    cartao_900 = SOISCartoesMagneticos.objects.filter(numero=900)
    cartao_901 = SOISCartoesMagneticos.objects.filter(numero=901)
    cartao_902 = SOISCartoesMagneticos.objects.filter(numero=902)
    cartao_903 = SOISCartoesMagneticos.objects.filter(numero=903)
    cartao_904 = SOISCartoesMagneticos.objects.filter(numero=904)
    cartao_905 = SOISCartoesMagneticos.objects.filter(numero=905)
    cartao_906 = SOISCartoesMagneticos.objects.filter(numero=906)
    cartao_907 = SOISCartoesMagneticos.objects.filter(numero=907)
    cartao_908 = SOISCartoesMagneticos.objects.filter(numero=908)
    cartao_909 = SOISCartoesMagneticos.objects.filter(numero=909)
    cartao_910 = SOISCartoesMagneticos.objects.filter(numero=910)
    cartao_911 = SOISCartoesMagneticos.objects.filter(numero=911)
    cartao_912 = SOISCartoesMagneticos.objects.filter(numero=912)
    cartao_913 = SOISCartoesMagneticos.objects.filter(numero=913)
    cartao_914 = SOISCartoesMagneticos.objects.filter(numero=914)
    cartao_915 = SOISCartoesMagneticos.objects.filter(numero=915)
    cartao_916 = SOISCartoesMagneticos.objects.filter(numero=916)
    cartao_917 = SOISCartoesMagneticos.objects.filter(numero=917)
    cartao_918 = SOISCartoesMagneticos.objects.filter(numero=918)
    cartao_919 = SOISCartoesMagneticos.objects.filter(numero=919)
    cartao_920 = SOISCartoesMagneticos.objects.filter(numero=920)
    cartao_921 = SOISCartoesMagneticos.objects.filter(numero=921)
    cartao_922 = SOISCartoesMagneticos.objects.filter(numero=922)
    cartao_923 = SOISCartoesMagneticos.objects.filter(numero=923)
    cartao_924 = SOISCartoesMagneticos.objects.filter(numero=924)
    cartao_925 = SOISCartoesMagneticos.objects.filter(numero=925)
    cartao_926 = SOISCartoesMagneticos.objects.filter(numero=926)
    cartao_927 = SOISCartoesMagneticos.objects.filter(numero=927)
    cartao_928 = SOISCartoesMagneticos.objects.filter(numero=928)
    cartao_929 = SOISCartoesMagneticos.objects.filter(numero=929)
    cartao_930 = SOISCartoesMagneticos.objects.filter(numero=930)
    cartao_931 = SOISCartoesMagneticos.objects.filter(numero=931)
    cartao_932 = SOISCartoesMagneticos.objects.filter(numero=932)
    cartao_933 = SOISCartoesMagneticos.objects.filter(numero=933)
    cartao_934 = SOISCartoesMagneticos.objects.filter(numero=934)
    cartao_935 = SOISCartoesMagneticos.objects.filter(numero=935)
    cartao_936 = SOISCartoesMagneticos.objects.filter(numero=936)
    cartao_937 = SOISCartoesMagneticos.objects.filter(numero=937)
    cartao_938 = SOISCartoesMagneticos.objects.filter(numero=938)
    cartao_939 = SOISCartoesMagneticos.objects.filter(numero=939)
    cartao_940 = SOISCartoesMagneticos.objects.filter(numero=940)
    cartao_941 = SOISCartoesMagneticos.objects.filter(numero=941)
    cartao_942 = SOISCartoesMagneticos.objects.filter(numero=942)
    cartao_943 = SOISCartoesMagneticos.objects.filter(numero=943)
    cartao_944 = SOISCartoesMagneticos.objects.filter(numero=944)
    cartao_945 = SOISCartoesMagneticos.objects.filter(numero=945)
    cartao_946 = SOISCartoesMagneticos.objects.filter(numero=946)
    cartao_947 = SOISCartoesMagneticos.objects.filter(numero=947)
    cartao_948 = SOISCartoesMagneticos.objects.filter(numero=948)
    cartao_949 = SOISCartoesMagneticos.objects.filter(numero=949)
    cartao_950 = SOISCartoesMagneticos.objects.filter(numero=950)
    cartao_951 = SOISCartoesMagneticos.objects.filter(numero=951)
    cartao_952 = SOISCartoesMagneticos.objects.filter(numero=952)
    cartao_953 = SOISCartoesMagneticos.objects.filter(numero=953)
    cartao_954 = SOISCartoesMagneticos.objects.filter(numero=954)
    cartao_955 = SOISCartoesMagneticos.objects.filter(numero=955)
    cartao_956 = SOISCartoesMagneticos.objects.filter(numero=956)
    cartao_957 = SOISCartoesMagneticos.objects.filter(numero=957)
    cartao_958 = SOISCartoesMagneticos.objects.filter(numero=958)
    cartao_959 = SOISCartoesMagneticos.objects.filter(numero=959)
    cartao_960 = SOISCartoesMagneticos.objects.filter(numero=960)
    cartao_961 = SOISCartoesMagneticos.objects.filter(numero=961)
    cartao_962 = SOISCartoesMagneticos.objects.filter(numero=962)
    cartao_963 = SOISCartoesMagneticos.objects.filter(numero=963)
    cartao_964 = SOISCartoesMagneticos.objects.filter(numero=964)
    cartao_965 = SOISCartoesMagneticos.objects.filter(numero=965)
    cartao_966 = SOISCartoesMagneticos.objects.filter(numero=966)
    cartao_967 = SOISCartoesMagneticos.objects.filter(numero=967)
    cartao_968 = SOISCartoesMagneticos.objects.filter(numero=968)
    cartao_969 = SOISCartoesMagneticos.objects.filter(numero=969)
    cartao_970 = SOISCartoesMagneticos.objects.filter(numero=970)
    cartao_971 = SOISCartoesMagneticos.objects.filter(numero=971)
    cartao_972 = SOISCartoesMagneticos.objects.filter(numero=972)
    cartao_973 = SOISCartoesMagneticos.objects.filter(numero=973)
    cartao_974 = SOISCartoesMagneticos.objects.filter(numero=974)
    cartao_975 = SOISCartoesMagneticos.objects.filter(numero=975)
    cartao_976 = SOISCartoesMagneticos.objects.filter(numero=976)
    cartao_977 = SOISCartoesMagneticos.objects.filter(numero=977)
    cartao_978 = SOISCartoesMagneticos.objects.filter(numero=978)
    cartao_979 = SOISCartoesMagneticos.objects.filter(numero=979)
    cartao_980 = SOISCartoesMagneticos.objects.filter(numero=980)
    cartao_981 = SOISCartoesMagneticos.objects.filter(numero=981)
    cartao_982 = SOISCartoesMagneticos.objects.filter(numero=982)
    cartao_983 = SOISCartoesMagneticos.objects.filter(numero=983)
    cartao_984 = SOISCartoesMagneticos.objects.filter(numero=984)
    cartao_985 = SOISCartoesMagneticos.objects.filter(numero=985)
    cartao_986 = SOISCartoesMagneticos.objects.filter(numero=986)
    cartao_987 = SOISCartoesMagneticos.objects.filter(numero=987)
    cartao_988 = SOISCartoesMagneticos.objects.filter(numero=988)
    cartao_989 = SOISCartoesMagneticos.objects.filter(numero=989)
    cartao_990 = SOISCartoesMagneticos.objects.filter(numero=990)
    cartao_991 = SOISCartoesMagneticos.objects.filter(numero=991)
    cartao_992 = SOISCartoesMagneticos.objects.filter(numero=992)
    cartao_993 = SOISCartoesMagneticos.objects.filter(numero=993)
    cartao_994 = SOISCartoesMagneticos.objects.filter(numero=994)
    cartao_995 = SOISCartoesMagneticos.objects.filter(numero=995)
    cartao_996 = SOISCartoesMagneticos.objects.filter(numero=996)
    cartao_997 = SOISCartoesMagneticos.objects.filter(numero=997)
    cartao_998 = SOISCartoesMagneticos.objects.filter(numero=998)
    cartao_999 = SOISCartoesMagneticos.objects.filter(numero=999)

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "form": form,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "cartoes": cartoes,
        "cartao_1": cartao_1,
        "cartao_2": cartao_2,
        "cartao_3": cartao_3,
        "cartao_4": cartao_4,
        "cartao_5": cartao_5,
        "cartao_6": cartao_6,
        "cartao_7": cartao_7,
        "cartao_8": cartao_8,
        "cartao_9": cartao_9,
        "cartao_10": cartao_10,
        "cartao_11": cartao_11,
        "cartao_12": cartao_12,
        "cartao_13": cartao_13,
        "cartao_14": cartao_14,
        "cartao_15": cartao_15,
        "cartao_16": cartao_16,
        "cartao_17": cartao_17,
        "cartao_18": cartao_18,
        "cartao_19": cartao_19,
        "cartao_20": cartao_20,
        "cartao_21": cartao_21,
        "cartao_22": cartao_22,
        "cartao_23": cartao_23,
        "cartao_24": cartao_24,
        "cartao_25": cartao_25,
        "cartao_26": cartao_26,
        "cartao_27": cartao_27,
        "cartao_28": cartao_28,
        "cartao_29": cartao_29,
        "cartao_30": cartao_30,
        "cartao_31": cartao_31,
        "cartao_32": cartao_32,
        "cartao_33": cartao_33,
        "cartao_34": cartao_34,
        "cartao_35": cartao_35,
        "cartao_36": cartao_36,
        "cartao_37": cartao_37,
        "cartao_38": cartao_38,
        "cartao_39": cartao_39,
        "cartao_40": cartao_40,
        "cartao_41": cartao_41,
        "cartao_42": cartao_42,
        "cartao_43": cartao_43,
        "cartao_44": cartao_44,
        "cartao_45": cartao_45,
        "cartao_46": cartao_46,
        "cartao_47": cartao_47,
        "cartao_48": cartao_48,
        "cartao_49": cartao_49,
        "cartao_50": cartao_50,
        "cartao_51": cartao_51,
        "cartao_52": cartao_52,
        "cartao_53": cartao_53,
        "cartao_54": cartao_54,
        "cartao_55": cartao_55,
        "cartao_56": cartao_56,
        "cartao_57": cartao_57,
        "cartao_58": cartao_58,
        "cartao_59": cartao_59,
        "cartao_60": cartao_60,
        "cartao_61": cartao_61,
        "cartao_62": cartao_62,
        "cartao_63": cartao_63,
        "cartao_64": cartao_64,
        "cartao_65": cartao_65,
        "cartao_66": cartao_66,
        "cartao_67": cartao_67,
        "cartao_68": cartao_68,
        "cartao_69": cartao_69,
        "cartao_70": cartao_70,
        "cartao_71": cartao_71,
        "cartao_72": cartao_72,
        "cartao_73": cartao_73,
        "cartao_74": cartao_74,
        "cartao_75": cartao_75,
        "cartao_76": cartao_76,
        "cartao_77": cartao_77,
        "cartao_78": cartao_78,
        "cartao_79": cartao_79,
        "cartao_80": cartao_80,
        "cartao_81": cartao_81,
        "cartao_82": cartao_82,
        "cartao_83": cartao_83,
        "cartao_84": cartao_84,
        "cartao_85": cartao_85,
        "cartao_86": cartao_86,
        "cartao_87": cartao_87,
        "cartao_88": cartao_88,
        "cartao_89": cartao_89,
        "cartao_90": cartao_90,
        "cartao_91": cartao_91,
        "cartao_92": cartao_92,
        "cartao_93": cartao_93,
        "cartao_94": cartao_94,
        "cartao_95": cartao_95,
        "cartao_96": cartao_96,
        "cartao_97": cartao_97,
        "cartao_98": cartao_98,
        "cartao_99": cartao_99,
        "cartao_100": cartao_100,
        "cartao_101": cartao_101,
        "cartao_102": cartao_102,
        "cartao_103": cartao_103,
        "cartao_104": cartao_104,
        "cartao_105": cartao_105,
        "cartao_106": cartao_106,
        "cartao_107": cartao_107,
        "cartao_108": cartao_108,
        "cartao_109": cartao_109,
        "cartao_110": cartao_110,
        "cartao_111": cartao_111,
        "cartao_112": cartao_112,
        "cartao_113": cartao_113,
        "cartao_114": cartao_114,
        "cartao_115": cartao_115,
        "cartao_116": cartao_116,
        "cartao_117": cartao_117,
        "cartao_118": cartao_118,
        "cartao_119": cartao_119,
        "cartao_120": cartao_120,
        "cartao_121": cartao_121,
        "cartao_122": cartao_122,
        "cartao_123": cartao_123,
        "cartao_124": cartao_124,
        "cartao_125": cartao_125,
        "cartao_126": cartao_126,
        "cartao_127": cartao_127,
        "cartao_128": cartao_128,
        "cartao_129": cartao_129,
        "cartao_130": cartao_130,
        "cartao_131": cartao_131,
        "cartao_132": cartao_132,
        "cartao_133": cartao_133,
        "cartao_134": cartao_134,
        "cartao_135": cartao_135,
        "cartao_136": cartao_136,
        "cartao_137": cartao_137,
        "cartao_138": cartao_138,
        "cartao_139": cartao_139,
        "cartao_140": cartao_140,
        "cartao_141": cartao_141,
        "cartao_142": cartao_142,
        "cartao_143": cartao_143,
        "cartao_144": cartao_144,
        "cartao_145": cartao_145,
        "cartao_146": cartao_146,
        "cartao_147": cartao_147,
        "cartao_148": cartao_148,
        "cartao_149": cartao_149,
        "cartao_150": cartao_150,
        "cartao_151": cartao_151,
        "cartao_152": cartao_152,
        "cartao_153": cartao_153,
        "cartao_154": cartao_154,
        "cartao_155": cartao_155,
        "cartao_156": cartao_156,
        "cartao_157": cartao_157,
        "cartao_158": cartao_158,
        "cartao_159": cartao_159,
        "cartao_160": cartao_160,
        "cartao_161": cartao_161,
        "cartao_162": cartao_162,
        "cartao_163": cartao_163,
        "cartao_164": cartao_164,
        "cartao_165": cartao_165,
        "cartao_166": cartao_166,
        "cartao_167": cartao_167,
        "cartao_168": cartao_168,
        "cartao_169": cartao_169,
        "cartao_170": cartao_170,
        "cartao_171": cartao_171,
        "cartao_172": cartao_172,
        "cartao_173": cartao_173,
        "cartao_174": cartao_174,
        "cartao_175": cartao_175,
        "cartao_176": cartao_176,
        "cartao_177": cartao_177,
        "cartao_178": cartao_178,
        "cartao_179": cartao_179,
        "cartao_180": cartao_180,
        "cartao_181": cartao_181,
        "cartao_182": cartao_182,
        "cartao_183": cartao_183,
        "cartao_184": cartao_184,
        "cartao_185": cartao_185,
        "cartao_186": cartao_186,
        "cartao_187": cartao_187,
        "cartao_188": cartao_188,
        "cartao_189": cartao_189,
        "cartao_190": cartao_190,
        "cartao_191": cartao_191,
        "cartao_192": cartao_192,
        "cartao_193": cartao_193,
        "cartao_194": cartao_194,
        "cartao_195": cartao_195,
        "cartao_196": cartao_196,
        "cartao_197": cartao_197,
        "cartao_198": cartao_198,
        "cartao_199": cartao_199,
        "cartao_200": cartao_200,
        "cartao_201": cartao_201,
        "cartao_202": cartao_202,
        "cartao_203": cartao_203,
        "cartao_204": cartao_204,
        "cartao_205": cartao_205,
        "cartao_206": cartao_206,
        "cartao_207": cartao_207,
        "cartao_208": cartao_208,
        "cartao_209": cartao_209,
        "cartao_210": cartao_210,
        "cartao_211": cartao_211,
        "cartao_212": cartao_212,
        "cartao_213": cartao_213,
        "cartao_214": cartao_214,
        "cartao_215": cartao_215,
        "cartao_216": cartao_216,
        "cartao_217": cartao_217,
        "cartao_218": cartao_218,
        "cartao_219": cartao_219,
        "cartao_220": cartao_220,
        "cartao_221": cartao_221,
        "cartao_222": cartao_222,
        "cartao_223": cartao_223,
        "cartao_224": cartao_224,
        "cartao_225": cartao_225,
        "cartao_226": cartao_226,
        "cartao_227": cartao_227,
        "cartao_228": cartao_228,
        "cartao_229": cartao_229,
        "cartao_230": cartao_230,
        "cartao_231": cartao_231,
        "cartao_232": cartao_232,
        "cartao_233": cartao_233,
        "cartao_234": cartao_234,
        "cartao_235": cartao_235,
        "cartao_236": cartao_236,
        "cartao_237": cartao_237,
        "cartao_238": cartao_238,
        "cartao_239": cartao_239,
        "cartao_240": cartao_240,
        "cartao_241": cartao_241,
        "cartao_242": cartao_242,
        "cartao_243": cartao_243,
        "cartao_244": cartao_244,
        "cartao_245": cartao_245,
        "cartao_246": cartao_246,
        "cartao_247": cartao_247,
        "cartao_248": cartao_248,
        "cartao_249": cartao_249,
        "cartao_250": cartao_250,
        "cartao_251": cartao_251,
        "cartao_252": cartao_252,
        "cartao_253": cartao_253,
        "cartao_254": cartao_254,
        "cartao_255": cartao_255,
        "cartao_256": cartao_256,
        "cartao_257": cartao_257,
        "cartao_258": cartao_258,
        "cartao_259": cartao_259,
        "cartao_260": cartao_260,
        "cartao_261": cartao_261,
        "cartao_262": cartao_262,
        "cartao_263": cartao_263,
        "cartao_264": cartao_264,
        "cartao_265": cartao_265,
        "cartao_266": cartao_266,
        "cartao_267": cartao_267,
        "cartao_268": cartao_268,
        "cartao_269": cartao_269,
        "cartao_270": cartao_270,
        "cartao_271": cartao_271,
        "cartao_272": cartao_272,
        "cartao_273": cartao_273,
        "cartao_274": cartao_274,
        "cartao_275": cartao_275,
        "cartao_276": cartao_276,
        "cartao_277": cartao_277,
        "cartao_278": cartao_278,
        "cartao_279": cartao_279,
        "cartao_280": cartao_280,
        "cartao_281": cartao_281,
        "cartao_282": cartao_282,
        "cartao_283": cartao_283,
        "cartao_284": cartao_284,
        "cartao_285": cartao_285,
        "cartao_286": cartao_286,
        "cartao_287": cartao_287,
        "cartao_288": cartao_288,
        "cartao_289": cartao_289,
        "cartao_290": cartao_290,
        "cartao_291": cartao_291,
        "cartao_292": cartao_292,
        "cartao_293": cartao_293,
        "cartao_294": cartao_294,
        "cartao_295": cartao_295,
        "cartao_296": cartao_296,
        "cartao_297": cartao_297,
        "cartao_298": cartao_298,
        "cartao_299": cartao_299,
        "cartao_300": cartao_300,
        "cartao_301": cartao_301,
        "cartao_302": cartao_302,
        "cartao_303": cartao_303,
        "cartao_304": cartao_304,
        "cartao_305": cartao_305,
        "cartao_306": cartao_306,
        "cartao_307": cartao_307,
        "cartao_308": cartao_308,
        "cartao_309": cartao_309,
        "cartao_310": cartao_310,
        "cartao_311": cartao_311,
        "cartao_312": cartao_312,
        "cartao_313": cartao_313,
        "cartao_314": cartao_314,
        "cartao_315": cartao_315,
        "cartao_316": cartao_316,
        "cartao_317": cartao_317,
        "cartao_318": cartao_318,
        "cartao_319": cartao_319,
        "cartao_320": cartao_320,
        "cartao_321": cartao_321,
        "cartao_322": cartao_322,
        "cartao_323": cartao_323,
        "cartao_324": cartao_324,
        "cartao_325": cartao_325,
        "cartao_326": cartao_326,
        "cartao_327": cartao_327,
        "cartao_328": cartao_328,
        "cartao_329": cartao_329,
        "cartao_330": cartao_330,
        "cartao_331": cartao_331,
        "cartao_332": cartao_332,
        "cartao_333": cartao_333,
        "cartao_334": cartao_334,
        "cartao_335": cartao_335,
        "cartao_336": cartao_336,
        "cartao_337": cartao_337,
        "cartao_338": cartao_338,
        "cartao_339": cartao_339,
        "cartao_340": cartao_340,
        "cartao_341": cartao_341,
        "cartao_342": cartao_342,
        "cartao_343": cartao_343,
        "cartao_344": cartao_344,
        "cartao_345": cartao_345,
        "cartao_346": cartao_346,
        "cartao_347": cartao_347,
        "cartao_348": cartao_348,
        "cartao_349": cartao_349,
        "cartao_350": cartao_350,
        "cartao_351": cartao_351,
        "cartao_352": cartao_352,
        "cartao_353": cartao_353,
        "cartao_354": cartao_354,
        "cartao_355": cartao_355,
        "cartao_356": cartao_356,
        "cartao_357": cartao_357,
        "cartao_358": cartao_358,
        "cartao_359": cartao_359,
        "cartao_360": cartao_360,
        "cartao_361": cartao_361,
        "cartao_362": cartao_362,
        "cartao_363": cartao_363,
        "cartao_364": cartao_364,
        "cartao_365": cartao_365,
        "cartao_366": cartao_366,
        "cartao_367": cartao_367,
        "cartao_368": cartao_368,
        "cartao_369": cartao_369,
        "cartao_370": cartao_370,
        "cartao_371": cartao_371,
        "cartao_372": cartao_372,
        "cartao_373": cartao_373,
        "cartao_374": cartao_374,
        "cartao_375": cartao_375,
        "cartao_376": cartao_376,
        "cartao_377": cartao_377,
        "cartao_378": cartao_378,
        "cartao_379": cartao_379,
        "cartao_380": cartao_380,
        "cartao_381": cartao_381,
        "cartao_382": cartao_382,
        "cartao_383": cartao_383,
        "cartao_384": cartao_384,
        "cartao_385": cartao_385,
        "cartao_386": cartao_386,
        "cartao_387": cartao_387,
        "cartao_388": cartao_388,
        "cartao_389": cartao_389,
        "cartao_390": cartao_390,
        "cartao_391": cartao_391,
        "cartao_392": cartao_392,
        "cartao_393": cartao_393,
        "cartao_394": cartao_394,
        "cartao_395": cartao_395,
        "cartao_396": cartao_396,
        "cartao_397": cartao_397,
        "cartao_398": cartao_398,
        "cartao_399": cartao_399,
        "cartao_400": cartao_400,
        "cartao_401": cartao_401,
        "cartao_402": cartao_402,
        "cartao_403": cartao_403,
        "cartao_404": cartao_404,
        "cartao_405": cartao_405,
        "cartao_406": cartao_406,
        "cartao_407": cartao_407,
        "cartao_408": cartao_408,
        "cartao_409": cartao_409,
        "cartao_410": cartao_410,
        "cartao_411": cartao_411,
        "cartao_412": cartao_412,
        "cartao_413": cartao_413,
        "cartao_414": cartao_414,
        "cartao_415": cartao_415,
        "cartao_416": cartao_416,
        "cartao_417": cartao_417,
        "cartao_418": cartao_418,
        "cartao_419": cartao_419,
        "cartao_420": cartao_420,
        "cartao_421": cartao_421,
        "cartao_422": cartao_422,
        "cartao_423": cartao_423,
        "cartao_424": cartao_424,
        "cartao_425": cartao_425,
        "cartao_426": cartao_426,
        "cartao_427": cartao_427,
        "cartao_428": cartao_428,
        "cartao_429": cartao_429,
        "cartao_430": cartao_430,
        "cartao_431": cartao_431,
        "cartao_432": cartao_432,
        "cartao_433": cartao_433,
        "cartao_434": cartao_434,
        "cartao_435": cartao_435,
        "cartao_436": cartao_436,
        "cartao_437": cartao_437,
        "cartao_438": cartao_438,
        "cartao_439": cartao_439,
        "cartao_440": cartao_440,
        "cartao_441": cartao_441,
        "cartao_442": cartao_442,
        "cartao_443": cartao_443,
        "cartao_444": cartao_444,
        "cartao_445": cartao_445,
        "cartao_446": cartao_446,
        "cartao_447": cartao_447,
        "cartao_448": cartao_448,
        "cartao_449": cartao_449,
        "cartao_450": cartao_450,
        "cartao_451": cartao_451,
        "cartao_452": cartao_452,
        "cartao_453": cartao_453,
        "cartao_454": cartao_454,
        "cartao_455": cartao_455,
        "cartao_456": cartao_456,
        "cartao_457": cartao_457,
        "cartao_458": cartao_458,
        "cartao_459": cartao_459,
        "cartao_460": cartao_460,
        "cartao_461": cartao_461,
        "cartao_462": cartao_462,
        "cartao_463": cartao_463,
        "cartao_464": cartao_464,
        "cartao_465": cartao_465,
        "cartao_466": cartao_466,
        "cartao_467": cartao_467,
        "cartao_468": cartao_468,
        "cartao_469": cartao_469,
        "cartao_470": cartao_470,
        "cartao_471": cartao_471,
        "cartao_472": cartao_472,
        "cartao_473": cartao_473,
        "cartao_474": cartao_474,
        "cartao_475": cartao_475,
        "cartao_476": cartao_476,
        "cartao_477": cartao_477,
        "cartao_478": cartao_478,
        "cartao_479": cartao_479,
        "cartao_480": cartao_480,
        "cartao_481": cartao_481,
        "cartao_482": cartao_482,
        "cartao_483": cartao_483,
        "cartao_484": cartao_484,
        "cartao_485": cartao_485,
        "cartao_486": cartao_486,
        "cartao_487": cartao_487,
        "cartao_488": cartao_488,
        "cartao_489": cartao_489,
        "cartao_490": cartao_490,
        "cartao_491": cartao_491,
        "cartao_492": cartao_492,
        "cartao_493": cartao_493,
        "cartao_494": cartao_494,
        "cartao_495": cartao_495,
        "cartao_496": cartao_496,
        "cartao_497": cartao_497,
        "cartao_498": cartao_498,
        "cartao_499": cartao_499,
        "cartao_500": cartao_500,
        "cartao_501": cartao_501,
        "cartao_502": cartao_502,
        "cartao_503": cartao_503,
        "cartao_504": cartao_504,
        "cartao_505": cartao_505,
        "cartao_506": cartao_506,
        "cartao_507": cartao_507,
        "cartao_508": cartao_508,
        "cartao_509": cartao_509,
        "cartao_510": cartao_510,
        "cartao_511": cartao_511,
        "cartao_512": cartao_512,
        "cartao_513": cartao_513,
        "cartao_514": cartao_514,
        "cartao_515": cartao_515,
        "cartao_516": cartao_516,
        "cartao_517": cartao_517,
        "cartao_518": cartao_518,
        "cartao_519": cartao_519,
        "cartao_520": cartao_520,
        "cartao_521": cartao_521,
        "cartao_522": cartao_522,
        "cartao_523": cartao_523,
        "cartao_524": cartao_524,
        "cartao_525": cartao_525,
        "cartao_526": cartao_526,
        "cartao_527": cartao_527,
        "cartao_528": cartao_528,
        "cartao_529": cartao_529,
        "cartao_530": cartao_530,
        "cartao_531": cartao_531,
        "cartao_532": cartao_532,
        "cartao_533": cartao_533,
        "cartao_534": cartao_534,
        "cartao_535": cartao_535,
        "cartao_536": cartao_536,
        "cartao_537": cartao_537,
        "cartao_538": cartao_538,
        "cartao_539": cartao_539,
        "cartao_540": cartao_540,
        "cartao_541": cartao_541,
        "cartao_542": cartao_542,
        "cartao_543": cartao_543,
        "cartao_544": cartao_544,
        "cartao_545": cartao_545,
        "cartao_546": cartao_546,
        "cartao_547": cartao_547,
        "cartao_548": cartao_548,
        "cartao_549": cartao_549,
        "cartao_550": cartao_550,
        "cartao_551": cartao_551,
        "cartao_552": cartao_552,
        "cartao_553": cartao_553,
        "cartao_554": cartao_554,
        "cartao_555": cartao_555,
        "cartao_556": cartao_556,
        "cartao_557": cartao_557,
        "cartao_558": cartao_558,
        "cartao_559": cartao_559,
        "cartao_560": cartao_560,
        "cartao_561": cartao_561,
        "cartao_562": cartao_562,
        "cartao_563": cartao_563,
        "cartao_564": cartao_564,
        "cartao_565": cartao_565,
        "cartao_566": cartao_566,
        "cartao_567": cartao_567,
        "cartao_568": cartao_568,
        "cartao_569": cartao_569,
        "cartao_570": cartao_570,
        "cartao_571": cartao_571,
        "cartao_572": cartao_572,
        "cartao_573": cartao_573,
        "cartao_574": cartao_574,
        "cartao_575": cartao_575,
        "cartao_576": cartao_576,
        "cartao_577": cartao_577,
        "cartao_578": cartao_578,
        "cartao_579": cartao_579,
        "cartao_580": cartao_580,
        "cartao_581": cartao_581,
        "cartao_582": cartao_582,
        "cartao_583": cartao_583,
        "cartao_584": cartao_584,
        "cartao_585": cartao_585,
        "cartao_586": cartao_586,
        "cartao_587": cartao_587,
        "cartao_588": cartao_588,
        "cartao_589": cartao_589,
        "cartao_590": cartao_590,
        "cartao_591": cartao_591,
        "cartao_592": cartao_592,
        "cartao_593": cartao_593,
        "cartao_594": cartao_594,
        "cartao_595": cartao_595,
        "cartao_596": cartao_596,
        "cartao_597": cartao_597,
        "cartao_598": cartao_598,
        "cartao_599": cartao_599,
        "cartao_600": cartao_600,
        "cartao_601": cartao_601,
        "cartao_602": cartao_602,
        "cartao_603": cartao_603,
        "cartao_604": cartao_604,
        "cartao_605": cartao_605,
        "cartao_606": cartao_606,
        "cartao_607": cartao_607,
        "cartao_608": cartao_608,
        "cartao_609": cartao_609,
        "cartao_610": cartao_610,
        "cartao_611": cartao_611,
        "cartao_612": cartao_612,
        "cartao_613": cartao_613,
        "cartao_614": cartao_614,
        "cartao_615": cartao_615,
        "cartao_616": cartao_616,
        "cartao_617": cartao_617,
        "cartao_618": cartao_618,
        "cartao_619": cartao_619,
        "cartao_620": cartao_620,
        "cartao_621": cartao_621,
        "cartao_622": cartao_622,
        "cartao_623": cartao_623,
        "cartao_624": cartao_624,
        "cartao_625": cartao_625,
        "cartao_626": cartao_626,
        "cartao_627": cartao_627,
        "cartao_628": cartao_628,
        "cartao_629": cartao_629,
        "cartao_630": cartao_630,
        "cartao_631": cartao_631,
        "cartao_632": cartao_632,
        "cartao_633": cartao_633,
        "cartao_634": cartao_634,
        "cartao_635": cartao_635,
        "cartao_636": cartao_636,
        "cartao_637": cartao_637,
        "cartao_638": cartao_638,
        "cartao_639": cartao_639,
        "cartao_640": cartao_640,
        "cartao_641": cartao_641,
        "cartao_642": cartao_642,
        "cartao_643": cartao_643,
        "cartao_644": cartao_644,
        "cartao_645": cartao_645,
        "cartao_646": cartao_646,
        "cartao_647": cartao_647,
        "cartao_648": cartao_648,
        "cartao_649": cartao_649,
        "cartao_650": cartao_650,
        "cartao_651": cartao_651,
        "cartao_652": cartao_652,
        "cartao_653": cartao_653,
        "cartao_654": cartao_654,
        "cartao_655": cartao_655,
        "cartao_656": cartao_656,
        "cartao_657": cartao_657,
        "cartao_658": cartao_658,
        "cartao_659": cartao_659,
        "cartao_660": cartao_660,
        "cartao_661": cartao_661,
        "cartao_662": cartao_662,
        "cartao_663": cartao_663,
        "cartao_664": cartao_664,
        "cartao_665": cartao_665,
        "cartao_666": cartao_666,
        "cartao_667": cartao_667,
        "cartao_668": cartao_668,
        "cartao_669": cartao_669,
        "cartao_670": cartao_670,
        "cartao_671": cartao_671,
        "cartao_672": cartao_672,
        "cartao_673": cartao_673,
        "cartao_674": cartao_674,
        "cartao_675": cartao_675,
        "cartao_676": cartao_676,
        "cartao_677": cartao_677,
        "cartao_678": cartao_678,
        "cartao_679": cartao_679,
        "cartao_680": cartao_680,
        "cartao_681": cartao_681,
        "cartao_682": cartao_682,
        "cartao_683": cartao_683,
        "cartao_684": cartao_684,
        "cartao_685": cartao_685,
        "cartao_686": cartao_686,
        "cartao_687": cartao_687,
        "cartao_688": cartao_688,
        "cartao_689": cartao_689,
        "cartao_690": cartao_690,
        "cartao_691": cartao_691,
        "cartao_692": cartao_692,
        "cartao_693": cartao_693,
        "cartao_694": cartao_694,
        "cartao_695": cartao_695,
        "cartao_696": cartao_696,
        "cartao_697": cartao_697,
        "cartao_698": cartao_698,
        "cartao_699": cartao_699,
        "cartao_700": cartao_700,
        "cartao_701": cartao_701,
        "cartao_702": cartao_702,
        "cartao_703": cartao_703,
        "cartao_704": cartao_704,
        "cartao_705": cartao_705,
        "cartao_706": cartao_706,
        "cartao_707": cartao_707,
        "cartao_708": cartao_708,
        "cartao_709": cartao_709,
        "cartao_710": cartao_710,
        "cartao_711": cartao_711,
        "cartao_712": cartao_712,
        "cartao_713": cartao_713,
        "cartao_714": cartao_714,
        "cartao_715": cartao_715,
        "cartao_716": cartao_716,
        "cartao_717": cartao_717,
        "cartao_718": cartao_718,
        "cartao_719": cartao_719,
        "cartao_720": cartao_720,
        "cartao_721": cartao_721,
        "cartao_722": cartao_722,
        "cartao_723": cartao_723,
        "cartao_724": cartao_724,
        "cartao_725": cartao_725,
        "cartao_726": cartao_726,
        "cartao_727": cartao_727,
        "cartao_728": cartao_728,
        "cartao_729": cartao_729,
        "cartao_730": cartao_730,
        "cartao_731": cartao_731,
        "cartao_732": cartao_732,
        "cartao_733": cartao_733,
        "cartao_734": cartao_734,
        "cartao_735": cartao_735,
        "cartao_736": cartao_736,
        "cartao_737": cartao_737,
        "cartao_738": cartao_738,
        "cartao_739": cartao_739,
        "cartao_740": cartao_740,
        "cartao_741": cartao_741,
        "cartao_742": cartao_742,
        "cartao_743": cartao_743,
        "cartao_744": cartao_744,
        "cartao_745": cartao_745,
        "cartao_746": cartao_746,
        "cartao_747": cartao_747,
        "cartao_748": cartao_748,
        "cartao_749": cartao_749,
        "cartao_750": cartao_750,
        "cartao_751": cartao_751,
        "cartao_752": cartao_752,
        "cartao_753": cartao_753,
        "cartao_754": cartao_754,
        "cartao_755": cartao_755,
        "cartao_756": cartao_756,
        "cartao_757": cartao_757,
        "cartao_758": cartao_758,
        "cartao_759": cartao_759,
        "cartao_760": cartao_760,
        "cartao_761": cartao_761,
        "cartao_762": cartao_762,
        "cartao_763": cartao_763,
        "cartao_764": cartao_764,
        "cartao_765": cartao_765,
        "cartao_766": cartao_766,
        "cartao_767": cartao_767,
        "cartao_768": cartao_768,
        "cartao_769": cartao_769,
        "cartao_770": cartao_770,
        "cartao_771": cartao_771,
        "cartao_772": cartao_772,
        "cartao_773": cartao_773,
        "cartao_774": cartao_774,
        "cartao_775": cartao_775,
        "cartao_776": cartao_776,
        "cartao_777": cartao_777,
        "cartao_778": cartao_778,
        "cartao_779": cartao_779,
        "cartao_780": cartao_780,
        "cartao_781": cartao_781,
        "cartao_782": cartao_782,
        "cartao_783": cartao_783,
        "cartao_784": cartao_784,
        "cartao_785": cartao_785,
        "cartao_786": cartao_786,
        "cartao_787": cartao_787,
        "cartao_788": cartao_788,
        "cartao_789": cartao_789,
        "cartao_790": cartao_790,
        "cartao_791": cartao_791,
        "cartao_792": cartao_792,
        "cartao_793": cartao_793,
        "cartao_794": cartao_794,
        "cartao_795": cartao_795,
        "cartao_796": cartao_796,
        "cartao_797": cartao_797,
        "cartao_798": cartao_798,
        "cartao_799": cartao_799,
        "cartao_800": cartao_800,
        "cartao_801": cartao_801,
        "cartao_802": cartao_802,
        "cartao_803": cartao_803,
        "cartao_804": cartao_804,
        "cartao_805": cartao_805,
        "cartao_806": cartao_806,
        "cartao_807": cartao_807,
        "cartao_808": cartao_808,
        "cartao_809": cartao_809,
        "cartao_810": cartao_810,
        "cartao_811": cartao_811,
        "cartao_812": cartao_812,
        "cartao_813": cartao_813,
        "cartao_814": cartao_814,
        "cartao_815": cartao_815,
        "cartao_816": cartao_816,
        "cartao_817": cartao_817,
        "cartao_818": cartao_818,
        "cartao_819": cartao_819,
        "cartao_820": cartao_820,
        "cartao_821": cartao_821,
        "cartao_822": cartao_822,
        "cartao_823": cartao_823,
        "cartao_824": cartao_824,
        "cartao_825": cartao_825,
        "cartao_826": cartao_826,
        "cartao_827": cartao_827,
        "cartao_828": cartao_828,
        "cartao_829": cartao_829,
        "cartao_830": cartao_830,
        "cartao_831": cartao_831,
        "cartao_832": cartao_832,
        "cartao_833": cartao_833,
        "cartao_834": cartao_834,
        "cartao_835": cartao_835,
        "cartao_836": cartao_836,
        "cartao_837": cartao_837,
        "cartao_838": cartao_838,
        "cartao_839": cartao_839,
        "cartao_840": cartao_840,
        "cartao_841": cartao_841,
        "cartao_842": cartao_842,
        "cartao_843": cartao_843,
        "cartao_844": cartao_844,
        "cartao_845": cartao_845,
        "cartao_846": cartao_846,
        "cartao_847": cartao_847,
        "cartao_848": cartao_848,
        "cartao_849": cartao_849,
        "cartao_850": cartao_850,
        "cartao_851": cartao_851,
        "cartao_852": cartao_852,
        "cartao_853": cartao_853,
        "cartao_854": cartao_854,
        "cartao_855": cartao_855,
        "cartao_856": cartao_856,
        "cartao_857": cartao_857,
        "cartao_858": cartao_858,
        "cartao_859": cartao_859,
        "cartao_860": cartao_860,
        "cartao_861": cartao_861,
        "cartao_862": cartao_862,
        "cartao_863": cartao_863,
        "cartao_864": cartao_864,
        "cartao_865": cartao_865,
        "cartao_866": cartao_866,
        "cartao_867": cartao_867,
        "cartao_868": cartao_868,
        "cartao_869": cartao_869,
        "cartao_870": cartao_870,
        "cartao_871": cartao_871,
        "cartao_872": cartao_872,
        "cartao_873": cartao_873,
        "cartao_874": cartao_874,
        "cartao_875": cartao_875,
        "cartao_876": cartao_876,
        "cartao_877": cartao_877,
        "cartao_878": cartao_878,
        "cartao_879": cartao_879,
        "cartao_880": cartao_880,
        "cartao_881": cartao_881,
        "cartao_882": cartao_882,
        "cartao_883": cartao_883,
        "cartao_884": cartao_884,
        "cartao_885": cartao_885,
        "cartao_886": cartao_886,
        "cartao_887": cartao_887,
        "cartao_888": cartao_888,
        "cartao_889": cartao_889,
        "cartao_890": cartao_890,
        "cartao_891": cartao_891,
        "cartao_892": cartao_892,
        "cartao_893": cartao_893,
        "cartao_894": cartao_894,
        "cartao_895": cartao_895,
        "cartao_896": cartao_896,
        "cartao_897": cartao_897,
        "cartao_898": cartao_898,
        "cartao_899": cartao_899,
        "cartao_900": cartao_900,
        "cartao_901": cartao_901,
        "cartao_902": cartao_902,
        "cartao_903": cartao_903,
        "cartao_904": cartao_904,
        "cartao_905": cartao_905,
        "cartao_906": cartao_906,
        "cartao_907": cartao_907,
        "cartao_908": cartao_908,
        "cartao_909": cartao_909,
        "cartao_910": cartao_910,
        "cartao_911": cartao_911,
        "cartao_912": cartao_912,
        "cartao_913": cartao_913,
        "cartao_914": cartao_914,
        "cartao_915": cartao_915,
        "cartao_916": cartao_916,
        "cartao_917": cartao_917,
        "cartao_918": cartao_918,
        "cartao_919": cartao_919,
        "cartao_920": cartao_920,
        "cartao_921": cartao_921,
        "cartao_922": cartao_922,
        "cartao_923": cartao_923,
        "cartao_924": cartao_924,
        "cartao_925": cartao_925,
        "cartao_926": cartao_926,
        "cartao_927": cartao_927,
        "cartao_928": cartao_928,
        "cartao_929": cartao_929,
        "cartao_930": cartao_930,
        "cartao_931": cartao_931,
        "cartao_932": cartao_932,
        "cartao_933": cartao_933,
        "cartao_934": cartao_934,
        "cartao_935": cartao_935,
        "cartao_936": cartao_936,
        "cartao_937": cartao_937,
        "cartao_938": cartao_938,
        "cartao_939": cartao_939,
        "cartao_940": cartao_940,
        "cartao_941": cartao_941,
        "cartao_942": cartao_942,
        "cartao_943": cartao_943,
        "cartao_944": cartao_944,
        "cartao_945": cartao_945,
        "cartao_946": cartao_946,
        "cartao_947": cartao_947,
        "cartao_948": cartao_948,
        "cartao_949": cartao_949,
        "cartao_950": cartao_950,
        "cartao_951": cartao_951,
        "cartao_952": cartao_952,
        "cartao_953": cartao_953,
        "cartao_954": cartao_954,
        "cartao_955": cartao_955,
        "cartao_956": cartao_956,
        "cartao_957": cartao_957,
        "cartao_958": cartao_958,
        "cartao_959": cartao_959,
        "cartao_960": cartao_960,
        "cartao_961": cartao_961,
        "cartao_962": cartao_962,
        "cartao_963": cartao_963,
        "cartao_964": cartao_964,
        "cartao_965": cartao_965,
        "cartao_966": cartao_966,
        "cartao_967": cartao_967,
        "cartao_968": cartao_968,
        "cartao_969": cartao_969,
        "cartao_970": cartao_970,
        "cartao_971": cartao_971,
        "cartao_972": cartao_972,
        "cartao_973": cartao_973,
        "cartao_974": cartao_974,
        "cartao_975": cartao_975,
        "cartao_976": cartao_976,
        "cartao_977": cartao_977,
        "cartao_978": cartao_978,
        "cartao_979": cartao_979,
        "cartao_980": cartao_980,
        "cartao_981": cartao_981,
        "cartao_982": cartao_982,
        "cartao_983": cartao_983,
        "cartao_984": cartao_984,
        "cartao_985": cartao_985,
        "cartao_986": cartao_986,
        "cartao_987": cartao_987,
        "cartao_988": cartao_988,
        "cartao_989": cartao_989,
        "cartao_990": cartao_990,
        "cartao_991": cartao_991,
        "cartao_992": cartao_992,
        "cartao_993": cartao_993,
        "cartao_994": cartao_994,
        "cartao_995": cartao_995,
        "cartao_996": cartao_996,
        "cartao_997": cartao_997,
        "cartao_998": cartao_998,
        "cartao_999": cartao_999,

    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_apagar(request, pk=None):
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pk).delete()
    context = {
        'pedido': pedido,
    }
    return HttpResponseRedirect(reverse("em_sois_seccao_controlo_cartoes_acesso_magnetico"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_cartoes_acesso_magnetico_vinculado_imprimir(request, pk=None, pkk=None):
    hoje = timezone.now().date()
    vinculado = 1
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_interno_id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "vinculado": vinculado,
        "pedido": pedido,
        "pessoa_vinculada": pessoa_vinculada,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/pedido_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_seccao_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir(request, pk=None, pkk=None):
    hoje = timezone.now().date()
    nao_vinculado = 1
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_externo_id=pk)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    context = {
        "nao_vinculado": nao_vinculado,
        "pedido": pedido,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/sois/seccao/pedido_cartoes_acesso_magnetico/pedido_nao_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois, login_url='/acesso_negado/')
def em_sois_seccao_datas_relevantes(request):
    import datetime

    ano = request.GET.get("ano")
    mostrar_passados = request.GET.get("passados")

    if not ano:
        ano = datetime.date.today().year
    else:
        ano = int(ano)

    hoje = datetime.date.today()

    eventos = DatasRelevantes.objects.filter(
        data__year=ano
    )

    if not mostrar_passados:
        eventos = eventos.filter(data__gte=hoje)

    eventos = eventos.order_by("data")

    anos = list(range(2026, datetime.date.today().year + 11))

    context = {
        "eventos": eventos,
        "anos": anos,
        "ano": ano,
        "mostrar_passados": mostrar_passados,
        "hoje": hoje
    }

    return render(
        request,
        'gestao/em/sois/seccao/datas_relevantes/index.html',
        context
    )


@login_required
def em_sois_datas_relevantes_modal(request):
    id_evento = request.GET.get("id")

    evento = None

    if id_evento:
        evento = DatasRelevantes.objects.get(id=id_evento)

    context = {
        "evento": evento
    }

    return render(
        request,
        "gestao/em/sois/seccao/datas_relevantes/modal_datas_relevantes.html",
        context
    )


@login_required
def em_sois_datas_relevantes_gravar(request):
    id_evento = request.POST.get("id")

    if id_evento:
        evento = DatasRelevantes.objects.get(id=id_evento)
    else:
        evento = DatasRelevantes()

    evento.data = request.POST.get("data")
    evento.evento = request.POST.get("evento")
    evento.descricao = request.POST.get("descricao")

    evento.save()

    return JsonResponse({"success": True})


@login_required
def em_sois_datas_relevantes_apagar(request, id):
    evento = DatasRelevantes.objects.get(id=id)

    evento.delete()

    return JsonResponse({"success": True})


# SOIS MULTIMÉDIA

def _get_foto_url(foto_field):
    if foto_field:
        try:
            return foto_field.url
        except Exception:
            return None
    return None


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos(request):
    pessoas = (
        PessoaVinculada.objects.filter(
            Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            ),
            conta_administrativa=False,
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_foto',
        )
        .distinct()
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    pessoas_lista = []
    for pessoa in pessoas:
        foto_obj = getattr(pessoa.user, 'pessoa_vinculada_foto', None)

        pessoas_lista.append({
            'id': pessoa.id,
            'pessoa': pessoa,
            'foto_url': _get_foto_url(foto_obj.foto) if foto_obj else None,
            'foto_lateral_url': _get_foto_url(foto_obj.foto_lateral) if foto_obj else None,
            'subunidade_abreviatura_interna': (
                pessoa.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna
                if getattr(pessoa.user, 'pessoa_vinculada_colocacao', None)
                   and pessoa.user.pessoa_vinculada_colocacao.subunidade
                else ''
            )
        })

    context = {
        'pessoas': pessoas_lista,
    }
    return render(request, 'gestao/em/sois/multimedia/pessoas_fotos/pessoas_fotos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos_modal(request, pessoa_id):
    pessoa = get_object_or_404(
        PessoaVinculada.objects.select_related(
            'user',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        ),
        pk=pessoa_id
    )

    foto_obj, _ = PessoaVinculadaFoto.objects.get_or_create(user=pessoa.user)

    form = PessoaVinculadaFotoForm(instance=foto_obj)

    html = render_to_string(
        'gestao/em/sois/multimedia/pessoas_fotos/modal_editar_fotos.html',
        {
            'pessoa': pessoa,
            'foto_obj': foto_obj,
            'form': form,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos_guardar(request, pessoa_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'erro': 'Método inválido.'}, status=405)

    pessoa = get_object_or_404(PessoaVinculada, pk=pessoa_id)
    foto_obj, _ = PessoaVinculadaFoto.objects.get_or_create(user=pessoa.user)

    form = PessoaVinculadaFotoForm(request.POST, request.FILES, instance=foto_obj)

    if form.is_valid():
        form.save()

        foto_url = _get_foto_url(foto_obj.foto)
        foto_lateral_url = _get_foto_url(foto_obj.foto_lateral)

        return JsonResponse({
            'success': True,
            'message': 'Fotos atualizadas com sucesso.',
            'foto_url': foto_url,
            'foto_lateral_url': foto_lateral_url,
        })

    html = render_to_string(
        'gestao/em/sois/multimedia/pessoas_fotos/modal_editar_fotos.html',
        {
            'pessoa': pessoa,
            'foto_obj': foto_obj,
            'form': form,
        },
        request=request
    )

    return JsonResponse({
        'success': False,
        'html': html,
    }, status=400)
