from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from modulos.qop.models import QOPCargoPostoPessoal
from django.db.models import Max
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Q
from django.utils.html import format_html
from datetime import date
from django.db.models import Value, CharField
from django.db.models.functions import Concat
from django.utils.html import strip_tags
from datetime import datetime, time


# INÍCIO
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm(request):
    return render(request, 'gestao/btm/index.html')


# SECRETARIA


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_pessoas_vinculadas_mod16(request, pk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    funcao_organica = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada_id=pk, tipo_funcao_organica="Primária")
    check_funcao = funcao_organica.count() > 0

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "funcao_organica": funcao_organica,
        "check_funcao": check_funcao,
    }
    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/documentos/modelo16.html', context)


# SECRETARIA - PESSOAS VINCULADAS


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_pessoas_vinculadas_ativas(request):
    # ▶️ usa timezone para garantir datetimes cientes de fuso
    now = timezone.localtime()  # datetime atual (com timezone)
    today = now.date()  # data de hoje (local)
    subun_btm = 1

    pessoas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False),
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
            "BTm/CCS", "BTm/CTm", "BTm/CTmAp"
        ]),
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
            "Ativo", "Adido", "Adido Permanente", "Soldado Recruta"
        ])
    ).select_related(
        'user',
        'user__pessoa_vinculada_foto',
        'user__pessoa_vinculada_identificacao',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_identificacao__categoria_militar',
        'user__pessoa_vinculada_colocacao',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user__pessoa_vinculada_carreira_qualificacao',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        'user__pessoa_vinculada_carreira_qualificacao__area_funcional',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_qp',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_qp',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_qp',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv',
        'user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv',
    )

    pessoas_info = []

    for pessoa in pessoas:
        user = pessoa.user
        identificacao = getattr(user, 'pessoa_vinculada_identificacao', None)
        colocacao = getattr(user, 'pessoa_vinculada_colocacao', None)
        foto_obj = getattr(user, 'pessoa_vinculada_foto', None)

        # Posto
        posto_obj = getattr(identificacao, 'posto_categoria_civil', None)
        posto_abrev = getattr(posto_obj, 'abreviatura', '') or ''
        posto_ordem = getattr(posto_obj, 'ordem', None)

        # FPS
        fps_obj = getattr(identificacao, 'forma_prestacao_servico', None)
        fps_abrev = getattr(fps_obj, 'abreviatura', '') or ''
        fps_ordem = getattr(fps_obj, 'ordem', None)

        # Subunidade
        subun_obj = getattr(colocacao, 'subunidade', None)
        subun_abrev = getattr(subun_obj, 'abreviatura_interna', '') or ''
        subun_ordem = getattr(subun_obj, 'ordem', None)

        # Situação Atual
        situacao_atual = getattr(getattr(identificacao, 'situacao_atual', None), 'situacao_atual', '') or ''

        # 🔁 Situação Diária ATIVA neste exato momento:
        #    data_hora_inicio <= now < data_hora_fim  (e não anulada)
        situacao_diaria = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                user=user,
                data_hora_inicio__lte=now,
                data_hora_fim__gt=now,
                anulado=False
            )
            .select_related('situacao_diaria')  # evita extra queries no template
            .order_by('-data_hora_inicio')
            .first()
        )

        # 🔹 Regra extra que já tinhas: se começar HOJE e for depois das 15h → não mostrar
        #    (mesmo que o now já tenha passado das 15h)
        if situacao_diaria and situacao_diaria.data_hora_inicio.date() == today:
            if situacao_diaria.data_hora_inicio.time() > time(15, 0):
                situacao_diaria = None

        # Carreira e Qualificação
        carreira_qualificacao = getattr(user, 'pessoa_vinculada_carreira_qualificacao', None)
        arma_servico_abrev = ''
        arma_servico_ordem = None
        qualificacao_str = ''

        categoria_militar = getattr(getattr(identificacao, 'categoria_militar', None), 'extenso', '') or ''
        forma_servico = fps_abrev

        if carreira_qualificacao:
            if forma_servico == "QP":
                arma = carreira_qualificacao.arma_servico
                if arma:
                    arma_servico_abrev = arma.abreviatura or ''
                    arma_servico_ordem = arma.ordem
            else:
                area = carreira_qualificacao.area_funcional
                if area:
                    arma_servico_abrev = area.abreviatura or ''
                    arma_servico_ordem = area.ordem

            # Qualificação
            if forma_servico == "QP":
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_oficial_qp, 'abreviatura', '')
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_sargento_qp, 'abreviatura', '')
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_praca_qp, 'abreviatura', '')
            elif forma_servico in ["RCE", "RC", "RV"]:
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_oficial_rc_rv, 'abreviatura', '')
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_sargento_rc_rv, 'abreviatura', '')
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_praca_rc_rv, 'abreviatura', '')

        # Funções / Impedimentos
        funcoes_qs = (
            PessoaVinculadaImpedimentoFuncaoCargo.objects
            .filter(user=user, funcao__isnull=False)
            .select_related('funcao__dependencia')
            .order_by('funcao__ordem')
        )

        funcoes_html = funcoes_qs.annotate(
            funcao_dependencia=Concat(
                Value('<strong>'),
                'funcao__nome',
                Value('</strong> - '),
                'funcao__dependencia__nome',
                output_field=CharField()
            )
        ).values_list('funcao_dependencia', flat=True)

        funcoes_listadas = "<br> ".join(funcoes_html) if funcoes_html else ""
        funcao_ordem = funcoes_qs.first().funcao.ordem if funcoes_qs.exists() else None

        pessoas_info.append({
            'foto': getattr(foto_obj, 'foto', None),
            'id': user.id,
            'nim': user.username,
            'posto': posto_abrev,
            'posto_ordem': posto_ordem,
            'nome': pessoa.nome,
            'fps': fps_abrev,
            'fps_ordem': fps_ordem,
            'subun': subun_abrev,
            'subun_ordem': subun_ordem,
            'situacao_atual': situacao_atual,
            'situacao_diaria': situacao_diaria,  # ✅ só vem se estiver ativa AGORA
            'user': user,
            'funcoes': funcoes_listadas,
            'funcoes_plain': [strip_tags(f) for f in funcoes_html],
            'funcao_ordem': funcao_ordem,
            'arma_servico': arma_servico_abrev,
            'arma_servico_ordem': arma_servico_ordem,
            'qualificacao': qualificacao_str,
        })

    return render(request, 'gestao/comum/pessoas_vinculadas/lista.html', {
        'pessoas_info': pessoas_info,
        'subun_btm': subun_btm,
        'colunas_filtro': range(10),
    })


