from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q, Count, F, Max
from django.db.models import Sum
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse

# PRS - Secção de Alimentação
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim(request):
    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/index.html')


# PRS - Secção de Alimentação - Alimentação
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alimentacao(request):
    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/index.html')


# PRS - Secção de Alimentação - Alimentação - Controlo Semanal
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_semanal(request):
    alimentacao_semanas = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))

    context = {
        "alimentacao_semanas": alimentacao_semanas,
    }

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_semanal/lista.html',
                  context)


# PRS - Secção de Alimentação - Alimentação - Controlo Semanal - Global
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_semanal_global(request):
    alimentacao_semanas = AlimentacaoSemanas.objects.all()

    context = {
        "alimentacao_semanas": alimentacao_semanas,
    }

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_semanal/lista_global.html',
                  context)


# PRS - Secção de Alimentação - Alimentação - Controlo Semanal - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_semanal_adicionar(request):
    form = AlimentacaoSemanasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Semana adicionada com sucesso!')
        return HttpResponseRedirect(reverse("ccs_prs_secalim_alim_controlo_semanal"))

    context = {
        "form": form,
    }

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_semanal/adicionar.html',
                  context)


# PRS - Secção de Alimentação - Alimentação - Controlo Semanal - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_semanal_editar(request, pk=None):
    semana = get_object_or_404(AlimentacaoSemanas, id=pk)
    form = AlimentacaoSemanasForm(request.POST or None, request.FILES or None, instance=semana)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Semana editada com sucesso!')
        return HttpResponseRedirect(reverse("ccs_prs_secalim_alim_controlo_semanal"))

    context = {
        "semana": semana,
        "form": form,
    }

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_semanal/editar.html',
                  context)


# PRS - Secção de Alimentação - Alimentação - Controlo Semanal - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_semanal_apagar(request, pk=None):
    semana = get_object_or_404(AlimentacaoSemanas, id=pk)

    if request.method == 'POST':
        semana.delete()
        messages.success(request, 'Semana apagada com sucesso!')

        return HttpResponseRedirect(reverse("ccs_prs_secalim_alim_controlo_semanal"))
    else:
        context = {
            "semana": semana,
        }
    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_semanal/apagar.html',
                  context)


# Secção de Alimentação - Alimentação - Controlo de Marcações - Semanas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas(request):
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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/lista.html',
                  context)


# Secção de Alimentação - Alimentação - Controlo de Marcações - Semanas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_global(request):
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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/lista_global.html',
                  context)


# Alimentação - Marcações Semanais - Dia 1
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_um(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/um.html',
                  context)


# Alimentação - Marcações Semanais - Dia 2
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_dois(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/dois.html',
                  context)


# Alimentação - Marcações Semanais - Dia 3
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_tres(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/tres.html',
                  context)


# Alimentação - Marcações Semanais - Dia 4
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_quatro(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/quatro.html',
                  context)


# Alimentação - Marcações Semanais - Dia 5
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_cinco(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/cinco.html',
                  context)


# Alimentação - Marcações Semanais - Dia 6
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_seis(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/seis.html',
                  context)


# Alimentação - Marcações Semanais - Dia 7
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_sete(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk)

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

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/dias/sete.html',
                  context)


# Pedido Alimentação

