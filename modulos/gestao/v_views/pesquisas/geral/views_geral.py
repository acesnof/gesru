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


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral, login_url='/acesso_negado/')
def pesquisas_geral_imprimir(request):
    rtm = 1
    ccs = 0
    compge = 0
    btm = 0
    btm_ccs = 0
    btm_ctm = 0
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_gmp_agpsp = request.GET.get('get_gmp_agpsp')

    if get_gmp_agpsp != '' and get_gmp_agpsp is not None:
        gmp_agpsp = 1
    else:
        gmp_agpsp = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    get_estatuto_trab_estudante = request.GET.get('get_estatuto_trab_estudante')

    if get_estatuto_trab_estudante != '' and get_estatuto_trab_estudante is not None:
        estatuto_trab_estudante = 1
    else:
        estatuto_trab_estudante = 0

    get_hab_literarias = request.GET.get('get_hab_literarias')

    if get_hab_literarias != '' and get_hab_literarias is not None:
        hab_literarias = 1
    else:
        hab_literarias = 0

    get_nr_ordem = request.GET.get('get_nr_ordem')

    if get_nr_ordem != '' and get_nr_ordem is not None:
        nr_ordem = 1
    else:
        nr_ordem = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'gmp_agpsp': gmp_agpsp,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
        'estatuto_trab_estudante': estatuto_trab_estudante,
        'hab_literarias': hab_literarias,
        'nr_ordem': nr_ordem,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_ccs, login_url='/acesso_negado/')
