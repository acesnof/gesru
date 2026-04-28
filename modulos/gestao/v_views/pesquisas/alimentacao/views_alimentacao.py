from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q, F, Count
from datetime import timedelta
from modulos.qop.models import *




# Alimentação - Controlo de Marcações - Semanas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas(request):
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/lista.html',
                  context)


# Alimentação - Controlo de Marcações - Semanas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_global(request):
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/lista_global.html',
                  context)


# Alimentação - Marcações Semanais - Dia 1
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_um(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem', 'user__pessoa_vinculada__apelido_em_uso')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/um.html',
                  context)


# Alimentação - Marcações Semanais - Dia 2
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_dois(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/dois.html',
                  context)


# Alimentação - Marcações Semanais - Dia 3
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_tres(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/tres.html',
                  context)


# Alimentação - Marcações Semanais - Dia 4
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_quatro(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/quatro.html',
                  context)


# Alimentação - Marcações Semanais - Dia 5
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_cinco(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/cinco.html',
                  context)


# Alimentação - Marcações Semanais - Dia 6
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_seis(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/seis.html',
                  context)


# Alimentação - Marcações Semanais - Dia 7
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao_controlo_marcacoes_semanas_dia_sete(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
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
                  'gestao/pesquisas/alimentacao/controlo_marcacoes/semanas/dias/sete.html',
                  context)
