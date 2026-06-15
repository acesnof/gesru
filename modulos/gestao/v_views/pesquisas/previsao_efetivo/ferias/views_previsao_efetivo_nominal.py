from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import date
import calendar
from datetime import timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias_rtm, login_url='/acesso_negado/')
def planeamento_ferias_anual_geral_imprimir(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    get_ferias_fnd = request.POST.get('get_ferias_fnd')

    if get_ferias_fnd != '' and get_ferias_fnd is not None:
        ferias_fnd = 1
        ferias_fnd1 = 'FMISS1'
        ferias_fnd2 = 'FMISS2'
    else:
        ferias_fnd = 0
        ferias_fnd1 = 'NFMISS1'
        ferias_fnd2 = 'NFMISS2'

    get_cor = request.POST.get('get_cor')

    if get_cor != '' and get_cor is not None:
        cor = 'Cor'
    else:
        cor = 'NCor'

    get_tcor = request.POST.get('get_tcor')

    if get_tcor != '' and get_tcor is not None:
        tcor = 'TCor'
    else:
        tcor = 'NTCor'

    get_maj = request.POST.get('get_maj')

    if get_maj != '' and get_maj is not None:
        maj = 'Maj'
    else:
        maj = 'NMaj'

    get_cap = request.POST.get('get_cap')

    if get_cap != '' and get_cap is not None:
        cap = 'Cap'
    else:
        cap = 'NCap'

    get_ten = request.POST.get('get_ten')

    if get_ten != '' and get_ten is not None:
        ten = 'Ten'
    else:
        ten = 'NTen'

    get_alf = request.POST.get('get_alf')

    if get_alf != '' and get_alf is not None:
        alf = 'Alf'
    else:
        alf = 'NAlf'

    get_aspof = request.POST.get('get_aspof')

    if get_aspof != '' and get_aspof is not None:
        aspof = 'AspOf'
    else:
        aspof = 'NAspOf'

    get_smor = request.POST.get('get_smor')

    if get_smor != '' and get_smor is not None:
        smor = 'SMor'
    else:
        smor = 'NSMor'

    get_sch = request.POST.get('get_sch')

    if get_sch != '' and get_sch is not None:
        sch = 'SCh'
    else:
        sch = 'NSCh'

    get_saj = request.POST.get('get_saj')

    if get_saj != '' and get_saj is not None:
        saj = 'SAj'
    else:
        saj = 'NSAj'

    get_prsarg = request.POST.get('get_prsarg')

    if get_prsarg != '' and get_prsarg is not None:
        prsarg = '1Sarg'
    else:
        prsarg = 'N1Sarg'

    get_sesarg = request.POST.get('get_sesarg')

    if get_sesarg != '' and get_sesarg is not None:
        sesarg = '2Sarg'
    else:
        sesarg = 'N2Sarg'

    get_furr = request.POST.get('get_furr')

    if get_furr != '' and get_furr is not None:
        furr = 'Furr'
    else:
        furr = 'NFurr'

    get_sefurr = request.POST.get('get_sefurr')

    if get_sefurr != '' and get_sefurr is not None:
        sefurr = '2Furr'
    else:
        sefurr = 'N2Furr'

    get_cbmor = request.POST.get('get_cbmor')

    if get_cbmor != '' and get_cbmor is not None:
        cbmor = 'CbMor'
    else:
        cbmor = 'NCbMor'

    get_cbsec = request.POST.get('get_cbsec')

    if get_cbsec != '' and get_cbsec is not None:
        cbsec = 'CbSec'
    else:
        cbsec = 'NCbSec'

    get_cbadj = request.POST.get('get_cbadj')

    if get_cbadj != '' and get_cbadj is not None:
        cbadj = 'CbAdj'
    else:
        cbadj = 'NCbAdj'

    get_prcb = request.POST.get('get_prcb')

    if get_prcb != '' and get_prcb is not None:
        prcb = '1Cb'
    else:
        prcb = 'N1Cb'

    get_secb = request.POST.get('get_secb')

    if get_secb != '' and get_secb is not None:
        secb = '2Cb'
    else:
        secb = 'N2Cb'

    get_sold = request.POST.get('get_sold')

    if get_sold != '' and get_sold is not None:
        sold = 'Sold'
    else:
        sold = 'NSold'

    get_asstec = request.POST.get('get_asstec')

    if get_asstec != '' and get_asstec is not None:
        asstec = 'AssTec'
    else:
        asstec = 'NAssTec'

    get_assop = request.POST.get('get_assop')

    if get_assop != '' and get_assop is not None:
        assop = 'AssOp'
    else:
        assop = 'NAssOp'

    get_tia = request.POST.get('get_tia')

    if get_tia != '' and get_tia is not None:
        tia = 'TIA'
    else:
        tia = 'NTIA'

    get_ccs = request.POST.get('get_ccs')

    if get_ccs != '' and get_ccs is not None:
        ccs = 'CCS'
    else:
        ccs = 'NCCS'

    get_compge = request.POST.get('get_compge')

    if get_compge != '' and get_compge is not None:
        compge = 'CompGE'
    else:
        compge = 'NCompGE'

    get_ccs_btm = request.POST.get('get_ccs_btm')

    if get_ccs_btm != '' and get_ccs_btm is not None:
        ccs_btm = 'BTm/CCS'
    else:
        ccs_btm = 'NBTm/CCS'

    get_ctm = request.POST.get('get_ctm')

    if get_ctm != '' and get_ctm is not None:
        ctm = 'BTm/CTm'
    else:
        ctm = 'NBTm/CTm'

    get_ctmap = request.POST.get('get_ctmap')

    if get_ctmap != '' and get_ctmap is not None:
        ctmap = 'BTm/CTmAp'
    else:
        ctmap = 'NBTm/CTmAp'

    get_org_sim = request.POST.get('get_org_sim')
    get_org_nao = request.POST.get('get_org_nao')

    if get_org_nao != '' and get_org_nao is not None:
        if ccs == "CCS" or ccs_btm == "BTm/CCS":
            organico_sim = True
            organico_nao = True
        if compge == "CompGE" or ctm == "BTm/CTm" or ctmap == "BTm/CTmAp":
            organico_sim = True
            organico_nao = True
    else:
        if get_org_sim != '' and get_org_sim is not None:
            organico_sim = False
            organico_nao = False
        else:
            organico_sim = True
            organico_nao = False

    get_org_sim = request.POST.get('get_org_sim')
    get_org_nao = request.POST.get('get_org_nao')

    if get_org_nao != '' and get_org_nao is not None:
        if ccs == "CCS" or ccs_btm == "BTm/CCS":
            organico_sim = True
            organico_nao = True
        if compge == "CompGE" or ctm == "BTm/CTm" or ctmap == "BTm/CTmAp":
            organico_sim = True
            organico_nao = True
    else:
        if get_org_sim != '' and get_org_sim is not None:
            organico_sim = False
            organico_nao = False
        else:
            organico_sim = True
            organico_nao = False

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

    if cbmor == 'CbMor' and cbsec == 'CbSec' and cbadj == 'CbAdj' and prcb == '1Cb' and secb == '2Cb' and sold == 'Sold':
        pracas_e = 1
    else:
        pracas_e = 0

    if asstec == 'AssTec' or assop == 'AssOp' or tia == 'TIA':
        civis_ou = 1
    else:
        civis_ou = 0

    if asstec == 'AssTec' and assop == 'AssOp' and tia == 'TIA':
        civis_e = 1
    else:
        civis_e = 0

    # Obtém o ano atual
    ano_atual = date.today().year

    # Obtém a lista de anos para o dropdown
    anos = list(range(ano_atual, 2051))

    # Obtém o ano selecionado a partir do formulário
    ano_selecionado = int(request.POST.get('year', ano_atual))

    # Obtém os meses selecionados a partir do formulário
    meses_selecionados = request.POST.getlist('months')
    if not meses_selecionados:
        meses_selecionados = ['01']  # Se nenhum mês for selecionado, assume janeiro

    # Obtém os dias para os meses selecionados
    dias = []
    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list('data', flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    nomes_meses = {
        '01': 'Janeiro',
        '02': 'Fevereiro',
        '03': 'Março',
        '04': 'Abril',
        '05': 'Maio',
        '06': 'Junho',
        '07': 'Julho',
        '08': 'Agosto',
        '09': 'Setembro',
        '10': 'Outubro',
        '11': 'Novembro',
        '12': 'Dezembro',
    }

    # Lógica para obter os dados com base no ano e meses escolhidos
    pessoas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
        (Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ccs) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbmor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbsec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tia)) &
        (Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
         Q(pessoa_vinculada_identificacao__em_formacao=False))
    ).order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []

        periodos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__year__lte=ano_selecionado) &
            Q(data_hora_fim__year__gte=ano_selecionado) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC") |
             Q(artigo__codigo_artigo=ferias_fnd1) |
             Q(artigo__codigo_artigo=ferias_fnd2) |
             Q(situacao_diaria__tipo="FND"))
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ).select_related('situacao_diaria')

        for periodo in periodos:
            if str(periodo.data_hora_inicio.month).zfill(2) in meses_selecionados or str(periodo.data_hora_fim.month).zfill(2) in meses_selecionados:
                periodo_ausencia = {
                    'inicio': periodo.data_hora_inicio.date(),
                    'fim': periodo.data_hora_fim.date(),
                    'artigo': periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    'continuacao_licenca': periodo.continuacao_licenca,
                    'dias_uteis_comeca_dia_anterior': periodo.dias_uteis_comeca_dia_anterior,
                    'dias_uteis_comeca_proprio_dia': periodo.dias_uteis_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)
            # Adicione as datas ausentes à lista de datas da pessoa
            for dia in dias:
                if (
                        periodo.data_hora_inicio.date() == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif (
                        periodo.data_hora_inicio.date() < dia < periodo.data_hora_fim.date()

                ):
                    dados[pessoa].append(dia)

        # Inicializar contrato_fim como None
        contrato_fim[pessoa.id] = None

        # Verifica se a pessoa tem uma forma de prestação de serviço válida (RV, RC ou RCE)
        if hasattr(pessoa, 'pessoa_vinculada_identificacao') and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura
            if forma_servico in ["RV", "RC", "RCE"]:
                if hasattr(pessoa, 'pessoa_vinculada_gestao_contratual'):
                    gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    # Calcular o número integral de dias filtrados
    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    if minimo_graduados != '' and minimo_graduados is not None:
        int_minimo_graduados = int(minimo_graduados)
    else:
        int_minimo_graduados = 50

    if minimo_pracas != '' and minimo_pracas is not None:
        int_minimo_pracas = int(minimo_pracas)
    else:
        int_minimo_pracas = 70

    context = {
        'int_minimo_graduados': int_minimo_graduados,
        'int_minimo_pracas': int_minimo_pracas,

        'dados': dados,

        'periodos_ausencia': periodos_ausencia,

        'anos': anos,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'nomes_meses': nomes_meses,
        'dias': dias,
        'feriados': feriados,
        'bissexto': bissexto,
        'total_dias_meses': total_dias_meses,
        'tit_colspan': tit_colspan,

        'oficiais_ou': oficiais_ou,
        'oficiais_e': oficiais_e,
        'sargentos_ou': sargentos_ou,
        'sargentos_e': sargentos_e,
        'pracas_ou': pracas_ou,
        'pracas_e': pracas_e,
        'civis_ou': civis_ou,
        'civis_e': civis_e,

        'ferias_fnd': ferias_fnd,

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
        'tia': tia,

        'ccs': ccs,
        'compge': compge,
        'ccs_btm': ccs_btm,
        'ctm': ctm,
        'ctmap': ctmap,
        'organico_sim': organico_sim,
        'organico_nao': organico_nao,

        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,
    }

    context.update({
        'contrato_fim': contrato_fim,
    })

    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/nominal/planeamento_anual_ferias_geral_imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias_rtm, login_url='/acesso_negado/')