# Pessoas Vinculadas - Adidos - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_pessoas_vinculadas_adidos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/adidos/lista.html', context)


# Pessoas Vinculadas - Alterar Password
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_pessoas_vinculadas_alterar_password(request, pk=None):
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
            return HttpResponseRedirect(reverse("btm_pessoas_vinculadas_ativas"))
        else:
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/alterar_password.html',
                          context)
    else:
        form = ChangePasswordForm(instance=user)
        context['form'] = form
        return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/alterar_password.html',
                      context)


# Pessoas Vinculadas - Detalhe
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_pessoas_vinculadas_detalhe(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/detalhe.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/geral/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("btm_dados_biograficos_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                      context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_identificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_identificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    lista_antiguidades = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_identificacao = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaIdentificacaoForm(request.POST, instance=pessoa_vinculada_identificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos de identificação editados com sucesso!')
            return HttpResponseRedirect(reverse("btm_dados_biograficos_identificacao", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaIdentificacaoForm(instance=pessoa_vinculada_identificacao)
        context = {
            'lista_antiguidades': lista_antiguidades,
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                      context)


# Pessoas Vinculadas - Dados Biográficos - Foto

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_foto(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/foto/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Foto - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_foto_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_foto = get_object_or_404(PessoaVinculadaFoto, id=pk)
    form = PessoaVinculadaFotoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_foto)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Foto editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_foto", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/foto/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_filiacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/filiacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_filiacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_filiacao = get_object_or_404(PessoaVinculadaFiliacao, id=pk)
    form = PessoaVinculadaFiliacaoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_filiacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Filiação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_filiacao", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/filiacao/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_naturalidade(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/naturalidade/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_naturalidade_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, id=pk)
    form = PessoaVinculadaNaturalidadeForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_naturalidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Naturalidade editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_naturalidade", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/naturalidade/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_estado_civil(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/estado_civil/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_estado_civil_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_estado_civil = get_object_or_404(PessoaVinculadaEstadoCivil, id=pk)
    form = PessoaVinculadaEstadoCivilForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_estado_civil)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado Civil editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_estado_civil", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/estado_civil/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_descendentes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['pessoa_vinculada_descendentes'] = PessoaVinculadaDescendentes.objects.filter(user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/lista.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_descendentes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "user": user,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/adicionar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_descendentes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_descendentes = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_descendentes)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_descendentes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_descendente = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)

    if request.method == 'POST':
        pessoa_vinculada_descendente.delete()
        messages.success(request, 'Descendente apagado com sucesso!')

        return HttpResponseRedirect(reverse("btm_dados_biograficos_descendentes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "pessoa_vinculada": pessoa_vinculada,
            "pessoa_vinculada_descendente": pessoa_vinculada_descendente,
        }
    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/descendentes/apagar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_residencia(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/residencia/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_residencia_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, id=pk)
    form = PessoaVinculadaResidenciaForm(request.POST or None, request.FILES or None,
                                         instance=pessoa_vinculada_residencia)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Residência editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_residencia", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/residencia/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_contactos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/contactos/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_contactos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, id=pk)
    form = PessoaVinculadaContactosForm(request.POST or None, request.FILES or None,
                                        instance=pessoa_vinculada_contactos)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Contactos editados com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_contactos", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/contactos/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_dados_biograficos_outros_dados(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/outros_dados/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_dados_biograficos_outros_dados_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, id=pk)
    form = PessoaVinculadaOutrosDadosForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Outros dados editados com sucesso!')
        return HttpResponseRedirect(reverse("btm_dados_biograficos_outros_dados", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/dados_biograficos/outros_dados/editar.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_colocacao_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/colocacao/geral/index.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_colocacao_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("btm_colocacao_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/colocacao/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/colocacao/geral/editar.html',
                      context)


# Pessoas Vinculadas - Colocação - GMP ou AGPS

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_colocacao_gmp_agps(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/colocacao/gmp_agps/index.html',
                  context)


# Pessoas Vinculadas - Colocação - GMP ou AGPS - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_colocacao_gmp_agps_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guarnição/Área editada com sucesso!')
            return HttpResponseRedirect(reverse("btm_colocacao_gmp_agps", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/carreira/geral/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_geral = get_object_or_404(PessoaVinculadaCarreiraGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraGeralForm(request.POST, instance=pessoa_vinculada_carreira_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos gerais da carreira editados com sucesso!')
            return HttpResponseRedirect(reverse("btm_carreira_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/carreira/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraGeralForm(instance=pessoa_vinculada_carreira_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/carreira/geral/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Qualificação

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_qualificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/carreira/qualificacao/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Qualificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_qualificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraQualificacaoForm(request.POST, instance=pessoa_vinculada_carreira_qualificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Qualificação editada com sucesso!')
            return HttpResponseRedirect(reverse("btm_carreira_qualificacao", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/btm/secretaria/pessoas_vinculadas/carreira/qualificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/btm/secretaria/pessoas_vinculadas/carreira/qualificacao/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Cursos

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_cursos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['carreira_cursos'] = PessoaVinculadaCarreiraCursos.objects.filter(user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/carreira/cursos/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Cursos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_cursos_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_cursos = PessoaVinculadaCarreiraCursos.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_cursos": carreira_cursos,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/cursos/adicionar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_cursos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, instance=carreira_cursos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "carreira_cursos": carreira_cursos,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/cursos/editar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_cursos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)

    if request.method == 'POST':
        carreira_cursos.delete()
        messages.success(request, 'Curso apagado com sucesso!')

        return HttpResponseRedirect(reverse("btm_carreira_cursos", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            'pessoa_vinculada': pessoa_vinculada,
            "carreira_cursos": carreira_cursos,
        }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/cursos/apagar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_certificacoes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['carreira_certificacoes'] = PessoaVinculadaCarreiraCertificacoes.objects.filter(user_id=pk)

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/carreira/certificacoes/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Certificacoes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_certificacoes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_certificacoes = PessoaVinculadaCarreiraCertificacoes.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_certificacoes", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_certificacoes": carreira_certificacoes,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/certificacoes/adicionar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_certificacoes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, instance=carreira_certificacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_certificacoes", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "carreira_certificacoes": carreira_certificacoes,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/certificacoes/editar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url='/acesso_negado/')
def btm_carreira_certificacoes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk)

    if request.method == 'POST':
        carreira_certificacoes.delete()
        messages.success(request, 'Certificação apagada com sucesso!')

        return HttpResponseRedirect(reverse("btm_carreira_certificacoes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            'pessoa_vinculada': pessoa_vinculada,
            "carreira_certificacoes": carreira_certificacoes,
        }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/certificacoes/apagar.html', context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_justica_disciplina(request, pk=None):
    hoje = timezone.now().date()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    carreira_jd_louvores = PessoaVinculadaCarreiraJDLouvores.objects.filter(user_id=pk)
    nr_carreira_jd_louvores = PessoaVinculadaCarreiraJDLouvores.objects.filter(user_id=pk).count()
    if nr_carreira_jd_louvores > 0:
        carreira_jd_louvores_recente = PessoaVinculadaCarreiraJDLouvores.objects.filter(user_id=pk).order_by('-data')[0]
        l_diferenca = hoje - carreira_jd_louvores_recente.data
        l_dias_diferenca = l_diferenca.days
        l_int_dias_diferenca = int(l_dias_diferenca)
        l_total_dias = l_int_dias_diferenca

        l_duracao = timedelta(days=l_total_dias)
        l_anos = l_duracao.days // 365
        l_meses = (l_duracao.days % 365) // 30
        l_dias = (l_duracao.days % 365) % 30

    else:
        carreira_jd_louvores_recente = 0
        l_dias_diferenca = 0
        l_total_dias = 0

        l_duracao = 0
        l_anos = 0
        l_meses = 0
        l_dias = 0

    carreira_jd_condecoracoes = PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(user_id=pk)
    nr_carreira_jd_condecoracoes = PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(user_id=pk).count()
    if nr_carreira_jd_condecoracoes > 0:
        carreira_jd_condecoracoes_recente = PessoaVinculadaCarreiraJDCondecoracoes.objects.filter(user_id=pk).order_by('-data')[0]
        c_diferenca = hoje - carreira_jd_condecoracoes_recente.data
        c_dias_diferenca = c_diferenca.days
        c_int_dias_diferenca = int(c_dias_diferenca)
        c_total_dias = c_int_dias_diferenca

        c_duracao = timedelta(days=c_total_dias)
        c_anos = c_duracao.days // 365
        c_meses = (c_duracao.days % 365) // 30
        c_dias = (c_duracao.days % 365) % 30

    else:
        carreira_jd_condecoracoes_recente = 0
        c_dias_diferenca = 0
        c_total_dias = 0

        c_duracao = 0
        c_anos = 0
        c_meses = 0
        c_dias = 0

    condecoracoes = PessoaVinculadaCarreiraJDCondecoracoes.objects.all()

    louvores_cativos_ids = []
    for condecoracao in condecoracoes:
        louvores_cativos_ids.extend(condecoracao.louvores_cativos.values_list('id', flat=True))

    louvores_cativos_ids = list(set(louvores_cativos_ids))

    louvor_msd_p1 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Relevantes")).filter(user_id=pk)
    louvor_msd_p2 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Extraordinários") | Q(texto__icontains="Extraordinarios")).filter(user_id=pk)
    louvor_msd_p3 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Honra e lustre")).filter(user_id=pk)

    louvor_mmm_p1 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Excecionais qualidades e virtudes militares") | Q(texto__icontains="Excepcionais qualidades e virtudes militares")).filter(user_id=pk)
    louvor_mmm_p2 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Elevados dotes de carácter") | Q(texto__icontains="Elevados dotes de caracter") | Q(texto__icontains="Elevados dotes de caráter") | Q(texto__icontains="Elevados dotes de carater")).filter(user_id=pk)
    louvor_mmm_p3 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Lealdade")).filter(user_id=pk)
    louvor_mmm_p4 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Abnegação") | Q(texto__icontains="Abnegacão") | Q(texto__icontains="Abnegaçao") | Q(texto__icontains="Abnegacao")).filter(user_id=pk)
    louvor_mmm_p5 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Espírito de sacrifício") | Q(texto__icontains="Espirito de sacrifício") | Q(texto__icontains="Espirito de sacrificio") | Q(texto__icontains="Espírito de sacrificio")).filter(user_id=pk)
    louvor_mmm_p6 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Obediência") | Q(texto__icontains="Obediencia")).filter(user_id=pk)
    louvor_mmm_p7 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Competência Profissional") | Q(texto__icontains="Competencia Profissional")).filter(user_id=pk)

    louvor_mah_p1 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Elevada competência") | Q(texto__icontains="Elevada competencia") | Q(texto__icontains="Elevadas competências") | Q(texto__icontains="Elevadas competencias")).filter(user_id=pk)
    louvor_mah_p2 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Extraordinário desempenho") | Q(texto__icontains="Extraordinario desempenho") | Q(texto__icontains="Extraordinario desempenho") | Q(texto__icontains="Extraordinarios desempenhos")).filter(user_id=pk)
    louvor_mah_p3 = PessoaVinculadaCarreiraJDLouvores.objects.filter(Q(texto__icontains="Relevantes qualidades pessoais")).filter(user_id=pk)
    louvor_mah_p4 = PessoaVinculadaCarreiraJDLouvores.objects.filter((Q(texto__icontains="Contribuindo significativamente para a eficiência, prestígio e cumprimento da missão") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiencia, prestígio e cumprimento da missão") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiencia, prestigio e cumprimento da missão") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiencia, prestigio e cumprimento da missao") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiência, prestigio e cumprimento da missão") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiência, prestigio e cumprimento da missao") |
                                                                      Q(texto__icontains="Contribuindo significativamente para a eficiência, prestígio e cumprimento da missao")) &
                                                                     (Q(texto__icontains="Exército") |
                                                                      Q(texto__icontains="Exercito"))).filter(user_id=pk)

    context = {
        'louvor_msd_p1': louvor_msd_p1,
        'louvor_msd_p2': louvor_msd_p2,
        'louvor_msd_p3': louvor_msd_p3,

        "louvor_mmm_p1": louvor_mmm_p1,
        "louvor_mmm_p2": louvor_mmm_p2,
        "louvor_mmm_p3": louvor_mmm_p3,
        "louvor_mmm_p4": louvor_mmm_p4,
        "louvor_mmm_p5": louvor_mmm_p5,
        "louvor_mmm_p6": louvor_mmm_p6,
        "louvor_mmm_p7": louvor_mmm_p7,

        "louvor_mah_p1": louvor_mah_p1,
        "louvor_mah_p2": louvor_mah_p2,
        "louvor_mah_p3": louvor_mah_p3,
        "louvor_mah_p4": louvor_mah_p4,

        'user': user,
        'pessoa_vinculada': pessoa_vinculada,
        'carreira_jd_louvores': carreira_jd_louvores,
        'nr_carreira_jd_louvores': nr_carreira_jd_louvores,
        'carreira_jd_louvores_recente': carreira_jd_louvores_recente,
        'l_dias_diferenca': l_dias_diferenca,
        'l_total_dias': l_total_dias,
        'l_anos': l_anos,
        'l_meses': l_meses,
        'l_dias': l_dias,
        'carreira_jd_condecoracoes': carreira_jd_condecoracoes,
        'nr_carreira_jd_condecoracoes': nr_carreira_jd_condecoracoes,
        'carreira_jd_condecoracoes_recente': carreira_jd_condecoracoes_recente,
        'c_dias_diferenca': c_dias_diferenca,
        'c_total_dias': c_total_dias,
        'c_anos': c_anos,
        'c_meses': c_meses,
        'c_dias': c_dias,
        'condecoracoes': condecoracoes,
        'louvores_cativos_ids': louvores_cativos_ids,
    }

    return render(request,
                  'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina - Louvores - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_louvores_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_jd_louvores = PessoaVinculadaCarreiraJDLouvores.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraJDLouvoresForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Louvor adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_jd_louvores": carreira_jd_louvores,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/louvor_adicionar.html', context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina - Louvores - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_louvores_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraJDLouvoresForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Louvor adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/louvor_adicionar.html', context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina - Louvores - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_louvores_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    louvor = get_object_or_404(PessoaVinculadaCarreiraJDLouvores, user_id=pk, id=pkk)
    form = PessoaVinculadaCarreiraJDLouvoresForm(request.POST or None, request.FILES or None, instance=louvor)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Louvor editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/louvor_editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_louvores_apagar(request, pk=None, pkk=None):
    louvor = get_object_or_404(PessoaVinculadaCarreiraJDLouvores, user_id=pk, id=pkk).delete()
    context = {
        'louvor': louvor,
    }
    return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))


# Pessoas Vinculadas - Carreira - Justiça e Disciplina - Condecoracoes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_carreira_jd_condecoracoes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraJDCondecoracoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Condecoração adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/condecoracao_adicionar.html', context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina - Condecoracoes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_condecoracoes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    condecoracao = get_object_or_404(PessoaVinculadaCarreiraJDCondecoracoes, user_id=pk, id=pkk)
    form = PessoaVinculadaCarreiraJDCondecoracoesForm(request.POST or None, request.FILES or None, instance=condecoracao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Condecoração editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/pessoas_vinculadas/carreira/justica_disciplina/condecoracao_editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def btm_carreira_jd_condecoracoes_apagar(request, pk=None, pkk=None):
    condecoracao = get_object_or_404(PessoaVinculadaCarreiraJDCondecoracoes, user_id=pk, id=pkk).delete()
    context = {
        'condecoracao': condecoracao,
    }
    return HttpResponseRedirect(reverse("btm_carreira_justica_disciplina", kwargs={'pk': pk}))


# GESTÃO DE EFETIVOS

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_gestao_efetivos(request):
    return render(request, 'gestao/btm/secretaria/gestao_efetivos/index.html')


# SITUAÇÕES DIÁRIAS

from datetime import datetime, timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Q
from django.utils.html import format_html


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_lista(request):
    subun_btm = 1
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    subunidades_permitidas = ["BTm/CCS", "BTm/CTm", "BTm/CTmAp"]
    situacoes_atuais_permitidas = ["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"]

    data_inicio_str = request.GET.get('data_inicio')
    data_fim_str = request.GET.get('data_fim')
    mostrar_anulados = request.GET.get('anulado') == 'on'
    mostrar_todas_pessoas = request.GET.get('todas_pessoas') == 'on'

    try:
        data_inicio = datetime.strptime(data_inicio_str, "%Y-%m-%d") if data_inicio_str else None
    except ValueError:
        data_inicio = None
    try:
        data_fim = datetime.strptime(data_fim_str, "%Y-%m-%d") if data_fim_str else None
    except ValueError:
        data_fim = None

    filtros = Q()

    # Só aplica subunidade/situação atual se checkbox "todas_pessoas" NÃO estiver ativo
    # Sempre restringe à subunidade CCS
    filtros &= Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_permitidas)

    # Só aplica filtro de situação atual se não estiver a mostrar todas as pessoas
    if not mostrar_todas_pessoas:
        filtros &= Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=situacoes_atuais_permitidas)

    if not data_inicio and not data_fim:
        filtros &= Q(data_hora_fim__gte=timezone.now())

    if not mostrar_anulados:
        filtros &= Q(anulado=False)

    if data_inicio and data_fim:
        filtros &= Q(data_hora_inicio__gte=data_inicio, data_hora_inicio__lt=data_fim + timedelta(days=1))
    elif data_inicio:
        filtros &= Q(data_hora_inicio__gte=data_inicio)
    elif data_fim:
        filtros &= Q(data_hora_inicio__lt=data_fim + timedelta(days=1))

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.select_related(
        'user__pessoa_vinculada',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'situacao_diaria',
        'artigo'
    ).filter(filtros).order_by('data_hora_inicio')

    for s in situacoes:
        # Cálculo de dias
        if s.numero_dias is not None:
            s.total_dias = s.numero_dias
            s.total_dias_info = None
        elif s.artigo and s.artigo.observacoes:
            obs = s.artigo.observacoes
            if obs == "Artigo referidos a toque de ordem do dia útil anterior":
                s.total_dias = s.dias_uteis_comeca_proprio_dia if s.continuacao_licenca else s.dias_uteis_comeca_dia_anterior
                s.total_dias_info = "Continuação de licença" if s.continuacao_licenca else None
            elif obs == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)":
                s.total_dias = s.dias_uteis_comeca_proprio_dia
                s.total_dias_info = None
            elif obs == "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)":
                s.total_dias = s.dias_corridos_comeca_proprio_dia
                s.total_dias_info = None
            else:
                s.total_dias = None
                s.total_dias_info = None
        else:
            s.total_dias = None
            s.total_dias_info = None

        # Autorizada
        if s.situacao_diaria and s.situacao_diaria.situacao in ["Licença", "Dispensa"]:
            cor = "#3db294" if s.verificacao else "#e45b68"
            valor = "SIM" if s.verificacao else "NÃO"
            s.autorizada_info = format_html('<strong style="color: {};">{}</strong>', cor, valor)
        else:
            s.autorizada_info = ""

        # Passaporte
        if s.situacao_diaria and (
                s.situacao_diaria.situacao in ["Licença", "Dispensa"] or s.situacao_diaria.codigo_situacao == "CIT1"
        ):
            cor = "#3db294" if s.verificacao else "#e45b68"
            valor = "SIM" if s.verificacao else "NÃO"
            s.passaporte_info = format_html('<strong style="color: {};">{}</strong>', cor, valor)
        else:
            s.passaporte_info = ""

        # O.S.
        if s.situacao_diaria and (
                s.situacao_diaria.situacao == "Licença" or s.situacao_diaria.codigo_situacao == "CIT1"
        ):
            sim_nao = lambda val: format_html(
                '<strong style="color: {};">{}</strong>',
                "#3db294" if val else "#e45b68",
                "SIM" if val else "NÃO"
            )
            s.os_info = format_html('{} / {}', sim_nao(s.lancamento_os_inicio), sim_nao(s.lancamento_os_apresentacao))
        else:
            s.os_info = ""

    context = {
        'subun_btm': subun_btm,
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'situacoes': situacoes,
        'data_inicio': data_inicio_str,
        'data_fim': data_fim_str,
        'mostrar_anulados': mostrar_anulados,
        'todas_pessoas': mostrar_todas_pessoas,
    }

    return render(request, 'gestao/comum/situacoes_diarias/lista.html', context)


# Situações Diárias - Verificação/Autorização
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_autorizar_verificar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request, 'gestao/btm/secretaria/situacoes_diarias/autorizar_verificar.html', context)


# Situações Diárias - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    if estado_marcacao_ferias.estado is True and praca and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/situacoes_diarias/editar.html', context)


# Situações Diárias - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/apagar.html',
                  context)


# Situações Diárias - Licenças - Passaporte
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_passaporte(request, pk=None, pkk=None):
    hoje = timezone.now()

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)

    dados = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    context = {
        "hoje": hoje,

        "user": user,
        "dados": dados,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
                  context)


# SECRETARIA - SITUAÇÕES DIÁRIAS - INDIVIDUAL

# Situações Diárias - Individual - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_lista(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        Q(data_hora_fim__gte=timezone.now())
        &
        Q(anulado=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/lista.html', context)


# Situações Diárias - Individual - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_lista_global(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(user_id=pk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request, 'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/lista_global.html',
                  context)


# Situações Diárias - Individual - Licenças Anuladas
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_lista_licencas_anuladas(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        Q(anulado=True)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/lista_licencas_anuladas.html', context)


# Situações Diárias - Individual - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/autorizar_verificar.html',
                  context)


# Situações Diárias - Individual - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/editar.html',
                  context)


# Situações Diárias - Individual - Individual - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/apagar.html',
                  context)


# Situações Diárias - Individual - Serviço - Externo - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_servico_externo(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaServicoExternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Serviço Externo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/servico/externo/adicionar.html',
                  context)


# Situações Diárias - Individual - Serviço - Interno - Adicionar
def btm_situacoes_diarias_individual_servico_interno(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaServicoInternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Serviço Interno adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/servico/interno/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Férias - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_licenca_para_ferias_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Férias - Civis - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/adicionar.html',
                  context)


# Secretaria- Situações Diárias - Individual - Licença - Por Mérito (Com Dispensa de Serviços) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorMeritoComDispensaServicosForm(request.POST or None, request.FILES or None,
                                                                 initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/por_merito/com_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Mérito (Sem Dispensa de Serviços) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorMeritoSemDispensaServicosForm(request.POST or None, request.FILES or None,
                                                                 initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/por_merito/sem_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - De Junta Médica (JHI) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_junta_medica_jhi(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorJuntaMedicaForm(request.POST or None, request.FILES or None,
                                                   initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/junta_medica_jhi/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Falecimento de Familiar - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_falecimento_familiar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaFalecimentoFamiliarForm(request.POST or None, request.FILES or None,
                                                        initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/falecimento_familiar/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Casamento - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_casamento(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaCasamentoForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/por_casamento/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Registada - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_registada(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaRegistadaForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/registada/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Proteção na Parentalidade - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_protecao_parentalidade(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaProtecaoParentalidadeForm(request.POST or None, request.FILES or None,
                                                          initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/protecao_na_parentalidade/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Motivo de Transferência - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_motivo_transferencia(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaMotivoTransferenciaForm(request.POST or None, request.FILES or None,
                                                        initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/por_motivo_transferencia/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Estudos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_para_estudos(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaEstudosForm(request.POST or None, request.FILES or None,
                                                initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_estudos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Especial - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_especial(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaEspecialForm(request.POST or None, request.FILES or None,
                                             initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/especial/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Ilimitada - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_ilimitada(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaIlimitadaForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/ilimitada/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Outras - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_licenca_outras(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaOutrasForm(request.POST or None, request.FILES or None,
                                           initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/outras/adicionar.html',
                  context)


# Situações Diárias - Licenças - Passaporte Manual
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_passaporte_licenca_manual(request):
    return render(request, 'gestao/comum/situacoes_diarias/documentos/passaporte_licenca_manual.html')


# Situações Diárias - Individual - Licenças - Passaporte
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_licenca_passaporte(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    dados = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    context = {
        "user": user,
        "dados": dados,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
                  context)


# Situações Diárias - Individual - Dispensa - Com Dispensa de Serviços - Adicionar
def btm_situacoes_diarias_individual_dispensa_com(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDispensaComDispensaServicosForm(request.POST or None, request.FILES or None,
                                                         initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/dispensa/com_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Dispensa - Com Dispensa de Serviços - Adicionar
def btm_situacoes_diarias_individual_dispensa_sem(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDispensaSemDispensaServicosForm(request.POST or None, request.FILES or None,
                                                         initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/dispensa/sem_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Guia de Marcha - Adicionar
def btm_situacoes_diarias_individual_guia_marcha(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaGuiaDeMarchaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/guia_marcha/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - Adicionar
def btm_situacoes_diarias_individual_diligencia_outras(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaOutrasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/diligencia/outras/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - FND - Adicionar
def btm_situacoes_diarias_individual_diligencia_fnd(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaFNDForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/diligencia/fnd/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - Curso/Estágio - Adicionar
def btm_situacoes_diarias_individual_diligencia_curso_estagio(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaCursoEstagioForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/diligencia/curso_estagio/adicionar.html',
                  context)


# Situações Diárias - Individual - Curso/Estágio Externo - Adicionar
def btm_situacoes_diarias_individual_curso_estagio_externo(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCursoEstagioExternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/curso_estagio/externo/adicionar.html',
                  context)


# Situações Diárias - Individual - Curso/Estágio Interno - Adicionar
def btm_situacoes_diarias_individual_curso_estagio_interno(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCursoEstagioInternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/curso_estagio/interno/adicionar.html',
                  context)


# Situações Diárias - Individual - FND - Adicionar
def btm_situacoes_diarias_individual_fnd(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaFNDForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/fnd/adicionar.html',
                  context)


# Situações Diárias - Individual - Convalescença - Domicílio - Adicionar
def btm_situacoes_diarias_individual_convalescenca_domicilio(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConvalescencaDomicilioForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Convalescença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/convalescenca/domicilio/adicionar.html',
                  context)


# Situações Diárias - Individual - Convalescença - Unidade - Adicionar
def btm_situacoes_diarias_individual_convalescenca_unidade(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConvalescencaUnidadeForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Convalescença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/convalescenca/unidade/adicionar.html',
                  context)


# Situações Diárias - Individual - CIT - Adicionar
def btm_situacoes_diarias_individual_cit(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCITForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'CIT adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/cit/adicionar.html',
                  context)


# Situações Diárias - Individual - CIT - Civis - Adicionar
def btm_situacoes_diarias_individual_cit_civis(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCITCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'CIT adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/cit/adicionar.html',
                  context)


# Situações Diárias - Individual - Consulta - Externa - Adicionar
def btm_situacoes_diarias_individual_consulta_externa(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConsultaExternaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Consulta Externa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/consulta_externa/adicionar.html',
                  context)


# Situações Diárias - Individual - Baixa Hospitalar

def btm_situacoes_diarias_individual_baixa_hospitalar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaBaixaHospitalarForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Baixa Hospitalar adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/baixa_hospitalar/adicionar.html',
                  context)


# Situações Diárias - Individual - Ausente - Sem Licença - Adicionar
def btm_situacoes_diarias_individual_ausente_sem_licenca(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaAusenteSemLicencaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Ausencia Sem Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/ausente_sem_licenca/adicionar.html',
                  context)


# Situações Diárias - Individual - Presente - Preso/Detido - Adicionar
def btm_situacoes_diarias_individual_preso_detido(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaPresoDetidoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/preso_detido/adicionar.html',
                  context)


# Situações Diárias - Individual - Ausente - Faltas (Civis) - Adicionar
def btm_situacoes_diarias_individual_faltas_civis(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaFaltasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Falta adicionada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/faltas_civis/adicionar.html',
                  context)


# LICENÇAS QUE COMEÇAM DENTRO DE 10 DIAS

# Situações Diárias - Proximas Licenças
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_proximas_licencas_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__situacao="Licença")
        &
        Q(verificacao=False)
        &
        Q(anulado=False)
        &
        Q(data_hora_inicio__gte=timezone.now())
        &
        Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/licenca/proximas_licencas.html',
                  context)


# Situações Diárias - Proximas Licenças - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_proximas_licencas_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_proximas_licencas_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/licenca/autorizar_verificar.html',
                  context)


# LANÇAMENTOS EM ORDEM DE SERVIÇO


# Lançamento em OS - Início

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_lancamento_os_inicio_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(situacao_diaria__situacao="Licença") | Q(situacao_diaria__codigo_situacao="CIT1") | Q(situacao_diaria__codigo_situacao="BH01"))
        &
        Q(lancamento_os_inicio=False) & Q(anulado=False)
        &
        Q(data_hora_inicio__lte=timezone.now())
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/inicio.html',
                  context)


# Lançamento em OS - Início - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_lancamento_os_inicio_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lancamento_os_inicio_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/autorizar_verificar.html',
                  context)


# Lançamento em OS - Apresentação

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_lancamento_os_apresentacao_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(situacao_diaria__situacao="Licença") | Q(situacao_diaria__codigo_situacao="CIT1") | Q(situacao_diaria__codigo_situacao="BH01"))
        &
        Q(lancamento_os_apresentacao=False) & Q(anulado=False)
        &
        Q(data_hora_fim__lte=timezone.now())
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/apresentacao.html',
                  context)


# Lançamento em OS - Apresentação - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lancamento_os_apresentacao_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/autorizar_verificar.html',
                  context)


# INDIVIDUAL - GESTÃO DE LICENÇA PARA FÉRIAS

# Secretaria  - Situações Diárias - Individual - Gestão - Licenças Para Férias
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_escolhido = ano
    else:
        ano_escolhido = timezone.now().year

    user = get_object_or_404(User, id=pk)

    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk).filter(ano=ano_escolhido)

    vista_faam = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk).filter(
        Q(ano=ano_escolhido) &
        Q(dias_ferias_ano_anterior__gt=0)
    )

    vista_facm = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk).filter(
        Q(ano=ano_escolhido) &
        Q(dias_ferias_ano_corrente__gt=0)
    )

    vista_ftsm = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk).filter(
        Q(ano=ano_escolhido) &
        Q(dias_ferias_tempo_servico__gt=0)
    )

    vista_fout = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk).filter(
        Q(ano=ano_escolhido) &
        Q(dias_ferias_outros__gt=0)
    )

    faam = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FAAM") | Q(artigo__codigo_artigo="FAAC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(autorizacao=True)
        &
        Q(anulado=False)
    )

    faam_gozadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FAAM") | Q(artigo__codigo_artigo="FAAC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(data_hora_fim__lte=timezone.now())
        &
        Q(autorizacao=True)
        &
        Q(verificacao=True)
        &
        Q(anulado=False)
    )

    facm = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FACM") | Q(artigo__codigo_artigo="FACC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(autorizacao=True)
        &
        Q(anulado=False)
    )

    facm_gozadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FACM") | Q(artigo__codigo_artigo="FACC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(data_hora_fim__lte=timezone.now())
        &
        Q(autorizacao=True)
        &
        Q(verificacao=True)
        &
        Q(anulado=False)
    )

    ftsm = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FTSM") | Q(artigo__codigo_artigo="FTSC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(autorizacao=True)
        &
        Q(anulado=False)
    )

    ftsm_gozadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FTSM") | Q(artigo__codigo_artigo="FTSC"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(data_hora_fim__lte=timezone.now())
        &
        Q(autorizacao=True)
        &
        Q(verificacao=True)
        &
        Q(anulado=False)
    )

    fout = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FRVM") | Q(artigo__codigo_artigo="ACTM"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(autorizacao=True)
        &
        Q(anulado=False)
    )

    fout_gozadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FRVM") | Q(artigo__codigo_artigo="ACTM"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(data_hora_fim__lte=timezone.now())
        &
        Q(autorizacao=True)
        &
        Q(verificacao=True)
        &
        Q(anulado=False)
    )

    licencas_ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        (Q(artigo__codigo_artigo="FAAM") |
         Q(artigo__codigo_artigo="FACM") |
         Q(artigo__codigo_artigo="FTSM") |
         Q(artigo__codigo_artigo="FAAC") |
         Q(artigo__codigo_artigo="FACC") |
         Q(artigo__codigo_artigo="FTSC") |
         Q(artigo__codigo_artigo="FRVM") |
         Q(artigo__codigo_artigo="ACTM"))
        &
        Q(data_hora_inicio__year=ano_escolhido)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(user_id=pk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,

        'vista_faam': vista_faam,
        'vista_facm': vista_facm,
        'vista_ftsm': vista_ftsm,
        'vista_fout': vista_fout,

        'ano_escolhido': ano_escolhido,
        'user': user,
        'dias_de_ferias': dias_de_ferias,
        'licencas_ferias': licencas_ferias,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,

        "faam": faam,
        "faam_gozadas": faam_gozadas,
        "facm": facm,
        "facm_gozadas": facm_gozadas,
        "ftsm": ftsm,
        "ftsm_gozadas": ftsm_gozadas,
        "fout": fout,
        "fout_gozadas": fout_gozadas,

    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/index.html',
                  context)



# INDIVIDUAL - GESTÃO DE LICENÇA PARA FÉRIAS

# Secretaria  - Situações Diárias - Individual - Gestão - Licenças Para Férias
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from datetime import datetime
from django.db.models import Q

from modulos.gestao.utils import (ferias_base_qs, build_stats_ferias, _build_leave_map, _build_year_calendar, CODIGOS_TODOS, C_FAAM, C_FACM, C_FTSM, C_FOUT)

def _ferias_urls_btm(licenca):
    """
    URLs BTm para editar/apagar/imprimir (ajusta se as tuas rotas forem diferentes).
    """
    base = f"/gestao/btm/ccs/secretaria/{licenca.user_id}/situacoes_diarias/individual/{licenca.id}/gestao/licenca_para_ferias/"
    edit_url = base + "editar/"
    delete_url = base + "apagar/"
    print_url = f"/gestao/area_individual/gestao/ferias/passaporte/{licenca.id}/imprimir/"  # se o print for o mesmo
    return edit_url, delete_url, print_url


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    agora = timezone.now()
    ano_atual = agora.year
    lista_anos = list(range(2019, ano_atual + 11))

    ano_param = request.GET.get("ano")
    try:
        ano_escolhido = int(ano_param) if ano_param else ano_atual
    except ValueError:
        ano_escolhido = ano_atual

    user = get_object_or_404(User, id=pk)

    # direitos anuais
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        user_id=pk, ano=ano_escolhido
    )

    # feriados (para o calendário)
    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano = FeriadosGlobal.objects.filter(data__year=ano_escolhido)

    # QS base (overlap no ano) — igual à Área Individual
    base_qs = ferias_base_qs(user_id=pk, ano=ano_escolhido)

    # ⚠️ Se quiseres manter “só pessoal BTm do RTm” como tinhas, aplica aqui:
    # base_qs = base_qs.filter(
    #   user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
    #   user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm",
    # )

    # tabela (inclui anuladas)
    licencas_ferias = base_qs.order_by("data_hora_inicio", "id")

    # para calendário: não anuladas (autorizadas ou não — igual ao teu index AI)
    licencas_para_cal = base_qs.filter(anulado=False)
    leave_map = _build_leave_map(licencas_para_cal)
    calendario_ano = _build_year_calendar(ano_escolhido, feriados_anuais_ano, leave_map=leave_map)

    # stats no servidor (igual AI)
    stats = build_stats_ferias(dias_de_ferias, base_qs, agora)

    # lista com URLs (igual ao AI, mas no contexto BTm)
    licencas_ferias_list = list(licencas_ferias)
    for l in licencas_ferias_list:
        edit_url, delete_url, print_url = _ferias_urls_btm(l)
        l.edit_url = edit_url
        l.delete_url = delete_url
        l.print_url = print_url

    tem_licencas_anuladas = licencas_ferias.filter(anulado=True).exists()

    context = {
        "estado_marcacao_ferias": estado_marcacao_ferias,

        "lista_anos": lista_anos,
        "ano_escolhido": ano_escolhido,
        "agora": agora,

        "user": user,
        "dias_de_ferias": dias_de_ferias,
        "licencas_ferias": licencas_ferias_list,
        "tem_licencas_anuladas": tem_licencas_anuladas,

        "feriados_anuais": feriados_anuais,
        "calendario_ano": calendario_ano,
        "stats": stats,
    }

    return render(
        request,
        "gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/index.html",
        context
    )






# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk)

    form = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuaisForm(request.POST or None, request.FILES or None,
                                                                initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dias de férias anuais adicionados com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "dias_de_ferias": dias_de_ferias,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/adicionar.html',
                  context)


# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(id=pkk, user_id=pk)
    dias_ferias_anuais = get_object_or_404(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais, id=pkk)
    form = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuaisForm(request.POST or None, request.FILES or None,
                                                                instance=dias_ferias_anuais)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dias de férias anuais editados com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "dias_de_ferias": dias_de_ferias,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/editar.html',
                  context)


# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(id=pkk, user_id=pk)
    dias_ferias_anuais = get_object_or_404(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais, id=pkk)

    if request.method == 'POST':
        dias_ferias_anuais.delete()
        messages.success(request, 'Dias de férias anuais apagados com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "dias_ferias_anuais": dias_ferias_anuais,
        "dias_de_ferias": dias_de_ferias,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/apagar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Civis - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )

    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None,
                                                       instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/autorizar_verificar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()

    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença editada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença editada com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/editar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )
    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("btm_situacoes_diarias_lista"))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/btm/secretaria/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/apagar.html',
                  context)


# GESTÃO DE IMPEDIMENTOS
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_gestao_impedimentos(request):
    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    impedidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by('user__pessoa_vinculada_identificacao__situacao_atual__ordem', 'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        "impedimentos": impedimentos,
        "impedidos": impedidos,

    }
    return render(request, 'gestao/btm/secretaria/gestao_efetivos/impedimentos_funcoes_cargos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_gestao_impedimentos_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)

    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Impedimento/Função/Cargo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_secretaria_gestao_impedimentos"))

    context = {
        "form": form,
        "impedimentos": impedimentos,
        "user": user,
        "feriados_anuais": feriados_anuais,

    }
    return render(request, 'gestao/btm/secretaria/gestao_efetivos/impedimentos_funcoes_cargos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_gestao_impedimentos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)

    impedidos = get_object_or_404(PessoaVinculadaImpedimentoFuncaoCargo, user_id=pk, id=pkk)

    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST or None, request.FILES or None, instance=impedidos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Impedimento/Função Não Orgânica editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_secretaria_gestao_impedimentos"))

    context = {
        "form": form,
        "impedimentos": impedimentos,
        "impedidos": impedidos,
        "user": user,
        "feriados_anuais": feriados_anuais,

    }
    return render(request, 'gestao/btm/secretaria/gestao_efetivos/impedimentos_funcoes_cargos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_gestao_impedimentos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    impedimento_apagar = get_object_or_404(PessoaVinculadaImpedimentoFuncaoCargo, user_id=pk, id=pkk).delete()

    context = {
        'user': user,
        'impedimento_apagar': impedimento_apagar,
    }
    return HttpResponseRedirect(reverse("btm_secretaria_gestao_impedimentos"))


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes(request):
    oferecimentos_global = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(oferecimentos_global, 200)

    try:
        lista_oferecimentos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_oferecimentos_global = paginator.page(1)
    except EmptyPage:
        lista_oferecimentos_global = paginator.page(paginator.num_pages)

    cursos_global = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos_global, 200)

    try:
        lista_cursos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_cursos_global = paginator.page(1)
    except EmptyPage:
        lista_cursos_global = paginator.page(paginator.num_pages)

    oferecimentos = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    cursos = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos, 200)

    try:
        cursos_formacoes = paginator.page(page)
    except PageNotAnInteger:
        cursos_formacoes = paginator.page(1)
    except EmptyPage:
        cursos_formacoes = paginator.page(paginator.num_pages)

    context = {
        "lista_oferecimentos_global": lista_oferecimentos_global,
        "lista_cursos_global": lista_cursos_global,
        "oferecimentos": oferecimentos,
        "cursos_formacoes": cursos_formacoes,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimento(request, pk=None):
    oferecimento = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk)

    form = PessoaVinculadaOferecimentoCursosFormacoesBTmForm(request.POST or None, request.FILES or None, initial={'curso': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Oferecimento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_secretaria_controlo_cursos_formacoes_oferecimento_individual", kwargs={'pk': instance.pk}))

    context = {
        "oferecimento": oferecimento,
        "form": form,
        "curso_formacao": curso_formacao,
        "feriados_anuais": feriados_anuais,

    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/oferecimento.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimento_individual(request, pk=None):
    individual = 1
    oferecimento_individual = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk)

    context = {
        "individual": individual,
        "oferecimento_individual": oferecimento_individual,

    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/oferecimento.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimento_individual_mod16(request, pk=None):
    oferecimento_individual = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk)

    context = {
        "oferecimento_individual": oferecimento_individual,

    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/modelo16.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_pre_requisitos(request, pk=None):
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk)

    context = {
        "curso_formacao": curso_formacao,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/pre_requisitos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimentos_lista(request):
    get_curso = request.GET.get('curso')

    if get_curso != '' and get_curso is not None:
        filtro = 1
        curso_id = int(get_curso)
        oferecimentos_total = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
            Q(user__conta_administrativa=False) &
            Q(user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(curso_id=curso_id))

        page = request.GET.get('page', 1)

        paginator = Paginator(oferecimentos_total, 200)

        try:
            oferecimentos = paginator.page(page)
        except PageNotAnInteger:
            oferecimentos = paginator.page(1)
        except EmptyPage:
            oferecimentos = paginator.page(paginator.num_pages)

    else:
        filtro = 0
        curso_id = 0
        oferecimentos_total = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
            Q(user__conta_administrativa=False) &
            Q(user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

        page = request.GET.get('page', 1)

        paginator = Paginator(oferecimentos_total, 200)

        try:
            oferecimentos = paginator.page(page)
        except PageNotAnInteger:
            oferecimentos = paginator.page(1)
        except EmptyPage:
            oferecimentos = paginator.page(paginator.num_pages)

    hoje = timezone.now().date()
    cursos = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=hoje) & Q(aprovado=True)
    )

    context = {
        "hoje": hoje,
        "cursos": cursos,
        "oferecimentos": oferecimentos,
        "get_curso": get_curso,
        "filtro": filtro,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/lista_oferecimentos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimento_individual_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    oferecimento_individual = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk)
    form = PessoaVinculadaOferecimentoCursosFormacoesBTmEditarForm(request.POST or None, request.FILES or None, instance=oferecimento_individual)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Oferecimento editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_secretaria_controlo_cursos_formacoes_oferecimentos_lista"))

    context = {
        "form": form,
        "oferecimento_individual": oferecimento_individual,
        "feriados_anuais": feriados_anuais,

    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/cursos_formacoes/editar_oferecimentos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_cursos_formacoes_oferecimento_individual_apagar(request, pk=None):
    oferecimento_individual = get_object_or_404(PessoaVinculadaOferecimentoCursosFormacoes, id=pk).delete()

    context = {
        'oferecimento_individual': oferecimento_individual,
    }
    return HttpResponseRedirect(reverse("btm_secretaria_controlo_cursos_formacoes_oferecimentos_lista"))


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_controlo_justica_disciplina(request):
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
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
    return render(request, 'gestao/btm/secretaria/controlo/justica_disciplina/lista.html', context)
