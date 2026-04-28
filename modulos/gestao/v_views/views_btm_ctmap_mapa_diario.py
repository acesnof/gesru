from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import datetime, timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_situacoes_diarias_mapa_diario(request):
    subun_btm_ctmap = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')

    data_convertida = timezone.now()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")

    data_convertida_dezembro = data_convertida.month == 12

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    hoje = data_convertida.date()

    dia_atual = timezone.now()

    previsao = data_convertida.date() > dia_atual.date()

    segunda_feira_normal = hoje.isoweekday() == 1 and hoje not in feriados and (
            (hoje - timedelta(days=3)) not in feriados)

    terca_feira_normal = hoje.isoweekday() == 2 and hoje not in feriados and (
            (hoje - timedelta(days=1)) not in feriados)

    quarta_feira_normal = hoje.isoweekday() == 3 and hoje not in feriados and (
            (hoje - timedelta(days=1)) not in feriados)

    quinta_feira_normal = hoje.isoweekday() == 4 and hoje not in feriados and (
            (hoje - timedelta(days=1)) not in feriados)

    sexta_feira_normal = hoje.isoweekday() == 5 and hoje not in feriados and (
            (hoje - timedelta(days=1)) not in feriados)

    segunda_feira_e_sexta_feira_foi_feriado = hoje.isoweekday() == 1 and hoje not in feriados and (
            (hoje - timedelta(days=3)) in feriados)

    terca_feira_e_segunda_feira_foi_feriado = hoje.isoweekday() == 2 and hoje not in feriados and (
            (hoje - timedelta(days=1)) in feriados)

    quarta_feira_e_terca_feira_foi_feriado = hoje.isoweekday() == 3 and hoje not in feriados and (
            (hoje - timedelta(days=1)) in feriados)

    quinta_feira_e_quarta_feira_foi_feriado = hoje.isoweekday() == 4 and hoje not in feriados and (
            (hoje - timedelta(days=1)) in feriados)

    sexta_feira_e_quinta_feira_foi_feriado = hoje.isoweekday() == 5 and hoje not in feriados and (
            (hoje - timedelta(days=1)) in feriados)

    sexta_feira_e_segunda_feira_e_feriado = hoje.isoweekday() == 5 and ((hoje + timedelta(days=3)) in feriados)

    # DOIS DIAS SEGUIDOS FERIADOS

    segunda_feira_e_quinta_feira_e_sexta_feira_foram_feriados = hoje.isoweekday() == 1 and hoje not in feriados and (
            ((hoje - timedelta(days=3)) in feriados) and ((hoje - timedelta(days=4)) in feriados))

    terca_feira_e_sexta_feira_e_segunda_feira_foram_feriados = hoje.isoweekday() == 2 and hoje not in feriados and (
            ((hoje - timedelta(days=1)) in feriados) and ((hoje - timedelta(days=4)) in feriados))

    quarta_feira_e_segunda_e_terca_feira_foram_feriados = hoje.isoweekday() == 3 and hoje not in feriados and (
            ((hoje - timedelta(days=1)) in feriados) and ((hoje - timedelta(days=2)) in feriados))

    quinta_feira_e_terca_feira_e_quarta_feira_foram_feriados = hoje.isoweekday() == 4 and hoje not in feriados and (
            ((hoje - timedelta(days=1)) in feriados) and ((hoje - timedelta(days=2)) in feriados))

    sexta_feira_e_quarta_feira_e_quinta_feira_foram_feriados = hoje.isoweekday() == 5 and hoje not in feriados and (
            ((hoje - timedelta(days=1)) in feriados) and ((hoje - timedelta(days=2)) in feriados))

    sexta_feira_e_segunda_feira_e_terca_feira_sao_feriados = hoje.isoweekday() == 5 and hoje not in feriados and (
            ((hoje + timedelta(days=3)) in feriados) and ((hoje + timedelta(days=4)) in feriados))

    dia_feriado = hoje in feriados
    dia_anterior_feriado = (hoje - timedelta(days=1)) in feriados
    dia_posterior_feriado = (hoje + timedelta(days=1)) in feriados
    fim_de_semana = hoje.isoweekday() == 6 and hoje.isoweekday() == 7

    # LICENÇAS

    if previsao:
        lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior - CONTINUAÇÃO DE LICENÇA

        lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)

        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)

        lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior - CONTINUAÇÃO DE LICENÇA

        lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)

        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)

        lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior
    lancamento_os_cit_inicio_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_inicio_normal = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_inicio_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
        &
        Q(data_hora_fim__date__lte=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
        &
        Q(data_hora_fim__date__lte=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_cit_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida - timedelta(days=1))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_baixa_hospitalar_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_inicio__date=(data_convertida - timedelta(days=1)))

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    lancamento_os_baixa_hospitalar_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    a = lancamento_os_licencas_inicio_to_dia_util_anterior and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    b = lancamento_os_licencas_inicio_to_dia_util_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    c = lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira and segunda_feira_normal
    d = lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    e = lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    f = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio
    g = lancamento_os_licenca_mesmo_dia_contagem_seguidos and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    h = lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    i = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira and segunda_feira_normal
    j = lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    k = lancamento_os_cit_inicio_segunda_feira and segunda_feira_normal
    l = lancamento_os_cit_inicio_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    m = lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    n = lancamento_os_cit_inicio_normal and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)

    aa = lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao
    ab = lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao
    ac = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ad = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira and segunda_feira_normal
    ae = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    af = lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    ag = lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira and segunda_feira_normal
    ah = lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    ai = lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    aj = lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ak = lancamento_os_cit_apresentacao_segunda_feira and segunda_feira_normal
    al = lancamento_os_cit_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    am = lancamento_os_cit_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    an = lancamento_os_cit_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)

    ao = lancamento_os_baixa_hospitalar_apresentacao

    anexo_licencas = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an
    anexo_cit = k or l or m or n
    inicio = a or b or c or d or e or f or g or h or i or j or l or m or n
    apresentacao = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an or ao

    nr_oficiais_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    nr_oficiais_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nr_oficiais_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    nr_oficiais_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    nr_oficiais_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Diligência") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")
         )
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    if previsao:
        nr_oficiais_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        nr_oficiais_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    nr_oficiais_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI02") | Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI022"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_oficiais_indisponiveis_total = nr_oficiais_indisponiveis_diligencia + nr_oficiais_indisponiveis_ausentes_sl + nr_oficiais_indisponiveis_doentes_convalescentes + nr_oficiais_indisponiveis_licenca + nr_oficiais_indisponiveis_entram_servico + nr_oficiais_indisponiveis_cursos_estagios + nr_oficiais_indisponiveis_presos_detidos

    nr_oficiais_efetivo_disponivel = nr_oficiais_efetivo_total - nr_oficiais_indisponiveis_total

    oficiais_nr_refeicoes_refeitorios_3 = nr_oficiais_efetivos_sold_recruta + nr_oficiais_indisponiveis_entram_servico + nr_oficiais_indisponiveis_cursos_estagios + nr_oficiais_indisponiveis_presos_detidos + nr_oficiais_indisponiveis_doentes_convalescentes_unidade
    oficiais_nr_refeicoes_refeitorios_1 = nr_oficiais_efetivos_sold_recruta + nr_oficiais_indisponiveis_entram_servico + nr_oficiais_indisponiveis_cursos_estagios + nr_oficiais_indisponiveis_presos_detidos + nr_oficiais_indisponiveis_doentes_convalescentes_unidade
    oficiais_nr_refeicoes_refeitorios_2 = nr_oficiais_efetivo_total - nr_oficiais_indisponiveis_diligencia - nr_oficiais_indisponiveis_ausentes_sl - nr_oficiais_indisponiveis_doentes_convalescentes - nr_oficiais_indisponiveis_licenca + nr_oficiais_indisponiveis_doentes_convalescentes_unidade

    nr_sargentos_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    nr_sargentos_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nr_sargentos_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    nr_sargentos_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    nr_sargentos_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Diligência") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")
         )
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    if previsao:
        nr_sargentos_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        nr_sargentos_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    nr_sargentos_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI03") | Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI04") | Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI022"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_sargentos_indisponiveis_total = nr_sargentos_indisponiveis_diligencia + nr_sargentos_indisponiveis_ausentes_sl + nr_sargentos_indisponiveis_doentes_convalescentes + nr_sargentos_indisponiveis_licenca + nr_sargentos_indisponiveis_entram_servico + nr_sargentos_indisponiveis_cursos_estagios + nr_sargentos_indisponiveis_presos_detidos

    nr_sargentos_efetivo_disponivel = nr_sargentos_efetivo_total - nr_sargentos_indisponiveis_total

    sargentos_nr_refeicoes_refeitorios_3 = nr_sargentos_efetivos_sold_recruta + nr_sargentos_indisponiveis_entram_servico + nr_sargentos_indisponiveis_cursos_estagios + nr_sargentos_indisponiveis_presos_detidos + nr_sargentos_indisponiveis_doentes_convalescentes_unidade
    sargentos_nr_refeicoes_refeitorios_1 = nr_sargentos_efetivos_sold_recruta + nr_sargentos_indisponiveis_entram_servico + nr_sargentos_indisponiveis_cursos_estagios + nr_sargentos_indisponiveis_presos_detidos + nr_sargentos_indisponiveis_doentes_convalescentes_unidade
    sargentos_nr_refeicoes_refeitorios_2 = nr_sargentos_efetivo_total - nr_sargentos_indisponiveis_diligencia - nr_sargentos_indisponiveis_ausentes_sl - nr_sargentos_indisponiveis_doentes_convalescentes - nr_sargentos_indisponiveis_licenca + nr_sargentos_indisponiveis_doentes_convalescentes_unidade

    nr_pracas_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    nr_pracas_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nr_pracas_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    nr_pracas_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    nr_pracas_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Diligência") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")
         )
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    if previsao:
        nr_pracas_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        nr_pracas_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    nr_pracas_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI05") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI06") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI07") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI08") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI09") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI10") | Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI11") | Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI12"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    nr_pracas_indisponiveis_total = nr_pracas_indisponiveis_diligencia + nr_pracas_indisponiveis_ausentes_sl + nr_pracas_indisponiveis_doentes_convalescentes + nr_pracas_indisponiveis_licenca + nr_pracas_indisponiveis_entram_servico + nr_pracas_indisponiveis_cursos_estagios + nr_pracas_indisponiveis_presos_detidos

    nr_pracas_efetivo_disponivel = nr_pracas_efetivo_total - nr_pracas_indisponiveis_total

    pracas_nr_refeicoes_refeitorios_3 = nr_pracas_efetivos_sold_recruta + nr_pracas_indisponiveis_entram_servico + nr_pracas_indisponiveis_cursos_estagios + nr_pracas_indisponiveis_presos_detidos + nr_pracas_indisponiveis_doentes_convalescentes_unidade
    pracas_nr_refeicoes_refeitorios_1 = nr_pracas_efetivos_sold_recruta + nr_pracas_indisponiveis_entram_servico + nr_pracas_indisponiveis_cursos_estagios + nr_pracas_indisponiveis_presos_detidos + nr_pracas_indisponiveis_doentes_convalescentes_unidade
    pracas_nr_refeicoes_refeitorios_2 = nr_pracas_efetivo_total - nr_pracas_indisponiveis_diligencia - nr_pracas_indisponiveis_ausentes_sl - nr_pracas_indisponiveis_doentes_convalescentes - nr_pracas_indisponiveis_licenca + nr_pracas_indisponiveis_doentes_convalescentes_unidade

    servico_oficial_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI02")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_cmdt_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI04")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_sargento_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI03")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_cabo_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI09")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_condutor_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI06")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_guarda_policia_ou_reforco = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI05") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI10"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_plantao = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI07")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    servico_quarteleiro = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI08")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    )

    identificacao_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1")
         |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")
         )
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    identificacao_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "subun_btm_ctmap": subun_btm_ctmap,
        "anexo_licencas": anexo_licencas,
        "anexo_cit": anexo_cit,

        "inicio": inicio,
        "apresentacao": apresentacao,

        "hoje": hoje,
        "data_convertida": data_convertida,
        "data_convertida_dezembro": data_convertida_dezembro,

        "nr_oficiais_efetivo_organico": nr_oficiais_efetivo_organico,
        "nr_oficiais_efetivo_adidos": nr_oficiais_efetivo_adidos,
        "nr_oficiais_efetivos_sold_recruta": nr_oficiais_efetivos_sold_recruta,
        "nr_oficiais_efetivo_total": nr_oficiais_efetivo_total,
        "nr_oficiais_indisponiveis_diligencia": nr_oficiais_indisponiveis_diligencia,
        "nr_oficiais_indisponiveis_ausentes_sl": nr_oficiais_indisponiveis_ausentes_sl,
        "nr_oficiais_indisponiveis_doentes_convalescentes": nr_oficiais_indisponiveis_doentes_convalescentes,
        "nr_oficiais_indisponiveis_licenca": nr_oficiais_indisponiveis_licenca,
        "nr_oficiais_indisponiveis_entram_servico": nr_oficiais_indisponiveis_entram_servico,
        "nr_oficiais_indisponiveis_cursos_estagios": nr_oficiais_indisponiveis_cursos_estagios,
        "nr_oficiais_indisponiveis_presos_detidos": nr_oficiais_indisponiveis_presos_detidos,
        "nr_oficiais_indisponiveis_total": nr_oficiais_indisponiveis_total,
        "nr_oficiais_efetivo_disponivel": nr_oficiais_efetivo_disponivel,
        "oficiais_nr_refeicoes_refeitorios_3": oficiais_nr_refeicoes_refeitorios_3,
        "oficiais_nr_refeicoes_refeitorios_1": oficiais_nr_refeicoes_refeitorios_1,
        "oficiais_nr_refeicoes_refeitorios_2": oficiais_nr_refeicoes_refeitorios_2,

        "nr_sargentos_efetivo_organico": nr_sargentos_efetivo_organico,
        "nr_sargentos_efetivo_adidos": nr_sargentos_efetivo_adidos,
        "nr_sargentos_efetivos_sold_recruta": nr_sargentos_efetivos_sold_recruta,
        "nr_sargentos_efetivo_total": nr_sargentos_efetivo_total,
        "nr_sargentos_indisponiveis_diligencia": nr_sargentos_indisponiveis_diligencia,
        "nr_sargentos_indisponiveis_ausentes_sl": nr_sargentos_indisponiveis_ausentes_sl,
        "nr_sargentos_indisponiveis_doentes_convalescentes": nr_sargentos_indisponiveis_doentes_convalescentes,
        "nr_sargentos_indisponiveis_licenca": nr_sargentos_indisponiveis_licenca,
        "nr_sargentos_indisponiveis_entram_servico": nr_sargentos_indisponiveis_entram_servico,
        "nr_sargentos_indisponiveis_cursos_estagios": nr_sargentos_indisponiveis_cursos_estagios,
        "nr_sargentos_indisponiveis_presos_detidos": nr_sargentos_indisponiveis_presos_detidos,
        "nr_sargentos_indisponiveis_total": nr_sargentos_indisponiveis_total,
        "nr_sargentos_efetivo_disponivel": nr_sargentos_efetivo_disponivel,
        "sargentos_nr_refeicoes_refeitorios_3": sargentos_nr_refeicoes_refeitorios_3,
        "sargentos_nr_refeicoes_refeitorios_1": sargentos_nr_refeicoes_refeitorios_1,
        "sargentos_nr_refeicoes_refeitorios_2": sargentos_nr_refeicoes_refeitorios_2,

        "nr_pracas_efetivo_organico": nr_pracas_efetivo_organico,
        "nr_pracas_efetivo_adidos": nr_pracas_efetivo_adidos,
        "nr_pracas_efetivos_sold_recruta": nr_pracas_efetivos_sold_recruta,
        "nr_pracas_efetivo_total": nr_pracas_efetivo_total,
        "nr_pracas_indisponiveis_diligencia": nr_pracas_indisponiveis_diligencia,
        "nr_pracas_indisponiveis_ausentes_sl": nr_pracas_indisponiveis_ausentes_sl,
        "nr_pracas_indisponiveis_doentes_convalescentes": nr_pracas_indisponiveis_doentes_convalescentes,
        "nr_pracas_indisponiveis_licenca": nr_pracas_indisponiveis_licenca,
        "nr_pracas_indisponiveis_entram_servico": nr_pracas_indisponiveis_entram_servico,
        "nr_pracas_indisponiveis_cursos_estagios": nr_pracas_indisponiveis_cursos_estagios,
        "nr_pracas_indisponiveis_presos_detidos": nr_pracas_indisponiveis_presos_detidos,
        "nr_pracas_indisponiveis_total": nr_pracas_indisponiveis_total,
        "nr_pracas_efetivo_disponivel": nr_pracas_efetivo_disponivel,
        "pracas_nr_refeicoes_refeitorios_3": pracas_nr_refeicoes_refeitorios_3,
        "pracas_nr_refeicoes_refeitorios_1": pracas_nr_refeicoes_refeitorios_1,
        "pracas_nr_refeicoes_refeitorios_2": pracas_nr_refeicoes_refeitorios_2,

        "servico_oficial_dia": servico_oficial_dia,
        "servico_cmdt_guarda": servico_cmdt_guarda,
        "servico_sargento_dia": servico_sargento_dia,
        "servico_cabo_guarda": servico_cabo_guarda,
        "servico_condutor_dia": servico_condutor_dia,
        "servico_guarda_policia_ou_reforco": servico_guarda_policia_ou_reforco,
        "servico_plantao": servico_plantao,
        "servico_quarteleiro": servico_quarteleiro,

        # LICENÇAS

        # LICENÇAS - Artigo referidos a toque de ordem do dia útil anterior
        # Início
        "lancamento_os_licencas_inicio_to_dia_util_anterior_feriado": lancamento_os_licencas_inicio_to_dia_util_anterior_feriado,
        "lancamento_os_licencas_inicio_to_dia_util_anterior": lancamento_os_licencas_inicio_to_dia_util_anterior,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira": lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado": lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado,
        # Apresentação
        "lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao": lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao,
        # - Início - Continuação de Licença
        "lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao": lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao,
        # Apresentação - Continuação de Licença
        "lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao": lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao,

        # LICENÇAS - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)
        # Início
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio,
        # Apresentação
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado,

        # LICENÇAS - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)
        # Início
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos": lancamento_os_licenca_mesmo_dia_contagem_seguidos,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado,
        # Apresentação
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado,

        # CIT
        # Início
        "lancamento_os_cit_inicio_segunda_feira": lancamento_os_cit_inicio_segunda_feira,
        "lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado": lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado,
        "lancamento_os_cit_inicio_normal": lancamento_os_cit_inicio_normal,
        "lancamento_os_cit_inicio_dia_anterior_feriado": lancamento_os_cit_inicio_dia_anterior_feriado,
        # Apresentação
        "lancamento_os_cit_apresentacao": lancamento_os_cit_apresentacao,
        "lancamento_os_cit_apresentacao_segunda_feira": lancamento_os_cit_apresentacao_segunda_feira,
        "lancamento_os_cit_apresentacao_segunda_sexta_feriado": lancamento_os_cit_apresentacao_segunda_sexta_feriado,
        "lancamento_os_cit_apresentacao_dia_anterior_feriado": lancamento_os_cit_apresentacao_dia_anterior_feriado,

        # BAIXA HOSPITALAR
        # Início
        "lancamento_os_baixa_hospitalar_inicio": lancamento_os_baixa_hospitalar_inicio,
        # Apresentação
        "lancamento_os_baixa_hospitalar_apresentacao": lancamento_os_baixa_hospitalar_apresentacao,

        "identificacao_convalescentes": identificacao_convalescentes,
        "identificacao_presos_detidos": identificacao_presos_detidos,

        "dia_feriado": dia_feriado,
        "dia_anterior_feriado": dia_anterior_feriado,
        "dia_posterior_feriado": dia_posterior_feriado,
        "fim_de_semana": fim_de_semana,

        "segunda_feira_normal": segunda_feira_normal,
        "terca_feira_normal": terca_feira_normal,
        "quarta_feira_normal": quarta_feira_normal,
        "quinta_feira_normal": quinta_feira_normal,
        "sexta_feira_normal": sexta_feira_normal,

        "segunda_feira_e_sexta_feira_foi_feriado": segunda_feira_e_sexta_feira_foi_feriado,
        "terca_feira_e_segunda_feira_foi_feriado": terca_feira_e_segunda_feira_foi_feriado,
        "quarta_feira_e_terca_feira_foi_feriado": quarta_feira_e_terca_feira_foi_feriado,
        "quinta_feira_e_quarta_feira_foi_feriado": quinta_feira_e_quarta_feira_foi_feriado,
        "sexta_feira_e_quinta_feira_foi_feriado": sexta_feira_e_quinta_feira_foi_feriado,

        "sexta_feira_e_segunda_feira_e_feriado": sexta_feira_e_segunda_feira_e_feriado,

        "feriados_anuais": feriados_anuais,

    }

    return render(request, 'gestao/comum/situacoes_diarias/documentos/mapa_diario/mapa_diario.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_situacoes_diarias_mapa_diario_manual(request):
    return render(request, 'gestao/comum/situacoes_diarias/documentos/mapa_diario/mapa_diario_manual.html')


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_situacoes_diarias_mapa_diario_folha_extra(request):
    return render(request, 'gestao/comum/situacoes_diarias/documentos/mapa_diario/folha_extra.html')