def planeamento_ferias_anual_impedimentos_imprimir(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    get_ferias_fnd = request.POST.get('get_ferias_fnd')

    if get_ferias_fnd != '' and get_ferias_fnd is not None:
        ferias_fnd = 1
        ferias_fnd1 = 'FMISS1'
        ferias_fnd2 = 'FMISS2'
    else:
        ferias_fnd = 0
        ferias_fnd1 = 'NFMISS1'
        ferias_fnd2 = 'NFMISS2'

    get_cor = request.POST.get('get_cor')

    if get_cor != '' and get_cor is not None:
        cor = 'Cor'
    else:
        cor = 'NCor'

    get_tcor = request.POST.get('get_tcor')

    if get_tcor != '' and get_tcor is not None:
        tcor = 'TCor'
    else:
        tcor = 'NTCor'

    get_maj = request.POST.get('get_maj')

    if get_maj != '' and get_maj is not None:
        maj = 'Maj'
    else:
        maj = 'NMaj'

    get_cap = request.POST.get('get_cap')

    if get_cap != '' and get_cap is not None:
        cap = 'Cap'
    else:
        cap = 'NCap'

    get_ten = request.POST.get('get_ten')

    if get_ten != '' and get_ten is not None:
        ten = 'Ten'
    else:
        ten = 'NTen'

    get_alf = request.POST.get('get_alf')

    if get_alf != '' and get_alf is not None:
        alf = 'Alf'
    else:
        alf = 'NAlf'

    get_aspof = request.POST.get('get_aspof')

    if get_aspof != '' and get_aspof is not None:
        aspof = 'AspOf'
    else:
        aspof = 'NAspOf'

    get_smor = request.POST.get('get_smor')

    if get_smor != '' and get_smor is not None:
        smor = 'SMor'
    else:
        smor = 'NSMor'

    get_sch = request.POST.get('get_sch')

    if get_sch != '' and get_sch is not None:
        sch = 'SCh'
    else:
        sch = 'NSCh'

    get_saj = request.POST.get('get_saj')

    if get_saj != '' and get_saj is not None:
        saj = 'SAj'
    else:
        saj = 'NSAj'

    get_prsarg = request.POST.get('get_prsarg')

    if get_prsarg != '' and get_prsarg is not None:
        prsarg = '1Sarg'
    else:
        prsarg = 'N1Sarg'

    get_sesarg = request.POST.get('get_sesarg')

    if get_sesarg != '' and get_sesarg is not None:
        sesarg = '2Sarg'
    else:
        sesarg = 'N2Sarg'

    get_furr = request.POST.get('get_furr')

    if get_furr != '' and get_furr is not None:
        furr = 'Furr'
    else:
        furr = 'NFurr'

    get_sefurr = request.POST.get('get_sefurr')

    if get_sefurr != '' and get_sefurr is not None:
        sefurr = '2Furr'
    else:
        sefurr = 'N2Furr'

    get_cbmor = request.POST.get('get_cbmor')

    if get_cbmor != '' and get_cbmor is not None:
        cbmor = 'CbMor'
    else:
        cbmor = 'NCbMor'

    get_cbsec = request.POST.get('get_cbsec')

    if get_cbsec != '' and get_cbsec is not None:
        cbsec = 'CbSec'
    else:
        cbsec = 'NCbSec'

    get_cbadj = request.POST.get('get_cbadj')

    if get_cbadj != '' and get_cbadj is not None:
        cbadj = 'CbAdj'
    else:
        cbadj = 'NCbAdj'

    get_prcb = request.POST.get('get_prcb')

    if get_prcb != '' and get_prcb is not None:
        prcb = '1Cb'
    else:
        prcb = 'N1Cb'

    get_secb = request.POST.get('get_secb')

    if get_secb != '' and get_secb is not None:
        secb = '2Cb'
    else:
        secb = 'N2Cb'

    get_sold = request.POST.get('get_sold')

    if get_sold != '' and get_sold is not None:
        sold = 'Sold'
    else:
        sold = 'NSold'

    get_asstec = request.POST.get('get_asstec')

    if get_asstec != '' and get_asstec is not None:
        asstec = 'AssTec'
    else:
        asstec = 'NAssTec'

    get_assop = request.POST.get('get_assop')

    if get_assop != '' and get_assop is not None:
        assop = 'AssOp'
    else:
        assop = 'NAssOp'

    get_tia = request.POST.get('get_tia')

    if get_tia != '' and get_tia is not None:
        tia = 'TIA'
    else:
        tia = 'NTIA'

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

    if cbmor == 'CbMor' and cbsec == 'CbSec' and cbadj == 'CbAdj' and prcb == '1Cb' and secb == '2Cb' and sold == 'Sold':
        pracas_e = 1
    else:
        pracas_e = 0

    if asstec == 'AssTec' or assop == 'AssOp' or tia == 'TIA':
        civis_ou = 1
    else:
        civis_ou = 0

    if asstec == 'AssTec' and assop == 'AssOp' and tia == 'TIA':
        civis_e = 1
    else:
        civis_e = 0

    get_secpes = request.POST.get('get_secpes')

    if get_secpes != '' and get_secpes is not None:
        secpes = 'SecPes'
    else:
        secpes = 'NSecPes'

    get_sois = request.POST.get('get_sois')

    if get_sois != '' and get_sois is not None:
        sois = 'SOIS'
    else:
        sois = 'NSOIS'

    get_seclog = request.POST.get('get_seclog')

    if get_seclog != '' and get_seclog is not None:
        seclog = 'SecLog'
    else:
        seclog = 'NSecLog'

    get_secform = request.POST.get('get_secform')

    if get_secform != '' and get_secform is not None:
        secform = 'SecForm'
    else:
        secform = 'NSecForm'

    get_secrcmd = request.POST.get('get_secrcmd')

    if get_secrcmd != '' and get_secrcmd is not None:
        secrcmd = 'Secretaria de Comando'
    else:
        secrcmd = 'NSecretaria de Comando'

    get_subsecfin = request.POST.get('get_subsecfin')

    if get_subsecfin != '' and get_subsecfin is not None:
        subsecfin = 'SubSecção Financeira'
    else:
        subsecfin = 'NSubSecção Financeira'

    get_scsi = request.POST.get('get_scsi')

    if get_scsi != '' and get_scsi is not None:
        scsi = 'Secção Informática - SCSI'
    else:
        scsi = 'NSecção Informática - SCSI'

    get_unisaude = request.POST.get('get_unisaude')

    if get_unisaude != '' and get_unisaude is not None:
        unisaude = 'Unidade de Saúde'
    else:
        unisaude = 'NUnidade de Saúde'

    get_secalim = request.POST.get('get_secalim')

    if get_secalim != '' and get_secalim is not None:
        secalim = 'Secção de Alimentação'
    else:
        secalim = 'NSecção de Alimentação'

    get_secobras = request.POST.get('get_secobras')

    if get_secobras != '' and get_secobras is not None:
        secobras = 'Secção de Conservação e Obras'
    else:
        secobras = 'NSecção de Conservação e Obras'

    get_ofauto = request.POST.get('get_ofauto')

    if get_ofauto != '' and get_ofauto is not None:
        ofauto = 'Oficinas Auto'
    else:
        ofauto = 'NOficinas Auto'

    get_pqautoun = request.POST.get('get_pqautoun')

    if get_pqautoun != '' and get_pqautoun is not None:
        pqautoun = 'Parque Auto Un'
    else:
        pqautoun = 'NParque Auto Un'

    # Obtém o ano atual
    ano_atual = date.today().year

    # Obtém a lista de anos para o dropdown
    anos = list(range(ano_atual, 2051))

    # Obtém o ano selecionado a partir do formulário
    ano_selecionado = int(request.POST.get('year', ano_atual))

    # Obtém os meses selecionados a partir do formulário
    meses_selecionados = request.POST.getlist('months')
    if not meses_selecionados:
        meses_selecionados = ['01']  # Se nenhum mês for selecionado, assume janeiro

    # Obtém os dias para os meses selecionados
    dias = []
    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list('data', flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    nomes_meses = {
        '01': 'Janeiro',
        '02': 'Fevereiro',
        '03': 'Março',
        '04': 'Abril',
        '05': 'Maio',
        '06': 'Junho',
        '07': 'Julho',
        '08': 'Agosto',
        '09': 'Setembro',
        '10': 'Outubro',
        '11': 'Novembro',
        '12': 'Dezembro',
    }

    # Lógica para obter os dados com base no ano e meses escolhidos
    pessoas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbmor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbsec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tia)) &
        (Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome=secpes) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome=sois) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome=seclog) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome=secform) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=secrcmd) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=subsecfin) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=scsi) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=unisaude) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=secalim) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=secobras) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=ofauto) |
         Q(pessoa_vinculada_impedimento_funcao_cargo__funcao__nome=pqautoun)) &
        (Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
         Q(pessoa_vinculada_identificacao__em_formacao=False))
    ).order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__year__lte=ano_selecionado) &
            Q(data_hora_fim__year__gte=ano_selecionado) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC") |
             Q(artigo__codigo_artigo=ferias_fnd1) |
             Q(artigo__codigo_artigo=ferias_fnd2) |
             Q(situacao_diaria__tipo="FND"))
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ).select_related('situacao_diaria')

        for periodo in periodos:
            if str(periodo.data_hora_inicio.month).zfill(2) in meses_selecionados or str(periodo.data_hora_fim.month).zfill(2) in meses_selecionados:
                periodo_ausencia = {
                    'inicio': periodo.data_hora_inicio.date(),
                    'fim': periodo.data_hora_fim.date(),
                    'artigo': periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    'continuacao_licenca': periodo.continuacao_licenca,
                    'dias_uteis_comeca_dia_anterior': periodo.dias_uteis_comeca_dia_anterior,
                    'dias_uteis_comeca_proprio_dia': periodo.dias_uteis_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)
            # Adicione as datas ausentes à lista de datas da pessoa
            for dia in dias:
                if (
                        periodo.data_hora_inicio.date() == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif (
                        periodo.data_hora_inicio.date() < dia < periodo.data_hora_fim.date()

                ):
                    dados[pessoa].append(dia)

        # Inicializar contrato_fim como None
        contrato_fim[pessoa.id] = None

        # Verifica se a pessoa tem uma forma de prestação de serviço válida (RV, RC ou RCE)
        if hasattr(pessoa, 'pessoa_vinculada_identificacao') and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura
            if forma_servico in ["RV", "RC", "RCE"]:
                if hasattr(pessoa, 'pessoa_vinculada_gestao_contratual'):
                    gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    # Calcular o número integral de dias filtrados
    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    if minimo_graduados != '' and minimo_graduados is not None:
        int_minimo_graduados = int(minimo_graduados)
    else:
        int_minimo_graduados = 50

    if minimo_pracas != '' and minimo_pracas is not None:
        int_minimo_pracas = int(minimo_pracas)
    else:
        int_minimo_pracas = 70

    context = {
        'int_minimo_graduados': int_minimo_graduados,
        'int_minimo_pracas': int_minimo_pracas,

        'dados': dados,

        'periodos_ausencia': periodos_ausencia,

        'anos': anos,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'nomes_meses': nomes_meses,
        'dias': dias,
        'feriados': feriados,
        'bissexto': bissexto,
        'total_dias_meses': total_dias_meses,
        'tit_colspan': tit_colspan,

        'oficiais_ou': oficiais_ou,
        'oficiais_e': oficiais_e,
        'sargentos_ou': sargentos_ou,
        'sargentos_e': sargentos_e,
        'pracas_ou': pracas_ou,
        'pracas_e': pracas_e,
        'civis_ou': civis_ou,
        'civis_e': civis_e,

        'ferias_fnd': ferias_fnd,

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
        'tia': tia,

        'secpes': secpes,
        'sois': sois,
        'seclog': seclog,
        'secform': secform,
        'secrcmd': secrcmd,
        'subsecfin': subsecfin,
        'scsi': scsi,
        'unisaude': unisaude,
        'secalim': secalim,
        'secobras': secobras,
        'ofauto': ofauto,
        'pqautoun': pqautoun,

        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,
    }

    context.update({
        'contrato_fim': contrato_fim,
    })

    # Renderizando o template
    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/nominal/planeamento_anual_ferias_impedimentos_imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias_rtm, login_url='/acesso_negado/')
