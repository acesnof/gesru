from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from django.db.models import Sum
from datetime import timedelta


# Início
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be(request):
    return render(request, 'gestao/be/index.html')


# SECRETARIA


# SECRETARIA - DASHBOARD

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria(request):
    return render(request, 'gestao/be/secretaria/index.html')


# SECRETARIA - PESSOAS VINCULADAS

# Pessoas Vinculadas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_pessoas_vinculadas_ativas(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))

    )
    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/be/secretaria/pessoas_vinculadas/lista.html', context)


# Pessoas Vinculadas - Adidos - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_pessoas_vinculadas_adidos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
        |
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
    )
    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/be/secretaria/pessoas_vinculadas/adidos/lista.html', context)


# Pessoas Vinculadas - Alterar Password
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_pessoas_vinculadas_alterar_password(request, pk=None):
    context = {}
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['user'] = get_object_or_404(User, id=pk)
    user = get_object_or_404(User, id=pk)
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST, instance=user)
        context['form'] = form
        if form.is_valid():
            form.save()
            messages.success(request, 'Password alterada com sucesso!')
            return HttpResponseRedirect(reverse("be_pessoas_vinculadas_ativas"))
        else:
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/alterar_password.html',
                          context)
    else:
        form = ChangePasswordForm(instance=user)
        context['form'] = form
        return render(request, 'gestao/be/secretaria/pessoas_vinculadas/alterar_password.html',
                      context)


