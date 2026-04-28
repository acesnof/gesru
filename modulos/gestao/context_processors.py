from modulos.pessoas.vinculadas.models import *
from django.utils import timezone
from datetime import timedelta
from modulos.gestao.models import Requisicao, AcessosRequisitante
from django.db.models import Q


def notificacoes(request):
    context = {}

    hoje = timezone.now()


    if request.user.is_authenticated:

        # ALERTAS SECPES

        # ALERTA UNICO
        context['secpes_alerta_unico_hoje'] = Alertas.objects.filter(
            Q(data_hora_inicio__lt=hoje) & Q(data_hora_fim__gte=hoje)
        )

        context['nr_secpes_alerta_unico_hoje'] = Alertas.objects.filter(
            Q(data_hora_inicio__lt=hoje) & Q(data_hora_fim__gte=hoje)
        ).count()

        # ALERTA MENSAL
        context['secpes_alerta_mensal'] = Alertas.objects.filter(
            Q(dia_de_inicio__lt=hoje.day) & Q(dia_de_fim__gte=hoje.day)
        )

        context['nr_secpes_alerta_mensal'] = Alertas.objects.filter(
            Q(dia_de_inicio__lt=hoje.day) & Q(dia_de_fim__gte=hoje.day)
        ).count()

        # ALERTA COM REPETICAO SEMANAL

        if timezone.now().isoweekday() == 1:
            context['secpes_alerta_rep_semanal_segunda'] = Alertas.objects.filter(Q(seg=True))
            nr_secpes_alerta_rep_semanal_segunda = context['secpes_alerta_rep_semanal_segunda'].count()
        else:
            nr_secpes_alerta_rep_semanal_segunda = 0

        if timezone.now().isoweekday() == 2:
            context['secpes_alerta_rep_semanal_terca'] = Alertas.objects.filter(Q(ter=True))
            nr_secpes_alerta_rep_semanal_terca = context['secpes_alerta_rep_semanal_terca'].count()
        else:
            nr_secpes_alerta_rep_semanal_terca = 0

        if timezone.now().isoweekday() == 3:
            context['secpes_alerta_rep_semanal_quarta'] = Alertas.objects.filter(Q(qua=True))
            nr_secpes_alerta_rep_semanal_quarta = context['secpes_alerta_rep_semanal_quarta'].count()
        else:
            nr_secpes_alerta_rep_semanal_quarta = 0

        if timezone.now().isoweekday() == 4:
            context['secpes_alerta_rep_semanal_quinta'] = Alertas.objects.filter(Q(qui=True))
            nr_secpes_alerta_rep_semanal_quinta = context['secpes_alerta_rep_semanal_quinta'].count()
        else:
            nr_secpes_alerta_rep_semanal_quinta = 0

        if timezone.now().isoweekday() == 5:
            context['secpes_alerta_rep_semanal_sexta'] = Alertas.objects.filter(Q(sex=True))
            nr_secpes_alerta_rep_semanal_sexta = context['secpes_alerta_rep_semanal_sexta'].count()
        else:
            nr_secpes_alerta_rep_semanal_sexta = 0

        if timezone.now().isoweekday() == 6:
            context['secpes_alerta_rep_semanal_sabado'] = Alertas.objects.filter(Q(sab=True))
            nr_secpes_alerta_rep_semanal_sabado = context['secpes_alerta_rep_semanal_sabado'].count()
        else:
            nr_secpes_alerta_rep_semanal_sabado = 0

        if timezone.now().isoweekday() == 7:
            context['secpes_alerta_rep_semanal_domingo'] = Alertas.objects.filter(Q(dom=True))
            nr_secpes_alerta_rep_semanal_domingo = context['secpes_alerta_rep_semanal_domingo'].count()
        else:
            nr_secpes_alerta_rep_semanal_domingo = 0

        context['nr_total_alertas'] = context['nr_secpes_alerta_unico_hoje'] + context['nr_secpes_alerta_mensal'] + nr_secpes_alerta_rep_semanal_segunda + nr_secpes_alerta_rep_semanal_terca + nr_secpes_alerta_rep_semanal_quarta + nr_secpes_alerta_rep_semanal_quinta + nr_secpes_alerta_rep_semanal_sexta + nr_secpes_alerta_rep_semanal_sabado + nr_secpes_alerta_rep_semanal_domingo


        # INDIVIDUAL -  LICENÇAS

        context['individual_licencas_proximos_10_dias_verificacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))).count()

        context['individual_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=9)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))).count()

        context['individual_licencas_proximos_9_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=8)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=9))).count()

        context['individual_licencas_proximos_8_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001")
            & Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=7)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=8))).count()

        context['individual_licencas_proximos_7_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=6)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=7))).count()

        context['individual_licencas_proximos_6_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=5)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=6))).count()

        context['individual_licencas_proximos_5_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=4)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=5))).count()

        context['individual_licencas_proximos_4_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=3)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=4))).count()

        context['individual_licencas_proximos_3_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=2)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=3))).count()

        context['individual_licencas_proximos_2_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=1)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=2))).count()

        context['individual_licencas_proximos_1_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=request.user) &
            Q(situacao_diaria__codigo_situacao="L001") &
            Q(anulado=False) &
            Q(data_hora_inicio__gte=timezone.now() + timedelta(days=0)) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=1))).count()

        # Licenças para os proximos 10 dias.

        context['ccs_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(situacao_diaria__situacao="Licença") &
            Q(anulado=False) &
            Q(verificacao=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
        ).count()

        context['compge_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(situacao_diaria__situacao="Licença") &
            Q(anulado=False) &
            Q(verificacao=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
        ).count()

        context['btm_ccs_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(situacao_diaria__situacao="Licença") &
            Q(anulado=False) &
            Q(verificacao=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
        ).count()

        context['btm_ctm_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(situacao_diaria__situacao="Licença") &
            Q(anulado=False) &
            Q(verificacao=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
        ).count()

        context['btm_ctmap_licencas_proximos_10_dias'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(situacao_diaria__situacao="Licença") &
            Q(anulado=False) &
            Q(verificacao=False) &
            Q(data_hora_inicio__gte=timezone.now()) &
            Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
        ).count()

        # LANÇAMENTO EM ORDEM DE SERVIÇO

        context['ccs_lancamento_os_inicio'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_inicio=False) &
            Q(anulado=False) &
            Q(data_hora_inicio__lte=timezone.now())
        ).count()

        context['ccs_lancamento_os_apresentacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_apresentacao=False) &
            Q(anulado=False) &
            Q(data_hora_fim__lte=timezone.now())
        ).count()

        context['ccs_total_notificacoes'] = (context['ccs_licencas_proximos_10_dias']) + (
        context['ccs_lancamento_os_inicio']) + (context['ccs_lancamento_os_apresentacao'])

        context['compge_lancamento_os_inicio'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_inicio=False) &
            Q(anulado=False) &
            Q(data_hora_inicio__lte=timezone.now())
        ).count()

        context['compge_lancamento_os_apresentacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_apresentacao=False) &
            Q(anulado=False) &
            Q(data_hora_fim__lte=timezone.now())
        ).count()

        context['compge_total_notificacoes'] = (context['compge_licencas_proximos_10_dias']) + (
        context['compge_lancamento_os_inicio']) + (context['compge_lancamento_os_apresentacao'])

        context['btm_ccs_lancamento_os_inicio'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_inicio=False) &
            Q(anulado=False) &
            Q(data_hora_inicio__lte=timezone.now())
        ).count()

        context['btm_ccs_lancamento_os_apresentacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_apresentacao=False) &
            Q(anulado=False) &
            Q(data_hora_fim__lte=timezone.now())
        ).count()

        context['btm_ccs_total_notificacoes'] = (context['btm_ccs_licencas_proximos_10_dias']) + (
        context['btm_ccs_lancamento_os_inicio']) + (context['btm_ccs_lancamento_os_apresentacao'])

        context['btm_ctm_lancamento_os_inicio'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_inicio=False) &
            Q(anulado=False) &
            Q(data_hora_inicio__lte=timezone.now())
        ).count()

        context['btm_ctm_lancamento_os_apresentacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_apresentacao=False) &
            Q(anulado=False) &
            Q(data_hora_fim__lte=timezone.now())
        ).count()

        context['btm_ctm_total_notificacoes'] = (context['btm_ctm_licencas_proximos_10_dias']) + (
        context['btm_ctm_lancamento_os_inicio']) + (context['btm_ctm_lancamento_os_apresentacao'])

        context['btm_ctmap_lancamento_os_inicio'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_inicio=False) &
            Q(anulado=False) &
            Q(data_hora_inicio__lte=timezone.now())
        ).count()

        context['btm_ctmap_lancamento_os_apresentacao'] = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            (Q(situacao_diaria__situacao="Licença") |
             Q(situacao_diaria__codigo_situacao="CIT1") |
             Q(situacao_diaria__codigo_situacao="BH01")) &
            Q(lancamento_os_apresentacao=False) &
            Q(anulado=False) &
            Q(data_hora_fim__lte=timezone.now())
        ).count()

        context['btm_ctmap_total_notificacoes'] = (context['btm_ctmap_licencas_proximos_10_dias']) + (
        context['btm_ctmap_lancamento_os_inicio']) + (context['btm_ctmap_lancamento_os_apresentacao'])

    return {'notificacoes': context}


def pessoas_nao_vinculadas(request):
    nao_vinculadas = PessoaNaoVinculada.objects.all().count()

    context = {
        'nao_vinculadas': nao_vinculadas,
    }
    return {'pessoas_nao_vinculadas': context}


def tema_aplicacao(request):
    azul = PessoaVinculadaTemaAplicacao.objects.filter(Q(tema="Azul") & Q(user_id=request.user.id))
    verde = PessoaVinculadaTemaAplicacao.objects.filter(Q(tema="Verde") & Q(user_id=request.user.id))
    amarelo = PessoaVinculadaTemaAplicacao.objects.filter(Q(tema="Amarelo") & Q(user_id=request.user.id))
    nulo = PessoaVinculadaTemaAplicacao.objects.filter(Q(tema=None) & Q(user_id=request.user.id))
    context = {
        'azul': azul,
        'verde': verde,
        'amarelo': amarelo,
        'nulo': nulo,

    }
    return {'tema_aplicacao': context}


def notificacoes_context_processor(request):
    context = {
        'total_notificacoes_para_aprovacao': 0,
        'total_requisicoes_reabastecimento': 0,
        'total_requisicoes_levantamento': 0,  # Nova variável para levantamento
    }

    if request.user.is_authenticated:
        # Notificações para aprovação de requisições
        total_notificacoes_para_aprovacao = 0
        acessos = AcessosRequisitante.objects.filter(pessoa__user=request.user)

        for acesso in acessos:
            if acesso.entidade_requisitante.niveis_aprovacao >= 1 and acesso.aprova_1:
                total_notificacoes_para_aprovacao += Requisicao.objects.filter(
                    entidade_requisitante=acesso.entidade_requisitante,
                    pronta_para_aprovacao=True,
                    aprovada_1=False,
                    cancelada=False,
                    concluida=False
                ).count()

            if acesso.entidade_requisitante.niveis_aprovacao >= 2 and acesso.aprova_2:
                total_notificacoes_para_aprovacao += Requisicao.objects.filter(
                    entidade_requisitante=acesso.entidade_requisitante,
                    aprovada_1=True,
                    aprovada_2=False,
                    cancelada=False,
                    concluida=False
                ).count()

            if acesso.entidade_requisitante.niveis_aprovacao == 3 and acesso.aprova_3:
                total_notificacoes_para_aprovacao += Requisicao.objects.filter(
                    entidade_requisitante=acesso.entidade_requisitante,
                    aprovada_1=True,
                    aprovada_2=True,
                    aprovada_3=False,
                    cancelada=False,
                    concluida=False
                ).count()

        context['total_notificacoes_para_aprovacao'] = total_notificacoes_para_aprovacao

        # Notificações para o grupo de segurança "EM SecLog Reabastecimento"
        if request.user.groups.filter(name="EM SecLog Reabastecimento").exists():
            total_requisicoes_reabastecimento = Requisicao.objects.filter(
                Q(entidade_requisitante__niveis_aprovacao=1, aprovada_1=True) |
                Q(entidade_requisitante__niveis_aprovacao=2, aprovada_1=True, aprovada_2=True) |
                Q(entidade_requisitante__niveis_aprovacao=3, aprovada_1=True, aprovada_2=True, aprovada_3=True),
                cancelada=False,
                concluida=False
            ).count()

            context['total_requisicoes_reabastecimento'] = total_requisicoes_reabastecimento

        # Notificações para levantamento
        entidades_do_usuario = AcessosRequisitante.objects.filter(pessoa__user=request.user).values_list('entidade_requisitante', flat=True)

        total_requisicoes_levantamento = Requisicao.objects.filter(
            Q(entidade_requisitante__in=entidades_do_usuario),
            Q(entidade_requisitante__niveis_aprovacao=1, aprovada_1=True) |
            Q(entidade_requisitante__niveis_aprovacao=2, aprovada_1=True, aprovada_2=True) |
            Q(entidade_requisitante__niveis_aprovacao=3, aprovada_1=True, aprovada_2=True, aprovada_3=True),
            para_levantamento=True,
            cancelada=False,
            concluida=False,
            recebida=False,
        ).count()

        context['total_requisicoes_levantamento'] = total_requisicoes_levantamento

        # Soma total de notificações relacionadas a entidades
        context['total_notificacoes_entidades'] = total_requisicoes_levantamento + total_notificacoes_para_aprovacao

    return context

