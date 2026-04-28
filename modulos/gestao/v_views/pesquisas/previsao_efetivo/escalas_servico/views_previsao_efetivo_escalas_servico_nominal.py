from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_escalas_servico, login_url='/acesso_negado/')
def previsao_efetivo_escalas_servico_nominal(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    get_of_sup_ass = request.GET.get('get_of_sup_ass')

    if get_of_sup_ass != '' and get_of_sup_ass is not None:
        of_sup_ass = 1
        OFSUPASS = "OFSUPASS"
    else:
        of_sup_ass = 0
        OFSUPASS = "NOFSUPASS"

    get_of_dia = request.GET.get('get_of_dia')

    if get_of_dia != '' and get_of_dia is not None:
        of_dia = 1
        OFDIA = "OFDIA"
    else:
        of_dia = 0
        OFDIA = "NOFDIA"

    get_grad_dia = request.GET.get('get_grad_dia')

    if get_grad_dia != '' and get_grad_dia is not None:
        grad_dia = 1
        GRADDIA = "GRADDIA"
    else:
        grad_dia = 0
        GRADDIA = "NGRADDIA"

    get_cmdt_guarda_sarg_dia = request.GET.get('get_cmdt_guarda_sarg_dia')

    if get_cmdt_guarda_sarg_dia != '' and get_cmdt_guarda_sarg_dia is not None:
        cmdt_guarda_sarg_dia = 1
        CMDTGUARDA_SARGDIA = "CMDTGUARDA_SARGDIA"
    else:
        cmdt_guarda_sarg_dia = 0
        CMDTGUARDA_SARGDIA = "NCMDTGUARDA_SARGDIA"

    get_cmdt_guarda = request.GET.get('get_cmdt_guarda')

    if get_cmdt_guarda != '' and get_cmdt_guarda is not None:
        cmdt_guarda = 1
        CMDTGUARDA = "CMDTGUARDA"
    else:
        cmdt_guarda = 0
        CMDTGUARDA = "NCMDTGUARDA"

    get_sarg_dia = request.GET.get('get_sarg_dia')

    if get_sarg_dia != '' and get_sarg_dia is not None:
        sarg_dia = 1
        SARGDIA = "SARGDIA"
    else:
        sarg_dia = 0
        SARGDIA = "NSARGDIA"

    get_cb_guarda = request.GET.get('get_cb_guarda')

    if get_cb_guarda != '' and get_cb_guarda is not None:
        cb_guarda = 1
        CBGUARDA = "CBGUARDA"
    else:
        cb_guarda = 0
        CBGUARDA = "NCBGUARDA"

    get_cb_dia = request.GET.get('get_cb_dia')

    if get_cb_dia != '' and get_cb_dia is not None:
        cb_dia = 1
        CBDIA = "CBDIA"
    else:
        cb_dia = 0
        CBDIA = "NCBDIA"

    get_pl_guarda = request.GET.get('get_pl_guarda')

    if get_pl_guarda != '' and get_pl_guarda is not None:
        pl_guarda = 1
        PLGUARDA = "PLGUARDA"
    else:
        pl_guarda = 0
        PLGUARDA = "NPLGUARDA"

    get_ref_pl_guarda = request.GET.get('get_ref_pl_guarda')

    if get_ref_pl_guarda != '' and get_ref_pl_guarda is not None:
        ref_pl_guarda = 1
        REFGUARDA = "REFGUARDA"
    else:
        ref_pl_guarda = 0
        REFGUARDA = "NREFGUARDA"

    get_cond_dia = request.GET.get('get_cond_dia')

    if get_cond_dia != '' and get_cond_dia is not None:
        cond_dia = 1
        CONDDIA = "CONDDIA"
    else:
        cond_dia = 0
        CONDDIA = "NCONDDIA"

    estado_of_sup_ass = EscalasServicoUnidade.objects.filter(Q(codigo="OFSUPASS") & Q(estado=True))
    estado_of_dia = EscalasServicoUnidade.objects.filter(Q(codigo="OFDIA") & Q(estado=True))
    estado_grad_dia = EscalasServicoUnidade.objects.filter(Q(codigo="GRADDIA") & Q(estado=True))
    estado_cmdt_guarda_sarg_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CMDTGUARDA_SARGDIA") & Q(estado=True))
    estado_cmdt_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="CMDTGUARDA") & Q(estado=True))
    estado_sarg_dia = EscalasServicoUnidade.objects.filter(Q(codigo="SARGDIA") & Q(estado=True))
    estado_cb_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="CBGUARDA") & Q(estado=True))
    estado_cb_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CBDIA") & Q(estado=True))
    estado_pl_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="PLGUARDA") & Q(estado=True))
    estado_ref_pl_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="REFGUARDA") & Q(estado=True))
    estado_cond_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CONDDIA") & Q(estado=True))

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=10, minute=30)
        data_convertida_inicio = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=00, minute=1)
        data_convertida_fim = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=23, minute=59)
    else:
        data_convertida = timezone.now().replace(hour=10, minute=30)
        data_convertida_inicio = timezone.now().replace(hour=00, minute=1)
        data_convertida_fim = timezone.now().replace(hour=23, minute=59)

    ef_of_sup_ass = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_of_sup_ass = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS"))
    )

    au_con_lic_of_sup_ass = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS"))
    )

    au_con_lic_fim_of_sup_ass = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS"))
    )

    disp_of_sup_ass = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFSUPASS") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFSUPASS"))
    )

    ef_of_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_of_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA"))
    )

    au_con_lic_of_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA"))
    )

    au_con_lic_fim_of_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA"))
    )

    disp_of_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="OFDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="OFDIA"))
    )

    ef_grad_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_grad_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA"))
    )

    au_con_lic_grad_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA"))
    )

    au_con_lic_fim_grad_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA"))
    )

    disp_grad_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="GRADDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="GRADDIA"))
    )

    ef_cmdt_guarda_sarg_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    ef_cmdt_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_cmdt_guarda_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA"))
    )

    au_cmdt_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA"))
    )

    au_con_lic_cmdt_guarda_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA"))
    )

    au_con_lic_cmdt_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA"))
    )

    au_con_lic_fim_cmdt_guarda_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA"))
    )

    au_con_lic_fim_cmdt_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA"))
    )

    disp_cmdt_guarda_sarg_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA"))
    )

    disp_cmdt_guarda = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA"))
    )

    ef_sarg_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA"))
    )

    au_con_lic_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA"))
    )

    au_con_lic_fim_sarg_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA"))
    )

    disp_sarg_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="SARGDIA"))
    )

    ef_cb_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_cb_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA"))
    )

    au_con_lic_cb_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA"))
    )

    au_con_lic_fim_cb_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA"))
    )

    disp_cb_guarda = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBGUARDA"))
    )

    ef_cb_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_cb_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA"))
    )

    au_con_lic_cb_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA"))
    )

    au_con_lic_fim_cb_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA"))
    )

    disp_cb_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CBDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CBDIA"))
    )

    ef_pl_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA"))
    )

    au_con_lic_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA"))
    )

    au_con_lic_fim_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA"))
    )

    disp_pl_guarda = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="PLGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="PLGUARDA"))
    )

    ef_ref_pl_guarda = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_ref_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA"))
    )

    au_con_lic_ref_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA"))
    )

    au_con_lic_fim_ref_pl_guarda = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA"))
    )

    disp_ref_pl_guarda = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="REFGUARDA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="REFGUARDA"))
    )

    ef_cond_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=data_convertida_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=data_convertida_inicio)))

    au_cond_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=False) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA"))
    )

    au_con_lic_cond_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA"))
    )

    au_con_lic_fim_cond_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        Q(continuacao_licenca=True) &
        Q(anulado=False) &
        Q(transitar=False) &
        Q(situacao_diaria__dispensa_servico=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA"))
    )

    disp_cond_dia = PessoaVinculadaDispensaServico.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_hora_inicio__lte=data_convertida_fim) &
        Q(data_hora_fim__gt=data_convertida_inicio) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CONDDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CONDDIA"))
    )


    context = {
        'feriados_anuais': feriados_anuais,

        'data_convertida': data_convertida,
        'data_convertida_inicio': data_convertida_inicio,
        'data_convertida_fim': data_convertida_fim,

        'estado_of_sup_ass': estado_of_sup_ass,
        'estado_of_dia': estado_of_dia,
        'estado_grad_dia': estado_grad_dia,
        'estado_cmdt_guarda_sarg_dia': estado_cmdt_guarda_sarg_dia,
        'estado_cmdt_guarda': estado_cmdt_guarda,
        'estado_sarg_dia': estado_sarg_dia,
        'estado_cb_guarda': estado_cb_guarda,
        'estado_cb_dia': estado_cb_dia,
        'estado_pl_guarda': estado_pl_guarda,
        'estado_ref_pl_guarda': estado_ref_pl_guarda,
        'estado_cond_dia': estado_cond_dia,

        'of_sup_ass': of_sup_ass,
        'of_dia': of_dia,
        'grad_dia': grad_dia,
        'cmdt_guarda_sarg_dia': cmdt_guarda_sarg_dia,
        'cmdt_guarda': cmdt_guarda,
        'sarg_dia': sarg_dia,
        'cb_guarda': cb_guarda,
        'cb_dia': cb_dia,
        'pl_guarda': pl_guarda,
        'ref_pl_guarda': ref_pl_guarda,
        'cond_dia': cond_dia,

        'ef_of_sup_ass': ef_of_sup_ass,
        'au_of_sup_ass': au_of_sup_ass,
        'au_con_lic_of_sup_ass': au_con_lic_of_sup_ass,
        'au_con_lic_fim_of_sup_ass': au_con_lic_fim_of_sup_ass,
        'disp_of_sup_ass': disp_of_sup_ass,

        'ef_of_dia': ef_of_dia,
        'au_of_dia': au_of_dia,
        'au_con_lic_of_dia': au_con_lic_of_dia,
        'au_con_lic_fim_of_dia': au_con_lic_fim_of_dia,
        'disp_of_dia': disp_of_dia,

        'ef_grad_dia': ef_grad_dia,
        'au_grad_dia': au_grad_dia,
        'au_con_lic_grad_dia': au_con_lic_grad_dia,
        'au_con_lic_fim_grad_dia': au_con_lic_fim_grad_dia,
        'disp_grad_dia': disp_grad_dia,

        'ef_cmdt_guarda_sarg_dia': ef_cmdt_guarda_sarg_dia,
        'au_cmdt_guarda_sarg_dia': au_cmdt_guarda_sarg_dia,
        'au_con_lic_cmdt_guarda_sarg_dia': au_con_lic_cmdt_guarda_sarg_dia,
        'au_con_lic_fim_cmdt_guarda_sarg_dia': au_con_lic_fim_cmdt_guarda_sarg_dia,
        'disp_cmdt_guarda_sarg_dia': disp_cmdt_guarda_sarg_dia,
        
        'ef_cmdt_guarda': ef_cmdt_guarda,
        'au_cmdt_guarda': au_cmdt_guarda,
        'au_con_lic_cmdt_guarda': au_con_lic_cmdt_guarda,
        'au_con_lic_fim_cmdt_guarda': au_con_lic_fim_cmdt_guarda,
        'disp_cmdt_guarda': disp_cmdt_guarda,

        'ef_sarg_dia': ef_sarg_dia,
        'au_sarg_dia': au_sarg_dia,
        'au_con_lic_sarg_dia': au_con_lic_sarg_dia,
        'au_con_lic_fim_sarg_dia': au_con_lic_fim_sarg_dia,
        'disp_sarg_dia': disp_sarg_dia,

        'ef_cb_guarda': ef_cb_guarda,
        'au_cb_guarda': au_cb_guarda,
        'au_con_lic_cb_guarda': au_con_lic_cb_guarda,
        'au_con_lic_fim_cb_guarda': au_con_lic_fim_cb_guarda,
        'disp_cb_guarda': disp_cb_guarda,

        'ef_cb_dia': ef_cb_dia,
        'au_cb_dia': au_cb_dia,
        'au_con_lic_cb_dia': au_con_lic_cb_dia,
        'au_con_lic_fim_cb_dia': au_con_lic_fim_cb_dia,
        'disp_cb_dia': disp_cb_dia,

        'ef_pl_guarda': ef_pl_guarda,
        'au_pl_guarda': au_pl_guarda,
        'au_con_lic_pl_guarda': au_con_lic_pl_guarda,
        'au_con_lic_fim_pl_guarda': au_con_lic_fim_pl_guarda,
        'disp_pl_guarda': disp_pl_guarda,

        'ef_ref_pl_guarda': ef_ref_pl_guarda,
        'au_ref_pl_guarda': au_ref_pl_guarda,
        'au_con_lic_ref_pl_guarda': au_con_lic_ref_pl_guarda,
        'au_con_lic_fim_ref_pl_guarda': au_con_lic_fim_ref_pl_guarda,
        'disp_ref_pl_guarda': disp_ref_pl_guarda,

        'ef_cond_dia': ef_cond_dia,
        'au_cond_dia': au_cond_dia,
        'au_con_lic_cond_dia': au_con_lic_cond_dia,
        'au_con_lic_fim_cond_dia': au_con_lic_fim_cond_dia,
        'disp_cond_dia': disp_cond_dia,
    }
    return render(request, 'gestao/pesquisas/previsao_efetivo/escalas_servico/nominal.html', context)