def pesquisas_geral_ccs_imprimir(request):
    rtm = 0
    ccs = 1
    compge = 0
    btm = 0
    btm_ccs = 0
    btm_ctm = 0
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_compge, login_url='/acesso_negado/')
def pesquisas_geral_compge_imprimir(request):
    rtm = 0
    ccs = 0
    compge = 1
    btm = 0
    btm_ccs = 0
    btm_ctm = 0
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm, login_url='/acesso_negado/')
def pesquisas_geral_btm_imprimir(request):
    rtm = 0
    ccs = 0
    compge = 0
    btm = 1
    btm_ccs = 0
    btm_ctm = 0
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ccs, login_url='/acesso_negado/')
def pesquisas_geral_btm_ccs_imprimir(request):
    rtm = 0
    ccs = 0
    compge = 0
    btm = 0
    btm_ccs = 1
    btm_ctm = 0
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ctm, login_url='/acesso_negado/')
def pesquisas_geral_btm_ctm_imprimir(request):
    rtm = 0
    ccs = 0
    compge = 0
    btm = 0
    btm_ccs = 0
    btm_ctm = 1
    btm_ctmap = 0

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ctmap, login_url='/acesso_negado/')
def pesquisas_geral_btm_ctmap_imprimir(request):
    rtm = 0
    ccs = 0
    compge = 0
    btm = 0
    btm_ccs = 0
    btm_ctm = 0
    btm_ctmap = 1

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    get_foto = request.GET.get('get_foto')

    if get_foto != '' and get_foto is not None:
        foto = 1
    else:
        foto = 0

    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = 1
    else:
        nim = 0

    get_posto = request.GET.get('get_posto')

    if get_posto != '' and get_posto is not None:
        posto = 1
    else:
        posto = 0

    get_nome = request.GET.get('get_nome')

    if get_nome != '' and get_nome is not None:
        nome = 1
    else:
        nome = 0

    get_regime = request.GET.get('get_regime')

    if get_regime != '' and get_regime is not None:
        regime = 1
    else:
        regime = 0

    get_qualificacao = request.GET.get('get_qualificacao')

    if get_qualificacao != '' and get_qualificacao is not None:
        qualificacao = 1
    else:
        qualificacao = 0

    get_subunidade = request.GET.get('get_subunidade')

    if get_subunidade != '' and get_subunidade is not None:
        subunidade = 1
    else:
        subunidade = 0

    get_funcao_organica = request.GET.get('get_funcao_organica')

    if get_funcao_organica != '' and get_funcao_organica is not None:
        funcao_organica = 1
    else:
        funcao_organica = 0

    get_impedimento = request.GET.get('get_impedimento')

    if get_impedimento != '' and get_impedimento is not None:
        impedimento = 1
    else:
        impedimento = 0

    get_morada = request.GET.get('get_morada')

    if get_morada != '' and get_morada is not None:
        morada = 1
    else:
        morada = 0

    get_telemovel_telefone = request.GET.get('get_telemovel_telefone')

    if get_telemovel_telefone != '' and get_telemovel_telefone is not None:
        tel_telefone = 1
    else:
        tel_telefone = 0

    get_email = request.GET.get('get_email')

    if get_email != '' and get_email is not None:
        email = 1
    else:
        email = 0

    get_cc = request.GET.get('get_cc')

    if get_cc != '' and get_cc is not None:
        cc = 1
    else:
        cc = 0

    get_id_fiscal = request.GET.get('get_id_fiscal')

    if get_id_fiscal != '' and get_id_fiscal is not None:
        id_fiscal = 1
    else:
        id_fiscal = 0

    get_seg_social = request.GET.get('get_seg_social')

    if get_seg_social != '' and get_seg_social is not None:
        seg_social = 1
    else:
        seg_social = 0

    get_utente = request.GET.get('get_utente')

    if get_utente != '' and get_utente is not None:
        utente = 1
    else:
        utente = 0

    get_data_nascimento = request.GET.get('get_data_nascimento')

    if get_data_nascimento != '' and get_data_nascimento is not None:
        data_nascimento = 1
    else:
        data_nascimento = 0

    get_bim_cim = request.GET.get('get_bim_cim')

    if get_bim_cim != '' and get_bim_cim is not None:
        bim_cim = 1
    else:
        bim_cim = 0

    get_adm = request.GET.get('get_adm')

    if get_adm != '' and get_adm is not None:
        adm = 1
    else:
        adm = 0

    get_carta_conducao_militar = request.GET.get('get_carta_conducao_militar')

    if get_carta_conducao_militar != '' and get_carta_conducao_militar is not None:
        carta_conducao_militar = 1
    else:
        carta_conducao_militar = 0

    get_carta_conducao_civil = request.GET.get('get_carta_conducao_civil')

    if get_carta_conducao_civil != '' and get_carta_conducao_civil is not None:
        carta_conducao_civil = 1
    else:
        carta_conducao_civil = 0

    get_aniversarios = request.GET.get('get_aniversarios')

    if get_aniversarios != '' and get_aniversarios is not None:
        aniversarios = 1
    else:
        aniversarios = 0

    get_lista_cat_cartas_conducao = request.GET.get('get_lista_cat_cartas_conducao')

    if get_lista_cat_cartas_conducao != '' and get_lista_cat_cartas_conducao is not None:
        lista_cat_cartas_conducao = 1
    else:
        lista_cat_cartas_conducao = 0

    if aniversarios == 1:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
            'user__pessoa_vinculada_naturalidade__data_nascimento__month',
            'user__pessoa_vinculada_naturalidade__data_nascimento__day')
    else:
        pessoas_vinculadas = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        'rtm': rtm,
        'ccs': ccs,
        'compge': compge,
        'btm': btm,
        'btm_ccs': btm_ccs,
        'btm_ctm': btm_ctm,
        'btm_ctmap': btm_ctmap,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'funcoes_organicas': funcoes_organicas,
        'foto': foto,
        'nim': nim,
        'posto': posto,
        'nome': nome,
        'regime': regime,
        'qualificacao': qualificacao,
        'subunidade': subunidade,
        'funcao_organica': funcao_organica,
        'impedimento': impedimento,
        'morada': morada,
        'tel_telefone': tel_telefone,
        'email': email,
        'cc': cc,
        'id_fiscal': id_fiscal,
        'seg_social': seg_social,
        'utente': utente,
        'data_nascimento': data_nascimento,
        'aniversarios': aniversarios,
        'bim_cim': bim_cim,
        'adm': adm,
        'carta_conducao_militar': carta_conducao_militar,
        'carta_conducao_civil': carta_conducao_civil,
        'lista_cat_cartas_conducao': lista_cat_cartas_conducao,
    }

    return render(request, 'gestao/pesquisas/geral/geral.html', context)
