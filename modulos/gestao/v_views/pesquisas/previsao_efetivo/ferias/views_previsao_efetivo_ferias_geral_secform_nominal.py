from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.decorators import *
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q, F, Count
from datetime import timedelta
from modulos.qop.models import *
from datetime import date, datetime
import calendar


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def pesquisas_previsao_ferias_geral_secform_nominal(request):
    
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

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

    get_org_sim = request.GET.get('get_org_sim')
    get_org_nao = request.GET.get('get_org_nao')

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

    if tcor == 'TCor' or maj == 'Maj' or cap == 'Cap' or ten == 'Ten' or alf == 'Alf' or aspof == 'AspOf':
        oficiais_ou = 1
    else:
        oficiais_ou = 0

    if tcor == 'TCor' and maj == 'Maj' and cap == 'Cap' and ten == 'Ten' and alf == 'Alf' and aspof == 'AspOf':
        oficiais_e = 1
    else:
        oficiais_e = 0


    if sch == 'SCh' or saj == 'SAj' or prsarg == '1Sarg' or sesarg == '2Sarg' or furr == 'Furr' or sefurr == '2Fur':
        sargentos_ou = 1
    else:
        sargentos_ou = 0

    if sch == 'SCh' and saj == 'SAj' and prsarg == '1Sarg' and sesarg == '2Sarg' and furr == 'Furr' and sefurr == '2Furr':
        sargentos_e = 1
    else:
        sargentos_e = 0


    if cbadj == 'CbAdj' or prcb == '1Cb' or secb == '2Cb' or sold == 'Sold':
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


    agora = timezone.now()
    ano = agora.replace(tzinfo=None).year

    get_janeiro = request.GET.get('get_janeiro')
    get_fevereiro = request.GET.get('get_fevereiro')
    get_marco = request.GET.get('get_marco')
    get_abril = request.GET.get('get_abril')
    get_maio = request.GET.get('get_maio')
    get_junho = request.GET.get('get_junho')
    get_julho = request.GET.get('get_julho')
    get_agosto = request.GET.get('get_agosto')
    get_setembro = request.GET.get('get_setembro')
    get_outubro = request.GET.get('get_outubro')
    get_novembro = request.GET.get('get_novembro')
    get_dezembro = request.GET.get('get_dezembro')

    if (get_janeiro != '' and get_janeiro is not None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "Jan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 1, 1, 10, 30)
            dia_2 = datetime(ano, 1, 2, 10, 30)
            dia_3 = datetime(ano, 1, 3, 10, 30)
            dia_4 = datetime(ano, 1, 4, 10, 30)
            dia_5 = datetime(ano, 1, 5, 10, 30)
            dia_6 = datetime(ano, 1, 6, 10, 30)
            dia_7 = datetime(ano, 1, 7, 10, 30)
            dia_8 = datetime(ano, 1, 8, 10, 30)
            dia_9 = datetime(ano, 1, 9, 10, 30)
            dia_10 = datetime(ano, 1, 10, 10, 30)
            dia_11 = datetime(ano, 1, 11, 10, 30)
            dia_12 = datetime(ano, 1, 12, 10, 30)
            dia_13 = datetime(ano, 1, 13, 10, 30)
            dia_14 = datetime(ano, 1, 14, 10, 30)
            dia_15 = datetime(ano, 1, 15, 10, 30)
            dia_16 = datetime(ano, 1, 16, 10, 30)
            dia_17 = datetime(ano, 1, 17, 10, 30)
            dia_18 = datetime(ano, 1, 18, 10, 30)
            dia_19 = datetime(ano, 1, 19, 10, 30)
            dia_20 = datetime(ano, 1, 20, 10, 30)
            dia_21 = datetime(ano, 1, 21, 10, 30)
            dia_22 = datetime(ano, 1, 22, 10, 30)
            dia_23 = datetime(ano, 1, 23, 10, 30)
            dia_24 = datetime(ano, 1, 24, 10, 30)
            dia_25 = datetime(ano, 1, 25, 10, 30)
            dia_26 = datetime(ano, 1, 26, 10, 30)
            dia_27 = datetime(ano, 1, 27, 10, 30)
            dia_28 = datetime(ano, 1, 28, 10, 30)
            dia_29 = datetime(ano, 1, 29, 10, 30)
            dia_30 = datetime(ano, 1, 30, 10, 30)
            dia_31 = datetime(ano, 1, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro != '' and get_fevereiro is not None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "Fev"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            fevereiro = "Fev"
            if calendar.isleap(ano):
                bissexto = "Bi"
                dia_1 = datetime(ano, 2, 1, 10, 30)
                dia_2 = datetime(ano, 2, 2, 10, 30)
                dia_3 = datetime(ano, 2, 3, 10, 30)
                dia_4 = datetime(ano, 2, 4, 10, 30)
                dia_5 = datetime(ano, 2, 5, 10, 30)
                dia_6 = datetime(ano, 2, 6, 10, 30)
                dia_7 = datetime(ano, 2, 7, 10, 30)
                dia_8 = datetime(ano, 2, 8, 10, 30)
                dia_9 = datetime(ano, 2, 9, 10, 30)
                dia_10 = datetime(ano, 2, 10, 10, 30)
                dia_11 = datetime(ano, 2, 11, 10, 30)
                dia_12 = datetime(ano, 2, 12, 10, 30)
                dia_13 = datetime(ano, 2, 13, 10, 30)
                dia_14 = datetime(ano, 2, 14, 10, 30)
                dia_15 = datetime(ano, 2, 15, 10, 30)
                dia_16 = datetime(ano, 2, 16, 10, 30)
                dia_17 = datetime(ano, 2, 17, 10, 30)
                dia_18 = datetime(ano, 2, 18, 10, 30)
                dia_19 = datetime(ano, 2, 19, 10, 30)
                dia_20 = datetime(ano, 2, 20, 10, 30)
                dia_21 = datetime(ano, 2, 21, 10, 30)
                dia_22 = datetime(ano, 2, 22, 10, 30)
                dia_23 = datetime(ano, 2, 23, 10, 30)
                dia_24 = datetime(ano, 2, 24, 10, 30)
                dia_25 = datetime(ano, 2, 25, 10, 30)
                dia_26 = datetime(ano, 2, 26, 10, 30)
                dia_27 = datetime(ano, 2, 27, 10, 30)
                dia_28 = datetime(ano, 2, 28, 10, 30)
                dia_29 = datetime(ano, 2, 29, 10, 30)
                dia_30 = datetime(ano, 2, 29, 10, 30)
                dia_31 = datetime(ano, 2, 29, 10, 30)
            else:
                bissexto = "NBi"
                dia_1 = datetime(ano, 2, 1, 10, 30)
                dia_2 = datetime(ano, 2, 2, 10, 30)
                dia_3 = datetime(ano, 2, 3, 10, 30)
                dia_4 = datetime(ano, 2, 4, 10, 30)
                dia_5 = datetime(ano, 2, 5, 10, 30)
                dia_6 = datetime(ano, 2, 6, 10, 30)
                dia_7 = datetime(ano, 2, 7, 10, 30)
                dia_8 = datetime(ano, 2, 8, 10, 30)
                dia_9 = datetime(ano, 2, 9, 10, 30)
                dia_10 = datetime(ano, 2, 10, 10, 30)
                dia_11 = datetime(ano, 2, 11, 10, 30)
                dia_12 = datetime(ano, 2, 12, 10, 30)
                dia_13 = datetime(ano, 2, 13, 10, 30)
                dia_14 = datetime(ano, 2, 14, 10, 30)
                dia_15 = datetime(ano, 2, 15, 10, 30)
                dia_16 = datetime(ano, 2, 16, 10, 30)
                dia_17 = datetime(ano, 2, 17, 10, 30)
                dia_18 = datetime(ano, 2, 18, 10, 30)
                dia_19 = datetime(ano, 2, 19, 10, 30)
                dia_20 = datetime(ano, 2, 20, 10, 30)
                dia_21 = datetime(ano, 2, 21, 10, 30)
                dia_22 = datetime(ano, 2, 22, 10, 30)
                dia_23 = datetime(ano, 2, 23, 10, 30)
                dia_24 = datetime(ano, 2, 24, 10, 30)
                dia_25 = datetime(ano, 2, 25, 10, 30)
                dia_26 = datetime(ano, 2, 26, 10, 30)
                dia_27 = datetime(ano, 2, 27, 10, 30)
                dia_28 = datetime(ano, 2, 28, 10, 30)
                dia_29 = datetime(ano, 2, 28, 10, 30)
                dia_30 = datetime(ano, 2, 28, 10, 30)
                dia_31 = datetime(ano, 2, 28, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco != '' and get_marco is not None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "Mar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 3, 1, 10, 30)
            dia_2 = datetime(ano, 3, 2, 10, 30)
            dia_3 = datetime(ano, 3, 3, 10, 30)
            dia_4 = datetime(ano, 3, 4, 10, 30)
            dia_5 = datetime(ano, 3, 5, 10, 30)
            dia_6 = datetime(ano, 3, 6, 10, 30)
            dia_7 = datetime(ano, 3, 7, 10, 30)
            dia_8 = datetime(ano, 3, 8, 10, 30)
            dia_9 = datetime(ano, 3, 9, 10, 30)
            dia_10 = datetime(ano, 3, 10, 10, 30)
            dia_11 = datetime(ano, 3, 11, 10, 30)
            dia_12 = datetime(ano, 3, 12, 10, 30)
            dia_13 = datetime(ano, 3, 13, 10, 30)
            dia_14 = datetime(ano, 3, 14, 10, 30)
            dia_15 = datetime(ano, 3, 15, 10, 30)
            dia_16 = datetime(ano, 3, 16, 10, 30)
            dia_17 = datetime(ano, 3, 17, 10, 30)
            dia_18 = datetime(ano, 3, 18, 10, 30)
            dia_19 = datetime(ano, 3, 19, 10, 30)
            dia_20 = datetime(ano, 3, 20, 10, 30)
            dia_21 = datetime(ano, 3, 21, 10, 30)
            dia_22 = datetime(ano, 3, 22, 10, 30)
            dia_23 = datetime(ano, 3, 23, 10, 30)
            dia_24 = datetime(ano, 3, 24, 10, 30)
            dia_25 = datetime(ano, 3, 25, 10, 30)
            dia_26 = datetime(ano, 3, 26, 10, 30)
            dia_27 = datetime(ano, 3, 27, 10, 30)
            dia_28 = datetime(ano, 3, 28, 10, 30)
            dia_29 = datetime(ano, 3, 29, 10, 30)
            dia_30 = datetime(ano, 3, 30, 10, 30)
            dia_31 = datetime(ano, 3, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril != '' and get_abril is not None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "Abr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 4, 1, 10, 30)
            dia_2 = datetime(ano, 4, 2, 10, 30)
            dia_3 = datetime(ano, 4, 3, 10, 30)
            dia_4 = datetime(ano, 4, 4, 10, 30)
            dia_5 = datetime(ano, 4, 5, 10, 30)
            dia_6 = datetime(ano, 4, 6, 10, 30)
            dia_7 = datetime(ano, 4, 7, 10, 30)
            dia_8 = datetime(ano, 4, 8, 10, 30)
            dia_9 = datetime(ano, 4, 9, 10, 30)
            dia_10 = datetime(ano, 4, 10, 10, 30)
            dia_11 = datetime(ano, 4, 11, 10, 30)
            dia_12 = datetime(ano, 4, 12, 10, 30)
            dia_13 = datetime(ano, 4, 13, 10, 30)
            dia_14 = datetime(ano, 4, 14, 10, 30)
            dia_15 = datetime(ano, 4, 15, 10, 30)
            dia_16 = datetime(ano, 4, 16, 10, 30)
            dia_17 = datetime(ano, 4, 17, 10, 30)
            dia_18 = datetime(ano, 4, 18, 10, 30)
            dia_19 = datetime(ano, 4, 19, 10, 30)
            dia_20 = datetime(ano, 4, 20, 10, 30)
            dia_21 = datetime(ano, 4, 21, 10, 30)
            dia_22 = datetime(ano, 4, 22, 10, 30)
            dia_23 = datetime(ano, 4, 23, 10, 30)
            dia_24 = datetime(ano, 4, 24, 10, 30)
            dia_25 = datetime(ano, 4, 25, 10, 30)
            dia_26 = datetime(ano, 4, 26, 10, 30)
            dia_27 = datetime(ano, 4, 27, 10, 30)
            dia_28 = datetime(ano, 4, 28, 10, 30)
            dia_29 = datetime(ano, 4, 29, 10, 30)
            dia_30 = datetime(ano, 4, 30, 10, 30)
            dia_31 = datetime(ano, 4, 30, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio != '' and get_maio is not None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "Mai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 5, 1, 10, 30)
            dia_2 = datetime(ano, 5, 2, 10, 30)
            dia_3 = datetime(ano, 5, 3, 10, 30)
            dia_4 = datetime(ano, 5, 4, 10, 30)
            dia_5 = datetime(ano, 5, 5, 10, 30)
            dia_6 = datetime(ano, 5, 6, 10, 30)
            dia_7 = datetime(ano, 5, 7, 10, 30)
            dia_8 = datetime(ano, 5, 8, 10, 30)
            dia_9 = datetime(ano, 5, 9, 10, 30)
            dia_10 = datetime(ano, 5, 10, 10, 30)
            dia_11 = datetime(ano, 5, 11, 10, 30)
            dia_12 = datetime(ano, 5, 12, 10, 30)
            dia_13 = datetime(ano, 5, 13, 10, 30)
            dia_14 = datetime(ano, 5, 14, 10, 30)
            dia_15 = datetime(ano, 5, 15, 10, 30)
            dia_16 = datetime(ano, 5, 16, 10, 30)
            dia_17 = datetime(ano, 5, 17, 10, 30)
            dia_18 = datetime(ano, 5, 18, 10, 30)
            dia_19 = datetime(ano, 5, 19, 10, 30)
            dia_20 = datetime(ano, 5, 20, 10, 30)
            dia_21 = datetime(ano, 5, 21, 10, 30)
            dia_22 = datetime(ano, 5, 22, 10, 30)
            dia_23 = datetime(ano, 5, 23, 10, 30)
            dia_24 = datetime(ano, 5, 24, 10, 30)
            dia_25 = datetime(ano, 5, 25, 10, 30)
            dia_26 = datetime(ano, 5, 26, 10, 30)
            dia_27 = datetime(ano, 5, 27, 10, 30)
            dia_28 = datetime(ano, 5, 28, 10, 30)
            dia_29 = datetime(ano, 5, 29, 10, 30)
            dia_30 = datetime(ano, 5, 30, 10, 30)
            dia_31 = datetime(ano, 5, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho != '' and get_junho is not None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "Jun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 6, 1, 10, 30)
            dia_2 = datetime(ano, 6, 2, 10, 30)
            dia_3 = datetime(ano, 6, 3, 10, 30)
            dia_4 = datetime(ano, 6, 4, 10, 30)
            dia_5 = datetime(ano, 6, 5, 10, 30)
            dia_6 = datetime(ano, 6, 6, 10, 30)
            dia_7 = datetime(ano, 6, 7, 10, 30)
            dia_8 = datetime(ano, 6, 8, 10, 30)
            dia_9 = datetime(ano, 6, 9, 10, 30)
            dia_10 = datetime(ano, 6, 10, 10, 30)
            dia_11 = datetime(ano, 6, 11, 10, 30)
            dia_12 = datetime(ano, 6, 12, 10, 30)
            dia_13 = datetime(ano, 6, 13, 10, 30)
            dia_14 = datetime(ano, 6, 14, 10, 30)
            dia_15 = datetime(ano, 6, 15, 10, 30)
            dia_16 = datetime(ano, 6, 16, 10, 30)
            dia_17 = datetime(ano, 6, 17, 10, 30)
            dia_18 = datetime(ano, 6, 18, 10, 30)
            dia_19 = datetime(ano, 6, 19, 10, 30)
            dia_20 = datetime(ano, 6, 20, 10, 30)
            dia_21 = datetime(ano, 6, 21, 10, 30)
            dia_22 = datetime(ano, 6, 22, 10, 30)
            dia_23 = datetime(ano, 6, 23, 10, 30)
            dia_24 = datetime(ano, 6, 24, 10, 30)
            dia_25 = datetime(ano, 6, 25, 10, 30)
            dia_26 = datetime(ano, 6, 26, 10, 30)
            dia_27 = datetime(ano, 6, 27, 10, 30)
            dia_28 = datetime(ano, 6, 28, 10, 30)
            dia_29 = datetime(ano, 6, 29, 10, 30)
            dia_30 = datetime(ano, 6, 30, 10, 30)
            dia_31 = datetime(ano, 6, 30, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho != '' and get_julho is not None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "Jul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 7, 1, 10, 30)
            dia_2 = datetime(ano, 7, 2, 10, 30)
            dia_3 = datetime(ano, 7, 3, 10, 30)
            dia_4 = datetime(ano, 7, 4, 10, 30)
            dia_5 = datetime(ano, 7, 5, 10, 30)
            dia_6 = datetime(ano, 7, 6, 10, 30)
            dia_7 = datetime(ano, 7, 7, 10, 30)
            dia_8 = datetime(ano, 7, 8, 10, 30)
            dia_9 = datetime(ano, 7, 9, 10, 30)
            dia_10 = datetime(ano, 7, 10, 10, 30)
            dia_11 = datetime(ano, 7, 11, 10, 30)
            dia_12 = datetime(ano, 7, 12, 10, 30)
            dia_13 = datetime(ano, 7, 13, 10, 30)
            dia_14 = datetime(ano, 7, 14, 10, 30)
            dia_15 = datetime(ano, 7, 15, 10, 30)
            dia_16 = datetime(ano, 7, 16, 10, 30)
            dia_17 = datetime(ano, 7, 17, 10, 30)
            dia_18 = datetime(ano, 7, 18, 10, 30)
            dia_19 = datetime(ano, 7, 19, 10, 30)
            dia_20 = datetime(ano, 7, 20, 10, 30)
            dia_21 = datetime(ano, 7, 21, 10, 30)
            dia_22 = datetime(ano, 7, 22, 10, 30)
            dia_23 = datetime(ano, 7, 23, 10, 30)
            dia_24 = datetime(ano, 7, 24, 10, 30)
            dia_25 = datetime(ano, 7, 25, 10, 30)
            dia_26 = datetime(ano, 7, 26, 10, 30)
            dia_27 = datetime(ano, 7, 27, 10, 30)
            dia_28 = datetime(ano, 7, 28, 10, 30)
            dia_29 = datetime(ano, 7, 29, 10, 30)
            dia_30 = datetime(ano, 7, 30, 10, 30)
            dia_31 = datetime(ano, 7, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto != '' and get_agosto is not None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "Ago"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 8, 1, 10, 30)
            dia_2 = datetime(ano, 8, 2, 10, 30)
            dia_3 = datetime(ano, 8, 3, 10, 30)
            dia_4 = datetime(ano, 8, 4, 10, 30)
            dia_5 = datetime(ano, 8, 5, 10, 30)
            dia_6 = datetime(ano, 8, 6, 10, 30)
            dia_7 = datetime(ano, 8, 7, 10, 30)
            dia_8 = datetime(ano, 8, 8, 10, 30)
            dia_9 = datetime(ano, 8, 9, 10, 30)
            dia_10 = datetime(ano, 8, 10, 10, 30)
            dia_11 = datetime(ano, 8, 11, 10, 30)
            dia_12 = datetime(ano, 8, 12, 10, 30)
            dia_13 = datetime(ano, 8, 13, 10, 30)
            dia_14 = datetime(ano, 8, 14, 10, 30)
            dia_15 = datetime(ano, 8, 15, 10, 30)
            dia_16 = datetime(ano, 8, 16, 10, 30)
            dia_17 = datetime(ano, 8, 17, 10, 30)
            dia_18 = datetime(ano, 8, 18, 10, 30)
            dia_19 = datetime(ano, 8, 19, 10, 30)
            dia_20 = datetime(ano, 8, 20, 10, 30)
            dia_21 = datetime(ano, 8, 21, 10, 30)
            dia_22 = datetime(ano, 8, 22, 10, 30)
            dia_23 = datetime(ano, 8, 23, 10, 30)
            dia_24 = datetime(ano, 8, 24, 10, 30)
            dia_25 = datetime(ano, 8, 25, 10, 30)
            dia_26 = datetime(ano, 8, 26, 10, 30)
            dia_27 = datetime(ano, 8, 27, 10, 30)
            dia_28 = datetime(ano, 8, 28, 10, 30)
            dia_29 = datetime(ano, 8, 29, 10, 30)
            dia_30 = datetime(ano, 8, 30, 10, 30)
            dia_31 = datetime(ano, 8, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro != '' and get_setembro is not None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "Set"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 9, 1, 10, 30)
            dia_2 = datetime(ano, 9, 2, 10, 30)
            dia_3 = datetime(ano, 9, 3, 10, 30)
            dia_4 = datetime(ano, 9, 4, 10, 30)
            dia_5 = datetime(ano, 9, 5, 10, 30)
            dia_6 = datetime(ano, 9, 6, 10, 30)
            dia_7 = datetime(ano, 9, 7, 10, 30)
            dia_8 = datetime(ano, 9, 8, 10, 30)
            dia_9 = datetime(ano, 9, 9, 10, 30)
            dia_10 = datetime(ano, 9, 10, 10, 30)
            dia_11 = datetime(ano, 9, 11, 10, 30)
            dia_12 = datetime(ano, 9, 12, 10, 30)
            dia_13 = datetime(ano, 9, 13, 10, 30)
            dia_14 = datetime(ano, 9, 14, 10, 30)
            dia_15 = datetime(ano, 9, 15, 10, 30)
            dia_16 = datetime(ano, 9, 16, 10, 30)
            dia_17 = datetime(ano, 9, 17, 10, 30)
            dia_18 = datetime(ano, 9, 18, 10, 30)
            dia_19 = datetime(ano, 9, 19, 10, 30)
            dia_20 = datetime(ano, 9, 20, 10, 30)
            dia_21 = datetime(ano, 9, 21, 10, 30)
            dia_22 = datetime(ano, 9, 22, 10, 30)
            dia_23 = datetime(ano, 9, 23, 10, 30)
            dia_24 = datetime(ano, 9, 24, 10, 30)
            dia_25 = datetime(ano, 9, 25, 10, 30)
            dia_26 = datetime(ano, 9, 26, 10, 30)
            dia_27 = datetime(ano, 9, 27, 10, 30)
            dia_28 = datetime(ano, 9, 28, 10, 30)
            dia_29 = datetime(ano, 9, 29, 10, 30)
            dia_30 = datetime(ano, 9, 30, 10, 30)
            dia_31 = datetime(ano, 9, 30, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro != '' and get_outubro is not None) or (get_novembro == '' and get_novembro is None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "Out"
            novembro = "NNov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 10, 1, 10, 30)
            dia_2 = datetime(ano, 10, 2, 10, 30)
            dia_3 = datetime(ano, 10, 3, 10, 30)
            dia_4 = datetime(ano, 10, 4, 10, 30)
            dia_5 = datetime(ano, 10, 5, 10, 30)
            dia_6 = datetime(ano, 10, 6, 10, 30)
            dia_7 = datetime(ano, 10, 7, 10, 30)
            dia_8 = datetime(ano, 10, 8, 10, 30)
            dia_9 = datetime(ano, 10, 9, 10, 30)
            dia_10 = datetime(ano, 10, 10, 10, 30)
            dia_11 = datetime(ano, 10, 11, 10, 30)
            dia_12 = datetime(ano, 10, 12, 10, 30)
            dia_13 = datetime(ano, 10, 13, 10, 30)
            dia_14 = datetime(ano, 10, 14, 10, 30)
            dia_15 = datetime(ano, 10, 15, 10, 30)
            dia_16 = datetime(ano, 10, 16, 10, 30)
            dia_17 = datetime(ano, 10, 17, 10, 30)
            dia_18 = datetime(ano, 10, 18, 10, 30)
            dia_19 = datetime(ano, 10, 19, 10, 30)
            dia_20 = datetime(ano, 10, 20, 10, 30)
            dia_21 = datetime(ano, 10, 21, 10, 30)
            dia_22 = datetime(ano, 10, 22, 10, 30)
            dia_23 = datetime(ano, 10, 23, 10, 30)
            dia_24 = datetime(ano, 10, 24, 10, 30)
            dia_25 = datetime(ano, 10, 25, 10, 30)
            dia_26 = datetime(ano, 10, 26, 10, 30)
            dia_27 = datetime(ano, 10, 27, 10, 30)
            dia_28 = datetime(ano, 10, 28, 10, 30)
            dia_29 = datetime(ano, 10, 29, 10, 30)
            dia_30 = datetime(ano, 10, 30, 10, 30)
            dia_31 = datetime(ano, 10, 31, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro != '' and get_novembro is not None) or (get_dezembro == '' and get_dezembro is None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "Nov"
            dezembro = "NDec"
            dia_1 = datetime(ano, 11, 1, 10, 30)
            dia_2 = datetime(ano, 11, 2, 10, 30)
            dia_3 = datetime(ano, 11, 3, 10, 30)
            dia_4 = datetime(ano, 11, 4, 10, 30)
            dia_5 = datetime(ano, 11, 5, 10, 30)
            dia_6 = datetime(ano, 11, 6, 10, 30)
            dia_7 = datetime(ano, 11, 7, 10, 30)
            dia_8 = datetime(ano, 11, 8, 10, 30)
            dia_9 = datetime(ano, 11, 9, 10, 30)
            dia_10 = datetime(ano, 11, 10, 10, 30)
            dia_11 = datetime(ano, 11, 11, 10, 30)
            dia_12 = datetime(ano, 11, 12, 10, 30)
            dia_13 = datetime(ano, 11, 13, 10, 30)
            dia_14 = datetime(ano, 11, 14, 10, 30)
            dia_15 = datetime(ano, 11, 15, 10, 30)
            dia_16 = datetime(ano, 11, 16, 10, 30)
            dia_17 = datetime(ano, 11, 17, 10, 30)
            dia_18 = datetime(ano, 11, 18, 10, 30)
            dia_19 = datetime(ano, 11, 19, 10, 30)
            dia_20 = datetime(ano, 11, 20, 10, 30)
            dia_21 = datetime(ano, 11, 21, 10, 30)
            dia_22 = datetime(ano, 11, 22, 10, 30)
            dia_23 = datetime(ano, 11, 23, 10, 30)
            dia_24 = datetime(ano, 11, 24, 10, 30)
            dia_25 = datetime(ano, 11, 25, 10, 30)
            dia_26 = datetime(ano, 11, 26, 10, 30)
            dia_27 = datetime(ano, 11, 27, 10, 30)
            dia_28 = datetime(ano, 11, 28, 10, 30)
            dia_29 = datetime(ano, 11, 29, 10, 30)
            dia_30 = datetime(ano, 11, 30, 10, 30)
            dia_31 = datetime(ano, 11, 30, 10, 30)

    elif (get_janeiro == '' and get_janeiro is None) or (get_fevereiro == '' and get_fevereiro is None) or (get_marco == '' and get_marco is None) or (get_abril == '' and get_abril is None) or (get_maio == '' and get_maio is None) or (get_junho == '' and get_junho is None) or (get_julho == '' and get_julho is None) or (get_agosto == '' and get_agosto is None) or (get_setembro == '' and get_setembro is None) or (get_outubro == '' and get_outubro is None) or (get_novembro == '' and get_novembro is None) or (get_dezembro != '' and get_dezembro is not None):
            janeiro = "NJan"
            fevereiro = "NFev"
            bissexto = "NBi"
            marco = "NMar"
            abril = "NAbr"
            maio = "NMai"
            junho = "NJun"
            julho = "NJul"
            agosto = "NAgo"
            setembro = "NSet"
            outubro = "NOut"
            novembro = "NNov"
            dezembro = "Dec"
            dia_1 = datetime(ano, 12, 1, 10, 30)
            dia_2 = datetime(ano, 12, 2, 10, 30)
            dia_3 = datetime(ano, 12, 3, 10, 30)
            dia_4 = datetime(ano, 12, 4, 10, 30)
            dia_5 = datetime(ano, 12, 5, 10, 30)
            dia_6 = datetime(ano, 12, 6, 10, 30)
            dia_7 = datetime(ano, 12, 7, 10, 30)
            dia_8 = datetime(ano, 12, 8, 10, 30)
            dia_9 = datetime(ano, 12, 9, 10, 30)
            dia_10 = datetime(ano, 12, 10, 10, 30)
            dia_11 = datetime(ano, 12, 11, 10, 30)
            dia_12 = datetime(ano, 12, 12, 10, 30)
            dia_13 = datetime(ano, 12, 13, 10, 30)
            dia_14 = datetime(ano, 12, 14, 10, 30)
            dia_15 = datetime(ano, 12, 15, 10, 30)
            dia_16 = datetime(ano, 12, 16, 10, 30)
            dia_17 = datetime(ano, 12, 17, 10, 30)
            dia_18 = datetime(ano, 12, 18, 10, 30)
            dia_19 = datetime(ano, 12, 19, 10, 30)
            dia_20 = datetime(ano, 12, 20, 10, 30)
            dia_21 = datetime(ano, 12, 21, 10, 30)
            dia_22 = datetime(ano, 12, 22, 10, 30)
            dia_23 = datetime(ano, 12, 23, 10, 30)
            dia_24 = datetime(ano, 12, 24, 10, 30)
            dia_25 = datetime(ano, 12, 25, 10, 30)
            dia_26 = datetime(ano, 12, 26, 10, 30)
            dia_27 = datetime(ano, 12, 27, 10, 30)
            dia_28 = datetime(ano, 12, 28, 10, 30)
            dia_29 = datetime(ano, 12, 29, 10, 30)
            dia_30 = datetime(ano, 12, 30, 10, 30)
            dia_31 = datetime(ano, 12, 31, 10, 30)

    else:
        janeiro = "NJan"
        fevereiro = "NFev"
        bissexto = "NBi"
        marco = "NMar"
        abril = "NAbr"
        maio = "NMai"
        junho = "NJun"
        julho = "NJul"
        agosto = "NAgo"
        setembro = "NSet"
        outubro = "NOut"
        novembro = "NNov"
        dezembro = "NDec"
        dia_1 = datetime(ano, 1, 1, 10, 30)
        dia_2 = datetime(ano, 1, 2, 10, 30)
        dia_3 = datetime(ano, 1, 3, 10, 30)
        dia_4 = datetime(ano, 1, 4, 10, 30)
        dia_5 = datetime(ano, 1, 5, 10, 30)
        dia_6 = datetime(ano, 1, 6, 10, 30)
        dia_7 = datetime(ano, 1, 7, 10, 30)
        dia_8 = datetime(ano, 1, 8, 10, 30)
        dia_9 = datetime(ano, 1, 9, 10, 30)
        dia_10 = datetime(ano, 1, 10, 10, 30)
        dia_11 = datetime(ano, 1, 11, 10, 30)
        dia_12 = datetime(ano, 1, 12, 10, 30)
        dia_13 = datetime(ano, 1, 13, 10, 30)
        dia_14 = datetime(ano, 1, 14, 10, 30)
        dia_15 = datetime(ano, 1, 15, 10, 30)
        dia_16 = datetime(ano, 1, 16, 10, 30)
        dia_17 = datetime(ano, 1, 17, 10, 30)
        dia_18 = datetime(ano, 1, 18, 10, 30)
        dia_19 = datetime(ano, 1, 19, 10, 30)
        dia_20 = datetime(ano, 1, 20, 10, 30)
        dia_21 = datetime(ano, 1, 21, 10, 30)
        dia_22 = datetime(ano, 1, 22, 10, 30)
        dia_23 = datetime(ano, 1, 23, 10, 30)
        dia_24 = datetime(ano, 1, 24, 10, 30)
        dia_25 = datetime(ano, 1, 25, 10, 30)
        dia_26 = datetime(ano, 1, 26, 10, 30)
        dia_27 = datetime(ano, 1, 27, 10, 30)
        dia_28 = datetime(ano, 1, 28, 10, 30)
        dia_29 = datetime(ano, 1, 29, 10, 30)
        dia_30 = datetime(ano, 1, 30, 10, 30)
        dia_31 = datetime(ano, 1, 31, 10, 30)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_dia_1 = dia_1.isoweekday() in (6, 7) or dia_1.date() in feriados
    ar_dia_2 = dia_2.isoweekday() in (6, 7) or dia_2.date() in feriados
    ar_dia_3 = dia_3.isoweekday() in (6, 7) or dia_3.date() in feriados
    ar_dia_4 = dia_4.isoweekday() in (6, 7) or dia_4.date() in feriados
    ar_dia_5 = dia_5.isoweekday() in (6, 7) or dia_5.date() in feriados
    ar_dia_6 = dia_6.isoweekday() in (6, 7) or dia_6.date() in feriados
    ar_dia_7 = dia_7.isoweekday() in (6, 7) or dia_7.date() in feriados
    ar_dia_8 = dia_8.isoweekday() in (6, 7) or dia_8.date() in feriados
    ar_dia_9 = dia_9.isoweekday() in (6, 7) or dia_9.date() in feriados
    ar_dia_10 = dia_10.isoweekday() in (6, 7) or dia_10.date() in feriados
    ar_dia_11 = dia_11.isoweekday() in (6, 7) or dia_11.date() in feriados
    ar_dia_12 = dia_12.isoweekday() in (6, 7) or dia_12.date() in feriados
    ar_dia_13 = dia_13.isoweekday() in (6, 7) or dia_13.date() in feriados
    ar_dia_14 = dia_14.isoweekday() in (6, 7) or dia_14.date() in feriados
    ar_dia_15 = dia_15.isoweekday() in (6, 7) or dia_15.date() in feriados
    ar_dia_16 = dia_16.isoweekday() in (6, 7) or dia_16.date() in feriados
    ar_dia_17 = dia_17.isoweekday() in (6, 7) or dia_17.date() in feriados
    ar_dia_18 = dia_18.isoweekday() in (6, 7) or dia_18.date() in feriados
    ar_dia_19 = dia_19.isoweekday() in (6, 7) or dia_19.date() in feriados
    ar_dia_20 = dia_20.isoweekday() in (6, 7) or dia_20.date() in feriados
    ar_dia_21 = dia_21.isoweekday() in (6, 7) or dia_21.date() in feriados
    ar_dia_22 = dia_22.isoweekday() in (6, 7) or dia_22.date() in feriados
    ar_dia_23 = dia_23.isoweekday() in (6, 7) or dia_23.date() in feriados
    ar_dia_24 = dia_24.isoweekday() in (6, 7) or dia_24.date() in feriados
    ar_dia_25 = dia_25.isoweekday() in (6, 7) or dia_25.date() in feriados
    ar_dia_26 = dia_26.isoweekday() in (6, 7) or dia_26.date() in feriados
    ar_dia_27 = dia_27.isoweekday() in (6, 7) or dia_27.date() in feriados
    ar_dia_28 = dia_28.isoweekday() in (6, 7) or dia_28.date() in feriados
    ar_dia_29 = dia_29.isoweekday() in (6, 7) or dia_29.date() in feriados
    ar_dia_30 = dia_30.isoweekday() in (6, 7) or dia_30.date() in feriados
    ar_dia_31 = dia_31.isoweekday() in (6, 7) or dia_31.date() in feriados

    if janeiro == "Jan" or fevereiro == "Fev" or marco == "Mar" or abril == "Abr" or maio == "Mai" or junho == "Jun" or julho == "Jul" or agosto == "Ago" or setembro == "Set" or outubro == "Out" or novembro == "Nov" or dezembro == "Dec":
        if cor == "Cor" or tcor == "TCor" or maj == "Maj" or cap == "Cap" or ten == "Ten" or alf == "Alf" or aspof == "AspOf":
            ef_of_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1)))
            ef_of_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2)))
            ef_of_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3)))
            ef_of_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4)))
            ef_of_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5)))
            ef_of_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6)))
            ef_of_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7)))
            ef_of_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8)))
            ef_of_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9)))
            ef_of_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10)))
            ef_of_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11)))
            ef_of_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12)))
            ef_of_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13)))
            ef_of_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14)))
            ef_of_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15)))
            ef_of_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16)))
            ef_of_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17)))
            ef_of_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18)))
            ef_of_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19)))
            ef_of_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20)))
            ef_of_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21)))
            ef_of_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22)))
            ef_of_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23)))
            ef_of_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24)))
            ef_of_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25)))
            ef_of_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26)))
            ef_of_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27)))
            ef_of_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28)))
            ef_of_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29)))
            ef_of_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30)))
            ef_of_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31)))
            au_of_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_of_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=tcor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=maj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cap) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=ten) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=alf) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=aspof)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        else:
            ef_of_1 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_2 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_3 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_4 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_5 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_6 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_7 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_8 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_9 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_10 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_11 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_12 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_13 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_14 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_15 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_16 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_17 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_18 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_19 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_20 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_21 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_22 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_23 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_24 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_25 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_26 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_27 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_28 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_29 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_30 = PessoaVinculada.objects.filter(Q(user=0))
            ef_of_31 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_1 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_2 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_3 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_4 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_5 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_6 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_7 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_8 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_9 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_10 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_11 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_12 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_13 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_14 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_15 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_16 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_17 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_18 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_19 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_20 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_21 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_22 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_23 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_24 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_25 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_26 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_27 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_28 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_29 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_30 = PessoaVinculada.objects.filter(Q(user=0))
            au_of_31 = PessoaVinculada.objects.filter(Q(user=0))
        if smor == "SMor" or sch == "SCh" or saj == "SAj" or prsarg == "1Sarg" or sesarg == "2Sarg" or furr == "Furr" or sefurr == "2Furr":
            ef_sarg_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1)))
            ef_sarg_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2)))
            ef_sarg_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3)))
            ef_sarg_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4)))
            ef_sarg_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5)))
            ef_sarg_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6)))
            ef_sarg_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7)))
            ef_sarg_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8)))
            ef_sarg_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9)))
            ef_sarg_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10)))
            ef_sarg_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11)))
            ef_sarg_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12)))
            ef_sarg_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & ((Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao))) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13)))
            ef_sarg_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14)))
            ef_sarg_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15)))
            ef_sarg_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16)))
            ef_sarg_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17)))
            ef_sarg_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18)))
            ef_sarg_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19)))
            ef_sarg_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20)))
            ef_sarg_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21)))
            ef_sarg_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22)))
            ef_sarg_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23)))
            ef_sarg_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24)))
            ef_sarg_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25)))
            ef_sarg_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26)))
            ef_sarg_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27)))
            ef_sarg_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28)))
            ef_sarg_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29)))
            ef_sarg_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30)))
            ef_sarg_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31)))
            au_sarg_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_sarg_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=smor) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sch) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=saj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prsarg) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        else:
            ef_sarg_1 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_2 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_3 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_4 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_5 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_6 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_7 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_8 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_9 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_10 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_11 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_12 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_13 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_14 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_15 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_16 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_17 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_18 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_19 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_20 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_21 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_22 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_23 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_24 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_25 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_26 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_27 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_28 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_29 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_30 = PessoaVinculada.objects.filter(Q(user=0))
            ef_sarg_31 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_1 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_2 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_3 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_4 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_5 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_6 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_7 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_8 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_9 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_10 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_11 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_12 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_13 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_14 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_15 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_16 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_17 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_18 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_19 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_20 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_21 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_22 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_23 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_24 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_25 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_26 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_27 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_28 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_29 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_30 = PessoaVinculada.objects.filter(Q(user=0))
            au_sarg_31 = PessoaVinculada.objects.filter(Q(user=0))
        if cbadj == "CbAdj" or prcb == "1Cb" or secb == "2Cb" or sold == "Sold":
            ef_pra_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1)))
            ef_pra_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2)))
            ef_pra_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3)))
            ef_pra_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4)))
            ef_pra_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5)))
            ef_pra_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6)))
            ef_pra_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7)))
            ef_pra_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8)))
            ef_pra_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9)))
            ef_pra_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10)))
            ef_pra_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11)))
            ef_pra_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12)))
            ef_pra_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13)))
            ef_pra_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14)))
            ef_pra_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15)))
            ef_pra_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16)))
            ef_pra_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17)))
            ef_pra_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18)))
            ef_pra_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19)))
            ef_pra_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20)))
            ef_pra_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21)))
            ef_pra_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22)))
            ef_pra_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23)))
            ef_pra_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24)))
            ef_pra_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25)))
            ef_pra_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26)))
            ef_pra_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27)))
            ef_pra_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28)))
            ef_pra_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29)))
            ef_pra_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30)))
            ef_pra_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31)))
            au_pra_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_pra_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        else:
            ef_pra_1 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_2 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_3 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_4 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_5 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_6 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_7 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_8 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_9 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_10 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_11 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_12 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_13 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_14 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_15 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_16 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_17 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_18 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_19 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_20 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_21 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_22 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_23 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_24 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_25 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_26 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_27 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_28 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_29 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_30 = PessoaVinculada.objects.filter(Q(user=0))
            ef_pra_31 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_1 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_2 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_3 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_4 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_5 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_6 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_7 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_8 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_9 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_10 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_11 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_12 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_13 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_14 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_15 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_16 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_17 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_18 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_19 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_20 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_21 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_22 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_23 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_24 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_25 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_26 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_27 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_28 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_29 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_30 = PessoaVinculada.objects.filter(Q(user=0))
            au_pra_31 = PessoaVinculada.objects.filter(Q(user=0))
        if asstec == "AssTec" or assop == "AssOp":
            ef_civ_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1)))
            ef_civ_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2)))
            ef_civ_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3)))
            ef_civ_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4)))
            ef_civ_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5)))
            ef_civ_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6)))
            ef_civ_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7)))
            ef_civ_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8)))
            ef_civ_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9)))
            ef_civ_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10)))
            ef_civ_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11)))
            ef_civ_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12)))
            ef_civ_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13)))
            ef_civ_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14)))
            ef_civ_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15)))
            ef_civ_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16)))
            ef_civ_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17)))
            ef_civ_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18)))
            ef_civ_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19)))
            ef_civ_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20)))
            ef_civ_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21)))
            ef_civ_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22)))
            ef_civ_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23)))
            ef_civ_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24)))
            ef_civ_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25)))
            ef_civ_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26)))
            ef_civ_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27)))
            ef_civ_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28)))
            ef_civ_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29)))
            ef_civ_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30)))
            ef_civ_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
            ).difference(
                PessoaVinculada.objects.filter(
                    Q(user__pessoa_vinculada__conta_administrativa=False) &
                    Q(
                        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                    (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                    (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                     Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND") &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                    Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31)))
            au_civ_1 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_2 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_3 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_4 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_5 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_6 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_7 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_8 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_9 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_10 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_11 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_12 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_13 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_14 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_15 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_16 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_17 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_18 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_19 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_20 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_21 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_22 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_23 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_24 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_25 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_26 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_27 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_28 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_29 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_30 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
            au_civ_31 = PessoaVinculada.objects.filter(
                Q(user__pessoa_vinculada__conta_administrativa=False) &
                Q(
                    user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
                (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
                 Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
                (Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_31) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) &
                Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
                (Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="ACTM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSM") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FAAC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FACC") |
                 Q(user__pessoa_vinculada_situacao_diaria_individual__artigo__codigo_artigo="FTSC") &
                 Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="FND")) &
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        else:
            ef_civ_1 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_2 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_3 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_4 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_5 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_6 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_7 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_8 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_9 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_10 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_11 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_12 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_13 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_14 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_15 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_16 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_17 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_18 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_19 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_20 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_21 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_22 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_23 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_24 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_25 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_26 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_27 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_28 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_29 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_30 = PessoaVinculada.objects.filter(Q(user=0))
            ef_civ_31 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_1 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_2 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_3 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_4 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_5 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_6 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_7 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_8 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_9 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_10 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_11 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_12 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_13 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_14 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_15 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_16 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_17 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_18 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_19 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_20 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_21 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_22 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_23 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_24 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_25 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_26 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_27 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_28 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_29 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_30 = PessoaVinculada.objects.filter(Q(user=0))
            au_civ_31 = PessoaVinculada.objects.filter(Q(user=0))
    else:
        ef_of_1 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_2 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_3 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_4 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_5 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_6 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_7 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_8 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_9 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_10 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_11 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_12 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_13 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_14 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_15 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_16 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_17 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_18 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_19 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_20 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_21 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_22 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_23 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_24 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_25 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_26 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_27 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_28 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_29 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_30 = PessoaVinculada.objects.filter(Q(user=0))
        ef_of_31 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_1 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_2 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_3 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_4 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_5 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_6 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_7 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_8 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_9 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_10 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_11 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_12 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_13 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_14 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_15 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_16 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_17 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_18 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_19 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_20 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_21 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_22 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_23 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_24 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_25 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_26 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_27 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_28 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_29 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_30 = PessoaVinculada.objects.filter(Q(user=0))
        ef_sarg_31 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_1 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_2 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_3 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_4 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_5 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_6 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_7 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_8 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_9 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_10 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_11 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_12 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_13 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_14 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_15 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_16 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_17 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_18 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_19 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_20 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_21 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_22 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_23 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_24 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_25 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_26 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_27 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_28 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_29 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_30 = PessoaVinculada.objects.filter(Q(user=0))
        ef_pra_31 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_1 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_2 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_3 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_4 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_5 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_6 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_7 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_8 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_9 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_10 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_11 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_12 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_13 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_14 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_15 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_16 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_17 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_18 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_19 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_20 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_21 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_22 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_23 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_24 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_25 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_26 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_27 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_28 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_29 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_30 = PessoaVinculada.objects.filter(Q(user=0))
        ef_civ_31 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_1 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_2 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_3 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_4 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_5 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_6 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_7 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_8 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_9 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_10 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_11 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_12 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_13 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_14 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_15 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_16 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_17 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_18 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_19 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_20 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_21 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_22 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_23 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_24 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_25 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_26 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_27 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_28 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_29 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_30 = PessoaVinculada.objects.filter(Q(user=0))
        au_of_31 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_1 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_2 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_3 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_4 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_5 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_6 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_7 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_8 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_9 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_10 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_11 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_12 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_13 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_14 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_15 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_16 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_17 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_18 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_19 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_20 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_21 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_22 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_23 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_24 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_25 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_26 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_27 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_28 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_29 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_30 = PessoaVinculada.objects.filter(Q(user=0))
        au_sarg_31 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_1 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_2 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_3 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_4 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_5 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_6 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_7 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_8 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_9 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_10 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_11 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_12 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_13 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_14 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_15 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_16 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_17 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_18 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_19 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_20 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_21 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_22 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_23 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_24 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_25 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_26 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_27 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_28 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_29 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_30 = PessoaVinculada.objects.filter(Q(user=0))
        au_pra_31 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_1 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_2 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_3 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_4 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_5 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_6 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_7 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_8 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_9 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_10 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_11 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_12 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_13 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_14 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_15 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_16 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_17 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_18 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_19 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_20 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_21 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_22 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_23 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_24 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_25 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_26 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_27 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_28 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_29 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_30 = PessoaVinculada.objects.filter(Q(user=0))
        au_civ_31 = PessoaVinculada.objects.filter(Q(user=0))

    nr_ef_of_1 = ef_of_1.count()
    nr_ef_of_2 = ef_of_2.count()
    nr_ef_of_3 = ef_of_3.count()
    nr_ef_of_4 = ef_of_4.count()
    nr_ef_of_5 = ef_of_5.count()
    nr_ef_of_6 = ef_of_6.count()
    nr_ef_of_7 = ef_of_7.count()
    nr_ef_of_8 = ef_of_8.count()
    nr_ef_of_9 = ef_of_9.count()
    nr_ef_of_10 = ef_of_10.count()
    nr_ef_of_11 = ef_of_11.count()
    nr_ef_of_12 = ef_of_12.count()
    nr_ef_of_13 = ef_of_13.count()
    nr_ef_of_14 = ef_of_14.count()
    nr_ef_of_15 = ef_of_15.count()
    nr_ef_of_16 = ef_of_16.count()
    nr_ef_of_17 = ef_of_17.count()
    nr_ef_of_18 = ef_of_18.count()
    nr_ef_of_19 = ef_of_19.count()
    nr_ef_of_20 = ef_of_20.count()
    nr_ef_of_21 = ef_of_21.count()
    nr_ef_of_22 = ef_of_22.count()
    nr_ef_of_23 = ef_of_23.count()
    nr_ef_of_24 = ef_of_24.count()
    nr_ef_of_25 = ef_of_25.count()
    nr_ef_of_26 = ef_of_26.count()
    nr_ef_of_27 = ef_of_27.count()
    nr_ef_of_28 = ef_of_28.count()
    nr_ef_of_29 = ef_of_29.count()
    nr_ef_of_30 = ef_of_30.count()
    nr_ef_of_31 = ef_of_31.count()
    nr_au_of_1 = au_of_1.count()
    nr_au_of_2 = au_of_2.count()
    nr_au_of_3 = au_of_3.count()
    nr_au_of_4 = au_of_4.count()
    nr_au_of_5 = au_of_5.count()
    nr_au_of_6 = au_of_6.count()
    nr_au_of_7 = au_of_7.count()
    nr_au_of_8 = au_of_8.count()
    nr_au_of_9 = au_of_9.count()
    nr_au_of_10 = au_of_10.count()
    nr_au_of_11 = au_of_11.count()
    nr_au_of_12 = au_of_12.count()
    nr_au_of_13 = au_of_13.count()
    nr_au_of_14 = au_of_14.count()
    nr_au_of_15 = au_of_15.count()
    nr_au_of_16 = au_of_16.count()
    nr_au_of_17 = au_of_17.count()
    nr_au_of_18 = au_of_18.count()
    nr_au_of_19 = au_of_19.count()
    nr_au_of_20 = au_of_20.count()
    nr_au_of_21 = au_of_21.count()
    nr_au_of_22 = au_of_22.count()
    nr_au_of_23 = au_of_23.count()
    nr_au_of_24 = au_of_24.count()
    nr_au_of_25 = au_of_25.count()
    nr_au_of_26 = au_of_26.count()
    nr_au_of_27 = au_of_27.count()
    nr_au_of_28 = au_of_28.count()
    nr_au_of_29 = au_of_29.count()
    nr_au_of_30 = au_of_30.count()
    nr_au_of_31 = au_of_31.count()

    nr_pre_of_1 = nr_ef_of_1 - nr_au_of_1
    nr_pre_of_2 = nr_ef_of_2 - nr_au_of_2
    nr_pre_of_3 = nr_ef_of_3 - nr_au_of_3
    nr_pre_of_4 = nr_ef_of_4 - nr_au_of_4
    nr_pre_of_5 = nr_ef_of_5 - nr_au_of_5
    nr_pre_of_6 = nr_ef_of_6 - nr_au_of_6
    nr_pre_of_7 = nr_ef_of_7 - nr_au_of_7
    nr_pre_of_8 = nr_ef_of_8 - nr_au_of_8
    nr_pre_of_9 = nr_ef_of_9 - nr_au_of_9
    nr_pre_of_10 = nr_ef_of_10 - nr_au_of_10
    nr_pre_of_11 = nr_ef_of_11 - nr_au_of_11
    nr_pre_of_12 = nr_ef_of_12 - nr_au_of_12
    nr_pre_of_13 = nr_ef_of_13 - nr_au_of_13
    nr_pre_of_14 = nr_ef_of_14 - nr_au_of_14
    nr_pre_of_15 = nr_ef_of_15 - nr_au_of_15
    nr_pre_of_16 = nr_ef_of_16 - nr_au_of_16
    nr_pre_of_17 = nr_ef_of_17 - nr_au_of_17
    nr_pre_of_18 = nr_ef_of_18 - nr_au_of_18
    nr_pre_of_19 = nr_ef_of_19 - nr_au_of_19
    nr_pre_of_20 = nr_ef_of_20 - nr_au_of_20
    nr_pre_of_21 = nr_ef_of_21 - nr_au_of_21
    nr_pre_of_22 = nr_ef_of_22 - nr_au_of_22
    nr_pre_of_23 = nr_ef_of_23 - nr_au_of_23
    nr_pre_of_24 = nr_ef_of_24 - nr_au_of_24
    nr_pre_of_25 = nr_ef_of_25 - nr_au_of_25
    nr_pre_of_26 = nr_ef_of_26 - nr_au_of_26
    nr_pre_of_27 = nr_ef_of_27 - nr_au_of_27
    nr_pre_of_28 = nr_ef_of_28 - nr_au_of_28
    nr_pre_of_29 = nr_ef_of_29 - nr_au_of_29
    nr_pre_of_30 = nr_ef_of_30 - nr_au_of_30
    nr_pre_of_31 = nr_ef_of_31 - nr_au_of_31

    if nr_pre_of_1 > 0:
        rc_of_dia_1 = (nr_pre_of_1 / nr_ef_of_1) * 100
        rc_of_dia_2 = (nr_pre_of_2 / nr_ef_of_2) * 100
        rc_of_dia_3 = (nr_pre_of_3 / nr_ef_of_3) * 100
        rc_of_dia_4 = (nr_pre_of_4 / nr_ef_of_4) * 100
        rc_of_dia_5 = (nr_pre_of_5 / nr_ef_of_5) * 100
        rc_of_dia_6 = (nr_pre_of_6 / nr_ef_of_6) * 100
        rc_of_dia_7 = (nr_pre_of_7 / nr_ef_of_7) * 100
        rc_of_dia_8 = (nr_pre_of_8 / nr_ef_of_8) * 100
        rc_of_dia_9 = (nr_pre_of_9 / nr_ef_of_9) * 100
        rc_of_dia_10 = (nr_pre_of_10 / nr_ef_of_10) * 100
        rc_of_dia_11 = (nr_pre_of_11 / nr_ef_of_11) * 100
        rc_of_dia_12 = (nr_pre_of_12 / nr_ef_of_12) * 100
        rc_of_dia_13 = (nr_pre_of_13 / nr_ef_of_13) * 100
        rc_of_dia_14 = (nr_pre_of_14 / nr_ef_of_14) * 100
        rc_of_dia_15 = (nr_pre_of_15 / nr_ef_of_15) * 100
        rc_of_dia_16 = (nr_pre_of_16 / nr_ef_of_16) * 100
        rc_of_dia_17 = (nr_pre_of_17 / nr_ef_of_17) * 100
        rc_of_dia_18 = (nr_pre_of_18 / nr_ef_of_18) * 100
        rc_of_dia_19 = (nr_pre_of_19 / nr_ef_of_19) * 100
        rc_of_dia_20 = (nr_pre_of_20 / nr_ef_of_20) * 100
        rc_of_dia_21 = (nr_pre_of_21 / nr_ef_of_21) * 100
        rc_of_dia_22 = (nr_pre_of_22 / nr_ef_of_22) * 100
        rc_of_dia_23 = (nr_pre_of_23 / nr_ef_of_23) * 100
        rc_of_dia_24 = (nr_pre_of_24 / nr_ef_of_24) * 100
        rc_of_dia_25 = (nr_pre_of_25 / nr_ef_of_25) * 100
        rc_of_dia_26 = (nr_pre_of_26 / nr_ef_of_26) * 100
        rc_of_dia_27 = (nr_pre_of_27 / nr_ef_of_27) * 100
        rc_of_dia_28 = (nr_pre_of_28 / nr_ef_of_28) * 100
        rc_of_dia_29 = (nr_pre_of_29 / nr_ef_of_29) * 100
        rc_of_dia_30 = (nr_pre_of_30 / nr_ef_of_30) * 100
        rc_of_dia_31 = (nr_pre_of_31 / nr_ef_of_31) * 100
    else:
        rc_of_dia_1 = 0
        rc_of_dia_2 = 0
        rc_of_dia_3 = 0
        rc_of_dia_4 = 0
        rc_of_dia_5 = 0
        rc_of_dia_6 = 0
        rc_of_dia_7 = 0
        rc_of_dia_8 = 0
        rc_of_dia_9 = 0
        rc_of_dia_10 = 0
        rc_of_dia_11 = 0
        rc_of_dia_12 = 0
        rc_of_dia_13 = 0
        rc_of_dia_14 = 0
        rc_of_dia_15 = 0
        rc_of_dia_16 = 0
        rc_of_dia_17 = 0
        rc_of_dia_18 = 0
        rc_of_dia_19 = 0
        rc_of_dia_20 = 0
        rc_of_dia_21 = 0
        rc_of_dia_22 = 0
        rc_of_dia_23 = 0
        rc_of_dia_24 = 0
        rc_of_dia_25 = 0
        rc_of_dia_26 = 0
        rc_of_dia_27 = 0
        rc_of_dia_28 = 0
        rc_of_dia_29 = 0
        rc_of_dia_30 = 0
        rc_of_dia_31 = 0

    nr_ef_sarg_1 = ef_sarg_1.count()
    nr_ef_sarg_2 = ef_sarg_2.count()
    nr_ef_sarg_3 = ef_sarg_3.count()
    nr_ef_sarg_4 = ef_sarg_4.count()
    nr_ef_sarg_5 = ef_sarg_5.count()
    nr_ef_sarg_6 = ef_sarg_6.count()
    nr_ef_sarg_7 = ef_sarg_7.count()
    nr_ef_sarg_8 = ef_sarg_8.count()
    nr_ef_sarg_9 = ef_sarg_9.count()
    nr_ef_sarg_10 = ef_sarg_10.count()
    nr_ef_sarg_11 = ef_sarg_11.count()
    nr_ef_sarg_12 = ef_sarg_12.count()
    nr_ef_sarg_13 = ef_sarg_13.count()
    nr_ef_sarg_14 = ef_sarg_14.count()
    nr_ef_sarg_15 = ef_sarg_15.count()
    nr_ef_sarg_16 = ef_sarg_16.count()
    nr_ef_sarg_17 = ef_sarg_17.count()
    nr_ef_sarg_18 = ef_sarg_18.count()
    nr_ef_sarg_19 = ef_sarg_19.count()
    nr_ef_sarg_20 = ef_sarg_20.count()
    nr_ef_sarg_21 = ef_sarg_21.count()
    nr_ef_sarg_22 = ef_sarg_22.count()
    nr_ef_sarg_23 = ef_sarg_23.count()
    nr_ef_sarg_24 = ef_sarg_24.count()
    nr_ef_sarg_25 = ef_sarg_25.count()
    nr_ef_sarg_26 = ef_sarg_26.count()
    nr_ef_sarg_27 = ef_sarg_27.count()
    nr_ef_sarg_28 = ef_sarg_28.count()
    nr_ef_sarg_29 = ef_sarg_29.count()
    nr_ef_sarg_30 = ef_sarg_30.count()
    nr_ef_sarg_31 = ef_sarg_31.count()

    nr_au_sarg_1 = au_sarg_1.count()
    nr_au_sarg_2 = au_sarg_2.count()
    nr_au_sarg_3 = au_sarg_3.count()
    nr_au_sarg_4 = au_sarg_4.count()
    nr_au_sarg_5 = au_sarg_5.count()
    nr_au_sarg_6 = au_sarg_6.count()
    nr_au_sarg_7 = au_sarg_7.count()
    nr_au_sarg_8 = au_sarg_8.count()
    nr_au_sarg_9 = au_sarg_9.count()
    nr_au_sarg_10 = au_sarg_10.count()
    nr_au_sarg_11 = au_sarg_11.count()
    nr_au_sarg_12 = au_sarg_12.count()
    nr_au_sarg_13 = au_sarg_13.count()
    nr_au_sarg_14 = au_sarg_14.count()
    nr_au_sarg_15 = au_sarg_15.count()
    nr_au_sarg_16 = au_sarg_16.count()
    nr_au_sarg_17 = au_sarg_17.count()
    nr_au_sarg_18 = au_sarg_18.count()
    nr_au_sarg_19 = au_sarg_19.count()
    nr_au_sarg_20 = au_sarg_20.count()
    nr_au_sarg_21 = au_sarg_21.count()
    nr_au_sarg_22 = au_sarg_22.count()
    nr_au_sarg_23 = au_sarg_23.count()
    nr_au_sarg_24 = au_sarg_24.count()
    nr_au_sarg_25 = au_sarg_25.count()
    nr_au_sarg_26 = au_sarg_26.count()
    nr_au_sarg_27 = au_sarg_27.count()
    nr_au_sarg_28 = au_sarg_28.count()
    nr_au_sarg_29 = au_sarg_29.count()
    nr_au_sarg_30 = au_sarg_30.count()
    nr_au_sarg_31 = au_sarg_31.count()

    nr_pre_sarg_1 = nr_ef_sarg_1 - nr_au_sarg_1
    nr_pre_sarg_2 = nr_ef_sarg_2 - nr_au_sarg_2
    nr_pre_sarg_3 = nr_ef_sarg_3 - nr_au_sarg_3
    nr_pre_sarg_4 = nr_ef_sarg_4 - nr_au_sarg_4
    nr_pre_sarg_5 = nr_ef_sarg_5 - nr_au_sarg_5
    nr_pre_sarg_6 = nr_ef_sarg_6 - nr_au_sarg_6
    nr_pre_sarg_7 = nr_ef_sarg_7 - nr_au_sarg_7
    nr_pre_sarg_8 = nr_ef_sarg_8 - nr_au_sarg_8
    nr_pre_sarg_9 = nr_ef_sarg_9 - nr_au_sarg_9
    nr_pre_sarg_10 = nr_ef_sarg_10 - nr_au_sarg_10
    nr_pre_sarg_11 = nr_ef_sarg_11 - nr_au_sarg_11
    nr_pre_sarg_12 = nr_ef_sarg_12 - nr_au_sarg_12
    nr_pre_sarg_13 = nr_ef_sarg_13 - nr_au_sarg_13
    nr_pre_sarg_14 = nr_ef_sarg_14 - nr_au_sarg_14
    nr_pre_sarg_15 = nr_ef_sarg_15 - nr_au_sarg_15
    nr_pre_sarg_16 = nr_ef_sarg_16 - nr_au_sarg_16
    nr_pre_sarg_17 = nr_ef_sarg_17 - nr_au_sarg_17
    nr_pre_sarg_18 = nr_ef_sarg_18 - nr_au_sarg_18
    nr_pre_sarg_19 = nr_ef_sarg_19 - nr_au_sarg_19
    nr_pre_sarg_20 = nr_ef_sarg_20 - nr_au_sarg_20
    nr_pre_sarg_21 = nr_ef_sarg_21 - nr_au_sarg_21
    nr_pre_sarg_22 = nr_ef_sarg_22 - nr_au_sarg_22
    nr_pre_sarg_23 = nr_ef_sarg_23 - nr_au_sarg_23
    nr_pre_sarg_24 = nr_ef_sarg_24 - nr_au_sarg_24
    nr_pre_sarg_25 = nr_ef_sarg_25 - nr_au_sarg_25
    nr_pre_sarg_26 = nr_ef_sarg_26 - nr_au_sarg_26
    nr_pre_sarg_27 = nr_ef_sarg_27 - nr_au_sarg_27
    nr_pre_sarg_28 = nr_ef_sarg_28 - nr_au_sarg_28
    nr_pre_sarg_29 = nr_ef_sarg_29 - nr_au_sarg_29
    nr_pre_sarg_30 = nr_ef_sarg_30 - nr_au_sarg_30
    nr_pre_sarg_31 = nr_ef_sarg_31 - nr_au_sarg_31

    if nr_pre_sarg_1 > 0:
        rc_sarg_dia_1 = (nr_pre_sarg_1 / nr_ef_sarg_1) * 100
        rc_sarg_dia_2 = (nr_pre_sarg_2 / nr_ef_sarg_2) * 100
        rc_sarg_dia_3 = (nr_pre_sarg_3 / nr_ef_sarg_3) * 100
        rc_sarg_dia_4 = (nr_pre_sarg_4 / nr_ef_sarg_4) * 100
        rc_sarg_dia_5 = (nr_pre_sarg_5 / nr_ef_sarg_5) * 100
        rc_sarg_dia_6 = (nr_pre_sarg_6 / nr_ef_sarg_6) * 100
        rc_sarg_dia_7 = (nr_pre_sarg_7 / nr_ef_sarg_7) * 100
        rc_sarg_dia_8 = (nr_pre_sarg_8 / nr_ef_sarg_8) * 100
        rc_sarg_dia_9 = (nr_pre_sarg_9 / nr_ef_sarg_9) * 100
        rc_sarg_dia_10 = (nr_pre_sarg_10 / nr_ef_sarg_10) * 100
        rc_sarg_dia_11 = (nr_pre_sarg_11 / nr_ef_sarg_11) * 100
        rc_sarg_dia_12 = (nr_pre_sarg_12 / nr_ef_sarg_12) * 100
        rc_sarg_dia_13 = (nr_pre_sarg_13 / nr_ef_sarg_13) * 100
        rc_sarg_dia_14 = (nr_pre_sarg_14 / nr_ef_sarg_14) * 100
        rc_sarg_dia_15 = (nr_pre_sarg_15 / nr_ef_sarg_15) * 100
        rc_sarg_dia_16 = (nr_pre_sarg_16 / nr_ef_sarg_16) * 100
        rc_sarg_dia_17 = (nr_pre_sarg_17 / nr_ef_sarg_17) * 100
        rc_sarg_dia_18 = (nr_pre_sarg_18 / nr_ef_sarg_18) * 100
        rc_sarg_dia_19 = (nr_pre_sarg_19 / nr_ef_sarg_19) * 100
        rc_sarg_dia_20 = (nr_pre_sarg_20 / nr_ef_sarg_20) * 100
        rc_sarg_dia_21 = (nr_pre_sarg_21 / nr_ef_sarg_21) * 100
        rc_sarg_dia_22 = (nr_pre_sarg_22 / nr_ef_sarg_22) * 100
        rc_sarg_dia_23 = (nr_pre_sarg_23 / nr_ef_sarg_23) * 100
        rc_sarg_dia_24 = (nr_pre_sarg_24 / nr_ef_sarg_24) * 100
        rc_sarg_dia_25 = (nr_pre_sarg_25 / nr_ef_sarg_25) * 100
        rc_sarg_dia_26 = (nr_pre_sarg_26 / nr_ef_sarg_26) * 100
        rc_sarg_dia_27 = (nr_pre_sarg_27 / nr_ef_sarg_27) * 100
        rc_sarg_dia_28 = (nr_pre_sarg_28 / nr_ef_sarg_28) * 100
        rc_sarg_dia_29 = (nr_pre_sarg_29 / nr_ef_sarg_29) * 100
        rc_sarg_dia_30 = (nr_pre_sarg_30 / nr_ef_sarg_30) * 100
        rc_sarg_dia_31 = (nr_pre_sarg_31 / nr_ef_sarg_31) * 100
    else:
        rc_sarg_dia_1 = 0
        rc_sarg_dia_2 = 0
        rc_sarg_dia_3 = 0
        rc_sarg_dia_4 = 0
        rc_sarg_dia_5 = 0
        rc_sarg_dia_6 = 0
        rc_sarg_dia_7 = 0
        rc_sarg_dia_8 = 0
        rc_sarg_dia_9 = 0
        rc_sarg_dia_10 = 0
        rc_sarg_dia_11 = 0
        rc_sarg_dia_12 = 0
        rc_sarg_dia_13 = 0
        rc_sarg_dia_14 = 0
        rc_sarg_dia_15 = 0
        rc_sarg_dia_16 = 0
        rc_sarg_dia_17 = 0
        rc_sarg_dia_18 = 0
        rc_sarg_dia_19 = 0
        rc_sarg_dia_20 = 0
        rc_sarg_dia_21 = 0
        rc_sarg_dia_22 = 0
        rc_sarg_dia_23 = 0
        rc_sarg_dia_24 = 0
        rc_sarg_dia_25 = 0
        rc_sarg_dia_26 = 0
        rc_sarg_dia_27 = 0
        rc_sarg_dia_28 = 0
        rc_sarg_dia_29 = 0
        rc_sarg_dia_30 = 0
        rc_sarg_dia_31 = 0

    nr_ef_pra_1 = ef_pra_1.count()
    nr_ef_pra_2 = ef_pra_2.count()
    nr_ef_pra_3 = ef_pra_3.count()
    nr_ef_pra_4 = ef_pra_4.count()
    nr_ef_pra_5 = ef_pra_5.count()
    nr_ef_pra_6 = ef_pra_6.count()
    nr_ef_pra_7 = ef_pra_7.count()
    nr_ef_pra_8 = ef_pra_8.count()
    nr_ef_pra_9 = ef_pra_9.count()
    nr_ef_pra_10 = ef_pra_10.count()
    nr_ef_pra_11 = ef_pra_11.count()
    nr_ef_pra_12 = ef_pra_12.count()
    nr_ef_pra_13 = ef_pra_13.count()
    nr_ef_pra_14 = ef_pra_14.count()
    nr_ef_pra_15 = ef_pra_15.count()
    nr_ef_pra_16 = ef_pra_16.count()
    nr_ef_pra_17 = ef_pra_17.count()
    nr_ef_pra_18 = ef_pra_18.count()
    nr_ef_pra_19 = ef_pra_19.count()
    nr_ef_pra_20 = ef_pra_20.count()
    nr_ef_pra_21 = ef_pra_21.count()
    nr_ef_pra_22 = ef_pra_22.count()
    nr_ef_pra_23 = ef_pra_23.count()
    nr_ef_pra_24 = ef_pra_24.count()
    nr_ef_pra_25 = ef_pra_25.count()
    nr_ef_pra_26 = ef_pra_26.count()
    nr_ef_pra_27 = ef_pra_27.count()
    nr_ef_pra_28 = ef_pra_28.count()
    nr_ef_pra_29 = ef_pra_29.count()
    nr_ef_pra_30 = ef_pra_30.count()
    nr_ef_pra_31 = ef_pra_31.count()

    nr_au_pra_1 = au_pra_1.count()
    nr_au_pra_2 = au_pra_2.count()
    nr_au_pra_3 = au_pra_3.count()
    nr_au_pra_4 = au_pra_4.count()
    nr_au_pra_5 = au_pra_5.count()
    nr_au_pra_6 = au_pra_6.count()
    nr_au_pra_7 = au_pra_7.count()
    nr_au_pra_8 = au_pra_8.count()
    nr_au_pra_9 = au_pra_9.count()
    nr_au_pra_10 = au_pra_10.count()
    nr_au_pra_11 = au_pra_11.count()
    nr_au_pra_12 = au_pra_12.count()
    nr_au_pra_13 = au_pra_13.count()
    nr_au_pra_14 = au_pra_14.count()
    nr_au_pra_15 = au_pra_15.count()
    nr_au_pra_16 = au_pra_16.count()
    nr_au_pra_17 = au_pra_17.count()
    nr_au_pra_18 = au_pra_18.count()
    nr_au_pra_19 = au_pra_19.count()
    nr_au_pra_20 = au_pra_20.count()
    nr_au_pra_21 = au_pra_21.count()
    nr_au_pra_22 = au_pra_22.count()
    nr_au_pra_23 = au_pra_23.count()
    nr_au_pra_24 = au_pra_24.count()
    nr_au_pra_25 = au_pra_25.count()
    nr_au_pra_26 = au_pra_26.count()
    nr_au_pra_27 = au_pra_27.count()
    nr_au_pra_28 = au_pra_28.count()
    nr_au_pra_29 = au_pra_29.count()
    nr_au_pra_30 = au_pra_30.count()
    nr_au_pra_31 = au_pra_31.count()

    nr_pre_pra_1 = nr_ef_pra_1 - nr_au_pra_1
    nr_pre_pra_2 = nr_ef_pra_2 - nr_au_pra_2
    nr_pre_pra_3 = nr_ef_pra_3 - nr_au_pra_3
    nr_pre_pra_4 = nr_ef_pra_4 - nr_au_pra_4
    nr_pre_pra_5 = nr_ef_pra_5 - nr_au_pra_5
    nr_pre_pra_6 = nr_ef_pra_6 - nr_au_pra_6
    nr_pre_pra_7 = nr_ef_pra_7 - nr_au_pra_7
    nr_pre_pra_8 = nr_ef_pra_8 - nr_au_pra_8
    nr_pre_pra_9 = nr_ef_pra_9 - nr_au_pra_9
    nr_pre_pra_10 = nr_ef_pra_10 - nr_au_pra_10
    nr_pre_pra_11 = nr_ef_pra_11 - nr_au_pra_11
    nr_pre_pra_12 = nr_ef_pra_12 - nr_au_pra_12
    nr_pre_pra_13 = nr_ef_pra_13 - nr_au_pra_13
    nr_pre_pra_14 = nr_ef_pra_14 - nr_au_pra_14
    nr_pre_pra_15 = nr_ef_pra_15 - nr_au_pra_15
    nr_pre_pra_16 = nr_ef_pra_16 - nr_au_pra_16
    nr_pre_pra_17 = nr_ef_pra_17 - nr_au_pra_17
    nr_pre_pra_18 = nr_ef_pra_18 - nr_au_pra_18
    nr_pre_pra_19 = nr_ef_pra_19 - nr_au_pra_19
    nr_pre_pra_20 = nr_ef_pra_20 - nr_au_pra_20
    nr_pre_pra_21 = nr_ef_pra_21 - nr_au_pra_21
    nr_pre_pra_22 = nr_ef_pra_22 - nr_au_pra_22
    nr_pre_pra_23 = nr_ef_pra_23 - nr_au_pra_23
    nr_pre_pra_24 = nr_ef_pra_24 - nr_au_pra_24
    nr_pre_pra_25 = nr_ef_pra_25 - nr_au_pra_25
    nr_pre_pra_26 = nr_ef_pra_26 - nr_au_pra_26
    nr_pre_pra_27 = nr_ef_pra_27 - nr_au_pra_27
    nr_pre_pra_28 = nr_ef_pra_28 - nr_au_pra_28
    nr_pre_pra_29 = nr_ef_pra_29 - nr_au_pra_29
    nr_pre_pra_30 = nr_ef_pra_30 - nr_au_pra_30
    nr_pre_pra_31 = nr_ef_pra_31 - nr_au_pra_31

    if nr_pre_pra_1 > 0:
        rc_pra_dia_1 = (nr_pre_pra_1 / nr_ef_pra_1) * 100
        rc_pra_dia_2 = (nr_pre_pra_2 / nr_ef_pra_2) * 100
        rc_pra_dia_3 = (nr_pre_pra_3 / nr_ef_pra_3) * 100
        rc_pra_dia_4 = (nr_pre_pra_4 / nr_ef_pra_4) * 100
        rc_pra_dia_5 = (nr_pre_pra_5 / nr_ef_pra_5) * 100
        rc_pra_dia_6 = (nr_pre_pra_6 / nr_ef_pra_6) * 100
        rc_pra_dia_7 = (nr_pre_pra_7 / nr_ef_pra_7) * 100
        rc_pra_dia_8 = (nr_pre_pra_8 / nr_ef_pra_8) * 100
        rc_pra_dia_9 = (nr_pre_pra_9 / nr_ef_pra_9) * 100
        rc_pra_dia_10 = (nr_pre_pra_10 / nr_ef_pra_10) * 100
        rc_pra_dia_11 = (nr_pre_pra_11 / nr_ef_pra_11) * 100
        rc_pra_dia_12 = (nr_pre_pra_12 / nr_ef_pra_12) * 100
        rc_pra_dia_13 = (nr_pre_pra_13 / nr_ef_pra_13) * 100
        rc_pra_dia_14 = (nr_pre_pra_14 / nr_ef_pra_14) * 100
        rc_pra_dia_15 = (nr_pre_pra_15 / nr_ef_pra_15) * 100
        rc_pra_dia_16 = (nr_pre_pra_16 / nr_ef_pra_16) * 100
        rc_pra_dia_17 = (nr_pre_pra_17 / nr_ef_pra_17) * 100
        rc_pra_dia_18 = (nr_pre_pra_18 / nr_ef_pra_18) * 100
        rc_pra_dia_19 = (nr_pre_pra_19 / nr_ef_pra_19) * 100
        rc_pra_dia_20 = (nr_pre_pra_20 / nr_ef_pra_20) * 100
        rc_pra_dia_21 = (nr_pre_pra_21 / nr_ef_pra_21) * 100
        rc_pra_dia_22 = (nr_pre_pra_22 / nr_ef_pra_22) * 100
        rc_pra_dia_23 = (nr_pre_pra_23 / nr_ef_pra_23) * 100
        rc_pra_dia_24 = (nr_pre_pra_24 / nr_ef_pra_24) * 100
        rc_pra_dia_25 = (nr_pre_pra_25 / nr_ef_pra_25) * 100
        rc_pra_dia_26 = (nr_pre_pra_26 / nr_ef_pra_26) * 100
        rc_pra_dia_27 = (nr_pre_pra_27 / nr_ef_pra_27) * 100
        rc_pra_dia_28 = (nr_pre_pra_28 / nr_ef_pra_28) * 100
        rc_pra_dia_29 = (nr_pre_pra_29 / nr_ef_pra_29) * 100
        rc_pra_dia_30 = (nr_pre_pra_30 / nr_ef_pra_30) * 100
        rc_pra_dia_31 = (nr_pre_pra_31 / nr_ef_pra_31) * 100
    else:
        rc_pra_dia_1 = 0
        rc_pra_dia_2 = 0
        rc_pra_dia_3 = 0
        rc_pra_dia_4 = 0
        rc_pra_dia_5 = 0
        rc_pra_dia_6 = 0
        rc_pra_dia_7 = 0
        rc_pra_dia_8 = 0
        rc_pra_dia_9 = 0
        rc_pra_dia_10 = 0
        rc_pra_dia_11 = 0
        rc_pra_dia_12 = 0
        rc_pra_dia_13 = 0
        rc_pra_dia_14 = 0
        rc_pra_dia_15 = 0
        rc_pra_dia_16 = 0
        rc_pra_dia_17 = 0
        rc_pra_dia_18 = 0
        rc_pra_dia_19 = 0
        rc_pra_dia_20 = 0
        rc_pra_dia_21 = 0
        rc_pra_dia_22 = 0
        rc_pra_dia_23 = 0
        rc_pra_dia_24 = 0
        rc_pra_dia_25 = 0
        rc_pra_dia_26 = 0
        rc_pra_dia_27 = 0
        rc_pra_dia_28 = 0
        rc_pra_dia_29 = 0
        rc_pra_dia_30 = 0
        rc_pra_dia_31 = 0

    nr_ef_civ_1 = ef_civ_1.count()
    nr_ef_civ_2 = ef_civ_2.count()
    nr_ef_civ_3 = ef_civ_3.count()
    nr_ef_civ_4 = ef_civ_4.count()
    nr_ef_civ_5 = ef_civ_5.count()
    nr_ef_civ_6 = ef_civ_6.count()
    nr_ef_civ_7 = ef_civ_7.count()
    nr_ef_civ_8 = ef_civ_8.count()
    nr_ef_civ_9 = ef_civ_9.count()
    nr_ef_civ_10 = ef_civ_10.count()
    nr_ef_civ_11 = ef_civ_11.count()
    nr_ef_civ_12 = ef_civ_12.count()
    nr_ef_civ_13 = ef_civ_13.count()
    nr_ef_civ_14 = ef_civ_14.count()
    nr_ef_civ_15 = ef_civ_15.count()
    nr_ef_civ_16 = ef_civ_16.count()
    nr_ef_civ_17 = ef_civ_17.count()
    nr_ef_civ_18 = ef_civ_18.count()
    nr_ef_civ_19 = ef_civ_19.count()
    nr_ef_civ_20 = ef_civ_20.count()
    nr_ef_civ_21 = ef_civ_21.count()
    nr_ef_civ_22 = ef_civ_22.count()
    nr_ef_civ_23 = ef_civ_23.count()
    nr_ef_civ_24 = ef_civ_24.count()
    nr_ef_civ_25 = ef_civ_25.count()
    nr_ef_civ_26 = ef_civ_26.count()
    nr_ef_civ_27 = ef_civ_27.count()
    nr_ef_civ_28 = ef_civ_28.count()
    nr_ef_civ_29 = ef_civ_29.count()
    nr_ef_civ_30 = ef_civ_30.count()
    nr_ef_civ_31 = ef_civ_31.count()

    nr_au_civ_1 = au_civ_1.count()
    nr_au_civ_2 = au_civ_2.count()
    nr_au_civ_3 = au_civ_3.count()
    nr_au_civ_4 = au_civ_4.count()
    nr_au_civ_5 = au_civ_5.count()
    nr_au_civ_6 = au_civ_6.count()
    nr_au_civ_7 = au_civ_7.count()
    nr_au_civ_8 = au_civ_8.count()
    nr_au_civ_9 = au_civ_9.count()
    nr_au_civ_10 = au_civ_10.count()
    nr_au_civ_11 = au_civ_11.count()
    nr_au_civ_12 = au_civ_12.count()
    nr_au_civ_13 = au_civ_13.count()
    nr_au_civ_14 = au_civ_14.count()
    nr_au_civ_15 = au_civ_15.count()
    nr_au_civ_16 = au_civ_16.count()
    nr_au_civ_17 = au_civ_17.count()
    nr_au_civ_18 = au_civ_18.count()
    nr_au_civ_19 = au_civ_19.count()
    nr_au_civ_20 = au_civ_20.count()
    nr_au_civ_21 = au_civ_21.count()
    nr_au_civ_22 = au_civ_22.count()
    nr_au_civ_23 = au_civ_23.count()
    nr_au_civ_24 = au_civ_24.count()
    nr_au_civ_25 = au_civ_25.count()
    nr_au_civ_26 = au_civ_26.count()
    nr_au_civ_27 = au_civ_27.count()
    nr_au_civ_28 = au_civ_28.count()
    nr_au_civ_29 = au_civ_29.count()
    nr_au_civ_30 = au_civ_30.count()
    nr_au_civ_31 = au_civ_31.count()

    nr_pre_civ_1 = nr_ef_civ_1 - nr_au_civ_1
    nr_pre_civ_2 = nr_ef_civ_2 - nr_au_civ_2
    nr_pre_civ_3 = nr_ef_civ_3 - nr_au_civ_3
    nr_pre_civ_4 = nr_ef_civ_4 - nr_au_civ_4
    nr_pre_civ_5 = nr_ef_civ_5 - nr_au_civ_5
    nr_pre_civ_6 = nr_ef_civ_6 - nr_au_civ_6
    nr_pre_civ_7 = nr_ef_civ_7 - nr_au_civ_7
    nr_pre_civ_8 = nr_ef_civ_8 - nr_au_civ_8
    nr_pre_civ_9 = nr_ef_civ_9 - nr_au_civ_9
    nr_pre_civ_10 = nr_ef_civ_10 - nr_au_civ_10
    nr_pre_civ_11 = nr_ef_civ_11 - nr_au_civ_11
    nr_pre_civ_12 = nr_ef_civ_12 - nr_au_civ_12
    nr_pre_civ_13 = nr_ef_civ_13 - nr_au_civ_13
    nr_pre_civ_14 = nr_ef_civ_14 - nr_au_civ_14
    nr_pre_civ_15 = nr_ef_civ_15 - nr_au_civ_15
    nr_pre_civ_16 = nr_ef_civ_16 - nr_au_civ_16
    nr_pre_civ_17 = nr_ef_civ_17 - nr_au_civ_17
    nr_pre_civ_18 = nr_ef_civ_18 - nr_au_civ_18
    nr_pre_civ_19 = nr_ef_civ_19 - nr_au_civ_19
    nr_pre_civ_20 = nr_ef_civ_20 - nr_au_civ_20
    nr_pre_civ_21 = nr_ef_civ_21 - nr_au_civ_21
    nr_pre_civ_22 = nr_ef_civ_22 - nr_au_civ_22
    nr_pre_civ_23 = nr_ef_civ_23 - nr_au_civ_23
    nr_pre_civ_24 = nr_ef_civ_24 - nr_au_civ_24
    nr_pre_civ_25 = nr_ef_civ_25 - nr_au_civ_25
    nr_pre_civ_26 = nr_ef_civ_26 - nr_au_civ_26
    nr_pre_civ_27 = nr_ef_civ_27 - nr_au_civ_27
    nr_pre_civ_28 = nr_ef_civ_28 - nr_au_civ_28
    nr_pre_civ_29 = nr_ef_civ_29 - nr_au_civ_29
    nr_pre_civ_30 = nr_ef_civ_30 - nr_au_civ_30
    nr_pre_civ_31 = nr_ef_civ_31 - nr_au_civ_31

    if nr_pre_civ_1 > 0:
        rc_civ_dia_1 = (nr_pre_civ_1 / nr_ef_civ_1) * 100
        rc_civ_dia_2 = (nr_pre_civ_2 / nr_ef_civ_2) * 100
        rc_civ_dia_3 = (nr_pre_civ_3 / nr_ef_civ_3) * 100
        rc_civ_dia_4 = (nr_pre_civ_4 / nr_ef_civ_4) * 100
        rc_civ_dia_5 = (nr_pre_civ_5 / nr_ef_civ_5) * 100
        rc_civ_dia_6 = (nr_pre_civ_6 / nr_ef_civ_6) * 100
        rc_civ_dia_7 = (nr_pre_civ_7 / nr_ef_civ_7) * 100
        rc_civ_dia_8 = (nr_pre_civ_8 / nr_ef_civ_8) * 100
        rc_civ_dia_9 = (nr_pre_civ_9 / nr_ef_civ_9) * 100
        rc_civ_dia_10 = (nr_pre_civ_10 / nr_ef_civ_10) * 100
        rc_civ_dia_11 = (nr_pre_civ_11 / nr_ef_civ_11) * 100
        rc_civ_dia_12 = (nr_pre_civ_12 / nr_ef_civ_12) * 100
        rc_civ_dia_13 = (nr_pre_civ_13 / nr_ef_civ_13) * 100
        rc_civ_dia_14 = (nr_pre_civ_14 / nr_ef_civ_14) * 100
        rc_civ_dia_15 = (nr_pre_civ_15 / nr_ef_civ_15) * 100
        rc_civ_dia_16 = (nr_pre_civ_16 / nr_ef_civ_16) * 100
        rc_civ_dia_17 = (nr_pre_civ_17 / nr_ef_civ_17) * 100
        rc_civ_dia_18 = (nr_pre_civ_18 / nr_ef_civ_18) * 100
        rc_civ_dia_19 = (nr_pre_civ_19 / nr_ef_civ_19) * 100
        rc_civ_dia_20 = (nr_pre_civ_20 / nr_ef_civ_20) * 100
        rc_civ_dia_21 = (nr_pre_civ_21 / nr_ef_civ_21) * 100
        rc_civ_dia_22 = (nr_pre_civ_22 / nr_ef_civ_22) * 100
        rc_civ_dia_23 = (nr_pre_civ_23 / nr_ef_civ_23) * 100
        rc_civ_dia_24 = (nr_pre_civ_24 / nr_ef_civ_24) * 100
        rc_civ_dia_25 = (nr_pre_civ_25 / nr_ef_civ_25) * 100
        rc_civ_dia_26 = (nr_pre_civ_26 / nr_ef_civ_26) * 100
        rc_civ_dia_27 = (nr_pre_civ_27 / nr_ef_civ_27) * 100
        rc_civ_dia_28 = (nr_pre_civ_28 / nr_ef_civ_28) * 100
        rc_civ_dia_29 = (nr_pre_civ_29 / nr_ef_civ_29) * 100
        rc_civ_dia_30 = (nr_pre_civ_30 / nr_ef_civ_30) * 100
        rc_civ_dia_31 = (nr_pre_civ_31 / nr_ef_civ_31) * 100
    else:
        rc_civ_dia_1 = 0
        rc_civ_dia_2 = 0
        rc_civ_dia_3 = 0
        rc_civ_dia_4 = 0
        rc_civ_dia_5 = 0
        rc_civ_dia_6 = 0
        rc_civ_dia_7 = 0
        rc_civ_dia_8 = 0
        rc_civ_dia_9 = 0
        rc_civ_dia_10 = 0
        rc_civ_dia_11 = 0
        rc_civ_dia_12 = 0
        rc_civ_dia_13 = 0
        rc_civ_dia_14 = 0
        rc_civ_dia_15 = 0
        rc_civ_dia_16 = 0
        rc_civ_dia_17 = 0
        rc_civ_dia_18 = 0
        rc_civ_dia_19 = 0
        rc_civ_dia_20 = 0
        rc_civ_dia_21 = 0
        rc_civ_dia_22 = 0
        rc_civ_dia_23 = 0
        rc_civ_dia_24 = 0
        rc_civ_dia_25 = 0
        rc_civ_dia_26 = 0
        rc_civ_dia_27 = 0
        rc_civ_dia_28 = 0
        rc_civ_dia_29 = 0
        rc_civ_dia_30 = 0
        rc_civ_dia_31 = 0

    nr_ef_1 = nr_ef_of_1 + nr_ef_sarg_1 + nr_ef_pra_1 + nr_ef_civ_1
    nr_ef_2 = nr_ef_of_2 + nr_ef_sarg_2 + nr_ef_pra_2 + nr_ef_civ_2
    nr_ef_3 = nr_ef_of_3 + nr_ef_sarg_3 + nr_ef_pra_3 + nr_ef_civ_3
    nr_ef_4 = nr_ef_of_4 + nr_ef_sarg_4 + nr_ef_pra_4 + nr_ef_civ_4
    nr_ef_5 = nr_ef_of_5 + nr_ef_sarg_5 + nr_ef_pra_5 + nr_ef_civ_5
    nr_ef_6 = nr_ef_of_6 + nr_ef_sarg_6 + nr_ef_pra_6 + nr_ef_civ_6
    nr_ef_7 = nr_ef_of_7 + nr_ef_sarg_7 + nr_ef_pra_7 + nr_ef_civ_7
    nr_ef_8 = nr_ef_of_8 + nr_ef_sarg_8 + nr_ef_pra_8 + nr_ef_civ_8
    nr_ef_9 = nr_ef_of_9 + nr_ef_sarg_9 + nr_ef_pra_9 + nr_ef_civ_9
    nr_ef_10 = nr_ef_of_10 + nr_ef_sarg_10 + nr_ef_pra_10 + nr_ef_civ_10
    nr_ef_11 = nr_ef_of_11 + nr_ef_sarg_11 + nr_ef_pra_11 + nr_ef_civ_11
    nr_ef_12 = nr_ef_of_12 + nr_ef_sarg_12 + nr_ef_pra_12 + nr_ef_civ_12
    nr_ef_13 = nr_ef_of_13 + nr_ef_sarg_13 + nr_ef_pra_13 + nr_ef_civ_13
    nr_ef_14 = nr_ef_of_14 + nr_ef_sarg_14 + nr_ef_pra_14 + nr_ef_civ_14
    nr_ef_15 = nr_ef_of_15 + nr_ef_sarg_15 + nr_ef_pra_15 + nr_ef_civ_15
    nr_ef_16 = nr_ef_of_16 + nr_ef_sarg_16 + nr_ef_pra_16 + nr_ef_civ_16
    nr_ef_17 = nr_ef_of_17 + nr_ef_sarg_17 + nr_ef_pra_17 + nr_ef_civ_17
    nr_ef_18 = nr_ef_of_18 + nr_ef_sarg_18 + nr_ef_pra_18 + nr_ef_civ_18
    nr_ef_19 = nr_ef_of_19 + nr_ef_sarg_19 + nr_ef_pra_19 + nr_ef_civ_19
    nr_ef_20 = nr_ef_of_20 + nr_ef_sarg_20 + nr_ef_pra_20 + nr_ef_civ_20
    nr_ef_21 = nr_ef_of_21 + nr_ef_sarg_21 + nr_ef_pra_21 + nr_ef_civ_21
    nr_ef_22 = nr_ef_of_22 + nr_ef_sarg_22 + nr_ef_pra_22 + nr_ef_civ_22
    nr_ef_23 = nr_ef_of_23 + nr_ef_sarg_23 + nr_ef_pra_23 + nr_ef_civ_23
    nr_ef_24 = nr_ef_of_24 + nr_ef_sarg_24 + nr_ef_pra_24 + nr_ef_civ_24
    nr_ef_25 = nr_ef_of_25 + nr_ef_sarg_25 + nr_ef_pra_25 + nr_ef_civ_25
    nr_ef_26 = nr_ef_of_26 + nr_ef_sarg_26 + nr_ef_pra_26 + nr_ef_civ_26
    nr_ef_27 = nr_ef_of_27 + nr_ef_sarg_27 + nr_ef_pra_27 + nr_ef_civ_27
    nr_ef_28 = nr_ef_of_28 + nr_ef_sarg_28 + nr_ef_pra_28 + nr_ef_civ_28
    nr_ef_29 = nr_ef_of_29 + nr_ef_sarg_29 + nr_ef_pra_29 + nr_ef_civ_29
    nr_ef_30 = nr_ef_of_30 + nr_ef_sarg_30 + nr_ef_pra_30 + nr_ef_civ_30
    nr_ef_31 = nr_ef_of_31 + nr_ef_sarg_31 + nr_ef_pra_31 + nr_ef_civ_31

    nr_pre_1 = nr_pre_of_1 + nr_pre_sarg_1 + nr_pre_pra_1 + nr_pre_civ_1
    nr_pre_2 = nr_pre_of_2 + nr_pre_sarg_2 + nr_pre_pra_2 + nr_pre_civ_2
    nr_pre_3 = nr_pre_of_3 + nr_pre_sarg_3 + nr_pre_pra_3 + nr_pre_civ_3
    nr_pre_4 = nr_pre_of_4 + nr_pre_sarg_4 + nr_pre_pra_4 + nr_pre_civ_4
    nr_pre_5 = nr_pre_of_5 + nr_pre_sarg_5 + nr_pre_pra_5 + nr_pre_civ_5
    nr_pre_6 = nr_pre_of_6 + nr_pre_sarg_6 + nr_pre_pra_6 + nr_pre_civ_6
    nr_pre_7 = nr_pre_of_7 + nr_pre_sarg_7 + nr_pre_pra_7 + nr_pre_civ_7
    nr_pre_8 = nr_pre_of_8 + nr_pre_sarg_8 + nr_pre_pra_8 + nr_pre_civ_8
    nr_pre_9 = nr_pre_of_9 + nr_pre_sarg_9 + nr_pre_pra_9 + nr_pre_civ_9
    nr_pre_10 = nr_pre_of_10 + nr_pre_sarg_10 + nr_pre_pra_10 + nr_pre_civ_10
    nr_pre_11 = nr_pre_of_11 + nr_pre_sarg_11 + nr_pre_pra_11 + nr_pre_civ_11
    nr_pre_12 = nr_pre_of_12 + nr_pre_sarg_12 + nr_pre_pra_12 + nr_pre_civ_12
    nr_pre_13 = nr_pre_of_13 + nr_pre_sarg_13 + nr_pre_pra_13 + nr_pre_civ_13
    nr_pre_14 = nr_pre_of_14 + nr_pre_sarg_14 + nr_pre_pra_14 + nr_pre_civ_14
    nr_pre_15 = nr_pre_of_15 + nr_pre_sarg_15 + nr_pre_pra_15 + nr_pre_civ_15
    nr_pre_16 = nr_pre_of_16 + nr_pre_sarg_16 + nr_pre_pra_16 + nr_pre_civ_16
    nr_pre_17 = nr_pre_of_17 + nr_pre_sarg_17 + nr_pre_pra_17 + nr_pre_civ_17
    nr_pre_18 = nr_pre_of_18 + nr_pre_sarg_18 + nr_pre_pra_18 + nr_pre_civ_18
    nr_pre_19 = nr_pre_of_19 + nr_pre_sarg_19 + nr_pre_pra_19 + nr_pre_civ_19
    nr_pre_20 = nr_pre_of_20 + nr_pre_sarg_20 + nr_pre_pra_20 + nr_pre_civ_20
    nr_pre_21 = nr_pre_of_21 + nr_pre_sarg_21 + nr_pre_pra_21 + nr_pre_civ_21
    nr_pre_22 = nr_pre_of_22 + nr_pre_sarg_22 + nr_pre_pra_22 + nr_pre_civ_22
    nr_pre_23 = nr_pre_of_23 + nr_pre_sarg_23 + nr_pre_pra_23 + nr_pre_civ_23
    nr_pre_24 = nr_pre_of_24 + nr_pre_sarg_24 + nr_pre_pra_24 + nr_pre_civ_24
    nr_pre_25 = nr_pre_of_25 + nr_pre_sarg_25 + nr_pre_pra_25 + nr_pre_civ_25
    nr_pre_26 = nr_pre_of_26 + nr_pre_sarg_26 + nr_pre_pra_26 + nr_pre_civ_26
    nr_pre_27 = nr_pre_of_27 + nr_pre_sarg_27 + nr_pre_pra_27 + nr_pre_civ_27
    nr_pre_28 = nr_pre_of_28 + nr_pre_sarg_28 + nr_pre_pra_28 + nr_pre_civ_28
    nr_pre_29 = nr_pre_of_29 + nr_pre_sarg_29 + nr_pre_pra_29 + nr_pre_civ_29
    nr_pre_30 = nr_pre_of_30 + nr_pre_sarg_30 + nr_pre_pra_30 + nr_pre_civ_30
    nr_pre_31 = nr_pre_of_31 + nr_pre_sarg_31 + nr_pre_pra_31 + nr_pre_civ_31

    if nr_ef_1 > 0:
        rc_dia_1 = (nr_pre_1 / nr_ef_1) * 100
        rc_dia_2 = (nr_pre_2 / nr_ef_2) * 100
        rc_dia_3 = (nr_pre_3 / nr_ef_3) * 100
        rc_dia_4 = (nr_pre_4 / nr_ef_4) * 100
        rc_dia_5 = (nr_pre_5 / nr_ef_5) * 100
        rc_dia_6 = (nr_pre_6 / nr_ef_6) * 100
        rc_dia_7 = (nr_pre_7 / nr_ef_7) * 100
        rc_dia_8 = (nr_pre_8 / nr_ef_8) * 100
        rc_dia_9 = (nr_pre_9 / nr_ef_9) * 100
        rc_dia_10 = (nr_pre_10 / nr_ef_10) * 100
        rc_dia_11 = (nr_pre_11 / nr_ef_11) * 100
        rc_dia_12 = (nr_pre_12 / nr_ef_12) * 100
        rc_dia_13 = (nr_pre_13 / nr_ef_13) * 100
        rc_dia_14 = (nr_pre_14 / nr_ef_14) * 100
        rc_dia_15 = (nr_pre_15 / nr_ef_15) * 100
        rc_dia_16 = (nr_pre_16 / nr_ef_16) * 100
        rc_dia_17 = (nr_pre_17 / nr_ef_17) * 100
        rc_dia_18 = (nr_pre_18 / nr_ef_18) * 100
        rc_dia_19 = (nr_pre_19 / nr_ef_19) * 100
        rc_dia_20 = (nr_pre_20 / nr_ef_20) * 100
        rc_dia_21 = (nr_pre_21 / nr_ef_21) * 100
        rc_dia_22 = (nr_pre_22 / nr_ef_22) * 100
        rc_dia_23 = (nr_pre_23 / nr_ef_23) * 100
        rc_dia_24 = (nr_pre_24 / nr_ef_24) * 100
        rc_dia_25 = (nr_pre_25 / nr_ef_25) * 100
        rc_dia_26 = (nr_pre_26 / nr_ef_26) * 100
        rc_dia_27 = (nr_pre_27 / nr_ef_27) * 100
        rc_dia_28 = (nr_pre_28 / nr_ef_28) * 100
        rc_dia_29 = (nr_pre_29 / nr_ef_29) * 100
        rc_dia_30 = (nr_pre_30 / nr_ef_30) * 100
        rc_dia_31 = (nr_pre_31 / nr_ef_31) * 100
    else:
        rc_dia_1 = 0
        rc_dia_2 = 0
        rc_dia_3 = 0
        rc_dia_4 = 0
        rc_dia_5 = 0
        rc_dia_6 = 0
        rc_dia_7 = 0
        rc_dia_8 = 0
        rc_dia_9 = 0
        rc_dia_10 = 0
        rc_dia_11 = 0
        rc_dia_12 = 0
        rc_dia_13 = 0
        rc_dia_14 = 0
        rc_dia_15 = 0
        rc_dia_16 = 0
        rc_dia_17 = 0
        rc_dia_18 = 0
        rc_dia_19 = 0
        rc_dia_20 = 0
        rc_dia_21 = 0
        rc_dia_22 = 0
        rc_dia_23 = 0
        rc_dia_24 = 0
        rc_dia_25 = 0
        rc_dia_26 = 0
        rc_dia_27 = 0
        rc_dia_28 = 0
        rc_dia_29 = 0
        rc_dia_30 = 0
        rc_dia_31 = 0

    if janeiro == "Jan":
        planeamento_jan = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=1) |
             Q(data_hora_fim__month=1)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_jan = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if fevereiro == "Fev":
        planeamento_fev = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=2) |
             Q(data_hora_fim__month=2)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_fev = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if marco == "Mar":
        planeamento_mar = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=3) |
             Q(data_hora_fim__month=3)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_mar = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if abril == "Abr":
        planeamento_abr = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=4) |
             Q(data_hora_fim__month=4)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_abr = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if maio == "Mai":
        planeamento_mai = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=5) |
             Q(data_hora_fim__month=5)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_mai = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if junho == "Jun":
        planeamento_jun = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=6) |
             Q(data_hora_fim__month=6)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_jun = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if julho == "Jul":
        planeamento_jul = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=7) |
             Q(data_hora_fim__month=7)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_jul = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if agosto == "Ago":
        planeamento_ago = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=8) |
             Q(data_hora_fim__month=8)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_ago = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)
    if setembro == "Set":
        planeamento_set = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=9) |
             Q(data_hora_fim__month=9)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_set = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)
    if outubro == "Out":
        planeamento_out = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=10) |
             Q(data_hora_fim__month=10)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_out = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if novembro == "Nov":
        planeamento_nov = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=11) |
             Q(data_hora_fim__month=11)) &
            Q(data_hora_inicio__year=timezone.now().year) &
            Q(data_hora_fim__year=timezone.now().year)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_nov = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    if dezembro == "Dec":
        planeamento_dec = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) | Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
            (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=furr) | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sefurr) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop)) &
            Q(anulado=False) &
            (Q(artigo__codigo_artigo="FAAM") |
             Q(artigo__codigo_artigo="ACTM") |
             Q(artigo__codigo_artigo="FACM") |
             Q(artigo__codigo_artigo="FTSM") |
             Q(artigo__codigo_artigo="FAAC") |
             Q(artigo__codigo_artigo="FACC") |
             Q(artigo__codigo_artigo="FTSC")) &
            (Q(data_hora_inicio__month=12) & Q(data_hora_inicio__year=timezone.now().year) | Q(data_hora_fim__month=12) & Q(data_hora_fim__year=timezone.now().year))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        planeamento_dec = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)


    planeamento_null = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=0)

    percentagens = get_object_or_404(GestaoEfetivosPlaneamentoFeriasThresholds, id=1)

    form = GestaoEfetivosPlaneamentoFeriasThresholdsForm(request.POST or None, request.FILES or None, instance=percentagens)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, '')
        return HttpResponseRedirect(
            reverse("pesquisas_previsao_ferias_geral"))

    pessoas_vinculadas_previsao_semanal = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs_btm) |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctm) |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")) &
        (Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) |
         Q(user__pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)) &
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
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sesarg) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=asstec) |
         Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=assop))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    if janeiro == "Jan" or fevereiro == "Fev" or marco == "Mar" or abril == "Abr" or maio == "Mai" or junho == "Jun" or julho == "Jul" or agosto == "Ago" or setembro == "Set" or outubro == "Out" or novembro == "Nov" or dezembro == "Dec":
        meses = 1
    else:
        meses = 0



    context = {
        'pessoas_vinculadas_previsao_semanal': pessoas_vinculadas_previsao_semanal,

        'meses': meses,

        'form': form,

        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,

        'janeiro': janeiro,
        'fevereiro': fevereiro,
        'marco': marco,
        'abril': abril,
        'maio': maio,
        'junho': junho,
        'julho': julho,
        'agosto': agosto,
        'setembro': setembro,
        'outubro': outubro,
        'novembro': novembro,
        'dezembro': dezembro,

        'dia_1': dia_1,
        'dia_2': dia_2,
        'dia_3': dia_3,
        'dia_4': dia_4,
        'dia_5': dia_5,
        'dia_6': dia_6,
        'dia_7': dia_7,
        'dia_8': dia_8,
        'dia_9': dia_9,
        'dia_10': dia_10,
        'dia_11': dia_11,
        'dia_12': dia_12,
        'dia_13': dia_13,
        'dia_14': dia_14,
        'dia_15': dia_15,
        'dia_16': dia_16,
        'dia_17': dia_17,
        'dia_18': dia_18,
        'dia_19': dia_19,
        'dia_20': dia_20,
        'dia_21': dia_21,
        'dia_22': dia_22,
        'dia_23': dia_23,
        'dia_24': dia_24,
        'dia_25': dia_25,
        'dia_26': dia_26,
        'dia_27': dia_27,
        'dia_28': dia_28,
        'dia_29': dia_29,
        'dia_30': dia_30,
        'dia_31': dia_31,

        'ar_dia_1':ar_dia_1,
        'ar_dia_2':ar_dia_2,
        'ar_dia_3':ar_dia_3,
        'ar_dia_4':ar_dia_4,
        'ar_dia_5':ar_dia_5,
        'ar_dia_6':ar_dia_6,
        'ar_dia_7':ar_dia_7,
        'ar_dia_8':ar_dia_8,
        'ar_dia_9':ar_dia_9,
        'ar_dia_10':ar_dia_10,
        'ar_dia_11':ar_dia_11,
        'ar_dia_12':ar_dia_12,
        'ar_dia_13':ar_dia_13,
        'ar_dia_14':ar_dia_14,
        'ar_dia_15':ar_dia_15,
        'ar_dia_16':ar_dia_16,
        'ar_dia_17':ar_dia_17,
        'ar_dia_18':ar_dia_18,
        'ar_dia_19':ar_dia_19,
        'ar_dia_20':ar_dia_20,
        'ar_dia_21':ar_dia_21,
        'ar_dia_22':ar_dia_22,
        'ar_dia_23':ar_dia_23,
        'ar_dia_24':ar_dia_24,
        'ar_dia_25':ar_dia_25,
        'ar_dia_26':ar_dia_26,
        'ar_dia_27':ar_dia_27,
        'ar_dia_28':ar_dia_28,
        'ar_dia_29':ar_dia_29,
        'ar_dia_30':ar_dia_30,
        'ar_dia_31':ar_dia_31,


        'nr_ef_of_1': nr_ef_of_1,
        'nr_ef_of_2': nr_ef_of_2,
        'nr_ef_of_3': nr_ef_of_3,
        'nr_ef_of_4': nr_ef_of_4,
        'nr_ef_of_5': nr_ef_of_5,
        'nr_ef_of_6': nr_ef_of_6,
        'nr_ef_of_7': nr_ef_of_7,
        'nr_ef_of_8': nr_ef_of_8,
        'nr_ef_of_9': nr_ef_of_9,
        'nr_ef_of_10': nr_ef_of_10,
        'nr_ef_of_11': nr_ef_of_11,
        'nr_ef_of_12': nr_ef_of_12,
        'nr_ef_of_13': nr_ef_of_13,
        'nr_ef_of_14': nr_ef_of_14,
        'nr_ef_of_15': nr_ef_of_15,
        'nr_ef_of_16': nr_ef_of_16,
        'nr_ef_of_17': nr_ef_of_17,
        'nr_ef_of_18': nr_ef_of_18,
        'nr_ef_of_19': nr_ef_of_19,
        'nr_ef_of_20': nr_ef_of_20,
        'nr_ef_of_21': nr_ef_of_21,
        'nr_ef_of_22': nr_ef_of_22,
        'nr_ef_of_23': nr_ef_of_23,
        'nr_ef_of_24': nr_ef_of_24,
        'nr_ef_of_25': nr_ef_of_25,
        'nr_ef_of_26': nr_ef_of_26,
        'nr_ef_of_27': nr_ef_of_27,
        'nr_ef_of_28': nr_ef_of_28,
        'nr_ef_of_29': nr_ef_of_29,
        'nr_ef_of_30': nr_ef_of_30,
        'nr_ef_of_31': nr_ef_of_31,

        'nr_pre_of_1': nr_pre_of_1,
        'nr_pre_of_2': nr_pre_of_2,
        'nr_pre_of_3': nr_pre_of_3,
        'nr_pre_of_4': nr_pre_of_4,
        'nr_pre_of_5': nr_pre_of_5,
        'nr_pre_of_6': nr_pre_of_6,
        'nr_pre_of_7': nr_pre_of_7,
        'nr_pre_of_8': nr_pre_of_8,
        'nr_pre_of_9': nr_pre_of_9,
        'nr_pre_of_10': nr_pre_of_10,
        'nr_pre_of_11': nr_pre_of_11,
        'nr_pre_of_12': nr_pre_of_12,
        'nr_pre_of_13': nr_pre_of_13,
        'nr_pre_of_14': nr_pre_of_14,
        'nr_pre_of_15': nr_pre_of_15,
        'nr_pre_of_16': nr_pre_of_16,
        'nr_pre_of_17': nr_pre_of_17,
        'nr_pre_of_18': nr_pre_of_18,
        'nr_pre_of_19': nr_pre_of_19,
        'nr_pre_of_20': nr_pre_of_20,
        'nr_pre_of_21': nr_pre_of_21,
        'nr_pre_of_22': nr_pre_of_22,
        'nr_pre_of_23': nr_pre_of_23,
        'nr_pre_of_24': nr_pre_of_24,
        'nr_pre_of_25': nr_pre_of_25,
        'nr_pre_of_26': nr_pre_of_26,
        'nr_pre_of_27': nr_pre_of_27,
        'nr_pre_of_28': nr_pre_of_28,
        'nr_pre_of_29': nr_pre_of_29,
        'nr_pre_of_30': nr_pre_of_30,
        'nr_pre_of_31': nr_pre_of_31,

        'rc_of_dia_1': rc_of_dia_1,
        'rc_of_dia_2': rc_of_dia_2,
        'rc_of_dia_3': rc_of_dia_3,
        'rc_of_dia_4': rc_of_dia_4,
        'rc_of_dia_5': rc_of_dia_5,
        'rc_of_dia_6': rc_of_dia_6,
        'rc_of_dia_7': rc_of_dia_7,
        'rc_of_dia_8': rc_of_dia_8,
        'rc_of_dia_9': rc_of_dia_9,
        'rc_of_dia_10': rc_of_dia_10,
        'rc_of_dia_11': rc_of_dia_11,
        'rc_of_dia_12': rc_of_dia_12,
        'rc_of_dia_13': rc_of_dia_13,
        'rc_of_dia_14': rc_of_dia_14,
        'rc_of_dia_15': rc_of_dia_15,
        'rc_of_dia_16': rc_of_dia_16,
        'rc_of_dia_17': rc_of_dia_17,
        'rc_of_dia_18': rc_of_dia_18,
        'rc_of_dia_19': rc_of_dia_19,
        'rc_of_dia_20': rc_of_dia_20,
        'rc_of_dia_21': rc_of_dia_21,
        'rc_of_dia_22': rc_of_dia_22,
        'rc_of_dia_23': rc_of_dia_23,
        'rc_of_dia_24': rc_of_dia_24,
        'rc_of_dia_25': rc_of_dia_25,
        'rc_of_dia_26': rc_of_dia_26,
        'rc_of_dia_27': rc_of_dia_27,
        'rc_of_dia_28': rc_of_dia_28,
        'rc_of_dia_29': rc_of_dia_29,
        'rc_of_dia_30': rc_of_dia_30,
        'rc_of_dia_31': rc_of_dia_31,


        'nr_ef_sarg_1': nr_ef_sarg_1,
        'nr_ef_sarg_2': nr_ef_sarg_2,
        'nr_ef_sarg_3': nr_ef_sarg_3,
        'nr_ef_sarg_4': nr_ef_sarg_4,
        'nr_ef_sarg_5': nr_ef_sarg_5,
        'nr_ef_sarg_6': nr_ef_sarg_6,
        'nr_ef_sarg_7': nr_ef_sarg_7,
        'nr_ef_sarg_8': nr_ef_sarg_8,
        'nr_ef_sarg_9': nr_ef_sarg_9,
        'nr_ef_sarg_10': nr_ef_sarg_10,
        'nr_ef_sarg_11': nr_ef_sarg_11,
        'nr_ef_sarg_12': nr_ef_sarg_12,
        'nr_ef_sarg_13': nr_ef_sarg_13,
        'nr_ef_sarg_14': nr_ef_sarg_14,
        'nr_ef_sarg_15': nr_ef_sarg_15,
        'nr_ef_sarg_16': nr_ef_sarg_16,
        'nr_ef_sarg_17': nr_ef_sarg_17,
        'nr_ef_sarg_18': nr_ef_sarg_18,
        'nr_ef_sarg_19': nr_ef_sarg_19,
        'nr_ef_sarg_20': nr_ef_sarg_20,
        'nr_ef_sarg_21': nr_ef_sarg_21,
        'nr_ef_sarg_22': nr_ef_sarg_22,
        'nr_ef_sarg_23': nr_ef_sarg_23,
        'nr_ef_sarg_24': nr_ef_sarg_24,
        'nr_ef_sarg_25': nr_ef_sarg_25,
        'nr_ef_sarg_26': nr_ef_sarg_26,
        'nr_ef_sarg_27': nr_ef_sarg_27,
        'nr_ef_sarg_28': nr_ef_sarg_28,
        'nr_ef_sarg_29': nr_ef_sarg_29,
        'nr_ef_sarg_30': nr_ef_sarg_30,
        'nr_ef_sarg_31': nr_ef_sarg_31,

        'nr_pre_sarg_1': nr_pre_sarg_1,
        'nr_pre_sarg_2': nr_pre_sarg_2,
        'nr_pre_sarg_3': nr_pre_sarg_3,
        'nr_pre_sarg_4': nr_pre_sarg_4,
        'nr_pre_sarg_5': nr_pre_sarg_5,
        'nr_pre_sarg_6': nr_pre_sarg_6,
        'nr_pre_sarg_7': nr_pre_sarg_7,
        'nr_pre_sarg_8': nr_pre_sarg_8,
        'nr_pre_sarg_9': nr_pre_sarg_9,
        'nr_pre_sarg_10': nr_pre_sarg_10,
        'nr_pre_sarg_11': nr_pre_sarg_11,
        'nr_pre_sarg_12': nr_pre_sarg_12,
        'nr_pre_sarg_13': nr_pre_sarg_13,
        'nr_pre_sarg_14': nr_pre_sarg_14,
        'nr_pre_sarg_15': nr_pre_sarg_15,
        'nr_pre_sarg_16': nr_pre_sarg_16,
        'nr_pre_sarg_17': nr_pre_sarg_17,
        'nr_pre_sarg_18': nr_pre_sarg_18,
        'nr_pre_sarg_19': nr_pre_sarg_19,
        'nr_pre_sarg_20': nr_pre_sarg_20,
        'nr_pre_sarg_21': nr_pre_sarg_21,
        'nr_pre_sarg_22': nr_pre_sarg_22,
        'nr_pre_sarg_23': nr_pre_sarg_23,
        'nr_pre_sarg_24': nr_pre_sarg_24,
        'nr_pre_sarg_25': nr_pre_sarg_25,
        'nr_pre_sarg_26': nr_pre_sarg_26,
        'nr_pre_sarg_27': nr_pre_sarg_27,
        'nr_pre_sarg_28': nr_pre_sarg_28,
        'nr_pre_sarg_29': nr_pre_sarg_29,
        'nr_pre_sarg_30': nr_pre_sarg_30,
        'nr_pre_sarg_31': nr_pre_sarg_31,

        'rc_sarg_dia_1': rc_sarg_dia_1,
        'rc_sarg_dia_2': rc_sarg_dia_2,
        'rc_sarg_dia_3': rc_sarg_dia_3,
        'rc_sarg_dia_4': rc_sarg_dia_4,
        'rc_sarg_dia_5': rc_sarg_dia_5,
        'rc_sarg_dia_6': rc_sarg_dia_6,
        'rc_sarg_dia_7': rc_sarg_dia_7,
        'rc_sarg_dia_8': rc_sarg_dia_8,
        'rc_sarg_dia_9': rc_sarg_dia_9,
        'rc_sarg_dia_10': rc_sarg_dia_10,
        'rc_sarg_dia_11': rc_sarg_dia_11,
        'rc_sarg_dia_12': rc_sarg_dia_12,
        'rc_sarg_dia_13': rc_sarg_dia_13,
        'rc_sarg_dia_14': rc_sarg_dia_14,
        'rc_sarg_dia_15': rc_sarg_dia_15,
        'rc_sarg_dia_16': rc_sarg_dia_16,
        'rc_sarg_dia_17': rc_sarg_dia_17,
        'rc_sarg_dia_18': rc_sarg_dia_18,
        'rc_sarg_dia_19': rc_sarg_dia_19,
        'rc_sarg_dia_20': rc_sarg_dia_20,
        'rc_sarg_dia_21': rc_sarg_dia_21,
        'rc_sarg_dia_22': rc_sarg_dia_22,
        'rc_sarg_dia_23': rc_sarg_dia_23,
        'rc_sarg_dia_24': rc_sarg_dia_24,
        'rc_sarg_dia_25': rc_sarg_dia_25,
        'rc_sarg_dia_26': rc_sarg_dia_26,
        'rc_sarg_dia_27': rc_sarg_dia_27,
        'rc_sarg_dia_28': rc_sarg_dia_28,
        'rc_sarg_dia_29': rc_sarg_dia_29,
        'rc_sarg_dia_30': rc_sarg_dia_30,
        'rc_sarg_dia_31': rc_sarg_dia_31,


        'nr_ef_pra_1': nr_ef_pra_1,
        'nr_ef_pra_2': nr_ef_pra_2,
        'nr_ef_pra_3': nr_ef_pra_3,
        'nr_ef_pra_4': nr_ef_pra_4,
        'nr_ef_pra_5': nr_ef_pra_5,
        'nr_ef_pra_6': nr_ef_pra_6,
        'nr_ef_pra_7': nr_ef_pra_7,
        'nr_ef_pra_8': nr_ef_pra_8,
        'nr_ef_pra_9': nr_ef_pra_9,
        'nr_ef_pra_10': nr_ef_pra_10,
        'nr_ef_pra_11': nr_ef_pra_11,
        'nr_ef_pra_12': nr_ef_pra_12,
        'nr_ef_pra_13': nr_ef_pra_13,
        'nr_ef_pra_14': nr_ef_pra_14,
        'nr_ef_pra_15': nr_ef_pra_15,
        'nr_ef_pra_16': nr_ef_pra_16,
        'nr_ef_pra_17': nr_ef_pra_17,
        'nr_ef_pra_18': nr_ef_pra_18,
        'nr_ef_pra_19': nr_ef_pra_19,
        'nr_ef_pra_20': nr_ef_pra_20,
        'nr_ef_pra_21': nr_ef_pra_21,
        'nr_ef_pra_22': nr_ef_pra_22,
        'nr_ef_pra_23': nr_ef_pra_23,
        'nr_ef_pra_24': nr_ef_pra_24,
        'nr_ef_pra_25': nr_ef_pra_25,
        'nr_ef_pra_26': nr_ef_pra_26,
        'nr_ef_pra_27': nr_ef_pra_27,
        'nr_ef_pra_28': nr_ef_pra_28,
        'nr_ef_pra_29': nr_ef_pra_29,
        'nr_ef_pra_30': nr_ef_pra_30,
        'nr_ef_pra_31': nr_ef_pra_31,

        'nr_pre_pra_1': nr_pre_pra_1,
        'nr_pre_pra_2': nr_pre_pra_2,
        'nr_pre_pra_3': nr_pre_pra_3,
        'nr_pre_pra_4': nr_pre_pra_4,
        'nr_pre_pra_5': nr_pre_pra_5,
        'nr_pre_pra_6': nr_pre_pra_6,
        'nr_pre_pra_7': nr_pre_pra_7,
        'nr_pre_pra_8': nr_pre_pra_8,
        'nr_pre_pra_9': nr_pre_pra_9,
        'nr_pre_pra_10': nr_pre_pra_10,
        'nr_pre_pra_11': nr_pre_pra_11,
        'nr_pre_pra_12': nr_pre_pra_12,
        'nr_pre_pra_13': nr_pre_pra_13,
        'nr_pre_pra_14': nr_pre_pra_14,
        'nr_pre_pra_15': nr_pre_pra_15,
        'nr_pre_pra_16': nr_pre_pra_16,
        'nr_pre_pra_17': nr_pre_pra_17,
        'nr_pre_pra_18': nr_pre_pra_18,
        'nr_pre_pra_19': nr_pre_pra_19,
        'nr_pre_pra_20': nr_pre_pra_20,
        'nr_pre_pra_21': nr_pre_pra_21,
        'nr_pre_pra_22': nr_pre_pra_22,
        'nr_pre_pra_23': nr_pre_pra_23,
        'nr_pre_pra_24': nr_pre_pra_24,
        'nr_pre_pra_25': nr_pre_pra_25,
        'nr_pre_pra_26': nr_pre_pra_26,
        'nr_pre_pra_27': nr_pre_pra_27,
        'nr_pre_pra_28': nr_pre_pra_28,
        'nr_pre_pra_29': nr_pre_pra_29,
        'nr_pre_pra_30': nr_pre_pra_30,
        'nr_pre_pra_31': nr_pre_pra_31,

        'rc_pra_dia_1': rc_pra_dia_1,
        'rc_pra_dia_2': rc_pra_dia_2,
        'rc_pra_dia_3': rc_pra_dia_3,
        'rc_pra_dia_4': rc_pra_dia_4,
        'rc_pra_dia_5': rc_pra_dia_5,
        'rc_pra_dia_6': rc_pra_dia_6,
        'rc_pra_dia_7': rc_pra_dia_7,
        'rc_pra_dia_8': rc_pra_dia_8,
        'rc_pra_dia_9': rc_pra_dia_9,
        'rc_pra_dia_10': rc_pra_dia_10,
        'rc_pra_dia_11': rc_pra_dia_11,
        'rc_pra_dia_12': rc_pra_dia_12,
        'rc_pra_dia_13': rc_pra_dia_13,
        'rc_pra_dia_14': rc_pra_dia_14,
        'rc_pra_dia_15': rc_pra_dia_15,
        'rc_pra_dia_16': rc_pra_dia_16,
        'rc_pra_dia_17': rc_pra_dia_17,
        'rc_pra_dia_18': rc_pra_dia_18,
        'rc_pra_dia_19': rc_pra_dia_19,
        'rc_pra_dia_20': rc_pra_dia_20,
        'rc_pra_dia_21': rc_pra_dia_21,
        'rc_pra_dia_22': rc_pra_dia_22,
        'rc_pra_dia_23': rc_pra_dia_23,
        'rc_pra_dia_24': rc_pra_dia_24,
        'rc_pra_dia_25': rc_pra_dia_25,
        'rc_pra_dia_26': rc_pra_dia_26,
        'rc_pra_dia_27': rc_pra_dia_27,
        'rc_pra_dia_28': rc_pra_dia_28,
        'rc_pra_dia_29': rc_pra_dia_29,
        'rc_pra_dia_30': rc_pra_dia_30,
        'rc_pra_dia_31': rc_pra_dia_31,


        'nr_ef_civ_1': nr_ef_civ_1,
        'nr_ef_civ_2': nr_ef_civ_2,
        'nr_ef_civ_3': nr_ef_civ_3,
        'nr_ef_civ_4': nr_ef_civ_4,
        'nr_ef_civ_5': nr_ef_civ_5,
        'nr_ef_civ_6': nr_ef_civ_6,
        'nr_ef_civ_7': nr_ef_civ_7,
        'nr_ef_civ_8': nr_ef_civ_8,
        'nr_ef_civ_9': nr_ef_civ_9,
        'nr_ef_civ_10': nr_ef_civ_10,
        'nr_ef_civ_11': nr_ef_civ_11,
        'nr_ef_civ_12': nr_ef_civ_12,
        'nr_ef_civ_13': nr_ef_civ_13,
        'nr_ef_civ_14': nr_ef_civ_14,
        'nr_ef_civ_15': nr_ef_civ_15,
        'nr_ef_civ_16': nr_ef_civ_16,
        'nr_ef_civ_17': nr_ef_civ_17,
        'nr_ef_civ_18': nr_ef_civ_18,
        'nr_ef_civ_19': nr_ef_civ_19,
        'nr_ef_civ_20': nr_ef_civ_20,
        'nr_ef_civ_21': nr_ef_civ_21,
        'nr_ef_civ_22': nr_ef_civ_22,
        'nr_ef_civ_23': nr_ef_civ_23,
        'nr_ef_civ_24': nr_ef_civ_24,
        'nr_ef_civ_25': nr_ef_civ_25,
        'nr_ef_civ_26': nr_ef_civ_26,
        'nr_ef_civ_27': nr_ef_civ_27,
        'nr_ef_civ_28': nr_ef_civ_28,
        'nr_ef_civ_29': nr_ef_civ_29,
        'nr_ef_civ_30': nr_ef_civ_30,
        'nr_ef_civ_31': nr_ef_civ_31,

        'nr_pre_civ_1': nr_pre_civ_1,
        'nr_pre_civ_2': nr_pre_civ_2,
        'nr_pre_civ_3': nr_pre_civ_3,
        'nr_pre_civ_4': nr_pre_civ_4,
        'nr_pre_civ_5': nr_pre_civ_5,
        'nr_pre_civ_6': nr_pre_civ_6,
        'nr_pre_civ_7': nr_pre_civ_7,
        'nr_pre_civ_8': nr_pre_civ_8,
        'nr_pre_civ_9': nr_pre_civ_9,
        'nr_pre_civ_10': nr_pre_civ_10,
        'nr_pre_civ_11': nr_pre_civ_11,
        'nr_pre_civ_12': nr_pre_civ_12,
        'nr_pre_civ_13': nr_pre_civ_13,
        'nr_pre_civ_14': nr_pre_civ_14,
        'nr_pre_civ_15': nr_pre_civ_15,
        'nr_pre_civ_16': nr_pre_civ_16,
        'nr_pre_civ_17': nr_pre_civ_17,
        'nr_pre_civ_18': nr_pre_civ_18,
        'nr_pre_civ_19': nr_pre_civ_19,
        'nr_pre_civ_20': nr_pre_civ_20,
        'nr_pre_civ_21': nr_pre_civ_21,
        'nr_pre_civ_22': nr_pre_civ_22,
        'nr_pre_civ_23': nr_pre_civ_23,
        'nr_pre_civ_24': nr_pre_civ_24,
        'nr_pre_civ_25': nr_pre_civ_25,
        'nr_pre_civ_26': nr_pre_civ_26,
        'nr_pre_civ_27': nr_pre_civ_27,
        'nr_pre_civ_28': nr_pre_civ_28,
        'nr_pre_civ_29': nr_pre_civ_29,
        'nr_pre_civ_30': nr_pre_civ_30,
        'nr_pre_civ_31': nr_pre_civ_31,

        'rc_civ_dia_1': rc_civ_dia_1,
        'rc_civ_dia_2': rc_civ_dia_2,
        'rc_civ_dia_3': rc_civ_dia_3,
        'rc_civ_dia_4': rc_civ_dia_4,
        'rc_civ_dia_5': rc_civ_dia_5,
        'rc_civ_dia_6': rc_civ_dia_6,
        'rc_civ_dia_7': rc_civ_dia_7,
        'rc_civ_dia_8': rc_civ_dia_8,
        'rc_civ_dia_9': rc_civ_dia_9,
        'rc_civ_dia_10': rc_civ_dia_10,
        'rc_civ_dia_11': rc_civ_dia_11,
        'rc_civ_dia_12': rc_civ_dia_12,
        'rc_civ_dia_13': rc_civ_dia_13,
        'rc_civ_dia_14': rc_civ_dia_14,
        'rc_civ_dia_15': rc_civ_dia_15,
        'rc_civ_dia_16': rc_civ_dia_16,
        'rc_civ_dia_17': rc_civ_dia_17,
        'rc_civ_dia_18': rc_civ_dia_18,
        'rc_civ_dia_19': rc_civ_dia_19,
        'rc_civ_dia_20': rc_civ_dia_20,
        'rc_civ_dia_21': rc_civ_dia_21,
        'rc_civ_dia_22': rc_civ_dia_22,
        'rc_civ_dia_23': rc_civ_dia_23,
        'rc_civ_dia_24': rc_civ_dia_24,
        'rc_civ_dia_25': rc_civ_dia_25,
        'rc_civ_dia_26': rc_civ_dia_26,
        'rc_civ_dia_27': rc_civ_dia_27,
        'rc_civ_dia_28': rc_civ_dia_28,
        'rc_civ_dia_29': rc_civ_dia_29,
        'rc_civ_dia_30': rc_civ_dia_30,
        'rc_civ_dia_31': rc_civ_dia_31,

        'nr_pre_1': nr_pre_1,
        'nr_pre_2': nr_pre_2,
        'nr_pre_3': nr_pre_3,
        'nr_pre_4': nr_pre_4,
        'nr_pre_5': nr_pre_5,
        'nr_pre_6': nr_pre_6,
        'nr_pre_7': nr_pre_7,
        'nr_pre_8': nr_pre_8,
        'nr_pre_9': nr_pre_9,
        'nr_pre_10': nr_pre_10,
        'nr_pre_11': nr_pre_11,
        'nr_pre_12': nr_pre_12,
        'nr_pre_13': nr_pre_13,
        'nr_pre_14': nr_pre_14,
        'nr_pre_15': nr_pre_15,
        'nr_pre_16': nr_pre_16,
        'nr_pre_17': nr_pre_17,
        'nr_pre_18': nr_pre_18,
        'nr_pre_19': nr_pre_19,
        'nr_pre_20': nr_pre_20,
        'nr_pre_21': nr_pre_21,
        'nr_pre_22': nr_pre_22,
        'nr_pre_23': nr_pre_23,
        'nr_pre_24': nr_pre_24,
        'nr_pre_25': nr_pre_25,
        'nr_pre_26': nr_pre_26,
        'nr_pre_27': nr_pre_27,
        'nr_pre_28': nr_pre_28,
        'nr_pre_29': nr_pre_29,
        'nr_pre_30': nr_pre_30,
        'nr_pre_31': nr_pre_31,

        'rc_dia_1': rc_dia_1,
        'rc_dia_2': rc_dia_2,
        'rc_dia_3': rc_dia_3,
        'rc_dia_4': rc_dia_4,
        'rc_dia_5': rc_dia_5,
        'rc_dia_6': rc_dia_6,
        'rc_dia_7': rc_dia_7,
        'rc_dia_8': rc_dia_8,
        'rc_dia_9': rc_dia_9,
        'rc_dia_10': rc_dia_10,
        'rc_dia_11': rc_dia_11,
        'rc_dia_12': rc_dia_12,
        'rc_dia_13': rc_dia_13,
        'rc_dia_14': rc_dia_14,
        'rc_dia_15': rc_dia_15,
        'rc_dia_16': rc_dia_16,
        'rc_dia_17': rc_dia_17,
        'rc_dia_18': rc_dia_18,
        'rc_dia_19': rc_dia_19,
        'rc_dia_20': rc_dia_20,
        'rc_dia_21': rc_dia_21,
        'rc_dia_22': rc_dia_22,
        'rc_dia_23': rc_dia_23,
        'rc_dia_24': rc_dia_24,
        'rc_dia_25': rc_dia_25,
        'rc_dia_26': rc_dia_26,
        'rc_dia_27': rc_dia_27,
        'rc_dia_28': rc_dia_28,
        'rc_dia_29': rc_dia_29,
        'rc_dia_30': rc_dia_30,
        'rc_dia_31': rc_dia_31,

        'bissexto': bissexto,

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
        'organico_sim': organico_sim,
        'organico_nao': organico_nao,

        'feriados': feriados,

        'planeamento_jan': planeamento_jan,
        'planeamento_fev': planeamento_fev,
        'planeamento_mar': planeamento_mar,
        'planeamento_abr': planeamento_abr,
        'planeamento_mai': planeamento_mai,
        'planeamento_jun': planeamento_jun,
        'planeamento_jul': planeamento_jul,
        'planeamento_ago': planeamento_ago,
        'planeamento_set': planeamento_set,
        'planeamento_out': planeamento_out,
        'planeamento_nov': planeamento_nov,
        'planeamento_dec': planeamento_dec,
        'planeamento_null': planeamento_null,
        'nr_ef_27': nr_ef_27,

    }

    return render(request, 'gestao/pesquisas/previsao_efetivo/ferias/geral_secform_nominal.html', context)