def planeamento_ferias_anual_servico_interno_imprimir(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    get_dispensa_escala = request.POST.get('get_dispensa_escala')

    if get_dispensa_escala != '' and get_dispensa_escala is not None:
        dispensa_escala = 1
    else:
        dispensa_escala = 0

    get_ferias_fnd = request.POST.get('get_ferias_fnd')

    if get_ferias_fnd != '' and get_ferias_fnd is not None:
        ferias_fnd = 1
        ferias_fnd1 = 'FMISS1'
        ferias_fnd2 = 'FMISS2'
    else:
        ferias_fnd = 0
        ferias_fnd1 = 'NFMISS1'
        ferias_fnd2 = 'NFMISS2'

    # Obtém o ano atual
    ano_atual = date.today().year

    # Obtém a lista de anos para o dropdown
    anos = list(range(ano_atual, 2051))

    # Obtém o ano selecionado a partir do formulário
    ano_selecionado = int(request.POST.get('year', ano_atual))

    # Obtém os meses selecionados a partir do formulário
    meses_selecionados = request.POST.getlist('months')
    if not meses_selecionados:
        meses_selecionados = ['01']  # Se nenhum mês for selecionado, assume janeiro

    # Obtém os dias para os meses selecionados
    dias = []
    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list('data', flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    nomes_meses = {
        '01': 'Janeiro',
        '02': 'Fevereiro',
        '03': 'Março',
        '04': 'Abril',
        '05': 'Maio',
        '06': 'Junho',
        '07': 'Julho',
        '08': 'Agosto',
        '09': 'Setembro',
        '10': 'Outubro',
        '11': 'Novembro',
        '12': 'Dezembro',
    }

    # Escalas disponíveis do tipo "Serviço Interno"
    escalas_disponiveis = EscalasServico.objects.filter(ativa=True, tipo_servico__nome="Serviço Interno")

    # Obter a escala selecionada do POST (id)
    escala_selecionada_id = request.POST.get('escala_selecionada')
    escala_selecionada = None
    if escala_selecionada_id:
        try:
            escala_selecionada = EscalasServico.objects.get(id=escala_selecionada_id)
        except EscalasServico.DoesNotExist:
            escala_selecionada = None

    if escala_selecionada:
        vinculacoes = PessoaVinculadaEscalasServico.objects.filter(
            escala_servico=escala_selecionada,
            data_inicio__lte=date.today()
        ).filter(
            Q(data_fim__gte=date.today()) | Q(data_fim__isnull=True)
        ).select_related('pessoa_vinculada__user')

        pessoas = [
            v.pessoa_vinculada.user
            for v in vinculacoes
            if v.pessoa_vinculada and hasattr(v.pessoa_vinculada, 'user') and v.pessoa_vinculada.user is not None
        ]

        pessoas = sorted(
            pessoas,
            key=lambda u: getattr(
                u.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', 99999
            )
        )
    else:
        vinculacoes = []
        pessoas = []

    escala_selecionada_id = request.POST.get('escala_selecionada')

    if escala_selecionada_id:
        try:
            escala_selecionada = EscalasServico.objects.get(id=escala_selecionada_id)
            escala_foi_filtrada = True
        except EscalasServico.DoesNotExist:
            escala_selecionada = None
            escala_foi_filtrada = False
    else:
        escala_selecionada = None
        escala_foi_filtrada = False

    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__year__lte=ano_selecionado) &
            Q(data_hora_fim__year__gte=ano_selecionado) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC") |
             Q(artigo__codigo_artigo=ferias_fnd1) |
             Q(artigo__codigo_artigo=ferias_fnd2) |
             Q(situacao_diaria__tipo="FND"))
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ).select_related('situacao_diaria')

        for periodo in periodos:
            if str(periodo.data_hora_inicio.month).zfill(2) in meses_selecionados or str(periodo.data_hora_fim.month).zfill(2) in meses_selecionados:
                periodo_ausencia = {
                    'inicio': periodo.data_hora_inicio.date(),
                    'fim': periodo.data_hora_fim.date(),
                    'artigo': periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    'continuacao_licenca': periodo.continuacao_licenca,
                    'dias_uteis_comeca_dia_anterior': periodo.dias_uteis_comeca_dia_anterior,
                    'dias_uteis_comeca_proprio_dia': periodo.dias_uteis_comeca_proprio_dia,
                    'dias_corridos_comeca_proprio_dia': periodo.dias_corridos_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)
            # Adicione as datas ausentes à lista de datas da pessoa
            for dia in dias:
                if (
                        periodo.data_hora_inicio.date() == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif (
                        periodo.data_hora_inicio.date() < dia < periodo.data_hora_fim.date()

                ):
                    dados[pessoa].append(dia)

        # Inicializar contrato_fim como None
        contrato_fim[pessoa.id] = None

        # Verifica se a pessoa tem uma forma de prestação de serviço válida (RV, RC ou RCE)
        if hasattr(pessoa, 'pessoa_vinculada_identificacao') and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura
            if forma_servico in ["RV", "RC", "RCE"]:
                if hasattr(pessoa, 'pessoa_vinculada_gestao_contratual'):
                    gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    dispensas = {}

    for vinculo in vinculacoes:
        user = vinculo.pessoa_vinculada.user if vinculo.pessoa_vinculada else None
        if not user:
            continue

        disp = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento=vinculo,
            dispensa_data_inicio__lte=max(dias),
            dispensa_data_fim__gte=min(dias),
        )

        for d in disp:
            periodo_dias = [d.dispensa_data_inicio + timedelta(days=i) for i in range((d.dispensa_data_fim - d.dispensa_data_inicio).days + 1)]
            for dia in periodo_dias:
                if user not in dispensas:
                    dispensas[user] = {}
                dispensas[user][dia] = {
                    'inicio': d.dispensa_data_inicio,
                    'fim': d.dispensa_data_fim
                }

    # Atualizar estrutura: periodos por dia
    periodos_por_dia = {}

    for pessoa in pessoas:
        periodos_por_dia[pessoa] = {}
        for periodo in PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
                user=pessoa,
                data_hora_inicio__year__lte=ano_selecionado,
                data_hora_fim__year__gte=ano_selecionado,
                anulado=False
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ):
            inicio = periodo.data_hora_inicio.date()
            fim_real = periodo.data_hora_fim.date()
            fim_title = fim_real - timedelta(days=1)

            # regra extra para ".ausente"
            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for d in dias:
                if inicio <= d <= fim_real:
                    periodos_por_dia[pessoa][d] = {
                        'inicio_ajustado': inicio_title,
                        'fim_ajustado': fim_title,
                        'codigo': periodo.artigo.codigo_artigo if periodo.artigo else "",
                        'tipo': periodo.situacao_diaria.tipo if periodo.situacao_diaria else "",
                    }

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    if minimo_graduados != '' and minimo_graduados is not None:
        int_minimo_graduados = int(minimo_graduados)
    else:
        int_minimo_graduados = 50

    if minimo_pracas != '' and minimo_pracas is not None:
        int_minimo_pracas = int(minimo_pracas)
    else:
        int_minimo_pracas = 70

    context = {
        'int_minimo_graduados': int_minimo_graduados,
        'int_minimo_pracas': int_minimo_pracas,

        'dados': dados,

        'periodos_ausencia': periodos_ausencia,

        'anos': anos,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'nomes_meses': nomes_meses,
        'dias': dias,
        'feriados': feriados,
        'bissexto': bissexto,
        'total_dias_meses': total_dias_meses,
        'tit_colspan': tit_colspan,

        'ferias_fnd': ferias_fnd,
        'dispensa_escala': dispensa_escala,

        'escalas_disponiveis': escalas_disponiveis,
        'escala_selecionada_id': int(escala_selecionada_id) if escala_selecionada_id else None,
        'escala_foi_filtrada': escala_foi_filtrada,
        'dispensas': dispensas,
    }

    context.update({
        'contrato_fim': contrato_fim,
        'periodos_por_dia': periodos_por_dia
    })

    # Renderizando o template
    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/nominal/planeamento_anual_ferias_servico_interno_imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias_rtm, login_url='/acesso_negado/')
