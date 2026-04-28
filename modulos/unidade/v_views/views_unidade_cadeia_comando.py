from modulos.qop.models import *
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from modulos.pessoas.naovinculadas.models import PessoaNaoVinculada


@login_required(login_url="/login/")
def unidade_cadeia_comando(request):
    comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=1))
    segundo_comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=2))
    adj_comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=3))

    ch_secpes = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=14))
    ch_sois = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=21))
    ch_seclog = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=27))
    ch_secform = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=36))
    ch_secr_cmd = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=5))

    cmdt_ccs = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=48))
    cmdt_pel_reab_svc = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=49))
    cmdt_pel_guar_seg = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=23))
    cmdt_scsi = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=54))
    cmdt_sec_man_trans = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=68))
    sec_sanitaria = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=65))

    dest_csi_norte = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="DEST. DE COM. E SISTEMAS DE INFORMAÇÃO DO NORTE/DCS") & Q(numero_ordem=1))

    ch_cge = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=107))

    cmdt_btm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=1))
    cmdt_ccs_btm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=25))
    cmdt_ctmap = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=199))
    cmdt_ctm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=109))
    cmdt_circ = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=316))

    cmdt_compge = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="COMPANHIA DE GUERRA ELETRÓNICA") & Q(numero_ordem=1))

    ch_banda = PessoaNaoVinculada.objects.filter(Q(chefe_da_bmp=True))

    context = {
        'comandante_rtm': comandante_rtm,
        'segundo_comandante_rtm': segundo_comandante_rtm,
        'adj_comandante_rtm': adj_comandante_rtm,

        'ch_secpes': ch_secpes,
        'ch_sois': ch_sois,
        'ch_seclog': ch_seclog,
        'ch_secform': ch_secform,
        'ch_secr_cmd': ch_secr_cmd,

        'cmdt_ccs': cmdt_ccs,
        'cmdt_pel_reab_svc': cmdt_pel_reab_svc,
        'cmdt_pel_guar_seg': cmdt_pel_guar_seg,
        'cmdt_scsi': cmdt_scsi,
        'cmdt_sec_man_trans': cmdt_sec_man_trans,
        'sec_sanitaria': sec_sanitaria,

        'dest_csi_norte': dest_csi_norte,

        'ch_cge': ch_cge,

        'cmdt_btm': cmdt_btm,
        'cmdt_ccs_btm': cmdt_ccs_btm,
        'cmdt_ctmap': cmdt_ctmap,
        'cmdt_ctm': cmdt_ctm,
        'cmdt_circ': cmdt_circ,

        'cmdt_compge': cmdt_compge,

        'ch_banda': ch_banda,

    }

    return render(request, 'unidade/cadeia_comando/index.html', context)


@login_required(login_url="/login/")
def unidade_cadeia_comando_imprimir(request):
    comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=1))
    segundo_comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=2))
    adj_comandante_rtm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=3))

    ch_secpes = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=14))
    ch_sois = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=21))
    ch_seclog = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=27))
    ch_secform = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=36))
    ch_secr_cmd = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=5))

    cmdt_ccs = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=48))
    cmdt_pel_reab_svc = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=49))
    cmdt_pel_guar_seg = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=23))
    cmdt_scsi = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=54))
    cmdt_sec_man_trans = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=68))
    sec_sanitaria = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=65))

    dest_csi_norte = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="DEST. DE COM. E SISTEMAS DE INFORMAÇÃO DO NORTE/DCS") & Q(numero_ordem=1))

    ch_cge = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=107))

    cmdt_btm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=1))
    cmdt_ccs_btm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=25))
    cmdt_ctmap = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=199))
    cmdt_ctm = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=109))
    cmdt_circ = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="BATALHÃO DE TRANSMISSÕES") & Q(numero_ordem=316))

    cmdt_compge = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="COMPANHIA DE GUERRA ELETRÓNICA") & Q(numero_ordem=1))

    ch_banda = PessoaNaoVinculada.objects.filter(Q(chefe_da_bmp=True))

    context = {
        'comandante_rtm': comandante_rtm,
        'segundo_comandante_rtm': segundo_comandante_rtm,
        'adj_comandante_rtm': adj_comandante_rtm,

        'ch_secpes': ch_secpes,
        'ch_sois': ch_sois,
        'ch_seclog': ch_seclog,
        'ch_secform': ch_secform,
        'ch_secr_cmd': ch_secr_cmd,

        'cmdt_ccs': cmdt_ccs,
        'cmdt_pel_reab_svc': cmdt_pel_reab_svc,
        'cmdt_pel_guar_seg': cmdt_pel_guar_seg,
        'cmdt_scsi': cmdt_scsi,
        'cmdt_sec_man_trans': cmdt_sec_man_trans,
        'sec_sanitaria': sec_sanitaria,

        'dest_csi_norte': dest_csi_norte,

        'ch_cge': ch_cge,

        'cmdt_btm': cmdt_btm,
        'cmdt_ccs_btm': cmdt_ccs_btm,
        'cmdt_ctmap': cmdt_ctmap,
        'cmdt_ctm': cmdt_ctm,
        'cmdt_circ': cmdt_circ,

        'cmdt_compge': cmdt_compge,

        'ch_banda': ch_banda,

    }

    return render(request, 'unidade/cadeia_comando/imprimir.html', context)
