from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q


# EFM - PAFs
@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_paf(request):
    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        if get_ano.isdigit():
            ano_escolhido = get_ano
            ano_escolhido_show = int(get_ano)
        else:
            ano_escolhido = int(timezone.now().year)
            ano_escolhido_show = timezone.now().year
    else:
        ano_escolhido = int(timezone.now().year)
        ano_escolhido_show = timezone.now().year

    get_semestre = request.GET.get('get_semestre')

    if get_semestre != '' and get_semestre is not None:
        if get_semestre.isdigit():
            semestre_escolhido = get_semestre
        else:
            semestre_escolhido = '1'
    else:
        semestre_escolhido = '1'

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

    get_ctmap_btm = request.GET.get('get_ctmap_btm')

    if get_ctmap_btm != '' and get_ctmap_btm is not None:
        ctmap_btm = 'BTm/CCS'
    else:
        ctmap_btm = 'NBTm/CCS'

    get_ctm = request.GET.get('get_ctm')

    if get_ctm != '' and get_ctm is not None:
        ctm = 'BTm/CTm'
    else:
        ctm = 'NBTm/CTm'

    get_ctmap = request.GET.get('get_ctmap')

    if get_ctmap != '' and get_ctmap is not None:
        ctmap = 'BTm/CTmAp'
    else:
        ctmap = 'BTm/CTmAp'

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

    if cbadj == 'CbAdj' or prcb == '1Cb' or secb == '2Cb' or sold == 'Sold':
        pracas_ou = 1
    else:
        pracas_ou = 0

    if cbadj == 'CbAdj' and prcb == '1Cb' and secb == '2Cb' and sold == 'Sold':
        pracas_e = 1
    else:
        pracas_e = 0

    if ccs == "CCS" or compge == "CompGE" or ctmap_btm == "BTm/CCS" or ctm == "BTm/CTm" or ctmap == "CTmAp" or cor == "Cor" or tcor == "TCor" or maj == "Maj" or cap == "Cap" or ten == "Ten" or alf == "Alf" or aspof == "AspOf" or smor == "SMor" or sch == "SCh" or saj == "SAj" or prsarg == "1Sarg" or sesarg == "2Sarg" or furr == "Furr" or sefurr == "2Furr" or cbadj == "CbAdj" or prcb == "1Cb" or secb == "2Cb" or sold == "Sold":
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ccs) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=compge) |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura=ctmap_btm) |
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
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=cbadj) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=prcb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=secb) |
             Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura=sold))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(user=0)

    context = {
        'ano_escolhido': ano_escolhido,
        'ano_escolhido_show': ano_escolhido_show,
        'semestre_escolhido': semestre_escolhido,
        'pessoas_vinculadas': pessoas_vinculadas,

        'oficiais_ou': oficiais_ou,
        'oficiais_e': oficiais_e,
        'sargentos_ou': sargentos_ou,
        'sargentos_e': sargentos_e,
        'pracas_ou': pracas_ou,
        'pracas_e': pracas_e,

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

        'ccs': ccs,
        'compge': compge,
        'ctmap_btm': ctmap_btm,
        'ctm': ctm,
        'ctmap': ctmap,
    }

    return render(request, 'gestao/btm/ctmap/secretaria/gestao_efetivos/paf/lista.html', context)


# EFM - PAFs - Adicionar Controlo
@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_paf_individual_adicionar(request, pk=None):
    user = get_object_or_404(User, id=pk)

    form = PessoaVinculadaGestaoPAFForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Controlo adicionado com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_ctmap_secretaria_gestao_paf"))

    context = {
        "user": user,
        "form": form,
    }

    return render(request, 'gestao/btm/ctmap/secretaria/gestao_efetivos/paf/adicionar.html', context)


# EFM - PAFs - Editar Controlo
@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_paf_individual_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, id=pkk, user_id=pk)
    form = PessoaVinculadaGestaoPAFForm(request.POST or None, request.FILES or None, instance=paf)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Controlo editado com sucesso!')
        return HttpResponseRedirect(
            reverse("btm_ctmap_secretaria_gestao_paf"))

    context = {
        "user": user,
        "form": form,
    }

    return render(request, 'gestao/btm/ctmap/secretaria/gestao_efetivos/paf/editar.html', context)
