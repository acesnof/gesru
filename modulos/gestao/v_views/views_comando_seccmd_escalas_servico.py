import hashlib
from datetime import datetime as dt
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Prefetch, Exists, OuterRef
from django.http import HttpResponseRedirect, Http404
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from modulos.administracao.forms import *
from modulos.gestao.decorators import *
from modulos.gestao.forms import *
import json
from django.db.models import Q
from django.db import models


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_previsao_efetivo(request):
    # Obter o ano e os meses selecionados a partir do formulário (ou definir valores padrão)
    meses_selecionados = request.POST.getlist('months') if request.method == 'POST' else []
    ano_selecionado = int(request.POST.get('year', timezone.now().year)) if request.method == 'POST' else timezone.now().year

    if not meses_selecionados:
        # Adicionar um valor padrão se nenhum mês for selecionado
        meses_selecionados = ['01']  # Janeiro como default

    # Continue com o resto da lógica de definição de intervalo e dados para o template
    data_inicio = datetime(ano_selecionado, int(min(meses_selecionados)), 1)
    data_fim = datetime(ano_selecionado, int(max(meses_selecionados)), 1) + timedelta(days=31)
    data_fim = data_fim.replace(day=1) - timedelta(days=1)

    # Gera a lista de dias no intervalo
    lista_dias = [(data_inicio + timedelta(days=i)) for i in range((data_fim - data_inicio).days + 1)]

    escala_id = request.POST.get('escala') if request.method == 'POST' else None
    escala_selecionada = EscalasServicoUnidade.objects.filter(id=escala_id, estado=True).first() if escala_id else None

    tabela_pessoas = []
    if meses_selecionados and escala_selecionada:
        pessoas = PessoaVinculada.objects.filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_servico_interno_unidade__escala_1=escala_selecionada,
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # Cria uma lista com a situação diária por pessoa
        for pessoa in pessoas:
            linha_pessoa = {'identificacao': pessoa.nim_posto_nome_apelido_em_uso, 'dias': []}
            situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
                user=pessoa.user, data_hora_inicio__lte=data_fim, data_hora_fim__gte=data_inicio
            ).select_related('situacao_diaria')
            dispensas = PessoaVinculadaDispensaServico.objects.filter(
                user=pessoa.user, data_hora_inicio__lte=data_fim, data_hora_fim__gte=data_inicio
            )

            # Atualize a parte que adiciona dispensas e situações na linha_pessoa
            for dia in range((data_fim - data_inicio).days + 1):
                data_atual = data_inicio + timedelta(days=dia)
                situacao_dia = situacoes.filter(
                    data_hora_inicio__date__lte=data_atual,
                    data_hora_fim__date__gte=data_atual
                ).first()

                dispensa_dia = dispensas.filter(
                    data_hora_inicio__date__lte=data_atual,
                    data_hora_fim__date__gte=data_atual
                ).first()

                if dispensa_dia:
                    linha_pessoa['dias'].append({
                        'tipo': 'dispensa',
                        'abreviatura': 'D',
                        'data_hora_inicio': dispensa_dia.data_hora_inicio,
                        'data_hora_fim': dispensa_dia.data_hora_fim,
                        'data': data_atual  # Adiciona a data correspondente
                    })
                elif situacao_dia:
                    linha_pessoa['dias'].append({
                        'tipo': 'situacao',
                        'abreviatura': situacao_dia.situacao_diaria.abreviatura,
                        'data_hora_inicio': situacao_dia.data_hora_inicio,
                        'data_hora_fim': situacao_dia.data_hora_fim,
                        'data': data_atual  # Adiciona a data correspondente
                    })
                else:
                    linha_pessoa['dias'].append({
                        'tipo': 'vazio',
                        'abreviatura': '',
                        'data': data_atual  # Adiciona a data correspondente
                    })

            tabela_pessoas.append(linha_pessoa)

    nomes_meses = {
        '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março', '04': 'Abril',
        '05': 'Maio', '06': 'Junho', '07': 'Julho', '08': 'Agosto',
        '09': 'Setembro', '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro',
    }

    escalas_ativas = EscalasServicoUnidade.objects.filter(estado=True)

    if escala_selecionada:
        # Conta o total de pessoas atribuídas à escala
        total_pessoas_escala = PessoaVinculada.objects.filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_servico_interno_unidade__escala_1=escala_selecionada,
        ).count()
    else:
        total_pessoas_escala = 0  # Caso nenhuma escala tenha sido selecionada

    context = {
        'total_pessoas_escala': total_pessoas_escala,
        'tabela_pessoas': tabela_pessoas,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'escala_selecionada': escala_selecionada,
        'nomes_meses': nomes_meses,
        'escalas_ativas': escalas_ativas,
        'ano_maximo': 2025,
        'lista_dias': lista_dias,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/previsao_efetivo.html', context)


# Gestão Escalas Serviço (Novo)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico(request):
    tipos_servico = TiposServico.objects.prefetch_related('escalasservico_set').all().order_by('-ordem')
    today = now().date()  # Pegamos a data de hoje

    # Criar um dicionário com estatísticas das escalas
    estatisticas_escalas = {}

    for escala in EscalasServico.objects.all():
        # Total de pessoas na escala
        total_pessoas = PessoaVinculadaEscalasServico.objects.filter(Q(escala_servico=escala) & (Q(data_fim__gte=today) | Q(data_fim__isnull=True))).count()

        # Número de dispensados HOJE (se data_inicio <= hoje <= data_fim)
        total_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento__escala_servico=escala,
            dispensa_data_inicio__lte=today,  # início <= hoje
            dispensa_data_fim__gte=today  # fim >= hoje
        ).count()

        # Pessoas disponíveis
        total_disponiveis = total_pessoas - total_dispensados

        # Guardamos os dados no dicionário
        estatisticas_escalas[escala.id] = {
            "total": total_pessoas,
            "dispensados": total_dispensados,
            "disponiveis": total_disponiveis
        }

    context = {
        'tipos_servico': tipos_servico,
        'estatisticas_escalas': estatisticas_escalas
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_adicionar(request):
    escala_adicionar = 1

    tipos_servico = TiposServico.objects.prefetch_related('escalasservico_set').all().order_by('-ordem')
    today = now().date()  # Pegamos a data de hoje

    # Contagem de escalas ativas com Infoboard
    total_escalas_infoboard = EscalasServico.objects.filter(infoboard=True, ativa=True).count()

    # Criar um dicionário com estatísticas das escalas
    estatisticas_escalas = {}

    for escala in EscalasServico.objects.all():
        # Total de pessoas na escala
        total_pessoas = PessoaVinculadaEscalasServico.objects.filter(escala_servico=escala).count()

        # Número de dispensados HOJE (se data_inicio <= hoje <= data_fim)
        total_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento__escala_servico=escala,
            dispensa_data_inicio__lte=today,  # início <= hoje
            dispensa_data_fim__gte=today  # fim >= hoje
        ).count()

        # Pessoas disponíveis
        total_disponiveis = total_pessoas - total_dispensados

        # Guardamos os dados no dicionário
        estatisticas_escalas[escala.id] = {
            "total": total_pessoas,
            "dispensados": total_dispensados,
            "disponiveis": total_disponiveis
        }

    form = EscalasServicoForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escala de serviço adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico"))

    context = {
        'escala_adicionar': escala_adicionar,
        'tipos_servico': tipos_servico,
        'estatisticas_escalas': estatisticas_escalas,
        'form': form,
        'total_escalas_infoboard': total_escalas_infoboard  # Passamos o número para o template
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_editar(request, pk=None):
    escala_editar = 1

    tipos_servico = TiposServico.objects.prefetch_related('escalasservico_set').all().order_by('-ordem')

    # Contagem de escalas ativas com Infoboard
    total_escalas_infoboard = EscalasServico.objects.filter(infoboard=True, ativa=True).count()

    today = now().date()  # Pegamos a data de hoje

    escalas = EscalasServico.objects.all()

    # Criar um dicionário com estatísticas das escalas
    estatisticas_escalas = {}

    for escala in EscalasServico.objects.all():
        # Total de pessoas na escala
        total_pessoas = PessoaVinculadaEscalasServico.objects.filter(escala_servico=escala).count()

        # Número de dispensados HOJE (se data_inicio <= hoje <= data_fim)
        total_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento__escala_servico=escala,
            dispensa_data_inicio__lte=today,  # início <= hoje
            dispensa_data_fim__gte=today  # fim >= hoje
        ).count()

        # Pessoas disponíveis
        total_disponiveis = total_pessoas - total_dispensados

        # Guardamos os dados no dicionário
        estatisticas_escalas[escala.id] = {
            "total": total_pessoas,
            "dispensados": total_dispensados,
            "disponiveis": total_disponiveis,
            "total_escalas_infoboard": total_escalas_infoboard,
        }

    escala = get_object_or_404(EscalasServico, id=pk)

    form = EscalasServicoForm(request.POST or None, request.FILES or None, instance=escala)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escala de serviço editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico"))

    context = {
        'escala_editar': escala_editar,
        'escalas': escalas,
        'tipos_servico': tipos_servico,
        'estatisticas_escalas': estatisticas_escalas,
        'form': form
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_apagar(request, pk=None):
    try:
        escala = EscalasServico.objects.get(id=pk)
        escala.delete()
    except EscalasServico.DoesNotExist:
        messages.error(request, "Erro: A escala contém militares!")  # Exibe mensagem de erro na interface
    return HttpResponseRedirect(reverse('comando_secrcmd_gestao_escalas_servico'))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados(request, pk=None):
    escala = get_object_or_404(EscalasServico, id=pk)
    hoje = timezone.now()

    # Subconsulta para verificar se a pessoa tem dispensas a decorrer
    dispensa_ativa = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        escalamento=OuterRef('pk')
    ).filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje
    )

    escalados = PessoaVinculadaEscalasServico.objects.filter(
        Q(escala_servico=pk) &
        (Q(data_fim__isnull=True) | Q(data_fim__gte=hoje.date()))
    ).annotate(
        tem_dispensa_ativa=Exists(dispensa_ativa)  # Adiciona um campo booleano
    ).prefetch_related(
        Prefetch(
            'pessoa_vinculada_escalas_servico_dispensas',
            queryset=PessoaVinculadaEscalasServicoDispensas.objects.filter(
                Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True)
            )
        )
    )

    nr_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje,
        escalamento__escala_servico=pk
    ).values('escalamento__pessoa_vinculada').distinct().count()

    nr_escalados = escalados.count()

    nr_disponiveis = nr_escalados - nr_dispensados

    context = {
        'escala': escala,
        'escalados': escalados,
        'nr_escalados': nr_escalados,
        'nr_dispensados': nr_dispensados,
        'nr_disponiveis': nr_disponiveis,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_global(request, pk=None):
    escalados_global = 1
    escala = get_object_or_404(EscalasServico, id=pk)
    hoje = timezone.now()

    # Subconsulta para verificar se a pessoa tem dispensas a decorrer
    dispensa_ativa = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        escalamento=OuterRef('pk')
    ).filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje
    )

    escalados = PessoaVinculadaEscalasServico.objects.filter(
        Q(escala_servico=pk)).annotate(
        tem_dispensa_ativa=Exists(dispensa_ativa)  # Adiciona um campo booleano
    ).prefetch_related(
        Prefetch(
            'pessoa_vinculada_escalas_servico_dispensas',
            queryset=PessoaVinculadaEscalasServicoDispensas.objects.filter(
                Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True)
            )
        )
    )

    nr_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje,
        escalamento__escala_servico=pk
    ).values('escalamento__pessoa_vinculada').distinct().count()

    nr_escalados = escalados.count()

    nr_disponiveis = nr_escalados - nr_dispensados

    context = {
        'escalados_global': escalados_global,
        'escala': escala,
        'escalados': escalados,
        'nr_escalados': nr_escalados,
        'nr_dispensados': nr_dispensados,
        'nr_disponiveis': nr_disponiveis,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_adicionar(request, pk=None):
    adicionar = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    escala = get_object_or_404(EscalasServico, id=pk)
    hoje = timezone.now()

    # Subconsulta para verificar se a pessoa tem dispensas a decorrer
    dispensa_ativa = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        escalamento=OuterRef('pk')
    ).filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje
    )

    escalados = PessoaVinculadaEscalasServico.objects.filter(
        Q(escala_servico=pk) &
        (Q(data_fim__isnull=True) | Q(data_fim__gte=hoje.date()))
    ).annotate(
        tem_dispensa_ativa=Exists(dispensa_ativa)  # Adiciona um campo booleano
    ).prefetch_related(
        Prefetch(
            'pessoa_vinculada_escalas_servico_dispensas',
            queryset=PessoaVinculadaEscalasServicoDispensas.objects.filter(
                Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True)
            )
        )
    )

    nr_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje,
        escalamento__escala_servico=pk
    ).values('escalamento__pessoa_vinculada').distinct().count()

    nr_escalados = escalados.count()

    nr_disponiveis = nr_escalados - nr_dispensados

    form = PessoaVinculadaEscalasServicoForm(request.POST or None, request.FILES or None, initial={'escala_servico': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_escala_escalados", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'adicionar': adicionar,
        'escala': escala,
        'escalados': escalados,
        'nr_escalados': nr_escalados,
        'nr_dispensados': nr_dispensados,
        'nr_disponiveis': nr_disponiveis,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_editar(request, pk=None, pkk=None):
    adicionar = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    escala = get_object_or_404(EscalasServico, id=pk)
    hoje = timezone.now()

    # Subconsulta para verificar se a pessoa tem dispensas a decorrer
    dispensa_ativa = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        escalamento=OuterRef('pk')
    ).filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje
    )

    escalados = PessoaVinculadaEscalasServico.objects.filter(
        Q(escala_servico=pk) &
        (Q(data_fim__isnull=True) | Q(data_fim__gte=hoje.date()))
    ).annotate(
        tem_dispensa_ativa=Exists(dispensa_ativa)  # Adiciona um campo booleano
    ).prefetch_related(
        Prefetch(
            'pessoa_vinculada_escalas_servico_dispensas',
            queryset=PessoaVinculadaEscalasServicoDispensas.objects.filter(
                Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True)
            )
        )
    )

    nr_dispensados = PessoaVinculadaEscalasServicoDispensas.objects.filter(
        Q(dispensa_data_fim__gte=hoje) | Q(dispensa_data_fim__isnull=True),
        dispensa_data_inicio__lte=hoje,
        escalamento__escala_servico=pk
    ).values('escalamento__pessoa_vinculada').distinct().count()

    nr_escalados = escalados.count()

    nr_disponiveis = nr_escalados - nr_dispensados

    escalado = get_object_or_404(PessoaVinculadaEscalasServico, id=pkk)

    form = PessoaVinculadaEscalasServicoForm(request.POST or None, request.FILES or None, instance=escalado)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_escala_escalados", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'adicionar': adicionar,
        'escala': escala,
        'escalado': escalado,
        'escalados': escalados,
        'nr_escalados': nr_escalados,
        'nr_dispensados': nr_dispensados,
        'nr_disponiveis': nr_disponiveis,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_apagar(request, pk=None, pkk=None):
    try:
        escalado = get_object_or_404(PessoaVinculadaEscalasServico, id=pkk)
        escalado.delete()
    except PessoaVinculadaEscalasServico.DoesNotExist:
        messages.error(request, "Erro: Esta pessoa tem dispensas associadas. Remova as dispensas para poder apagar a pessoa da escala!")  # Exibe mensagem de erro na interface
    return HttpResponseRedirect(reverse('comando_secrcmd_gestao_escalas_servico_escala_escalados', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    escala = get_object_or_404(EscalasServico, id=pk)
    escalado = get_object_or_404(PessoaVinculadaEscalasServico, id=pkk)
    dispensas = PessoaVinculadaEscalasServicoDispensas.objects.filter(escalamento=pkk).order_by('-dispensa_data_fim')

    context = {
        'feriados_anuais': feriados_anuais,
        'escala': escala,
        'escalado': escalado,
        'dispensas': dispensas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/dispensas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_adicionar(request, pk=None, pkk=None):
    dispensa_adicionar = 1
    feriados_anuais = FeriadosGlobal.objects.all()

    escala = get_object_or_404(EscalasServico, id=pk)
    escalado = get_object_or_404(PessoaVinculadaEscalasServico, id=pkk)
    dispensas = PessoaVinculadaEscalasServicoDispensas.objects.filter(escalamento=pkk)
    form = PessoaVinculadaEscalasServicoDispensasForm(request.POST or None, request.FILES or None, initial={'escalamento': pkk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')

        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'dispensa_adicionar': dispensa_adicionar,
        'escala': escala,
        'escalado': escalado,
        'dispensas': dispensas,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/dispensas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_editar(request, pk=None, pkk=None, pkkk=None):
    dispensa_editar = 1
    feriados_anuais = FeriadosGlobal.objects.all()

    escala = get_object_or_404(EscalasServico, id=pk)
    escalado = get_object_or_404(PessoaVinculadaEscalasServico, id=pkk)
    dispensas = PessoaVinculadaEscalasServicoDispensas.objects.filter(escalamento=pkk)

    dispensa = get_object_or_404(PessoaVinculadaEscalasServicoDispensas, id=pkkk)

    form = PessoaVinculadaEscalasServicoDispensasForm(request.POST or None, request.FILES or None, instance=dispensa)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa editada com sucesso!')

        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'dispensa_editar': dispensa_editar,
        'escala': escala,
        'escalado': escalado,
        'dispensas': dispensas,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/escala/dispensas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_apagar(request, pk=None, pkk=None, pkkk=None):
    dispensa = get_object_or_404(PessoaVinculadaEscalasServicoDispensas, id=pkkk)
    dispensa.delete()

    messages.success(request, 'Dispensa apagada com sucesso!')

    return HttpResponseRedirect(reverse('comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas', kwargs={'pk': pk, 'pkk': pkk}))


# _________________________________________________________________________________________________________________________________________________________________________________________________ #

@login_required(login_url="/login/")
def ajax_definir_tipo_escala(request):
    data_str = request.GET.get('data')
    if not data_str:
        return JsonResponse({'tipo': 'A'})
    try:
        data_obj = datetime.strptime(data_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({'tipo': 'A'})
    if data_obj.weekday() in (5, 6) or FeriadosGlobal.objects.filter(data=data_obj).exists():
        return JsonResponse({'tipo': 'B'})
    return JsonResponse({'tipo': 'A'})


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_registo_escala(request):
    from calendar import monthrange

    # --------------- ESCALAS BASE ---------------
    escalas_base = EscalasServico.objects.filter(espelho_os=True, ativa=True).order_by('ordem')
    feriados_anuais = FeriadosGlobal.objects.all().order_by('data')

    # --------------- EXPANDE POR total_efetivo ---------------
    escalas_expandida = []
    for escala in escalas_base:
        total = escala.total_efetivo or 1
        for i in range(total):
            escalas_expandida.append({"obj": escala, "indice": i + 1})

    # --------------- DETERMINAR DIA DE REFERÊNCIA ---------------
    modo = "adicionar"
    registo_existente = None
    hoje = date.today()
    dia_obj = hoje

    editar_str = request.GET.get('editar')
    adicionar_str = request.GET.get('adicionar')
    dia_base_str = request.GET.get('dia_base')
    tipo_esperado = request.GET.get('tipo_esperado')  # 👈 novo parâmetro

    if editar_str:
        try:
            dia_obj = datetime.strptime(editar_str, "%Y-%m-%d").date()
        except ValueError:
            dia_obj = hoje
        registo_existente = EscalasServicoRegistoEscala.objects.filter(dia=dia_obj).first()
        modo = "edicao" if registo_existente else "adicionar"

    elif adicionar_str:
        try:
            dia_obj = datetime.strptime(adicionar_str, "%Y-%m-%d").date()
        except ValueError:
            dia_obj = hoje
        modo = "adicionar"

    elif dia_base_str:
        try:
            dia_obj = datetime.strptime(dia_base_str, "%Y-%m-%d").date()
        except ValueError:
            dia_obj = hoje
        registo_existente = EscalasServicoRegistoEscala.objects.filter(dia=dia_obj).first()
        modo = "edicao" if registo_existente else "adicionar"

    else:
        registo_hoje = EscalasServicoRegistoEscala.objects.filter(dia=hoje).first()
        if registo_hoje:
            modo = "edicao"
            registo_existente = registo_hoje
            dia_obj = hoje
        else:
            modo = "adicionar"
            dia_obj = hoje

    # --------------- GERAR CALENDÁRIO (3 MESES) ---------------
    meses_pt = [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]

    meses = []
    for offset in (-1, 0, 1):
        mes_ref = (dia_obj.month - 1 + offset) % 12 + 1
        ano_ref = dia_obj.year + ((dia_obj.month - 1 + offset) // 12)
        _, dias_no_mes = monthrange(ano_ref, mes_ref)

        dias = []
        for d in range(1, dias_no_mes + 1):
            data_dia = date(ano_ref, mes_ref, d)
            reg = EscalasServicoRegistoEscala.objects.filter(dia=data_dia).first()

            is_fds = data_dia.weekday() in (5, 6)
            is_feriado = FeriadosGlobal.objects.filter(data=data_dia).exists()

            if not reg:
                cor = "#f0f0f0"
            elif reg.saiu_os is False and reg.efetivado is False:
                cor = "#fbfabd"
            elif reg.saiu_os is True and reg.efetivado is False:
                cor = "#aff3e6"
            elif reg.saiu_os is True and reg.efetivado is True:
                cor = "#9ed0f1"
            else:
                cor = "#f0f0f0"

            dias.append({
                "data": data_dia,
                "dia": d,
                "tem_registo": bool(reg),
                "cor": cor,
                "is_fds": is_fds,
                "is_feriado": is_feriado,
            })

        meses.append({
            "nome": meses_pt[mes_ref - 1],
            "ano": ano_ref,
            "dias": dias,
        })

    # --------------- PESSOAS POR ESCALA ---------------
    pessoas_por_escala = {}
    for escala in escalas_base:
        pessoas_ativas = (
            PessoaVinculadaEscalasServico.objects
            .filter(escala_servico=escala)
            .filter(models.Q(data_fim__isnull=True) | models.Q(data_fim__gte=dia_obj))
            .select_related('pessoa_vinculada')
        )
        pessoas_por_escala[escala.id] = [p.pessoa_vinculada for p in pessoas_ativas]

    # --------------- VALORES EXISTENTES ---------------
    valores_escala = {}
    if modo == "edicao" and registo_existente:
        for item in registo_existente.itens.all():
            valores_escala.setdefault(item.escala_servico.id, {})[item.indice] = {
                'efetivo': item.efetivo or '',
                'pt_pd': item.pt_pd or '',
                'efetivo_pt_pd': item.efetivo_pt_pd or '',
                'reserva': item.reserva or '',
                'efetivo_inopinado': item.efetivo_inopinado or '',
                'efetivo_inopinado_conta_para_dois': item.efetivo_inopinado_conta_para_dois,
                'data_hora_entrada_efetivo': item.data_hora_entrada_efetivo.strftime("%d/%m/%Y %H:%M") if item.data_hora_entrada_efetivo else '',
                'data_hora_entrada_efetivo_inopinado': item.data_hora_entrada_efetivo_inopinado.strftime("%d/%m/%Y %H:%M") if item.data_hora_entrada_efetivo_inopinado else '',
            }

    # --------------- FORM (POST/GET) ---------------
    if request.method == 'POST':
        form = EscalasServicoRegistoEscalaForm(request.POST, instance=registo_existente)
        if form.is_valid():
            dia_txt = form.cleaned_data.get('dia')
            if isinstance(dia_txt, str):
                try:
                    form.instance.dia = datetime.strptime(dia_txt, "%d/%m/%Y").date()
                except ValueError:
                    messages.error(request, "Data inválida. Usa o formato DD/MM/AAAA.")
                    return redirect('comando_secrcmd_gestao_escalas_servico_registo_escala')

            registo = form.save(commit=False)
            registo.save()

            # 🔹 Atualiza ou cria itens
            for escala_item in escalas_expandida:
                escala = escala_item["obj"]
                indice = escala_item["indice"]
                item, _ = EscalasServicoRegistoEscalaItem.objects.get_or_create(
                    registo=registo,
                    escala_servico=escala,
                    indice=indice,
                )
                item.efetivo = request.POST.get(f"efetivo_{escala.id}_{indice}", "")
                item.pt_pd = request.POST.get(f"pt_pd_{escala.id}_{indice}", "")
                item.efetivo_pt_pd = request.POST.get(f"efetivo_pt_pd_{escala.id}_{indice}", "")
                item.reserva = request.POST.get(f"reserva_{escala.id}_{indice}", "")
                item.efetivo_inopinado = request.POST.get(f"efetivo_inopinado_{escala.id}_{indice}", "")
                item.efetivo_inopinado_conta_para_dois = (
                        request.POST.get(f"efetivo_inopinado_conta_para_dois_{escala.id}_{indice}") == "on"
                )
                valor_ef = request.POST.get(f"data_hora_entrada_efetivo_{escala.id}_{indice}", "")
                if valor_ef:
                    try:
                        item.data_hora_entrada_efetivo = datetime.strptime(valor_ef, "%d/%m/%Y %H:%M")
                    except ValueError:
                        item.data_hora_entrada_efetivo = None
                else:
                    item.data_hora_entrada_efetivo = None
                valor_inop = request.POST.get(f"data_hora_entrada_efetivo_inopinado_{escala.id}_{indice}", "")
                if valor_inop:
                    try:
                        item.data_hora_entrada_efetivo_inopinado = datetime.strptime(valor_inop, "%d/%m/%Y %H:%M")
                    except ValueError:
                        item.data_hora_entrada_efetivo_inopinado = None
                else:
                    item.data_hora_entrada_efetivo_inopinado = None
                item.save()

            messages.success(request, f"Registo de {form.instance.dia.strftime('%d/%m/%Y')} gravado com sucesso!")

            # 🔹 Redireciona sempre em modo edição (já existe)
            data_redirect = form.instance.dia.strftime('%Y-%m-%d')
            return redirect(f"{reverse('comando_secrcmd_gestao_escalas_servico_registo_escala')}?editar={data_redirect}")
        else:
            messages.error(request, "Erro ao processar o formulário.")
    else:
        if registo_existente:
            form = EscalasServicoRegistoEscalaForm(instance=registo_existente)
        else:
            initial_data = {"dia": dia_obj.strftime("%d/%m/%Y")}
            # 👇 lógica final de definição automática de tipo_escala
            if tipo_esperado in ["A", "B"]:
                initial_data["tipo_escala"] = tipo_esperado
            else:
                if dia_obj.weekday() in (5, 6) or FeriadosGlobal.objects.filter(data=dia_obj).exists():
                    initial_data["tipo_escala"] = "B"
                else:
                    initial_data["tipo_escala"] = "A"
            form = EscalasServicoRegistoEscalaForm(initial=initial_data)

    # Determinar se existe pelo menos 1 efetivo_inopinado no registo
    mostrar_colunas_extra = False

    if registo_existente:
        mostrar_colunas_extra = EscalasServicoRegistoEscalaItem.objects.filter(
            registo=registo_existente,
            efetivo_inopinado__isnull=False
        ).exclude(efetivo_inopinado="").exists()

    context = {
        'form': form,
        'meses': meses,
        'modo': modo,
        'escalas_expandida': escalas_expandida,
        'pessoas_por_escala': pessoas_por_escala,
        'feriados_anuais': feriados_anuais,
        'valores_escala': valores_escala,
        'dia_base_iso': dia_obj.strftime("%Y-%m-%d"),
        'dia_base_pt': dia_obj.strftime("%d/%m/%Y"),
        'today': date.today(),
        'mostrar_colunas_extra': mostrar_colunas_extra,

    }

    # --- Permissões do utilizador ---
    pode_editar_totalmente = request.user.groups.filter(
        name__in=["CMD Chefe Secretaria de Comando", "ADMIN Administradores"]
    ).exists()

    # --- Caso o registo esteja efetivado e o utilizador não tenha permissões totais ---
    bloquear_campos = False
    if registo_existente and registo_existente.efetivado and not pode_editar_totalmente:
        bloquear_campos = True

    # --------------- ITENS INOPINADOS BLOQUEADOS ---------------
    itens_inop_bloqueados = set()

    if registo_existente:
        inopinados_lancados = (
            EscalasServicoRegistoEscalaItem.objects.filter(
                Q(registo=registo_existente) &
                ~Q(efetivo_inopinado__isnull=True) &
                ~Q(efetivo_inopinado__exact='') &
                Q(controlo_inopinado__lancado_em_os=True)
            )
            .values_list('escala_servico_id', 'indice')
        )
        itens_inop_bloqueados = {f"{e_id}_{idx}" for e_id, idx in inopinados_lancados}

    context.update({
        'pode_editar_totalmente': pode_editar_totalmente,
        'bloquear_campos': bloquear_campos,
        # Para o template (server-side “disabled”)
        'itens_inop_bloqueados': list(itens_inop_bloqueados),  # lista → “in” funciona no template
        # Para o JS (client-side reforço)
        'itens_inop_bloqueados_json': json.dumps(list(itens_inop_bloqueados)),
    })

    return render(
        request,
        'gestao/comando/secr_cmd/gestao/escalas_servico/registo_escala/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_registo_escala_controlo_efetivo_inopinado(request):
    from datetime import datetime, date, time

    # === FORMATADORES MILITARES ===
    def formatar_data_militar(d):
        """Retorna DDMMMYY — Ex: 17NOV25"""
        meses = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN",
                 "JUL", "AGO", "SET", "OUT", "NOV", "DEC"]

        if isinstance(d, str):
            try:
                d = datetime.strptime(d, "%Y-%m-%d")
            except:
                return ""

        if isinstance(d, datetime):
            return f"{d.day:02d}{meses[d.month - 1]}{str(d.year)[-2:]}"
        if isinstance(d, date):
            return f"{d.day:02d}{meses[d.month - 1]}{str(d.year)[-2:]}"
        return ""

    def formatar_data_hora_militar(dt):
        """Retorna DDHHMMMMMYY — Ex: 250315NOV25"""
        meses = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN",
                 "JUL", "AGO", "SET", "OUT", "NOV", "DEC"]

        if dt is None:
            return ""

        # Se for string
        if isinstance(dt, str):
            try:
                dt = datetime.strptime(dt, "%Y-%m-%d %H:%M")
            except:
                try:
                    dt = datetime.strptime(dt, "%Y-%m-%d")
                except:
                    return ""

        # Se for date → datetime com hora 00:00
        if isinstance(dt, date) and not isinstance(dt, datetime):
            dt = datetime.combine(dt, time(0, 0))

        return f"{dt.day:02d}{dt.hour:02d}{dt.minute:02d}{meses[dt.month - 1]}{str(dt.year)[-2:]}"

    # === FILTROS ===
    mostrar_todos = request.GET.get("mostrar_todos") == "1"

    itens_inop = (
        EscalasServicoRegistoEscalaItem.objects
        .filter(~models.Q(efetivo_inopinado__isnull=True),
                ~models.Q(efetivo_inopinado__exact=""))
        .select_related("registo", "escala_servico")
        .order_by("-registo__dia")
    )

    if not mostrar_todos:
        itens_inop = itens_inop.filter(
            models.Q(controlo_inopinado__isnull=True) |
            models.Q(controlo_inopinado__lancado_em_os=False)
        )

    # === PROCESSAMENTO ===
    registros = []

    for item in itens_inop:

        reg = item.registo
        controlo = getattr(item, "controlo_inopinado", None)

        # --- Determinar formato correto da data ---
        if item.efetivo_inopinado_conta_para_dois:
            data_fmt = formatar_data_hora_militar(item.data_hora_entrada_efetivo_inopinado or reg.dia)
        else:
            data_fmt = formatar_data_militar(reg.dia)

        # --- Texto militar ---
        if item.efetivo_inopinado_conta_para_dois:
            texto = (
                f"Em {data_fmt} entrou de Serviço de {item.escala_servico.nome} "
                f"o {item.efetivo_inopinado} em substituição de {item.efetivo}."
            )
        else:
            texto = (
                f"Em {data_fmt} entrou de Serviço de {item.escala_servico.nome} "
                f"o {item.efetivo_inopinado} e não o {item.efetivo}, como publicado."
            )

        registros.append({
            "id": item.id,
            "dia": reg.dia,
            "escala_servico": item.escala_servico.nome,
            "efetivo": item.efetivo,
            "efetivo_inopinado": item.efetivo_inopinado,
            "texto_detalhe": texto,
            "lancado_em_os": controlo.lancado_em_os if controlo else False,
            "data_os": controlo.data_os if controlo else None,
            "numero_os": controlo.numero_os if controlo else "",
        })

    context = {
        "registros": registros,
        "mostrar_todos": mostrar_todos,
    }

    return render(
        request,
        "gestao/comando/secr_cmd/gestao/escalas_servico/registo_escala/controlo_efetivo_inopinado.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_previsao_pdf(request, dia_str):
    from datetime import datetime, date, time

    # === FORMATADORES MILITARES ===
    def formatar_data_militar(d):
        meses = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN",
                 "JUL", "AGO", "SET", "OUT", "NOV", "DEC"]

        if isinstance(d, str):
            try: d = datetime.strptime(d, "%Y-%m-%d")
            except: return ""

        if isinstance(d, datetime):
            return f"{d.day:02d}{meses[d.month - 1]}{str(d.year)[-2:]}"
        if isinstance(d, date):
            return f"{d.day:02d}{meses[d.month - 1]}{str(d.year)[-2:]}"
        return ""

    def formatar_data_hora_militar(dt):
        meses = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN",
                 "JUL", "AGO", "SET", "OUT", "NOV", "DEC"]

        if dt is None:
            return ""

        if isinstance(dt, str):
            try:
                dt = datetime.strptime(dt, "%Y-%m-%d %H:%M")
            except:
                try:
                    dt = datetime.strptime(dt, "%Y-%m-%d")
                except:
                    return ""

        if isinstance(dt, date) and not isinstance(dt, datetime):
            dt = datetime.combine(dt, time(0, 0))

        return f"{dt.day:02d}{dt.hour:02d}{dt.minute:02d}{meses[dt.month - 1]}{str(dt.year)[-2:]}"

    # === DATA PRINCIPAL ===
    try:
        dia_obj = datetime.strptime(dia_str, "%Y-%m-%d").date()
    except ValueError:
        raise Http404("Data inválida")

    dias = [dia_obj]
    if dia_obj.weekday() == 5:  # sábado
        dias.append(dia_obj + timedelta(days=1))
        dias.append(dia_obj + timedelta(days=2))

    # === REGISTOS NORMAIS ===
    registos = []
    for d in dias:
        reg = EscalasServicoRegistoEscala.objects.filter(dia=d).first()
        if not reg:
            continue

        itens = reg.itens.select_related("escala_servico").order_by(
            "escala_servico__ordem", "indice"
        )

        linhas = []
        for item in itens:
            efetivo_str = item.efetivo or ""
            if item.pt_pd and item.efetivo_pt_pd:
                efetivo_str += f" {item.pt_pd} {item.efetivo_pt_pd}"

            linhas.append({
                "designacao": item.escala_servico.nome,
                "efetivo": efetivo_str.strip(),
                "reserva": item.reserva or "",
            })

        registos.append({
            "data": d,
            "registo": reg,
            "linhas": linhas,
        })

    # === INOPINADOS PENDENTES ===
    itens_inop_pendentes = (
        EscalasServicoRegistoEscalaItem.objects
        .filter(
            ~models.Q(efetivo_inopinado__isnull=True),
            ~models.Q(efetivo_inopinado__exact="")
        )
        .filter(
            models.Q(controlo_inopinado__isnull=True)
            | models.Q(controlo_inopinado__lancado_em_os=False)
        )
        .select_related("registo", "escala_servico")
        .order_by("-registo__dia")
    )

    inop_textos = []

    for item in itens_inop_pendentes:

        if item.efetivo_inopinado_conta_para_dois:
            data_fmt = formatar_data_hora_militar(item.data_hora_entrada_efetivo_inopinado or item.registo.dia)
        else:
            data_fmt = formatar_data_militar(item.registo.dia)

        if item.efetivo_inopinado_conta_para_dois:
            frase = (
                f"Em {data_fmt} entrou de Serviço de {item.escala_servico.nome} "
                f"o {item.efetivo_inopinado} em substituição de {item.efetivo}."
            )
        else:
            frase = (
                f"Em {data_fmt} entrou de Serviço de {item.escala_servico.nome} "
                f"o {item.efetivo_inopinado} e não o {item.efetivo}, como publicado."
            )

        inop_textos.append(frase)

    context = {
        "registos": registos,
        "inop_textos": inop_textos,
    }

    return render(
        request,
        "gestao/comando/secr_cmd/gestao/escalas_servico/registo_escala/previsao_servico.html",
        context
    )


@login_required(login_url="/login/")
def ajax_atualizar_efetivo_inopinado(request, item_id):
    feriados_anuais = FeriadosGlobal.objects.all().order_by('data')
    item = get_object_or_404(EscalasServicoRegistoEscalaItem, pk=item_id)
    controlo, _ = EfetivoInopinadoControlo.objects.get_or_create(item=item)

    if request.method == "POST":
        form = EfetivoInopinadoControloForm(request.POST, instance=controlo)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors}, status=400)

    form = EfetivoInopinadoControloForm(instance=controlo)
    return render(
        request,
        "gestao/comando/secr_cmd/gestao/escalas_servico/registo_escala/popup_editar_inopinado.html",
        {"form": form, "item": item, "feriados_anuais": feriados_anuais, }  # request.path fica disponível na template
    )


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livros_escala(request):
    from calendar import monthrange
    hoje = date.today()

    # 🔹 Escalas com espelho_os = True
    escalas = EscalasServico.objects.filter(espelho_os=True, ativa=True).order_by("ordem")

    # 🔹 Valores do filtro
    escala_id = request.GET.get("escala_id") or (escalas.first().id if escalas.exists() else None)
    data_inicio_str = request.GET.get("data_inicio_filtro")
    data_fim_str = request.GET.get("data_fim_filtro")

    # 🔹 Intervalo padrão: mês atual
    if not data_inicio_str or not data_fim_str:
        primeiro_dia = hoje.replace(day=1)
        _, ultimo_dia_num = monthrange(hoje.year, hoje.month)
        ultimo_dia = hoje.replace(day=ultimo_dia_num)
        data_inicio = primeiro_dia
        data_fim = ultimo_dia
    else:
        data_inicio = datetime.strptime(data_inicio_str, "%d/%m/%Y").date()
        data_fim = datetime.strptime(data_fim_str, "%d/%m/%Y").date()

    # 🔹 Escala selecionada
    escala_selecionada = (
        EscalasServico.objects
        .filter(id=escala_id)
        .select_related("tipo_servico")
        .first()
    )

    entradas = []
    if escala_selecionada:
        # 🔹 Recolhe apenas registos válidos (efetivados e com número de O.S.)
        registos = (
            EscalasServicoRegistoEscala.objects
            .filter(
                dia__range=(data_inicio, data_fim),
                efetivado=True,
            )
            .exclude(models.Q(numero_os__isnull=True) | models.Q(numero_os=""))
            .order_by("dia")
        )

        reg_dict = {r.dia: r for r in registos}

        # 🔹 Gera todos os dias no intervalo
        dia_atual = data_inicio
        while dia_atual <= data_fim:
            reg = reg_dict.get(dia_atual)
            if reg:
                itens = (
                    EscalasServicoRegistoEscalaItem.objects
                    .filter(registo=reg, escala_servico=escala_selecionada)
                    .order_by("indice")
                )

                tipo = reg.tipo_escala
                numero_os = reg.numero_os or "---"

                # 🔹 Concatena todos os efetivos e reservas
                efetivos = []
                reservas = []
                observacoes = []

                for it in itens:

                    efetivos_item = []
                    reservas_item = []

                    # Sempre começa pelo efetivo normal
                    if it.efetivo:
                        efetivos_item.append(it.efetivo)

                    # Tenta obter controlo (se existir)
                    try:
                        controlo = it.controlo_inopinado
                    except EfetivoInopinadoControlo.DoesNotExist:
                        controlo = None

                    publicado = bool(controlo and controlo.lancado_em_os)

                    # === CASO 1: conta_para_dois=True E publicado em O.S. ===
                    if it.efetivo_inopinado_conta_para_dois and publicado:
                        if it.efetivo_inopinado:
                            efetivos_item.append(it.efetivo_inopinado)

                        # Observação extra (se houver OS)
                        if controlo and controlo.numero_os:
                            observacoes.append(
                                f"Alteração no efetivo publicada na O.S. {controlo.numero_os}"
                            )

                    # === CASO 2: conta_para_dois=False mas publicado em O.S. ===
                    elif (not it.efetivo_inopinado_conta_para_dois) and publicado:
                        if it.efetivo_inopinado:
                            efetivos_item = [it.efetivo_inopinado]  # substitui completamente

                        if controlo and controlo.numero_os:
                            observacoes.append(
                                f"Alteração no efetivo publicada na O.S. {controlo.numero_os}"
                            )

                    # === CASO 3: não publicado em O.S. ===
                    # mantém somente o efetivo normal (já está no início)

                    # Reserva igual
                    if it.reserva:
                        reservas_item.append(it.reserva)

                    efetivos.extend(efetivos_item)
                    reservas.extend(reservas_item)

                # ✅ Concatenação final para o template
                efetivo = "<br>".join(efetivos) if efetivos else "---------"
                reserva = "<br>".join(reservas) if reservas else "---------"
                obs_texto = "<br>".join(observacoes) if observacoes else ""

            else:
                tipo = "---"
                efetivo = "---------"
                reserva = "---------"
                numero_os = "---"
                obs_texto = ""

            # 🔹 Destacar sábados, domingos e feriados
            is_b = (tipo == "B")
            is_fds = dia_atual.weekday() in (5, 6)
            is_feriado = FeriadosGlobal.objects.filter(data=dia_atual).exists()
            highlight = is_b or is_fds or is_feriado

            entradas.append({
                "data": dia_atual,
                "tipo": tipo,
                "efetivo": efetivo,
                "reserva": reserva,
                "numero_os": numero_os,
                "observacoes": obs_texto,  # 👈 Enviado para o template
                "highlight": highlight,
            })
            dia_atual += timedelta(days=1)

    context = {
        "escalas": escalas,
        "escala_selecionada": escala_selecionada,
        "entradas": entradas,
        "data_inicio_filtro": data_inicio.strftime("%d/%m/%Y"),
        "data_fim_filtro": data_fim.strftime("%d/%m/%Y"),
        "feriados_anuais": FeriadosGlobal.objects.all(),
        "hoje": hoje,
    }

    return render(
        request,
        "gestao/comando/secr_cmd/gestao/escalas_servico/registo_escala/registo_escalas_imprimir.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livro_escalas(request):
    tipos_servico = TiposServico.objects.all()

    def gerar_cor(tipo_servico_nome):
        hash_object = hashlib.md5(tipo_servico_nome.encode())
        hex_color = "#" + hash_object.hexdigest()[:6]
        return hex_color

    cores_tipos_servico = {tipo.nome: gerar_cor(tipo.nome) for tipo in tipos_servico}

    livros_escala = EscalasServicoLivrosEscala.objects.filter(escala_servico__isnull=False).order_by('-escala_servico__tipo_servico__ordem', 'escala_servico__ordem')

    context = {
        'livros_escala': livros_escala,
        'cores_tipos_servico': cores_tipos_servico,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/livro_escalas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_livro_escala = 1

    tipos_servico = TiposServico.objects.all()

    def gerar_cor(tipo_servico_nome):
        hash_object = hashlib.md5(tipo_servico_nome.encode())
        hex_color = "#" + hash_object.hexdigest()[:6]
        return hex_color

    cores_tipos_servico = {tipo.nome: gerar_cor(tipo.nome) for tipo in tipos_servico}

    livros_escala = EscalasServicoLivrosEscala.objects.filter(escala_servico__isnull=False).order_by('-escala_servico__tipo_servico__ordem', 'escala_servico__ordem')

    livro_escala = get_object_or_404(EscalasServicoLivrosEscala, id=pk)

    entradas_livro_escala = PessoaVinculadaEscalasServicoLivrosEscala.objects.filter(livro_escala=pk)

    page = request.GET.get('page', 1)
    paginator = Paginator(entradas_livro_escala, 365)
    try:
        entradas = paginator.page(page)
    except PageNotAnInteger:
        entradas = paginator.page(1)
    except EmptyPage:
        entradas = paginator.page(paginator.num_pages)

    form = PessoaVinculadaEscalasServicoLivrosEscalaForm(request.POST or None, request.FILES or None, initial={'livro_escala': livro_escala})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.livro_escala = livro_escala
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')

        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'adicionar_livro_escala': adicionar_livro_escala,
        'entradas_livro_escala': entradas_livro_escala,
        'entradas': entradas,
        'livros_escala': livros_escala,
        'cores_tipos_servico': cores_tipos_servico,
        'livro_escala': livro_escala,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/livro_escalas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livro_escalas_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_livro_escala = 1

    tipos_servico = TiposServico.objects.all()

    def gerar_cor(tipo_servico_nome):
        hash_object = hashlib.md5(tipo_servico_nome.encode())
        hex_color = "#" + hash_object.hexdigest()[:6]
        return hex_color

    cores_tipos_servico = {tipo.nome: gerar_cor(tipo.nome) for tipo in tipos_servico}

    livros_escala = EscalasServicoLivrosEscala.objects.filter(escala_servico__isnull=False).order_by('escala_servico__tipo_servico__ordem', 'escala_servico__ordem')

    livro_escala = get_object_or_404(EscalasServicoLivrosEscala, id=pk)

    entradas_livro_escala = PessoaVinculadaEscalasServicoLivrosEscala.objects.filter(livro_escala=pk)

    page = request.GET.get('page', 1)

    paginator = Paginator(entradas_livro_escala, 365)

    try:
        entradas = paginator.page(page)
    except PageNotAnInteger:
        entradas = paginator.page(1)
    except EmptyPage:
        entradas = paginator.page(paginator.num_pages)

    entrada = get_object_or_404(PessoaVinculadaEscalasServicoLivrosEscala, id=pkk)

    form = PessoaVinculadaEscalasServicoLivrosEscalaForm(request.POST or None, request.FILES or None, instance=entrada)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.livro_escala = livro_escala
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')

        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'editar_livro_escala': editar_livro_escala,
        'entradas_livro_escala': entradas_livro_escala,
        'entradas': entradas,
        'livros_escala': livros_escala,
        'cores_tipos_servico': cores_tipos_servico,
        'livro_escala': livro_escala,
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/livro_escalas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livro_escalas_apagar(request, pk=None, pkk=None):
    entrada = get_object_or_404(PessoaVinculadaEscalasServicoLivrosEscala, id=pkk)
    entrada.delete()

    messages.success(request, 'Dispensa apagada com sucesso!')

    return HttpResponseRedirect(reverse('comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_livro_escalas_imprimir(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    livro_escala = get_object_or_404(EscalasServicoLivrosEscala, id=pk)

    # ✅ Pegamos o primeiro e último dia do mês atual como padrão
    hoje = now().date()
    primeiro_dia_mes = hoje.replace(day=1)
    ultimo_dia_mes = (primeiro_dia_mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)

    # ✅ Pegamos os filtros do usuário
    data_inicio_filtro = request.GET.get('data_inicio_filtro')
    data_fim_filtro = request.GET.get('data_fim_filtro')

    def converter_para_iso(data_str):
        """ Converte data de 'd/m/Y' para 'YYYY-MM-DD' se for válida. """
        try:
            return dt.strptime(data_str, '%d/%m/%Y').strftime('%Y-%m-%d')
        except (ValueError, TypeError):
            return None  # Retorna None se a conversão falhar

    # ✅ Convertendo as datas do formulário
    data_inicio_filtro_iso = converter_para_iso(data_inicio_filtro) if data_inicio_filtro else primeiro_dia_mes.strftime('%Y-%m-%d')
    data_fim_filtro_iso = converter_para_iso(data_fim_filtro) if data_fim_filtro else ultimo_dia_mes.strftime('%Y-%m-%d')

    # ✅ Filtramos os registros dentro do intervalo de datas convertido
    entradas = PessoaVinculadaEscalasServicoLivrosEscala.objects.filter(
        livro_escala=pk,
        data_livro_escala__range=[data_inicio_filtro_iso, data_fim_filtro_iso]
    ).order_by('data_livro_escala')

    # ✅ Enviamos as datas para o template no formato d/m/Y
    data_inicio_filtro_exibicao = dt.strptime(data_inicio_filtro_iso, '%Y-%m-%d').strftime('%d/%m/%Y')
    data_fim_filtro_exibicao = dt.strptime(data_fim_filtro_iso, '%Y-%m-%d').strftime('%d/%m/%Y')

    context = {
        'feriados_anuais': feriados_anuais,
        'livro_escala': livro_escala,
        'entradas': entradas,
        'data_inicio_filtro': data_inicio_filtro_exibicao,
        'data_fim_filtro': data_fim_filtro_exibicao,
        'hoje': hoje,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/escalas_servico/livro_escalas/imprimir.html', context)