def planeamento_ferias_anual_servico_externo_imprimir(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    get_dispensa_escala = request.POST.get('get_dispensa_escala')

    if get_dispensa_escala != '' and get_dispensa_escala is not None:
        dispensa_escala = 1
    else:
        dispensa_escala = 0

    get_ferias_fnd = request.POST.get('get_ferias_fnd')

    if get_ferias_fnd != '' and get_ferias_fnd is not None:
        ferias_fnd = 1
        ferias_fnd1 = 'FMISS1'
        ferias_fnd2 = 'FMISS2'
    else:
        ferias_fnd = 0
        ferias_fnd1 = 'NFMISS1'
        ferias_fnd2 = 'NFMISS2'

    # Obtém o ano atual
    ano_atual = date.today().year

    # Obtém a lista de anos para o dropdown
    anos = list(range(ano_atual, 2051))

    # Obtém o ano selecionado a partir do formulário
    ano_selecionado = int(request.POST.get('year', ano_atual))

    # Obtém os meses selecionados a partir do formulário
    meses_selecionados = request.POST.getlist('months')
    if not meses_selecionados:
        meses_selecionados = ['01']  # Se nenhum mês for selecionado, assume janeiro

    # Obtém os dias para os meses selecionados
    dias = []
    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list('data', flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    nomes_meses = {
        '01': 'Janeiro',
        '02': 'Fevereiro',
        '03': 'Março',
        '04': 'Abril',
        '05': 'Maio',
        '06': 'Junho',
        '07': 'Julho',
        '08': 'Agosto',
        '09': 'Setembro',
        '10': 'Outubro',
        '11': 'Novembro',
        '12': 'Dezembro',
    }

    # Escalas disponíveis do tipo "Serviço Interno"
    escalas_disponiveis = EscalasServico.objects.filter(ativa=True, tipo_servico__nome="Serviço Exterior")

    # Obter a escala selecionada do POST (id)
    escala_selecionada_id = request.POST.get('escala_selecionada')
    escala_selecionada = None
    if escala_selecionada_id:
        try:
            escala_selecionada = EscalasServico.objects.get(id=escala_selecionada_id)
        except EscalasServico.DoesNotExist:
            escala_selecionada = None

    if escala_selecionada:
        vinculacoes = PessoaVinculadaEscalasServico.objects.filter(
            escala_servico=escala_selecionada,
            data_inicio__lte=date.today()
        ).filter(
            Q(data_fim__gte=date.today()) | Q(data_fim__isnull=True)
        ).select_related('pessoa_vinculada__user')

        pessoas = [
            v.pessoa_vinculada.user
            for v in vinculacoes
            if v.pessoa_vinculada and hasattr(v.pessoa_vinculada, 'user') and v.pessoa_vinculada.user is not None
        ]

        pessoas = sorted(
            pessoas,
            key=lambda u: getattr(
                u.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', 99999
            )
        )
    else:
        vinculacoes = []
        pessoas = []

    escala_selecionada_id = request.POST.get('escala_selecionada')

    if escala_selecionada_id:
        try:
            escala_selecionada = EscalasServico.objects.get(id=escala_selecionada_id)
            escala_foi_filtrada = True
        except EscalasServico.DoesNotExist:
            escala_selecionada = None
            escala_foi_filtrada = False
    else:
        escala_selecionada = None
        escala_foi_filtrada = False

    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__year__lte=ano_selecionado) &
            Q(data_hora_fim__year__gte=ano_selecionado) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC") |
             Q(artigo__codigo_artigo=ferias_fnd1) |
             Q(artigo__codigo_artigo=ferias_fnd2) |
             Q(situacao_diaria__tipo="FND"))
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ).select_related('situacao_diaria')

        for periodo in periodos:
            if str(periodo.data_hora_inicio.month).zfill(2) in meses_selecionados or str(periodo.data_hora_fim.month).zfill(2) in meses_selecionados:
                periodo_ausencia = {
                    'inicio': periodo.data_hora_inicio.date(),
                    'fim': periodo.data_hora_fim.date(),
                    'artigo': periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    'continuacao_licenca': periodo.continuacao_licenca,
                    'dias_uteis_comeca_dia_anterior': periodo.dias_uteis_comeca_dia_anterior,
                    'dias_uteis_comeca_proprio_dia': periodo.dias_uteis_comeca_proprio_dia,
                    'dias_corridos_comeca_proprio_dia': periodo.dias_corridos_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)
            # Adicione as datas ausentes à lista de datas da pessoa
            for dia in dias:
                if (
                        periodo.data_hora_inicio.date() == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif (
                        periodo.data_hora_inicio.date() < dia < periodo.data_hora_fim.date()

                ):
                    dados[pessoa].append(dia)

        # Inicializar contrato_fim como None
        contrato_fim[pessoa.id] = None

        # Verifica se a pessoa tem uma forma de prestação de serviço válida (RV, RC ou RCE)
        if hasattr(pessoa, 'pessoa_vinculada_identificacao') and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura
            if forma_servico in ["RV", "RC", "RCE"]:
                if hasattr(pessoa, 'pessoa_vinculada_gestao_contratual'):
                    gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    dispensas = {}

    for vinculo in vinculacoes:
        user = vinculo.pessoa_vinculada.user if vinculo.pessoa_vinculada else None
        if not user:
            continue

        disp = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento=vinculo,
            dispensa_data_inicio__lte=max(dias),
            dispensa_data_fim__gte=min(dias),
        )

        for d in disp:
            periodo_dias = [d.dispensa_data_inicio + timedelta(days=i) for i in range((d.dispensa_data_fim - d.dispensa_data_inicio).days + 1)]
            for dia in periodo_dias:
                if user not in dispensas:
                    dispensas[user] = {}
                dispensas[user][dia] = {
                    'inicio': d.dispensa_data_inicio,
                    'fim': d.dispensa_data_fim
                }

    # Atualizar estrutura: periodos por dia
    periodos_por_dia = {}

    for pessoa in pessoas:
        periodos_por_dia[pessoa] = {}
        for periodo in PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
                user=pessoa,
                data_hora_inicio__year__lte=ano_selecionado,
                data_hora_fim__year__gte=ano_selecionado,
                anulado=False
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ):
            inicio = periodo.data_hora_inicio.date()
            fim_real = periodo.data_hora_fim.date()
            fim_title = fim_real - timedelta(days=1)

            # regra extra para ".ausente"
            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for d in dias:
                if inicio <= d <= fim_real:
                    periodos_por_dia[pessoa][d] = {
                        'inicio_ajustado': inicio_title,
                        'fim_ajustado': fim_title,
                        'codigo': periodo.artigo.codigo_artigo if periodo.artigo else "",
                        'tipo': periodo.situacao_diaria.tipo if periodo.situacao_diaria else "",
                    }

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    if minimo_graduados != '' and minimo_graduados is not None:
        int_minimo_graduados = int(minimo_graduados)
    else:
        int_minimo_graduados = 50

    if minimo_pracas != '' and minimo_pracas is not None:
        int_minimo_pracas = int(minimo_pracas)
    else:
        int_minimo_pracas = 70

    context = {
        'int_minimo_graduados': int_minimo_graduados,
        'int_minimo_pracas': int_minimo_pracas,

        'dados': dados,

        'periodos_ausencia': periodos_ausencia,

        'anos': anos,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'nomes_meses': nomes_meses,
        'dias': dias,
        'feriados': feriados,
        'bissexto': bissexto,
        'total_dias_meses': total_dias_meses,
        'tit_colspan': tit_colspan,

        'ferias_fnd': ferias_fnd,
        'dispensa_escala': dispensa_escala,

        'escalas_disponiveis': escalas_disponiveis,
        'escala_selecionada_id': int(escala_selecionada_id) if escala_selecionada_id else None,
        'escala_foi_filtrada': escala_foi_filtrada,
        'dispensas': dispensas,
    }

    context.update({
        'contrato_fim': contrato_fim,
        'periodos_por_dia': periodos_por_dia
    })

    # Renderizando o template
    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/nominal/planeamento_anual_ferias_servico_externo_imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias_rtm, login_url='/acesso_negado/')