# Pessoas Vinculadas - Detalhe
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_pessoas_vinculadas_detalhe(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/detalhe.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/geral/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_geral_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("be_dados_biograficos_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                      context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_identificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_identificacao_editar(request, pk=None):
    lista_antiguidades = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
    )
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_identificacao = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaIdentificacaoForm(request.POST, instance=pessoa_vinculada_identificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos de identificação editados com sucesso!')
            return HttpResponseRedirect(reverse("be_dados_biograficos_identificacao", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaIdentificacaoForm(instance=pessoa_vinculada_identificacao)
        context = {
            'lista_antiguidades': lista_antiguidades,
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                      context)


# Pessoas Vinculadas - Dados Biográficos - Foto

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_foto(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/foto/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Foto - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_foto_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_foto = get_object_or_404(PessoaVinculadaFoto, id=pk)
    form = PessoaVinculadaFotoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_foto)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Foto editada com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_foto", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/foto/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_filiacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/filiacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_filiacao_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_filiacao = get_object_or_404(PessoaVinculadaFiliacao, id=pk)
    form = PessoaVinculadaFiliacaoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_filiacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Filiação editada com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_filiacao", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/filiacao/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_naturalidade(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/naturalidade/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_naturalidade_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, id=pk)
    form = PessoaVinculadaNaturalidadeForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_naturalidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Naturalidade editada com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_naturalidade", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/naturalidade/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_estado_civil(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/estado_civil/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_estado_civil_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_estado_civil = get_object_or_404(PessoaVinculadaEstadoCivil, id=pk)
    form = PessoaVinculadaEstadoCivilForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_estado_civil)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado Civil editado com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_estado_civil", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/estado_civil/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_descendentes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['pessoa_vinculada_descendentes'] = PessoaVinculadaDescendentes.objects.filter(user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/lista.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_descendentes_adicionar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente adicionado com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "user": user,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/adicionar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_descendentes_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_descendentes = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_descendentes)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente editado com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_descendentes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_descendente = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)

    if request.method == 'POST':
        pessoa_vinculada_descendente.delete()
        messages.success(request, 'Descendente apagado com sucesso!')

        return HttpResponseRedirect(reverse("be_dados_biograficos_descendentes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "pessoa_vinculada": pessoa_vinculada,
            "pessoa_vinculada_descendente": pessoa_vinculada_descendente,
        }
    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/apagar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_residencia(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/residencia/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_residencia_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, id=pk)
    form = PessoaVinculadaResidenciaForm(request.POST or None, request.FILES or None,
                                         instance=pessoa_vinculada_residencia)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Residência editada com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_residencia", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/residencia/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_contactos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/contactos/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_contactos_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, id=pk)
    form = PessoaVinculadaContactosForm(request.POST or None, request.FILES or None,
                                        instance=pessoa_vinculada_contactos)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Contactos editados com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_contactos", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/contactos/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_dados_biograficos_outros_dados(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/outros_dados/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_dados_biograficos_outros_dados_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, id=pk)
    form = PessoaVinculadaOutrosDadosForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Outros dados editados com sucesso!')
        return HttpResponseRedirect(reverse("be_dados_biograficos_outros_dados", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
    }

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/dados_biograficos/outros_dados/editar.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_colocacao_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/colocacao/geral/index.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_colocacao_geral_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("be_colocacao_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/colocacao/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/colocacao/geral/editar.html',
                      context)


# Pessoas Vinculadas - Colocação - Funções

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_colocacao_funcoes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/colocacao/funcoes/index.html',
                  context)


# Pessoas Vinculadas - Colocação - Funções - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_colocacao_funcoes_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_funcoes = get_object_or_404(PessoaVinculadaColocacaoFuncoes, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoFuncoesForm(request.POST, instance=pessoa_vinculada_colocacao_funcoes)
        if form.is_valid():
            form.save()
            messages.success(request, 'Função(ões) editada(s)com sucesso!')
            return HttpResponseRedirect(reverse("be_colocacao_funcoes", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/colocacao/funcoes/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoFuncoesForm(instance=pessoa_vinculada_colocacao_funcoes)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/colocacao/funcoes/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_carreira_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/carreira/geral/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_carreira_geral_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_geral = get_object_or_404(PessoaVinculadaCarreiraGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraGeralForm(request.POST, instance=pessoa_vinculada_carreira_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos gerais da carreira editados com sucesso!')
            return HttpResponseRedirect(reverse("be_carreira_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/carreira/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraGeralForm(instance=pessoa_vinculada_carreira_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/carreira/geral/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Qualificação

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_carreira_qualificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/carreira/qualificacao/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Qualificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_carreira_qualificacao_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraQualificacaoForm(request.POST, instance=pessoa_vinculada_carreira_qualificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Qualificação editada com sucesso!')
            return HttpResponseRedirect(reverse("be_carreira_qualificacao", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
            }
            return render(request,
                          'gestao/be/secretaria/pessoas_vinculadas/carreira/qualificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/be/secretaria/pessoas_vinculadas/carreira/qualificacao/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Cursos

@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_carreira_cursos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['carreira_cursos'] = PessoaVinculadaCarreiraCursos.objects.filter(user_id=pk)

    return render(request,
                  'gestao/be/secretaria/pessoas_vinculadas/carreira/cursos/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Cursos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_carreira_cursos_adicionar(request, pk=None):
    carreira_cursos = PessoaVinculadaCarreiraCursos.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("be_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_cursos": carreira_cursos,
    }

    return render(request, 'gestao/be/secretaria/pessoas_vinculadas/carreira/cursos/adicionar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_carreira_cursos_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, instance=carreira_cursos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("be_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        "carreira_cursos": carreira_cursos,
        "form": form,
    }

    return render(request, 'gestao/be/secretaria/pessoas_vinculadas/carreira/cursos/editar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_be_adj_cmdt, login_url='/acesso_negado/')
def be_carreira_cursos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)

    if request.method == 'POST':
        carreira_cursos.delete()
        messages.success(request, 'Curso apagado com sucesso!')

        return HttpResponseRedirect(reverse("be_carreira_cursos", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "carreira_cursos": carreira_cursos,
        }

    return render(request, 'gestao/be/secretaria/pessoas_vinculadas/carreira/cursos/apagar.html', context)


# ALIMENTAÇÃO DA SUBUNIDADE

# Alimentação
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_alimentacao(request):
    contas_administrativas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=True)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    context = {
        'contas_administrativas': contas_administrativas,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/index.html', context)


# Alimentação - Controlo de Marcações - Semanas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas(request):
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(semana__data_fim__gte=timezone.now()))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/lista.html', context)


# Alimentação - Controlo de Marcações - Semanas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_global(request):
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.all()
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/lista_global.html', context)


# Alimentação - Marcações Semanais - Dia 1
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_um(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/um.html', context)


# Alimentação - Marcações Semanais - Dia 2
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_dois(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/dois.html', context)


# Alimentação - Marcações Semanais - Dia 3
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_tres(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/tres.html', context)


# Alimentação - Marcações Semanais - Dia 4
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_quatro(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/quatro.html', context)


# Alimentação - Marcações Semanais - Dia 5
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_cinco(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/cinco.html', context)


# Alimentação - Marcações Semanais - Dia 6
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_seis(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/seis.html', context)


# Alimentação - Marcações Semanais - Dia 7
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_secretaria_controlo_marcacoes_semanas_dia_sete(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
        &
        (
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE"))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_marcacoes/semanas/dias/sete.html', context)


# ALIMENTAÇÃO INDIVIDUAL DAS PESSOAS DA SUBUNIDADE

# Alimentação - Controlo Semanal
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana__data_fim__gte=timezone.now()) & Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/individual/lista.html', context)


# Alimentação - Controlo Semanal - Global
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_global(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/individual/lista_global.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_marcacao(request, pk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None,
                                            initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal efetuada com sucesso!')
        return HttpResponseRedirect(
            reverse("be_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        'user': user,
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/individual/marcacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_marcacao_editar(request, pk=None, pkk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    marcacao_semanal = get_object_or_404(AlimentacaoMarcacoesSemanais, id=pkk)

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None, instance=marcacao_semanal)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    if user.id == marcacao_semanal.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal editada com sucesso!')
        return HttpResponseRedirect(
            reverse("be_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        "user": user,
        "form": form,
        "marcacao_semanal": marcacao_semanal,
        "controlo_semanal": controlo_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/individual/marcacao_editar.html',
                  context)


# MARCAÇÃO COLETIVA DE REFEIÇÕES - CONTA ADMINISTRATIVA

# Alimentação - Controlo Semanal - Coletivo
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_coletivo(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana__data_fim__gte=timezone.now()) & Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/coletivo/lista.html', context)


# Alimentação - Controlo Semanal - Coletivo - Global
@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_coletivo_global(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/coletivo/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_coletivo_marcacao(request, pk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)
    fim_de_semana_ou_feriado_data_inicio = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_um__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_dois__in=feriados) | Q(data_inicio_mais_dois__week_day=1) | Q(data_inicio_mais_dois__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_tres__in=feriados) | Q(data_inicio_mais_tres__week_day=1) | Q(data_inicio_mais_tres__week_day=2)))
    fim_de_semana_ou_feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_quatro__in=feriados) | Q(data_inicio_mais_quatro__week_day=5) | Q(data_inicio_mais_quatro__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_cinco__in=feriados) | Q(data_inicio_mais_cinco__week_day=1) | Q(data_inicio_mais_cinco__week_day=7)))
    fim_de_semana_ou_feriado_data_fim = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_fim__in=feriados) | Q(data_fim__week_day=1) | Q(data_fim__week_day=7)))

    form = AlimentacaoMarcacoesSemanaisColetivasForm(request.POST or None, request.FILES or None,
                                                     initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal coletiva efetuada com sucesso!')
        return HttpResponseRedirect(
            reverse("be_alimentacao_controlo_semanal_coletivo_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        'user': user,
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "fim_de_semana_ou_feriado_data_inicio": fim_de_semana_ou_feriado_data_inicio,
        "fim_de_semana_ou_feriado_data_inicio_mais_um": fim_de_semana_ou_feriado_data_inicio_mais_um,
        "fim_de_semana_ou_feriado_data_inicio_mais_dois": fim_de_semana_ou_feriado_data_inicio_mais_dois,
        "fim_de_semana_ou_feriado_data_inicio_mais_tres": fim_de_semana_ou_feriado_data_inicio_mais_tres,
        "fim_de_semana_ou_feriado_data_inicio_mais_quatro": fim_de_semana_ou_feriado_data_inicio_mais_quatro,
        "fim_de_semana_ou_feriado_data_inicio_mais_cinco": fim_de_semana_ou_feriado_data_inicio_mais_cinco,
        "fim_de_semana_ou_feriado_data_fim": fim_de_semana_ou_feriado_data_fim,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/coletivo/marcacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_be_secretaria, login_url='/acesso_negado/')
def be_alimentacao_controlo_semanal_coletivo_marcacao_editar(request, pk=None, pkk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    marcacao_semanal = get_object_or_404(AlimentacaoMarcacoesSemanaisColetivas, id=pkk)
    form = AlimentacaoMarcacoesSemanaisColetivasForm(request.POST or None, request.FILES or None,
                                                     instance=marcacao_semanal)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)
    fim_de_semana_ou_feriado_data_inicio = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_um__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_dois__in=feriados) | Q(data_inicio_mais_dois__week_day=1) | Q(data_inicio_mais_dois__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_tres__in=feriados) | Q(data_inicio_mais_tres__week_day=1) | Q(data_inicio_mais_tres__week_day=2)))
    fim_de_semana_ou_feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_quatro__in=feriados) | Q(data_inicio_mais_quatro__week_day=5) | Q(data_inicio_mais_quatro__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_inicio_mais_cinco__in=feriados) | Q(data_inicio_mais_cinco__week_day=1) | Q(data_inicio_mais_cinco__week_day=7)))
    fim_de_semana_ou_feriado_data_fim = AlimentacaoSemanas.objects.filter(Q(id=pk) & (Q(data_fim__in=feriados) | Q(data_fim__week_day=1) | Q(data_fim__week_day=7)))

    if user.id == marcacao_semanal.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal editada com sucesso!')
        return HttpResponseRedirect(
            reverse("be_alimentacao_controlo_semanal_coletivo_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        "user": user,
        "form": form,
        "marcacao_semanal": marcacao_semanal,
        "controlo_semanal": controlo_semanal,

        "fim_de_semana_ou_feriado_data_inicio": fim_de_semana_ou_feriado_data_inicio,
        "fim_de_semana_ou_feriado_data_inicio_mais_um": fim_de_semana_ou_feriado_data_inicio_mais_um,
        "fim_de_semana_ou_feriado_data_inicio_mais_dois": fim_de_semana_ou_feriado_data_inicio_mais_dois,
        "fim_de_semana_ou_feriado_data_inicio_mais_tres": fim_de_semana_ou_feriado_data_inicio_mais_tres,
        "fim_de_semana_ou_feriado_data_inicio_mais_quatro": fim_de_semana_ou_feriado_data_inicio_mais_quatro,
        "fim_de_semana_ou_feriado_data_inicio_mais_cinco": fim_de_semana_ou_feriado_data_inicio_mais_cinco,
        "fim_de_semana_ou_feriado_data_fim": fim_de_semana_ou_feriado_data_fim,
    }

    return render(request, 'gestao/be/secretaria/alimentacao/controlo_semanal/coletivo/marcacao_editar.html',
                  context)