@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def rtm_alimentacao_pedido(request):
    data = request.GET.get('data')

    hoje = timezone.now()
    semana_atual = hoje.strftime("%V")

    data_convertida = timezone.now()

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    dia_um = data_convertida
    dia_dois = data_convertida + timedelta(days=1)
    dia_tres = data_convertida + timedelta(days=2)
    dia_quatro = data_convertida + timedelta(days=3)
    dia_cinco = data_convertida + timedelta(days=4)
    dia_seis = data_convertida + timedelta(days=5)
    dia_sete = data_convertida + timedelta(days=6)

    dia_um_data = dia_um.date()
    dia_dois_data = dia_dois.date()
    dia_tres_data = dia_tres.date()
    dia_quatro_data = dia_quatro.date()
    dia_cinco_data = dia_cinco.date()
    dia_seis_data = dia_seis.date()
    dia_sete_data = dia_sete.date()

    dia_feriado_um = dia_um_data in feriados
    dia_feriado_dois = dia_dois_data in feriados
    dia_feriado_tres = dia_tres_data in feriados
    dia_feriado_quatro = dia_quatro_data in feriados
    dia_feriado_cinco = dia_cinco_data in feriados
    dia_feriado_seis = dia_seis_data in feriados
    dia_feriado_sete = dia_sete_data in feriados

    atividade_reduzida_um = (dia_um_data.isoweekday() == 6 or dia_um_data.isoweekday() == 7) or dia_feriado_um
    atividade_reduzida_dois = (dia_dois_data.isoweekday() == 6 or dia_dois_data.isoweekday() == 7) or dia_feriado_dois
    atividade_reduzida_tres = (dia_tres_data.isoweekday() == 6 or dia_tres_data.isoweekday() == 7) or dia_feriado_tres
    atividade_reduzida_quatro = (dia_quatro_data.isoweekday() == 6 or dia_quatro_data.isoweekday() == 7) or dia_feriado_quatro
    atividade_reduzida_cinco = (dia_cinco_data.isoweekday() == 6 or dia_cinco_data.isoweekday() == 7) or dia_feriado_cinco
    atividade_reduzida_seis = (dia_seis_data.isoweekday() == 6 or dia_seis_data.isoweekday() == 7) or dia_feriado_seis
    atividade_reduzida_sete = (dia_sete_data.isoweekday() == 6 or dia_sete_data.isoweekday() == 7) or dia_feriado_sete

    dia_um_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
    ).count()

    dia_um_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
    ).count()

    dia_um_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
    ).count()

    dia_um_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
    ).count()

    dia_um_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
    ).count()

    dia_um_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
    ).count()

    dia_um_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
    ).count()

    dia_um_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_um_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_um_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_um_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_um_total_inst_form = dia_um_oficiais_direito_alimentacao + dia_um_sargentos_direito_alimentacao + dia_um_pracas_direito_alimentacao
    dia_um_total_curso_estagio = dia_um_ccs_nr_oficiais_efetivos_curso_estagio + dia_um_ccs_nr_sargentos_efetivos_curso_estagio + dia_um_ccs_nr_pracas_efetivos_curso_estagio + dia_um_ccs_nr_civis_efetivos_curso_estagio

    dia_um_refeicoes_restante_efetivo_oficiais = dia_um_ccs_nr_oficiais_efetivos_presentes - dia_um_oficiais_direito_alimentacao - dia_um_ccs_nr_oficiais_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_sargentos = dia_um_ccs_nr_sargentos_efetivos_presentes - dia_um_sargentos_direito_alimentacao - dia_um_ccs_nr_sargentos_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_pracas = dia_um_ccs_nr_pracas_efetivos_presentes - dia_um_pracas_direito_alimentacao - dia_um_ccs_nr_pracas_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_civis = dia_um_ccs_nr_civis_efetivos_presentes - dia_um_ccs_nr_civis_efetivos_curso_estagio
    dia_um_total_restante_efetivo = dia_um_refeicoes_restante_efetivo_oficiais + dia_um_refeicoes_restante_efetivo_sargentos + dia_um_refeicoes_restante_efetivo_pracas + dia_um_refeicoes_restante_efetivo_civis

    dia_um_refeicoes_total_oficiais = dia_um_refeicoes_restante_efetivo_oficiais + dia_um_oficiais_direito_alimentacao + dia_um_ccs_nr_oficiais_efetivos_curso_estagio
    dia_um_refeicoes_total_sargentos = dia_um_refeicoes_restante_efetivo_sargentos + dia_um_sargentos_direito_alimentacao + dia_um_ccs_nr_sargentos_efetivos_curso_estagio
    dia_um_refeicoes_total_pracas = dia_um_refeicoes_restante_efetivo_pracas + dia_um_pracas_direito_alimentacao + dia_um_ccs_nr_pracas_efetivos_curso_estagio
    dia_um_refeicoes_total_civis = dia_um_refeicoes_restante_efetivo_civis + dia_um_ccs_nr_civis_efetivos_curso_estagio

    dia_um_refeicoes_totais_efetivo = dia_um_refeicoes_total_oficiais + dia_um_refeicoes_total_sargentos + dia_um_refeicoes_total_pracas + dia_um_refeicoes_total_civis

    dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_um_atividade_reduzida_refeicoes_total_oficiais = dia_um_oficiais_direito_alimentacao + dia_um_ccs_nr_oficiais_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_sargentos = dia_um_sargentos_direito_alimentacao + dia_um_ccs_nr_sargentos_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_pracas = dia_um_pracas_direito_alimentacao + dia_um_ccs_nr_pracas_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_civis = dia_um_ccs_nr_civis_efetivos_curso_estagio

    dia_um_atividade_reduzida_refeicoes_totais_efetivo = dia_um_atividade_reduzida_refeicoes_total_oficiais + dia_um_atividade_reduzida_refeicoes_total_sargentos + dia_um_atividade_reduzida_refeicoes_total_pracas + dia_um_atividade_reduzida_refeicoes_total_civis

    dia_dois_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
    ).count()

    dia_dois_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
    ).count()

    dia_dois_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
    ).count()

    dia_dois_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
    ).count()

    dia_dois_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
    ).count()

    dia_dois_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
    ).count()

    dia_dois_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
    ).count()

    dia_dois_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_dois_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_dois_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_dois_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_dois_total_inst_form = dia_dois_oficiais_direito_alimentacao + dia_dois_sargentos_direito_alimentacao + dia_dois_pracas_direito_alimentacao
    dia_dois_total_curso_estagio = dia_dois_ccs_nr_oficiais_efetivos_curso_estagio + dia_dois_ccs_nr_sargentos_efetivos_curso_estagio + dia_dois_ccs_nr_pracas_efetivos_curso_estagio + dia_dois_ccs_nr_civis_efetivos_curso_estagio

    dia_dois_refeicoes_restante_efetivo_oficiais = dia_dois_ccs_nr_oficiais_efetivos_presentes - dia_dois_oficiais_direito_alimentacao - dia_dois_ccs_nr_oficiais_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_sargentos = dia_dois_ccs_nr_sargentos_efetivos_presentes - dia_dois_sargentos_direito_alimentacao - dia_dois_ccs_nr_sargentos_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_pracas = dia_dois_ccs_nr_pracas_efetivos_presentes - dia_dois_pracas_direito_alimentacao - dia_dois_ccs_nr_pracas_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_civis = dia_dois_ccs_nr_civis_efetivos_presentes - dia_dois_ccs_nr_civis_efetivos_curso_estagio
    dia_dois_total_restante_efetivo = dia_dois_refeicoes_restante_efetivo_oficiais + dia_dois_refeicoes_restante_efetivo_sargentos + dia_dois_refeicoes_restante_efetivo_pracas + dia_dois_refeicoes_restante_efetivo_civis

    dia_dois_refeicoes_total_oficiais = dia_dois_refeicoes_restante_efetivo_oficiais + dia_dois_oficiais_direito_alimentacao + dia_dois_ccs_nr_oficiais_efetivos_curso_estagio
    dia_dois_refeicoes_total_sargentos = dia_dois_refeicoes_restante_efetivo_sargentos + dia_dois_sargentos_direito_alimentacao + dia_dois_ccs_nr_sargentos_efetivos_curso_estagio
    dia_dois_refeicoes_total_pracas = dia_dois_refeicoes_restante_efetivo_pracas + dia_dois_pracas_direito_alimentacao + dia_dois_ccs_nr_pracas_efetivos_curso_estagio
    dia_dois_refeicoes_total_civis = dia_dois_refeicoes_restante_efetivo_civis + dia_dois_ccs_nr_civis_efetivos_curso_estagio

    dia_dois_refeicoes_totais_efetivo = dia_dois_refeicoes_total_oficiais + dia_dois_refeicoes_total_sargentos + dia_dois_refeicoes_total_pracas + dia_dois_refeicoes_total_civis

    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_dois_atividade_reduzida_refeicoes_total_oficiais = dia_dois_oficiais_direito_alimentacao + dia_dois_ccs_nr_oficiais_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_sargentos = dia_dois_sargentos_direito_alimentacao + dia_dois_ccs_nr_sargentos_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_pracas = dia_dois_pracas_direito_alimentacao + dia_dois_ccs_nr_pracas_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_civis = dia_dois_ccs_nr_civis_efetivos_curso_estagio

    dia_dois_atividade_reduzida_refeicoes_totais_efetivo = dia_dois_atividade_reduzida_refeicoes_total_oficiais + dia_dois_atividade_reduzida_refeicoes_total_sargentos + dia_dois_atividade_reduzida_refeicoes_total_pracas + dia_dois_atividade_reduzida_refeicoes_total_civis

    dia_tres_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
    ).count()

    dia_tres_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
    ).count()

    dia_tres_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
    ).count()

    dia_tres_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
    ).count()

    dia_tres_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
    ).count()

    dia_tres_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
    ).count()

    dia_tres_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
    ).count()

    dia_tres_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_tres_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_tres_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_tres_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_tres_total_inst_form = dia_tres_oficiais_direito_alimentacao + dia_tres_sargentos_direito_alimentacao + dia_tres_pracas_direito_alimentacao
    dia_tres_total_curso_estagio = dia_tres_ccs_nr_oficiais_efetivos_curso_estagio + dia_tres_ccs_nr_sargentos_efetivos_curso_estagio + dia_tres_ccs_nr_pracas_efetivos_curso_estagio + dia_tres_ccs_nr_civis_efetivos_curso_estagio

    dia_tres_refeicoes_restante_efetivo_oficiais = dia_tres_ccs_nr_oficiais_efetivos_presentes - dia_tres_oficiais_direito_alimentacao - dia_tres_ccs_nr_oficiais_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_sargentos = dia_tres_ccs_nr_sargentos_efetivos_presentes - dia_tres_sargentos_direito_alimentacao - dia_tres_ccs_nr_sargentos_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_pracas = dia_tres_ccs_nr_pracas_efetivos_presentes - dia_tres_pracas_direito_alimentacao - dia_tres_ccs_nr_pracas_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_civis = dia_tres_ccs_nr_civis_efetivos_presentes - dia_tres_ccs_nr_civis_efetivos_curso_estagio
    dia_tres_total_restante_efetivo = dia_tres_refeicoes_restante_efetivo_oficiais + dia_tres_refeicoes_restante_efetivo_sargentos + dia_tres_refeicoes_restante_efetivo_pracas + dia_tres_refeicoes_restante_efetivo_civis

    dia_tres_refeicoes_total_oficiais = dia_tres_refeicoes_restante_efetivo_oficiais + dia_tres_oficiais_direito_alimentacao + dia_tres_ccs_nr_oficiais_efetivos_curso_estagio
    dia_tres_refeicoes_total_sargentos = dia_tres_refeicoes_restante_efetivo_sargentos + dia_tres_sargentos_direito_alimentacao + dia_tres_ccs_nr_sargentos_efetivos_curso_estagio
    dia_tres_refeicoes_total_pracas = dia_tres_refeicoes_restante_efetivo_pracas + dia_tres_pracas_direito_alimentacao + dia_tres_ccs_nr_pracas_efetivos_curso_estagio
    dia_tres_refeicoes_total_civis = dia_tres_refeicoes_restante_efetivo_civis + dia_tres_ccs_nr_civis_efetivos_curso_estagio

    dia_tres_refeicoes_totais_efetivo = dia_tres_refeicoes_total_oficiais + dia_tres_refeicoes_total_sargentos + dia_tres_refeicoes_total_pracas + dia_tres_refeicoes_total_civis

    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_tres_atividade_reduzida_refeicoes_total_oficiais = dia_tres_oficiais_direito_alimentacao + dia_tres_ccs_nr_oficiais_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_sargentos = dia_tres_sargentos_direito_alimentacao + dia_tres_ccs_nr_sargentos_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_pracas = dia_tres_pracas_direito_alimentacao + dia_tres_ccs_nr_pracas_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_civis = dia_tres_ccs_nr_civis_efetivos_curso_estagio

    dia_tres_atividade_reduzida_refeicoes_totais_efetivo = dia_tres_atividade_reduzida_refeicoes_total_oficiais + dia_tres_atividade_reduzida_refeicoes_total_sargentos + dia_tres_atividade_reduzida_refeicoes_total_pracas + dia_tres_atividade_reduzida_refeicoes_total_civis

    dia_quatro_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
    ).count()

    dia_quatro_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
    ).count()

    dia_quatro_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
    ).count()

    dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
    ).count()

    dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
    ).count()

    dia_quatro_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
    ).count()

    dia_quatro_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
    ).count()

    dia_quatro_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_quatro_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_quatro_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_quatro_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_quatro_total_inst_form = dia_quatro_oficiais_direito_alimentacao + dia_quatro_sargentos_direito_alimentacao + dia_quatro_pracas_direito_alimentacao
    dia_quatro_total_curso_estagio = dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio + dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio + dia_quatro_ccs_nr_pracas_efetivos_curso_estagio + dia_quatro_ccs_nr_civis_efetivos_curso_estagio

    dia_quatro_refeicoes_restante_efetivo_oficiais = dia_quatro_ccs_nr_oficiais_efetivos_presentes - dia_quatro_oficiais_direito_alimentacao - dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_sargentos = dia_quatro_ccs_nr_sargentos_efetivos_presentes - dia_quatro_sargentos_direito_alimentacao - dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_pracas = dia_quatro_ccs_nr_pracas_efetivos_presentes - dia_quatro_pracas_direito_alimentacao - dia_quatro_ccs_nr_pracas_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_civis = dia_quatro_ccs_nr_civis_efetivos_presentes - dia_quatro_ccs_nr_civis_efetivos_curso_estagio
    dia_quatro_total_restante_efetivo = dia_quatro_refeicoes_restante_efetivo_oficiais + dia_quatro_refeicoes_restante_efetivo_sargentos + dia_quatro_refeicoes_restante_efetivo_pracas + dia_quatro_refeicoes_restante_efetivo_civis

    dia_quatro_refeicoes_total_oficiais = dia_quatro_refeicoes_restante_efetivo_oficiais + dia_quatro_oficiais_direito_alimentacao + dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio
    dia_quatro_refeicoes_total_sargentos = dia_quatro_refeicoes_restante_efetivo_sargentos + dia_quatro_sargentos_direito_alimentacao + dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio
    dia_quatro_refeicoes_total_pracas = dia_quatro_refeicoes_restante_efetivo_pracas + dia_quatro_pracas_direito_alimentacao + dia_quatro_ccs_nr_pracas_efetivos_curso_estagio
    dia_quatro_refeicoes_total_civis = dia_quatro_refeicoes_restante_efetivo_civis + dia_quatro_ccs_nr_civis_efetivos_curso_estagio

    dia_quatro_refeicoes_totais_efetivo = dia_quatro_refeicoes_total_oficiais + dia_quatro_refeicoes_total_sargentos + dia_quatro_refeicoes_total_pracas + dia_quatro_refeicoes_total_civis

    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_quatro_atividade_reduzida_refeicoes_total_oficiais = dia_quatro_oficiais_direito_alimentacao + dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_sargentos = dia_quatro_sargentos_direito_alimentacao + dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_pracas = dia_quatro_pracas_direito_alimentacao + dia_quatro_ccs_nr_pracas_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_civis = dia_quatro_ccs_nr_civis_efetivos_curso_estagio

    dia_quatro_atividade_reduzida_refeicoes_totais_efetivo = dia_quatro_atividade_reduzida_refeicoes_total_oficiais + dia_quatro_atividade_reduzida_refeicoes_total_sargentos + dia_quatro_atividade_reduzida_refeicoes_total_pracas + dia_quatro_atividade_reduzida_refeicoes_total_civis

    dia_cinco_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
    ).count()

    dia_cinco_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
    ).count()

    dia_cinco_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
    ).count()

    dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
    ).count()

    dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
    ).count()

    dia_cinco_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
    ).count()

    dia_cinco_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
    ).count()

    dia_cinco_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_cinco_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_cinco_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_cinco_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_cinco_total_inst_form = dia_cinco_oficiais_direito_alimentacao + dia_cinco_sargentos_direito_alimentacao + dia_cinco_pracas_direito_alimentacao
    dia_cinco_total_curso_estagio = dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio + dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio + dia_cinco_ccs_nr_pracas_efetivos_curso_estagio + dia_cinco_ccs_nr_civis_efetivos_curso_estagio

    dia_cinco_refeicoes_restante_efetivo_oficiais = dia_cinco_ccs_nr_oficiais_efetivos_presentes - dia_cinco_oficiais_direito_alimentacao - dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_sargentos = dia_cinco_ccs_nr_sargentos_efetivos_presentes - dia_cinco_sargentos_direito_alimentacao - dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_pracas = dia_cinco_ccs_nr_pracas_efetivos_presentes - dia_cinco_pracas_direito_alimentacao - dia_cinco_ccs_nr_pracas_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_civis = dia_cinco_ccs_nr_civis_efetivos_presentes - dia_cinco_ccs_nr_civis_efetivos_curso_estagio
    dia_cinco_total_restante_efetivo = dia_cinco_refeicoes_restante_efetivo_oficiais + dia_cinco_refeicoes_restante_efetivo_sargentos + dia_cinco_refeicoes_restante_efetivo_pracas + dia_cinco_refeicoes_restante_efetivo_civis

    dia_cinco_refeicoes_total_oficiais = dia_cinco_refeicoes_restante_efetivo_oficiais + dia_cinco_oficiais_direito_alimentacao + dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio
    dia_cinco_refeicoes_total_sargentos = dia_cinco_refeicoes_restante_efetivo_sargentos + dia_cinco_sargentos_direito_alimentacao + dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio
    dia_cinco_refeicoes_total_pracas = dia_cinco_refeicoes_restante_efetivo_pracas + dia_cinco_pracas_direito_alimentacao + dia_cinco_ccs_nr_pracas_efetivos_curso_estagio
    dia_cinco_refeicoes_total_civis = dia_cinco_refeicoes_restante_efetivo_civis + dia_cinco_ccs_nr_civis_efetivos_curso_estagio

    dia_cinco_refeicoes_totais_efetivo = dia_cinco_refeicoes_total_oficiais + dia_cinco_refeicoes_total_sargentos + dia_cinco_refeicoes_total_pracas + dia_cinco_refeicoes_total_civis

    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_cinco_atividade_reduzida_refeicoes_total_oficiais = dia_cinco_oficiais_direito_alimentacao + dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_sargentos = dia_cinco_sargentos_direito_alimentacao + dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_pracas = dia_cinco_pracas_direito_alimentacao + dia_cinco_ccs_nr_pracas_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_civis = dia_cinco_ccs_nr_civis_efetivos_curso_estagio

    dia_cinco_atividade_reduzida_refeicoes_totais_efetivo = dia_cinco_atividade_reduzida_refeicoes_total_oficiais + dia_cinco_atividade_reduzida_refeicoes_total_sargentos + dia_cinco_atividade_reduzida_refeicoes_total_pracas + dia_cinco_atividade_reduzida_refeicoes_total_civis

    dia_seis_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
    ).count()

    dia_seis_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
    ).count()

    dia_seis_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
    ).count()

    dia_seis_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
    ).count()

    dia_seis_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
    ).count()

    dia_seis_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
    ).count()

    dia_seis_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
    ).count()

    dia_seis_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_seis_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_seis_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_seis_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_seis_total_inst_form = dia_seis_oficiais_direito_alimentacao + dia_seis_sargentos_direito_alimentacao + dia_seis_pracas_direito_alimentacao
    dia_seis_total_curso_estagio = dia_seis_ccs_nr_oficiais_efetivos_curso_estagio + dia_seis_ccs_nr_sargentos_efetivos_curso_estagio + dia_seis_ccs_nr_pracas_efetivos_curso_estagio + dia_seis_ccs_nr_civis_efetivos_curso_estagio

    dia_seis_refeicoes_restante_efetivo_oficiais = dia_seis_ccs_nr_oficiais_efetivos_presentes - dia_seis_oficiais_direito_alimentacao - dia_seis_ccs_nr_oficiais_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_sargentos = dia_seis_ccs_nr_sargentos_efetivos_presentes - dia_seis_sargentos_direito_alimentacao - dia_seis_ccs_nr_sargentos_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_pracas = dia_seis_ccs_nr_pracas_efetivos_presentes - dia_seis_pracas_direito_alimentacao - dia_seis_ccs_nr_pracas_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_civis = dia_seis_ccs_nr_civis_efetivos_presentes - dia_seis_ccs_nr_civis_efetivos_curso_estagio
    dia_seis_total_restante_efetivo = dia_seis_refeicoes_restante_efetivo_oficiais + dia_seis_refeicoes_restante_efetivo_sargentos + dia_seis_refeicoes_restante_efetivo_pracas + dia_seis_refeicoes_restante_efetivo_civis

    dia_seis_refeicoes_total_oficiais = dia_seis_refeicoes_restante_efetivo_oficiais + dia_seis_oficiais_direito_alimentacao + dia_seis_ccs_nr_oficiais_efetivos_curso_estagio
    dia_seis_refeicoes_total_sargentos = dia_seis_refeicoes_restante_efetivo_sargentos + dia_seis_sargentos_direito_alimentacao + dia_seis_ccs_nr_sargentos_efetivos_curso_estagio
    dia_seis_refeicoes_total_pracas = dia_seis_refeicoes_restante_efetivo_pracas + dia_seis_pracas_direito_alimentacao + dia_seis_ccs_nr_pracas_efetivos_curso_estagio
    dia_seis_refeicoes_total_civis = dia_seis_refeicoes_restante_efetivo_civis + dia_seis_ccs_nr_civis_efetivos_curso_estagio

    dia_seis_refeicoes_totais_efetivo = dia_seis_refeicoes_total_oficiais + dia_seis_refeicoes_total_sargentos + dia_seis_refeicoes_total_pracas + dia_seis_refeicoes_total_civis

    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_seis_atividade_reduzida_refeicoes_total_oficiais = dia_seis_oficiais_direito_alimentacao + dia_seis_ccs_nr_oficiais_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_sargentos = dia_seis_sargentos_direito_alimentacao + dia_seis_ccs_nr_sargentos_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_pracas = dia_seis_pracas_direito_alimentacao + dia_seis_ccs_nr_pracas_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_civis = dia_seis_ccs_nr_civis_efetivos_curso_estagio

    dia_seis_atividade_reduzida_refeicoes_totais_efetivo = dia_seis_atividade_reduzida_refeicoes_total_oficiais + dia_seis_atividade_reduzida_refeicoes_total_sargentos + dia_seis_atividade_reduzida_refeicoes_total_pracas + dia_seis_atividade_reduzida_refeicoes_total_civis

    dia_sete_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
    ).count()

    dia_sete_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
    ).count()

    dia_sete_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
    ).count()

    dia_sete_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
    ).count()

    dia_sete_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
    ).count()

    dia_sete_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
    ).count()

    dia_sete_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
    ).count()

    dia_sete_ccs_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_sete_ccs_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_sete_ccs_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_sete_ccs_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()) - (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).count()

    dia_sete_total_inst_form = dia_sete_oficiais_direito_alimentacao + dia_sete_sargentos_direito_alimentacao + dia_sete_pracas_direito_alimentacao
    dia_sete_total_curso_estagio = dia_sete_ccs_nr_oficiais_efetivos_curso_estagio + dia_sete_ccs_nr_sargentos_efetivos_curso_estagio + dia_sete_ccs_nr_pracas_efetivos_curso_estagio + dia_sete_ccs_nr_civis_efetivos_curso_estagio

    dia_sete_refeicoes_restante_efetivo_oficiais = dia_sete_ccs_nr_oficiais_efetivos_presentes - dia_sete_oficiais_direito_alimentacao - dia_sete_ccs_nr_oficiais_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_sargentos = dia_sete_ccs_nr_sargentos_efetivos_presentes - dia_sete_sargentos_direito_alimentacao - dia_sete_ccs_nr_sargentos_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_pracas = dia_sete_ccs_nr_pracas_efetivos_presentes - dia_sete_pracas_direito_alimentacao - dia_sete_ccs_nr_pracas_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_civis = dia_sete_ccs_nr_civis_efetivos_presentes - dia_sete_ccs_nr_civis_efetivos_curso_estagio
    dia_sete_total_restante_efetivo = dia_sete_refeicoes_restante_efetivo_oficiais + dia_sete_refeicoes_restante_efetivo_sargentos + dia_sete_refeicoes_restante_efetivo_pracas + dia_sete_refeicoes_restante_efetivo_civis

    dia_sete_refeicoes_total_oficiais = dia_sete_refeicoes_restante_efetivo_oficiais + dia_sete_oficiais_direito_alimentacao + dia_sete_ccs_nr_oficiais_efetivos_curso_estagio
    dia_sete_refeicoes_total_sargentos = dia_sete_refeicoes_restante_efetivo_sargentos + dia_sete_sargentos_direito_alimentacao + dia_sete_ccs_nr_sargentos_efetivos_curso_estagio
    dia_sete_refeicoes_total_pracas = dia_sete_refeicoes_restante_efetivo_pracas + dia_sete_pracas_direito_alimentacao + dia_sete_ccs_nr_pracas_efetivos_curso_estagio
    dia_sete_refeicoes_total_civis = dia_sete_refeicoes_restante_efetivo_civis + dia_sete_ccs_nr_civis_efetivos_curso_estagio

    dia_sete_refeicoes_totais_efetivo = dia_sete_refeicoes_total_oficiais + dia_sete_refeicoes_total_sargentos + dia_sete_refeicoes_total_pracas + dia_sete_refeicoes_total_civis

    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_sete_atividade_reduzida_refeicoes_total_oficiais = dia_sete_oficiais_direito_alimentacao + dia_sete_ccs_nr_oficiais_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_sargentos = dia_sete_sargentos_direito_alimentacao + dia_sete_ccs_nr_sargentos_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_pracas = dia_sete_pracas_direito_alimentacao + dia_sete_ccs_nr_pracas_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_civis = dia_sete_ccs_nr_civis_efetivos_curso_estagio

    dia_sete_atividade_reduzida_refeicoes_totais_efetivo = dia_sete_atividade_reduzida_refeicoes_total_oficiais + dia_sete_atividade_reduzida_refeicoes_total_sargentos + dia_sete_atividade_reduzida_refeicoes_total_pracas + dia_sete_atividade_reduzida_refeicoes_total_civis

    dia_um_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_um)
        &
        Q(data_hora_fim__gt=dia_um)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_um = dia_um_efetivos_diligencia.count()

    dia_dois_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_dois)
        &
        Q(data_hora_fim__gt=dia_dois)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_dois = dia_dois_efetivos_diligencia.count()

    dia_tres_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_tres)
        &
        Q(data_hora_fim__gt=dia_tres)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_tres = dia_tres_efetivos_diligencia.count()

    dia_quatro_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_quatro)
        &
        Q(data_hora_fim__gt=dia_quatro)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_quatro = dia_quatro_efetivos_diligencia.count()

    dia_cinco_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_cinco)
        &
        Q(data_hora_fim__gt=dia_cinco)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_cinco = dia_cinco_efetivos_diligencia.count()

    dia_seis_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_seis)
        &
        Q(data_hora_fim__gt=dia_seis)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_seis = dia_seis_efetivos_diligencia.count()

    dia_sete_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_sete)
        &
        Q(data_hora_fim__gt=dia_sete)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_sete = dia_sete_efetivos_diligencia.count()

    context = {
        'semana_atual': semana_atual,
        'dia_um_efetivos_diligencia': dia_um_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_um': nr_efetivos_diligencia_dia_um,
        'dia_dois_efetivos_diligencia': dia_dois_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_dois': nr_efetivos_diligencia_dia_dois,
        'dia_tres_efetivos_diligencia': dia_tres_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_tres': nr_efetivos_diligencia_dia_tres,
        'dia_quatro_efetivos_diligencia': dia_quatro_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_quatro': nr_efetivos_diligencia_dia_quatro,
        'dia_cinco_efetivos_diligencia': dia_cinco_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_cinco': nr_efetivos_diligencia_dia_cinco,
        'dia_seis_efetivos_diligencia': dia_seis_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_seis': nr_efetivos_diligencia_dia_seis,
        'dia_sete_efetivos_diligencia': dia_sete_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_sete': nr_efetivos_diligencia_dia_sete,

        'data_convertida': data_convertida,
        'atividade_reduzida_um': atividade_reduzida_um,
        'atividade_reduzida_dois': atividade_reduzida_dois,
        'atividade_reduzida_tres': atividade_reduzida_tres,
        'atividade_reduzida_quatro': atividade_reduzida_quatro,
        'atividade_reduzida_cinco': atividade_reduzida_cinco,
        'atividade_reduzida_seis': atividade_reduzida_seis,
        'atividade_reduzida_sete': atividade_reduzida_sete,

        'dia_um': dia_um,
        'dia_dois': dia_dois,
        'dia_tres': dia_tres,
        'dia_quatro': dia_quatro,
        'dia_cinco': dia_cinco,
        'dia_seis': dia_seis,
        'dia_sete': dia_sete,

        'dia_um_data': dia_um_data,
        'dia_dois_data': dia_dois_data,
        'dia_tres_data': dia_tres_data,
        'dia_quatro_data': dia_quatro_data,
        'dia_cinco_data': dia_cinco_data,
        'dia_seis_data': dia_seis_data,
        'dia_sete_data': dia_sete_data,

        'dia_um_oficiais_direito_alimentacao': dia_um_oficiais_direito_alimentacao,
        'dia_um_sargentos_direito_alimentacao': dia_um_sargentos_direito_alimentacao,
        'dia_um_pracas_direito_alimentacao': dia_um_pracas_direito_alimentacao,
        'dia_um_total_inst_form': dia_um_total_inst_form,

        'dia_um_ccs_nr_oficiais_efetivos_curso_estagio': dia_um_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_um_ccs_nr_sargentos_efetivos_curso_estagio': dia_um_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_um_ccs_nr_pracas_efetivos_curso_estagio': dia_um_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_um_ccs_nr_civis_efetivos_curso_estagio': dia_um_ccs_nr_civis_efetivos_curso_estagio,
        'dia_um_total_curso_estagio': dia_um_total_curso_estagio,

        'dia_um_refeicoes_restante_efetivo_oficiais': dia_um_refeicoes_restante_efetivo_oficiais,
        'dia_um_refeicoes_restante_efetivo_sargentos': dia_um_refeicoes_restante_efetivo_sargentos,
        'dia_um_refeicoes_restante_efetivo_pracas': dia_um_refeicoes_restante_efetivo_pracas,
        'dia_um_refeicoes_restante_efetivo_civis': dia_um_refeicoes_restante_efetivo_civis,
        'dia_um_total_restante_efetivo': dia_um_total_restante_efetivo,

        'dia_um_refeicoes_total_oficiais': dia_um_refeicoes_total_oficiais,
        'dia_um_refeicoes_total_sargentos': dia_um_refeicoes_total_sargentos,
        'dia_um_refeicoes_total_pracas': dia_um_refeicoes_total_pracas,
        'dia_um_refeicoes_total_civis': dia_um_refeicoes_total_civis,

        'dia_um_refeicoes_totais_efetivo': dia_um_refeicoes_totais_efetivo,

        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_um_atividade_reduzida_refeicoes_total_oficiais': dia_um_atividade_reduzida_refeicoes_total_oficiais,
        'dia_um_atividade_reduzida_refeicoes_total_sargentos': dia_um_atividade_reduzida_refeicoes_total_sargentos,
        'dia_um_atividade_reduzida_refeicoes_total_pracas': dia_um_atividade_reduzida_refeicoes_total_pracas,
        'dia_um_atividade_reduzida_refeicoes_total_civis': dia_um_atividade_reduzida_refeicoes_total_civis,

        'dia_um_atividade_reduzida_refeicoes_totais_efetivo': dia_um_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_dois_oficiais_direito_alimentacao': dia_dois_oficiais_direito_alimentacao,
        'dia_dois_sargentos_direito_alimentacao': dia_dois_sargentos_direito_alimentacao,
        'dia_dois_pracas_direito_alimentacao': dia_dois_pracas_direito_alimentacao,
        'dia_dois_total_inst_form': dia_dois_total_inst_form,

        'dia_dois_ccs_nr_oficiais_efetivos_curso_estagio': dia_dois_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_dois_ccs_nr_sargentos_efetivos_curso_estagio': dia_dois_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_dois_ccs_nr_pracas_efetivos_curso_estagio': dia_dois_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_dois_ccs_nr_civis_efetivos_curso_estagio': dia_dois_ccs_nr_civis_efetivos_curso_estagio,
        'dia_dois_total_curso_estagio': dia_dois_total_curso_estagio,

        'dia_dois_refeicoes_restante_efetivo_oficiais': dia_dois_refeicoes_restante_efetivo_oficiais,
        'dia_dois_refeicoes_restante_efetivo_sargentos': dia_dois_refeicoes_restante_efetivo_sargentos,
        'dia_dois_refeicoes_restante_efetivo_pracas': dia_dois_refeicoes_restante_efetivo_pracas,
        'dia_dois_refeicoes_restante_efetivo_civis': dia_dois_refeicoes_restante_efetivo_civis,
        'dia_dois_total_restante_efetivo': dia_dois_total_restante_efetivo,

        'dia_dois_refeicoes_total_oficiais': dia_dois_refeicoes_total_oficiais,
        'dia_dois_refeicoes_total_sargentos': dia_dois_refeicoes_total_sargentos,
        'dia_dois_refeicoes_total_pracas': dia_dois_refeicoes_total_pracas,
        'dia_dois_refeicoes_total_civis': dia_dois_refeicoes_total_civis,

        'dia_dois_refeicoes_totais_efetivo': dia_dois_refeicoes_totais_efetivo,

        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_dois_atividade_reduzida_refeicoes_total_oficiais': dia_dois_atividade_reduzida_refeicoes_total_oficiais,
        'dia_dois_atividade_reduzida_refeicoes_total_sargentos': dia_dois_atividade_reduzida_refeicoes_total_sargentos,
        'dia_dois_atividade_reduzida_refeicoes_total_pracas': dia_dois_atividade_reduzida_refeicoes_total_pracas,
        'dia_dois_atividade_reduzida_refeicoes_total_civis': dia_dois_atividade_reduzida_refeicoes_total_civis,

        'dia_dois_atividade_reduzida_refeicoes_totais_efetivo': dia_dois_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_tres_oficiais_direito_alimentacao': dia_tres_oficiais_direito_alimentacao,
        'dia_tres_sargentos_direito_alimentacao': dia_tres_sargentos_direito_alimentacao,
        'dia_tres_pracas_direito_alimentacao': dia_tres_pracas_direito_alimentacao,
        'dia_tres_total_inst_form': dia_tres_total_inst_form,

        'dia_tres_ccs_nr_oficiais_efetivos_curso_estagio': dia_tres_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_tres_ccs_nr_sargentos_efetivos_curso_estagio': dia_tres_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_tres_ccs_nr_pracas_efetivos_curso_estagio': dia_tres_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_tres_ccs_nr_civis_efetivos_curso_estagio': dia_tres_ccs_nr_civis_efetivos_curso_estagio,
        'dia_tres_total_curso_estagio': dia_tres_total_curso_estagio,

        'dia_tres_refeicoes_restante_efetivo_oficiais': dia_tres_refeicoes_restante_efetivo_oficiais,
        'dia_tres_refeicoes_restante_efetivo_sargentos': dia_tres_refeicoes_restante_efetivo_sargentos,
        'dia_tres_refeicoes_restante_efetivo_pracas': dia_tres_refeicoes_restante_efetivo_pracas,
        'dia_tres_refeicoes_restante_efetivo_civis': dia_tres_refeicoes_restante_efetivo_civis,
        'dia_tres_total_restante_efetivo': dia_tres_total_restante_efetivo,

        'dia_tres_refeicoes_total_oficiais': dia_tres_refeicoes_total_oficiais,
        'dia_tres_refeicoes_total_sargentos': dia_tres_refeicoes_total_sargentos,
        'dia_tres_refeicoes_total_pracas': dia_tres_refeicoes_total_pracas,
        'dia_tres_refeicoes_total_civis': dia_tres_refeicoes_total_civis,

        'dia_tres_refeicoes_totais_efetivo': dia_tres_refeicoes_totais_efetivo,

        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_tres_atividade_reduzida_refeicoes_total_oficiais': dia_tres_atividade_reduzida_refeicoes_total_oficiais,
        'dia_tres_atividade_reduzida_refeicoes_total_sargentos': dia_tres_atividade_reduzida_refeicoes_total_sargentos,
        'dia_tres_atividade_reduzida_refeicoes_total_pracas': dia_tres_atividade_reduzida_refeicoes_total_pracas,
        'dia_tres_atividade_reduzida_refeicoes_total_civis': dia_tres_atividade_reduzida_refeicoes_total_civis,

        'dia_tres_atividade_reduzida_refeicoes_totais_efetivo': dia_tres_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_quatro_oficiais_direito_alimentacao': dia_quatro_oficiais_direito_alimentacao,
        'dia_quatro_sargentos_direito_alimentacao': dia_quatro_sargentos_direito_alimentacao,
        'dia_quatro_pracas_direito_alimentacao': dia_quatro_pracas_direito_alimentacao,
        'dia_quatro_total_inst_form': dia_quatro_total_inst_form,

        'dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio': dia_quatro_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio': dia_quatro_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_quatro_ccs_nr_pracas_efetivos_curso_estagio': dia_quatro_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_quatro_ccs_nr_civis_efetivos_curso_estagio': dia_quatro_ccs_nr_civis_efetivos_curso_estagio,
        'dia_quatro_total_curso_estagio': dia_quatro_total_curso_estagio,

        'dia_quatro_refeicoes_restante_efetivo_oficiais': dia_quatro_refeicoes_restante_efetivo_oficiais,
        'dia_quatro_refeicoes_restante_efetivo_sargentos': dia_quatro_refeicoes_restante_efetivo_sargentos,
        'dia_quatro_refeicoes_restante_efetivo_pracas': dia_quatro_refeicoes_restante_efetivo_pracas,
        'dia_quatro_refeicoes_restante_efetivo_civis': dia_quatro_refeicoes_restante_efetivo_civis,
        'dia_quatro_total_restante_efetivo': dia_quatro_total_restante_efetivo,

        'dia_quatro_refeicoes_total_oficiais': dia_quatro_refeicoes_total_oficiais,
        'dia_quatro_refeicoes_total_sargentos': dia_quatro_refeicoes_total_sargentos,
        'dia_quatro_refeicoes_total_pracas': dia_quatro_refeicoes_total_pracas,
        'dia_quatro_refeicoes_total_civis': dia_quatro_refeicoes_total_civis,

        'dia_quatro_refeicoes_totais_efetivo': dia_quatro_refeicoes_totais_efetivo,

        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_quatro_atividade_reduzida_refeicoes_total_oficiais': dia_quatro_atividade_reduzida_refeicoes_total_oficiais,
        'dia_quatro_atividade_reduzida_refeicoes_total_sargentos': dia_quatro_atividade_reduzida_refeicoes_total_sargentos,
        'dia_quatro_atividade_reduzida_refeicoes_total_pracas': dia_quatro_atividade_reduzida_refeicoes_total_pracas,
        'dia_quatro_atividade_reduzida_refeicoes_total_civis': dia_quatro_atividade_reduzida_refeicoes_total_civis,

        'dia_quatro_atividade_reduzida_refeicoes_totais_efetivo': dia_quatro_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_cinco_oficiais_direito_alimentacao': dia_cinco_oficiais_direito_alimentacao,
        'dia_cinco_sargentos_direito_alimentacao': dia_cinco_sargentos_direito_alimentacao,
        'dia_cinco_pracas_direito_alimentacao': dia_cinco_pracas_direito_alimentacao,
        'dia_cinco_total_inst_form': dia_cinco_total_inst_form,

        'dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio': dia_cinco_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio': dia_cinco_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_cinco_ccs_nr_pracas_efetivos_curso_estagio': dia_cinco_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_cinco_ccs_nr_civis_efetivos_curso_estagio': dia_cinco_ccs_nr_civis_efetivos_curso_estagio,
        'dia_cinco_total_curso_estagio': dia_cinco_total_curso_estagio,

        'dia_cinco_refeicoes_restante_efetivo_oficiais': dia_cinco_refeicoes_restante_efetivo_oficiais,
        'dia_cinco_refeicoes_restante_efetivo_sargentos': dia_cinco_refeicoes_restante_efetivo_sargentos,
        'dia_cinco_refeicoes_restante_efetivo_pracas': dia_cinco_refeicoes_restante_efetivo_pracas,
        'dia_cinco_refeicoes_restante_efetivo_civis': dia_cinco_refeicoes_restante_efetivo_civis,
        'dia_cinco_total_restante_efetivo': dia_cinco_total_restante_efetivo,

        'dia_cinco_refeicoes_total_oficiais': dia_cinco_refeicoes_total_oficiais,
        'dia_cinco_refeicoes_total_sargentos': dia_cinco_refeicoes_total_sargentos,
        'dia_cinco_refeicoes_total_pracas': dia_cinco_refeicoes_total_pracas,
        'dia_cinco_refeicoes_total_civis': dia_cinco_refeicoes_total_civis,

        'dia_cinco_refeicoes_totais_efetivo': dia_cinco_refeicoes_totais_efetivo,

        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_cinco_atividade_reduzida_refeicoes_total_oficiais': dia_cinco_atividade_reduzida_refeicoes_total_oficiais,
        'dia_cinco_atividade_reduzida_refeicoes_total_sargentos': dia_cinco_atividade_reduzida_refeicoes_total_sargentos,
        'dia_cinco_atividade_reduzida_refeicoes_total_pracas': dia_cinco_atividade_reduzida_refeicoes_total_pracas,
        'dia_cinco_atividade_reduzida_refeicoes_total_civis': dia_cinco_atividade_reduzida_refeicoes_total_civis,

        'dia_cinco_atividade_reduzida_refeicoes_totais_efetivo': dia_cinco_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_seis_oficiais_direito_alimentacao': dia_seis_oficiais_direito_alimentacao,
        'dia_seis_sargentos_direito_alimentacao': dia_seis_sargentos_direito_alimentacao,
        'dia_seis_pracas_direito_alimentacao': dia_seis_pracas_direito_alimentacao,
        'dia_seis_total_inst_form': dia_seis_total_inst_form,

        'dia_seis_ccs_nr_oficiais_efetivos_curso_estagio': dia_seis_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_seis_ccs_nr_sargentos_efetivos_curso_estagio': dia_seis_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_seis_ccs_nr_pracas_efetivos_curso_estagio': dia_seis_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_seis_ccs_nr_civis_efetivos_curso_estagio': dia_seis_ccs_nr_civis_efetivos_curso_estagio,
        'dia_seis_total_curso_estagio': dia_seis_total_curso_estagio,

        'dia_seis_refeicoes_restante_efetivo_oficiais': dia_seis_refeicoes_restante_efetivo_oficiais,
        'dia_seis_refeicoes_restante_efetivo_sargentos': dia_seis_refeicoes_restante_efetivo_sargentos,
        'dia_seis_refeicoes_restante_efetivo_pracas': dia_seis_refeicoes_restante_efetivo_pracas,
        'dia_seis_refeicoes_restante_efetivo_civis': dia_seis_refeicoes_restante_efetivo_civis,
        'dia_seis_total_restante_efetivo': dia_seis_total_restante_efetivo,

        'dia_seis_refeicoes_total_oficiais': dia_seis_refeicoes_total_oficiais,
        'dia_seis_refeicoes_total_sargentos': dia_seis_refeicoes_total_sargentos,
        'dia_seis_refeicoes_total_pracas': dia_seis_refeicoes_total_pracas,
        'dia_seis_refeicoes_total_civis': dia_seis_refeicoes_total_civis,

        'dia_seis_refeicoes_totais_efetivo': dia_seis_refeicoes_totais_efetivo,

        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_seis_atividade_reduzida_refeicoes_total_oficiais': dia_seis_atividade_reduzida_refeicoes_total_oficiais,
        'dia_seis_atividade_reduzida_refeicoes_total_sargentos': dia_seis_atividade_reduzida_refeicoes_total_sargentos,
        'dia_seis_atividade_reduzida_refeicoes_total_pracas': dia_seis_atividade_reduzida_refeicoes_total_pracas,
        'dia_seis_atividade_reduzida_refeicoes_total_civis': dia_seis_atividade_reduzida_refeicoes_total_civis,

        'dia_seis_atividade_reduzida_refeicoes_totais_efetivo': dia_seis_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_sete_oficiais_direito_alimentacao': dia_sete_oficiais_direito_alimentacao,
        'dia_sete_sargentos_direito_alimentacao': dia_sete_sargentos_direito_alimentacao,
        'dia_sete_pracas_direito_alimentacao': dia_sete_pracas_direito_alimentacao,
        'dia_sete_total_inst_form': dia_sete_total_inst_form,

        'dia_sete_ccs_nr_oficiais_efetivos_curso_estagio': dia_sete_ccs_nr_oficiais_efetivos_curso_estagio,
        'dia_sete_ccs_nr_sargentos_efetivos_curso_estagio': dia_sete_ccs_nr_sargentos_efetivos_curso_estagio,
        'dia_sete_ccs_nr_pracas_efetivos_curso_estagio': dia_sete_ccs_nr_pracas_efetivos_curso_estagio,
        'dia_sete_ccs_nr_civis_efetivos_curso_estagio': dia_sete_ccs_nr_civis_efetivos_curso_estagio,
        'dia_sete_total_curso_estagio': dia_sete_total_curso_estagio,

        'dia_sete_refeicoes_restante_efetivo_oficiais': dia_sete_refeicoes_restante_efetivo_oficiais,
        'dia_sete_refeicoes_restante_efetivo_sargentos': dia_sete_refeicoes_restante_efetivo_sargentos,
        'dia_sete_refeicoes_restante_efetivo_pracas': dia_sete_refeicoes_restante_efetivo_pracas,
        'dia_sete_refeicoes_restante_efetivo_civis': dia_sete_refeicoes_restante_efetivo_civis,
        'dia_sete_total_restante_efetivo': dia_sete_total_restante_efetivo,

        'dia_sete_refeicoes_total_oficiais': dia_sete_refeicoes_total_oficiais,
        'dia_sete_refeicoes_total_sargentos': dia_sete_refeicoes_total_sargentos,
        'dia_sete_refeicoes_total_pracas': dia_sete_refeicoes_total_pracas,
        'dia_sete_refeicoes_total_civis': dia_sete_refeicoes_total_civis,

        'dia_sete_refeicoes_totais_efetivo': dia_sete_refeicoes_totais_efetivo,

        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_sete_atividade_reduzida_refeicoes_total_oficiais': dia_sete_atividade_reduzida_refeicoes_total_oficiais,
        'dia_sete_atividade_reduzida_refeicoes_total_sargentos': dia_sete_atividade_reduzida_refeicoes_total_sargentos,
        'dia_sete_atividade_reduzida_refeicoes_total_pracas': dia_sete_atividade_reduzida_refeicoes_total_pracas,
        'dia_sete_atividade_reduzida_refeicoes_total_civis': dia_sete_atividade_reduzida_refeicoes_total_civis,

        'dia_sete_atividade_reduzida_refeicoes_totais_efetivo': dia_sete_atividade_reduzida_refeicoes_totais_efetivo,

    }

    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/pedido/imprimir.html', context)