def planeamento_ferias_anual_consultar(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    get_ferias_fnd = request.POST.get('get_ferias_fnd')

    if get_ferias_fnd != '' and get_ferias_fnd is not None:
        ferias_fnd = 1
        ferias_fnd1 = 'FMISS1'
        ferias_fnd2 = 'FMISS2'
    else:
        ferias_fnd = 0
        ferias_fnd1 = 'NFMISS1'
        ferias_fnd2 = 'NFMISS2'

    get_cor = request.POST.get('get_cor')

    if get_cor != '' and get_cor is not None:
        cor = 'Cor'
    else:
        cor = 'NCor'

    get_tcor = request.POST.get('get_tcor')

    if get_tcor != '' and get_tcor is not None:
        tcor = 'TCor'
    else:
        tcor = 'NTCor'

    get_maj = request.POST.get('get_maj')

    if get_maj != '' and get_maj is not None:
        maj = 'Maj'
    else:
        maj = 'NMaj'

    get_cap = request.POST.get('get_cap')

    if get_cap != '' and get_cap is not None:
        cap = 'Cap'
    else:
        cap = 'NCap'

    get_ten = request.POST.get('get_ten')

    if get_ten != '' and get_ten is not None:
        ten = 'Ten'
    else:
        ten = 'NTen'

    get_alf = request.POST.get('get_alf')

    if get_alf != '' and get_alf is not None:
        alf = 'Alf'
    else:
        alf = 'NAlf'

    get_aspof = request.POST.get('get_aspof')

    if get_aspof != '' and get_aspof is not None:
        aspof = 'AspOf'
    else:
        aspof = 'NAspOf'

    get_smor = request.POST.get('get_smor')

    if get_smor != '' and get_smor is not None:
        smor = 'SMor'
    else:
        smor = 'NSMor'

    get_sch = request.POST.get('get_sch')

    if get_sch != '' and get_sch is not None:
        sch = 'SCh'
    else:
        sch = 'NSCh'

    get_saj = request.POST.get('get_saj')

    if get_saj != '' and get_saj is not None:
        saj = 'SAj'
    else:
        saj = 'NSAj'

    get_prsarg = request.POST.get('get_prsarg')

    if get_prsarg != '' and get_prsarg is not None:
        prsarg = '1Sarg'
    else:
        prsarg = 'N1Sarg'

    get_sesarg = request.POST.get('get_sesarg')

    if get_sesarg != '' and get_sesarg is not None:
        sesarg = '2Sarg'
    else:
        sesarg = 'N2Sarg'

    get_furr = request.POST.get('get_furr')

    if get_furr != '' and get_furr is not None:
        furr = 'Furr'
    else:
        furr = 'NFurr'

    get_sefurr = request.POST.get('get_sefurr')

    if get_sefurr != '' and get_sefurr is not None:
        sefurr = '2Furr'
    else:
        sefurr = 'N2Furr'

    get_cbmor = request.POST.get('get_cbmor')

    if get_cbmor != '' and get_cbmor is not None:
        cbmor = 'CbMor'
    else:
        cbmor = 'NCbMor'

    get_cbsec = request.POST.get('get_cbsec')

    if get_cbsec != '' and get_cbsec is not None:
        cbsec = 'CbSec'
    else:
        cbsec = 'NCbSec'

    get_cbadj = request.POST.get('get_cbadj')

    if get_cbadj != '' and get_cbadj is not None:
        cbadj = 'CbAdj'
    else:
        cbadj = 'NCbAdj'

    get_prcb = request.POST.get('get_prcb')

    if get_prcb != '' and get_prcb is not None:
        prcb = '1Cb'
    else:
        prcb = 'N1Cb'

    get_secb = request.POST.get('get_secb')

    if get_secb != '' and get_secb is not None:
        secb = '2Cb'
    else:
        secb = 'N2Cb'

    get_sold = request.POST.get('get_sold')

    if get_sold != '' and get_sold is not None:
        sold = 'Sold'
    else:
        sold = 'NSold'

    get_asstec = request.POST.get('get_asstec')

    if get_asstec != '' and get_asstec is not None:
        asstec = 'AssTec'
    else:
        asstec = 'NAssTec'

    get_assop = request.POST.get('get_assop')

    if get_assop != '' and get_assop is not None:
        assop = 'AssOp'
    else:
        assop = 'NAssOp'

    get_tia = request.POST.get('get_tia')

    if get_tia != '' and get_tia is not None:
        tia = 'TIA'
    else:
        tia = 'NTIA'

    get_ccs = request.POST.get('get_ccs')

    if get_ccs != '' and get_ccs is not None:
        ccs = 'CCS'
    else:
        ccs = 'NCCS'

    get_compge = request.POST.get('get_compge')

    if get_compge != '' and get_compge is not None:
        compge = 'CompGE'
    else:
        compge = 'NCompGE'

    get_ccs_btm = request.POST.get('get_ccs_btm')

    if get_ccs_btm != '' and get_ccs_btm is not None:
        ccs_btm = 'BTm/CCS'
    else:
        ccs_btm = 'NBTm/CCS'

    get_ctm = request.POST.get('get_ctm')

    if get_ctm != '' and get_ctm is not None:
        ctm = 'BTm/CTm'
    else:
        ctm = 'NBTm/CTm'

    get_ctmap = request.POST.get('get_ctmap')

    if get_ctmap != '' and get_ctmap is not None:
        ctmap = 'BTm/CTmAp'
    else:
        ctmap = 'NBTm/CTmAp'

    get_org_sim = request.POST.get('get_org_sim')
    get_org_nao = request.POST.get('get_org_nao')

    if get_org_nao != '' and get_org_nao is not None:
        if ccs == "CCS" or ccs_btm == "BTm/CCS":
            organico_sim = True
            organico_nao = True
        if compge == "CompGE" or ctm == "BTm/CTm" or ctmap == "BTm/CTmAp":
            organico_sim = True
            organico_nao = True
    else:
        if get_org_sim != '' and get_org_sim is not None:
            organico_sim = False
            organico_nao = False
        else:
            organico_sim = True
            organico_nao = False

    get_org_sim = request.POST.get('get_org_sim')
    get_org_nao = request.POST.get('get_org_nao')

    if get_org_nao != '' and get_org_nao is not None:
        if ccs == "CCS" or ccs_btm == "BTm/CCS":
            organico_sim = True
            organico_nao = True
        if compge == "CompGE" or ctm == "BTm/CTm" or ctmap == "BTm/CTmAp":
            organico_sim = True
            organico_nao = True
    else:
        if get_org_sim != '' and get_org_sim is not None:
            organico_sim = False
            organico_nao = False
        else:
            organico_sim = True
            organico_nao = False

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

    if cbmor == 'CbMor' and cbsec == 'CbSec' and cbadj == 'CbAdj' and prcb == '1Cb' and secb == '2Cb' and sold == 'Sold':
        pracas_e = 1
    else:
        pracas_e = 0

    if asstec == 'AssTec' or assop == 'AssOp' or tia == 'TIA':
        civis_ou = 1
    else:
        civis_ou = 0

    if asstec == 'AssTec' and assop == 'AssOp' and tia == 'TIA':
        civis_e = 1
    else:
        civis_e = 0

    # Obtém o ano atual
    ano_atual = date.today().year

    # Obtém a lista de anos para o dropdown
    anos = list(range(ano_atual, 2051))

    # Obtém o ano selecionado a partir do formulário
    ano_selecionado = int(request.POST.get('year', ano_atual))

    # Obtém os meses selecionados a partir do formulário
    meses_selecionados = request.POST.getlist('months')
    if not meses_selecionados:
        meses_selecionados = ['01']  # Se nenhum mês for selecionado, assume janeiro

    # Obtém os dias para os meses selecionados
    dias = []
    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list('data', flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    nomes_meses = {
        '01': 'Janeiro',
        '02': 'Fevereiro',
        '03': 'Março',
        '04': 'Abril',
        '05': 'Maio',
        '06': 'Junho',
        '07': 'Julho',
        '08': 'Agosto',
        '09': 'Setembro',
        '10': 'Outubro',
        '11': 'Novembro',
        '12': 'Dezembro',
    }

    # Lógica para obter os dados com base no ano e meses escolhidos
    pessoas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
        (Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ccs) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
         Q(pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbmor) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbsec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop) |
         Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tia)) &
        (Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
         Q(pessoa_vinculada_identificacao__em_formacao=False))
    ).order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__year__lte=ano_selecionado) &
            Q(data_hora_fim__year__gte=ano_selecionado) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC") |
             Q(artigo__codigo_artigo=ferias_fnd1) |
             Q(artigo__codigo_artigo=ferias_fnd2) |
             Q(situacao_diaria__tipo="FND"))
        ).exclude(
            Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
            Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
        ).select_related('situacao_diaria')

        for periodo in periodos:
            if str(periodo.data_hora_inicio.month).zfill(2) in meses_selecionados or str(periodo.data_hora_fim.month).zfill(2) in meses_selecionados:
                periodo_ausencia = {
                    'inicio': periodo.data_hora_inicio.date(),
                    'fim': periodo.data_hora_fim.date(),
                    'artigo': periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    'continuacao_licenca': periodo.continuacao_licenca,
                    'dias_uteis_comeca_dia_anterior': periodo.dias_uteis_comeca_dia_anterior,
                    'dias_uteis_comeca_proprio_dia': periodo.dias_uteis_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)
            # Adicione as datas ausentes à lista de datas da pessoa
            for dia in dias:
                if (
                        periodo.data_hora_inicio.date() == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif (
                        periodo.data_hora_inicio.date() < dia < periodo.data_hora_fim.date()

                ):
                    dados[pessoa].append(dia)

        # Inicializar contrato_fim como None
        contrato_fim[pessoa.id] = None

        # Verifica se a pessoa tem uma forma de prestação de serviço válida (RV, RC ou RCE)
        if hasattr(pessoa, 'pessoa_vinculada_identificacao') and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura
            if forma_servico in ["RV", "RC", "RCE"]:
                if hasattr(pessoa, 'pessoa_vinculada_gestao_contratual'):
                    gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    # Calcular o número integral de dias filtrados
    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    if minimo_graduados != '' and minimo_graduados is not None:
        int_minimo_graduados = int(minimo_graduados)
    else:
        int_minimo_graduados = 50

    if minimo_pracas != '' and minimo_pracas is not None:
        int_minimo_pracas = int(minimo_pracas)
    else:
        int_minimo_pracas = 70

    context = {
        'int_minimo_graduados': int_minimo_graduados,
        'int_minimo_pracas': int_minimo_pracas,

        'dados': dados,

        'periodos_ausencia': periodos_ausencia,

        'anos': anos,
        'ano_selecionado': ano_selecionado,
        'meses_selecionados': meses_selecionados,
        'nomes_meses': nomes_meses,
        'dias': dias,
        'feriados': feriados,
        'bissexto': bissexto,
        'total_dias_meses': total_dias_meses,
        'tit_colspan': tit_colspan,

        'oficiais_ou': oficiais_ou,
        'oficiais_e': oficiais_e,
        'sargentos_ou': sargentos_ou,
        'sargentos_e': sargentos_e,
        'pracas_ou': pracas_ou,
        'pracas_e': pracas_e,
        'civis_ou': civis_ou,
        'civis_e': civis_e,

        'ferias_fnd': ferias_fnd,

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
        'tia': tia,

        'ccs': ccs,
        'compge': compge,
        'ccs_btm': ccs_btm,
        'ctm': ctm,
        'ctmap': ctmap,
        'organico_sim': organico_sim,
        'organico_nao': organico_nao,

        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,
    }

    context.update({
        'contrato_fim': contrato_fim,
    })

    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/consultar/planeamento_anual_ferias_consultar.html', context)
