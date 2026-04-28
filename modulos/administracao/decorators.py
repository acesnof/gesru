def admin(user):
    return user.groups.filter(name__in=['ADMIN Administradores'])


def admin_adicionar_utilizadores(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'ADMIN Adicionar Utilizadores'])


def admin_adicionar_pessoas_nao_vinculadas(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores',
                  'ADMIN Adicionar Pessoas Não Vinculadas'])


def admin_em(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Estado Maior'])


def admin_secpes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Pessoal'])


def admin_secpes_pes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal'])


def admin_secpes_pes_sarg_pess(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_em_sois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS'])


def admin_em_sois_sarg_ois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS', 'EM SOIS Sargento OpInSeg'])


def admin_secform(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Formação'])


def admin_em_secform_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Formação'])


def admin_be(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Banda do Exército'])


def admin_be_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Secretaria'])


def admin_be_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Adjunto do Comandante'])


# Companhia de Comando e Serviços

def admin_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Companhia de Comando e Serviços'])


def admin_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Adjunto do Comandante'])


def admin_ccs_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Secretaria'])


def admin_ccs_prs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Pelotão de Reabastecimento e Serviços'])


def admin_ccs_sec_alim(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS PRS Secção de Alimentação'])


def admin_compge(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Companhia de Guerra Eletrónica'])


def admin_compge_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Secretaria'])


def admin_compge_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Adjunto do Comandante'])


def admin_btm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Batalhão de Transmissões'])


def admin_btm_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Secretaria'])


def admin_btm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Adjunto do Comandante'])


def admin_btm_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Companhia de Comando e Serviços'])


def admin_btm_ccs_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Secretaria'])


def admin_btm_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Adjunto do Comandante'])


def admin_btm_ctm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Companhia de Transmissões'])


def admin_btm_ctm_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Secretaria'])


def admin_btm_ctm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Adjunto do Comandante'])


def admin_btm_ctmap(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Companhia de Transmissões de Apoio'])


def admin_btm_ctmap_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Secretaria'])


def admin_btm_ctmap_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Adjunto do Comandante'])
