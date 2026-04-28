# GERAL

def admin(user):
    return user.groups.filter(name__in=['ADMIN Administradores'])


# INFOBOARD

def admin_infoboard(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB InfoBoard'])


def admin_infoboard_noticias_fotos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Notícias Fotos'])


def admin_infoboard_aniversarios(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Aniversários'])


def admin_infoboard_servicos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Serviços'])


def admin_infoboard_informacao_importante(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Informação Importante'])


def admin_infoboard_ementa(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Ementa'])


# COVID-19

def admin_covid19_escrita(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Escrita'])


def admin_covid19_leitura(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Leitura'])


def admin_covid19_visualizacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Visualização'])


def admin_covid19_unidade_resumo(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Resumo'])


def admin_covid19_unidade_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos'])


def admin_covid19_ccs_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'CCS Adjunto do Comandante'])


def admin_covid19_compge_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'CompGE Adjunto do Comandante'])


def admin_covid19_btm_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'BTm Adjunto do Comandante'])


def admin_covid19_btm_ccs_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'BTm CCS Adjunto do Comandante'])


def admin_covid19_btm_ctm_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'BTm CTm Adjunto do Comandante'])


def admin_covid19_btm_ctmap_casos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'COVID19 Unidade Casos', 'BTm CTmAp Adjunto do Comandante'])
