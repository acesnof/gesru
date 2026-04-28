from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_mapa_diario(request):
    data = request.GET.get('data')

    data_convertida = timezone.now()

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")

    data_convertida_dezembro = data_convertida.month == 12

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    hoje = data_convertida.date()

    dia_atual = timezone.now()

    previsao = data_convertida.date() > dia_atual.date()

    segunda_feira_normal = hoje.isoweekday() == 1 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=3)) not in feriados)

    terca_feira_normal = hoje.isoweekday() == 2 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) not in feriados)

    quarta_feira_normal = hoje.isoweekday() == 3 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) not in feriados)

    quinta_feira_normal = hoje.isoweekday() == 4 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) not in feriados)

    sexta_feira_normal = hoje.isoweekday() == 5 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) not in feriados)

    segunda_feira_e_sexta_feira_foi_feriado = hoje.isoweekday() == 1 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=3)) in feriados)

    terca_feira_e_segunda_feira_foi_feriado = hoje.isoweekday() == 2 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) in feriados)

    quarta_feira_e_terca_feira_foi_feriado = hoje.isoweekday() == 3 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) in feriados)

    quinta_feira_e_quarta_feira_foi_feriado = hoje.isoweekday() == 4 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) in feriados)

    sexta_feira_e_quinta_feira_foi_feriado = hoje.isoweekday() == 5 and hoje not in feriados and (
            (hoje - datetime.timedelta(days=1)) in feriados)

    sexta_feira_e_segunda_feira_e_feriado = hoje.isoweekday() == 5 and ((hoje + datetime.timedelta(days=3)) in feriados)

    # DOIS DIAS SEGUIDOS FERIADOS

    segunda_feira_e_quinta_feira_e_sexta_feira_foram_feriados = hoje.isoweekday() == 1 and hoje not in feriados and (
            ((hoje - datetime.timedelta(days=3)) in feriados) and ((hoje - datetime.timedelta(days=4)) in feriados))

    terca_feira_e_sexta_feira_e_segunda_feira_foram_feriados = hoje.isoweekday() == 2 and hoje not in feriados and (
            ((hoje - datetime.timedelta(days=1)) in feriados) and ((hoje - datetime.timedelta(days=4)) in feriados))

    quarta_feira_e_segunda_e_terca_feira_foram_feriados = hoje.isoweekday() == 3 and hoje not in feriados and (
            ((hoje - datetime.timedelta(days=1)) in feriados) and ((hoje - datetime.timedelta(days=2)) in feriados))

    quinta_feira_e_terca_feira_e_quarta_feira_foram_feriados = hoje.isoweekday() == 4 and hoje not in feriados and (
            ((hoje - datetime.timedelta(days=1)) in feriados) and ((hoje - datetime.timedelta(days=2)) in feriados))

    sexta_feira_e_quarta_feira_e_quinta_feira_foram_feriados = hoje.isoweekday() == 5 and hoje not in feriados and (
            ((hoje - datetime.timedelta(days=1)) in feriados) and ((hoje - datetime.timedelta(days=2)) in feriados))

    sexta_feira_e_segunda_feira_e_terca_feira_sao_feriados = hoje.isoweekday() == 5 and hoje not in feriados and (
            ((hoje + datetime.timedelta(days=3)) in feriados) and ((hoje + datetime.timedelta(days=4)) in feriados))

    dia_feriado = hoje in feriados
    dia_anterior_feriado = (hoje - datetime.timedelta(days=1)) in feriados
    dia_posterior_feriado = (hoje + datetime.timedelta(days=1)) in feriados
    fim_de_semana = hoje.isoweekday() == 6 and hoje.isoweekday() == 7

    # LICENÇAS

    if previsao:
        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior
    em_secpes_lancamento_os_cit_inicio_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_lancamento_os_cit_inicio_normal = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    em_secpes_lancamento_os_cit_inicio_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_lancamento_os_cit_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    em_secpes_lancamento_os_cit_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_lancamento_os_cit_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_lancamento_os_cit_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida - timedelta(days=1))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    em_secpes_lancamento_os_baixa_hospitalar_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_inicio__date=(data_convertida - timedelta(days=1)))

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    em_secpes_lancamento_os_baixa_hospitalar_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    a = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    b = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    c = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira and segunda_feira_normal
    d = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    e = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    f = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio
    g = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    h = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    i = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira and segunda_feira_normal
    j = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    k = em_secpes_lancamento_os_cit_inicio_segunda_feira and segunda_feira_normal
    l = em_secpes_lancamento_os_cit_inicio_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    m = em_secpes_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    n = em_secpes_lancamento_os_cit_inicio_normal and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)

    aa = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao
    ab = em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao
    ac = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ad = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira and segunda_feira_normal
    ae = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    af = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    ag = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira and segunda_feira_normal
    ah = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    ai = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    aj = em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ak = em_secpes_lancamento_os_cit_apresentacao_segunda_feira and segunda_feira_normal
    al = em_secpes_lancamento_os_cit_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    am = em_secpes_lancamento_os_cit_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    an = em_secpes_lancamento_os_cit_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)

    ao = em_secpes_lancamento_os_baixa_hospitalar_apresentacao

    anexo_licencas = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an
    anexo_cit = k or l or m or n
    inicio = a or b or c or d or e or f or g or h or i or j or l or m or n
    apresentacao = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an or ao

    em_secpes_nr_oficiais_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    em_secpes_nr_oficiais_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    em_secpes_nr_oficiais_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    em_secpes_nr_oficiais_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    em_secpes_nr_oficiais_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_oficiais_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
        em_secpes_nr_oficiais_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        em_secpes_nr_oficiais_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    em_secpes_nr_oficiais_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
    ).count()

    em_secpes_nr_oficiais_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_oficiais_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_oficiais_indisponiveis_total = em_secpes_nr_oficiais_indisponiveis_diligencia + em_secpes_nr_oficiais_indisponiveis_ausentes_sl + em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes + em_secpes_nr_oficiais_indisponiveis_licenca + em_secpes_nr_oficiais_indisponiveis_entram_servico + em_secpes_nr_oficiais_indisponiveis_cursos_estagios + em_secpes_nr_oficiais_indisponiveis_presos_detidos

    em_secpes_nr_oficiais_efetivo_disponivel = em_secpes_nr_oficiais_efetivo_total - em_secpes_nr_oficiais_indisponiveis_total

    em_secpes_oficiais_nr_refeicoes_refeitorios_3 = em_secpes_nr_oficiais_efetivos_sold_recruta + em_secpes_nr_oficiais_indisponiveis_entram_servico + em_secpes_nr_oficiais_indisponiveis_cursos_estagios + em_secpes_nr_oficiais_indisponiveis_presos_detidos + em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes_unidade
    em_secpes_oficiais_nr_refeicoes_refeitorios_1 = em_secpes_nr_oficiais_efetivos_sold_recruta + em_secpes_nr_oficiais_indisponiveis_entram_servico + em_secpes_nr_oficiais_indisponiveis_cursos_estagios + em_secpes_nr_oficiais_indisponiveis_presos_detidos + em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes_unidade
    em_secpes_oficiais_nr_refeicoes_refeitorios_2 = em_secpes_nr_oficiais_efetivo_total - em_secpes_nr_oficiais_indisponiveis_diligencia - em_secpes_nr_oficiais_indisponiveis_ausentes_sl - em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes - em_secpes_nr_oficiais_indisponiveis_licenca + em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes_unidade

    em_secpes_nr_sargentos_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    em_secpes_nr_sargentos_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    em_secpes_nr_sargentos_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    em_secpes_nr_sargentos_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    em_secpes_nr_sargentos_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_sargentos_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
        em_secpes_nr_sargentos_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        em_secpes_nr_sargentos_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    em_secpes_nr_sargentos_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI03") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI04"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    em_secpes_nr_sargentos_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_sargentos_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_sargentos_indisponiveis_total = em_secpes_nr_sargentos_indisponiveis_diligencia + em_secpes_nr_sargentos_indisponiveis_ausentes_sl + em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes + em_secpes_nr_sargentos_indisponiveis_licenca + em_secpes_nr_sargentos_indisponiveis_entram_servico + em_secpes_nr_sargentos_indisponiveis_cursos_estagios + em_secpes_nr_sargentos_indisponiveis_presos_detidos

    em_secpes_nr_sargentos_efetivo_disponivel = em_secpes_nr_sargentos_efetivo_total - em_secpes_nr_sargentos_indisponiveis_total

    em_secpes_sargentos_nr_refeicoes_refeitorios_3 = em_secpes_nr_sargentos_efetivos_sold_recruta + em_secpes_nr_sargentos_indisponiveis_entram_servico + em_secpes_nr_sargentos_indisponiveis_cursos_estagios + em_secpes_nr_sargentos_indisponiveis_presos_detidos + em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes_unidade
    em_secpes_sargentos_nr_refeicoes_refeitorios_1 = em_secpes_nr_sargentos_efetivos_sold_recruta + em_secpes_nr_sargentos_indisponiveis_entram_servico + em_secpes_nr_sargentos_indisponiveis_cursos_estagios + em_secpes_nr_sargentos_indisponiveis_presos_detidos + em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes_unidade
    em_secpes_sargentos_nr_refeicoes_refeitorios_2 = em_secpes_nr_sargentos_efetivo_total - em_secpes_nr_sargentos_indisponiveis_diligencia - em_secpes_nr_sargentos_indisponiveis_ausentes_sl - em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes - em_secpes_nr_sargentos_indisponiveis_licenca + em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes_unidade

    em_secpes_nr_pracas_efetivo_organico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    em_secpes_nr_pracas_efetivo_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
         |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    em_secpes_nr_pracas_efetivos_sold_recruta = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
    ).count()

    em_secpes_nr_pracas_efetivo_total = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).count()

    em_secpes_nr_pracas_indisponiveis_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_pracas_indisponiveis_ausentes_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_pracas_indisponiveis_doentes_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_pracas_indisponiveis_doentes_convalescentes_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
        em_secpes_nr_pracas_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()
    else:
        em_secpes_nr_pracas_indisponiveis_licenca = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Licença") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
        ).count()

    em_secpes_nr_pracas_indisponiveis_entram_servico = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI10") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI11") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="SI12"))
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)
    ).count()

    em_secpes_nr_pracas_indisponiveis_cursos_estagios = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_pracas_indisponiveis_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_nr_pracas_indisponiveis_total = em_secpes_nr_pracas_indisponiveis_diligencia + em_secpes_nr_pracas_indisponiveis_ausentes_sl + em_secpes_nr_pracas_indisponiveis_doentes_convalescentes + em_secpes_nr_pracas_indisponiveis_licenca + em_secpes_nr_pracas_indisponiveis_entram_servico + em_secpes_nr_pracas_indisponiveis_cursos_estagios + em_secpes_nr_pracas_indisponiveis_presos_detidos

    em_secpes_nr_pracas_efetivo_disponivel = em_secpes_nr_pracas_efetivo_total - em_secpes_nr_pracas_indisponiveis_total

    em_secpes_pracas_nr_refeicoes_refeitorios_3 = em_secpes_nr_pracas_efetivos_sold_recruta + em_secpes_nr_pracas_indisponiveis_entram_servico + em_secpes_nr_pracas_indisponiveis_cursos_estagios + em_secpes_nr_pracas_indisponiveis_presos_detidos + em_secpes_nr_pracas_indisponiveis_doentes_convalescentes_unidade
    em_secpes_pracas_nr_refeicoes_refeitorios_1 = em_secpes_nr_pracas_efetivos_sold_recruta + em_secpes_nr_pracas_indisponiveis_entram_servico + em_secpes_nr_pracas_indisponiveis_cursos_estagios + em_secpes_nr_pracas_indisponiveis_presos_detidos + em_secpes_nr_pracas_indisponiveis_doentes_convalescentes_unidade
    em_secpes_pracas_nr_refeicoes_refeitorios_2 = em_secpes_nr_pracas_efetivo_total - em_secpes_nr_pracas_indisponiveis_diligencia - em_secpes_nr_pracas_indisponiveis_ausentes_sl - em_secpes_nr_pracas_indisponiveis_doentes_convalescentes - em_secpes_nr_pracas_indisponiveis_licenca + em_secpes_nr_pracas_indisponiveis_doentes_convalescentes_unidade

    em_secpes_servico_oficial_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_cmdt_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_sargento_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_cabo_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_condutor_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_guarda_policia_ou_reforco = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_plantao = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_servico_quarteleiro = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_identificacao_convalescentes = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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

    em_secpes_identificacao_presos_detidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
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
        "anexo_licencas": anexo_licencas,
        "anexo_cit": anexo_cit,

        "inicio": inicio,
        "apresentacao": apresentacao,

        "hoje": hoje,
        "data_convertida": data_convertida,
        "data_convertida_dezembro": data_convertida_dezembro,

        "em_secpes_nr_oficiais_efetivo_organico": em_secpes_nr_oficiais_efetivo_organico,
        "em_secpes_nr_oficiais_efetivo_adidos": em_secpes_nr_oficiais_efetivo_adidos,
        "em_secpes_nr_oficiais_efetivos_sold_recruta": em_secpes_nr_oficiais_efetivos_sold_recruta,
        "em_secpes_nr_oficiais_efetivo_total": em_secpes_nr_oficiais_efetivo_total,
        "em_secpes_nr_oficiais_indisponiveis_diligencia": em_secpes_nr_oficiais_indisponiveis_diligencia,
        "em_secpes_nr_oficiais_indisponiveis_ausentes_sl": em_secpes_nr_oficiais_indisponiveis_ausentes_sl,
        "em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes": em_secpes_nr_oficiais_indisponiveis_doentes_convalescentes,
        "em_secpes_nr_oficiais_indisponiveis_licenca": em_secpes_nr_oficiais_indisponiveis_licenca,
        "em_secpes_nr_oficiais_indisponiveis_entram_servico": em_secpes_nr_oficiais_indisponiveis_entram_servico,
        "em_secpes_nr_oficiais_indisponiveis_cursos_estagios": em_secpes_nr_oficiais_indisponiveis_cursos_estagios,
        "em_secpes_nr_oficiais_indisponiveis_presos_detidos": em_secpes_nr_oficiais_indisponiveis_presos_detidos,
        "em_secpes_nr_oficiais_indisponiveis_total": em_secpes_nr_oficiais_indisponiveis_total,
        "em_secpes_nr_oficiais_efetivo_disponivel": em_secpes_nr_oficiais_efetivo_disponivel,
        "em_secpes_oficiais_nr_refeicoes_refeitorios_3": em_secpes_oficiais_nr_refeicoes_refeitorios_3,
        "em_secpes_oficiais_nr_refeicoes_refeitorios_1": em_secpes_oficiais_nr_refeicoes_refeitorios_1,
        "em_secpes_oficiais_nr_refeicoes_refeitorios_2": em_secpes_oficiais_nr_refeicoes_refeitorios_2,

        "em_secpes_nr_sargentos_efetivo_organico": em_secpes_nr_sargentos_efetivo_organico,
        "em_secpes_nr_sargentos_efetivo_adidos": em_secpes_nr_sargentos_efetivo_adidos,
        "em_secpes_nr_sargentos_efetivos_sold_recruta": em_secpes_nr_sargentos_efetivos_sold_recruta,
        "em_secpes_nr_sargentos_efetivo_total": em_secpes_nr_sargentos_efetivo_total,
        "em_secpes_nr_sargentos_indisponiveis_diligencia": em_secpes_nr_sargentos_indisponiveis_diligencia,
        "em_secpes_nr_sargentos_indisponiveis_ausentes_sl": em_secpes_nr_sargentos_indisponiveis_ausentes_sl,
        "em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes": em_secpes_nr_sargentos_indisponiveis_doentes_convalescentes,
        "em_secpes_nr_sargentos_indisponiveis_licenca": em_secpes_nr_sargentos_indisponiveis_licenca,
        "em_secpes_nr_sargentos_indisponiveis_entram_servico": em_secpes_nr_sargentos_indisponiveis_entram_servico,
        "em_secpes_nr_sargentos_indisponiveis_cursos_estagios": em_secpes_nr_sargentos_indisponiveis_cursos_estagios,
        "em_secpes_nr_sargentos_indisponiveis_presos_detidos": em_secpes_nr_sargentos_indisponiveis_presos_detidos,
        "em_secpes_nr_sargentos_indisponiveis_total": em_secpes_nr_sargentos_indisponiveis_total,
        "em_secpes_nr_sargentos_efetivo_disponivel": em_secpes_nr_sargentos_efetivo_disponivel,
        "em_secpes_sargentos_nr_refeicoes_refeitorios_3": em_secpes_sargentos_nr_refeicoes_refeitorios_3,
        "em_secpes_sargentos_nr_refeicoes_refeitorios_1": em_secpes_sargentos_nr_refeicoes_refeitorios_1,
        "em_secpes_sargentos_nr_refeicoes_refeitorios_2": em_secpes_sargentos_nr_refeicoes_refeitorios_2,

        "em_secpes_nr_pracas_efetivo_organico": em_secpes_nr_pracas_efetivo_organico,
        "em_secpes_nr_pracas_efetivo_adidos": em_secpes_nr_pracas_efetivo_adidos,
        "em_secpes_nr_pracas_efetivos_sold_recruta": em_secpes_nr_pracas_efetivos_sold_recruta,
        "em_secpes_nr_pracas_efetivo_total": em_secpes_nr_pracas_efetivo_total,
        "em_secpes_nr_pracas_indisponiveis_diligencia": em_secpes_nr_pracas_indisponiveis_diligencia,
        "em_secpes_nr_pracas_indisponiveis_ausentes_sl": em_secpes_nr_pracas_indisponiveis_ausentes_sl,
        "em_secpes_nr_pracas_indisponiveis_doentes_convalescentes": em_secpes_nr_pracas_indisponiveis_doentes_convalescentes,
        "em_secpes_nr_pracas_indisponiveis_licenca": em_secpes_nr_pracas_indisponiveis_licenca,
        "em_secpes_nr_pracas_indisponiveis_entram_servico": em_secpes_nr_pracas_indisponiveis_entram_servico,
        "em_secpes_nr_pracas_indisponiveis_cursos_estagios": em_secpes_nr_pracas_indisponiveis_cursos_estagios,
        "em_secpes_nr_pracas_indisponiveis_presos_detidos": em_secpes_nr_pracas_indisponiveis_presos_detidos,
        "em_secpes_nr_pracas_indisponiveis_total": em_secpes_nr_pracas_indisponiveis_total,
        "em_secpes_nr_pracas_efetivo_disponivel": em_secpes_nr_pracas_efetivo_disponivel,
        "em_secpes_pracas_nr_refeicoes_refeitorios_3": em_secpes_pracas_nr_refeicoes_refeitorios_3,
        "em_secpes_pracas_nr_refeicoes_refeitorios_1": em_secpes_pracas_nr_refeicoes_refeitorios_1,
        "em_secpes_pracas_nr_refeicoes_refeitorios_2": em_secpes_pracas_nr_refeicoes_refeitorios_2,

        "em_secpes_servico_oficial_dia": em_secpes_servico_oficial_dia,
        "em_secpes_servico_cmdt_guarda": em_secpes_servico_cmdt_guarda,
        "em_secpes_servico_sargento_dia": em_secpes_servico_sargento_dia,
        "em_secpes_servico_cabo_guarda": em_secpes_servico_cabo_guarda,
        "em_secpes_servico_condutor_dia": em_secpes_servico_condutor_dia,
        "em_secpes_servico_guarda_policia_ou_reforco": em_secpes_servico_guarda_policia_ou_reforco,
        "em_secpes_servico_plantao": em_secpes_servico_plantao,
        "em_secpes_servico_quarteleiro": em_secpes_servico_quarteleiro,

        # LICENÇAS

        # LICENÇAS - Artigo referidos a toque de ordem do dia útil anterior
        # Início
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado,
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior,
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira,
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado,
        # Apresentação
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao,
        # - Início - Continuação de Licença
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao,
        # Apresentação - Continuação de Licença
        "em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao": em_secpes_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao,

        # LICENÇAS - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)
        # Início
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio,
        # Apresentação
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado,

        # LICENÇAS - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)
        # Início
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado,
        # Apresentação
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado,
        "em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado": em_secpes_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado,

        # CIT
        # Início
        "em_secpes_lancamento_os_cit_inicio_segunda_feira": em_secpes_lancamento_os_cit_inicio_segunda_feira,
        "em_secpes_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado": em_secpes_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado,
        "em_secpes_lancamento_os_cit_inicio_normal": em_secpes_lancamento_os_cit_inicio_normal,
        "em_secpes_lancamento_os_cit_inicio_dia_anterior_feriado": em_secpes_lancamento_os_cit_inicio_dia_anterior_feriado,
        # Apresentação
        "em_secpes_lancamento_os_cit_apresentacao": em_secpes_lancamento_os_cit_apresentacao,
        "em_secpes_lancamento_os_cit_apresentacao_segunda_feira": em_secpes_lancamento_os_cit_apresentacao_segunda_feira,
        "em_secpes_lancamento_os_cit_apresentacao_segunda_sexta_feriado": em_secpes_lancamento_os_cit_apresentacao_segunda_sexta_feriado,
        "em_secpes_lancamento_os_cit_apresentacao_dia_anterior_feriado": em_secpes_lancamento_os_cit_apresentacao_dia_anterior_feriado,

        # BAIXA HOSPITALAR
        # Início
        "em_secpes_lancamento_os_baixa_hospitalar_inicio": em_secpes_lancamento_os_baixa_hospitalar_inicio,
        # Apresentação
        "em_secpes_lancamento_os_baixa_hospitalar_apresentacao": em_secpes_lancamento_os_baixa_hospitalar_apresentacao,

        "em_secpes_identificacao_convalescentes": em_secpes_identificacao_convalescentes,
        "em_secpes_identificacao_presos_detidos": em_secpes_identificacao_presos_detidos,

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

    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/mapa_diario/mapa_diario.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_mapa_diario_manual(request):
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/mapa_diario/mapa_diario_manual.html')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_mapa_diario_folha_extra(request):
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/mapa_diario/folha_extra.html')
