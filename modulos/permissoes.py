"""Regras de acesso por grupo usadas pelas views."""


def admin(user):
    return user.groups.filter(name__in=['ADMIN Administradores'])


def admin_adicionar_utilizadores(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'ADMIN Adicionar Utilizadores'])


def admin_adicionar_pessoas_nao_vinculadas(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores',
                  'ADMIN Adicionar Pessoas Não Vinculadas'])


def admin_em_sois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS'])


def admin_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Adjunto do Comandante'])


def admin_ccs_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Secretaria'])


def admin_ccs_prs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Pelotão de Reabastecimento e Serviços'])


def admin_compge_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Secretaria'])


def admin_compge_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Adjunto do Comandante'])


def admin_btm_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Secretaria'])


def admin_btm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Adjunto do Comandante'])


def admin_btm_ccs_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Secretaria'])


def admin_btm_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Adjunto do Comandante'])


def admin_btm_ctm_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Secretaria'])


def admin_btm_ctm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Adjunto do Comandante'])


def admin_btm_ctmap_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Secretaria'])


def admin_btm_ctmap_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Adjunto do Comandante'])


def admin_infoboard_noticias_fotos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Notícias Fotos'])


def admin_pesquisas_geral(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'PESQ Pesquisas Geral',
                                        'EM SecPes Pessoal Sargento de Pessoal'])


def admin_pesquisas_geral_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'CCS Adjunto do Comandante'])


def admin_pesquisas_geral_compge(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'CompGE Adjunto do Comandante'])


def admin_pesquisas_geral_btm(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'BTm Adjunto do Comandante'])


def admin_pesquisas_geral_btm_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'BTm CCS Adjunto do Comandante'])


def admin_pesquisas_geral_btm_ctm(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'BTm CTm Adjunto do Comandante'])


def admin_pesquisas_geral_btm_ctmap(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'BTm CTmAp Adjunto do Comandante'])


def admin_pesquisas_previsao_efetivo_geral(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo Geral'])


def admin_pesquisas_previsao_efetivo_ferias(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo Férias'])


def admin_comando(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Comando'])


def admin_comando_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Comandante'])


def admin_comando_2cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD 2º Comandante'])


def admin_comando_secr_cmd(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Secretaria de Comando'])


def admin_comando_gac(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Gabinete Apoio ao Comandante'])


def admin_em_secpes_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal'])


def admin_em_secpes_matricula(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Matrícula'])


def admin_em_secpes_pessoal_sarg_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal'])


def consulta_mapa_nomeacoes(user):
    """Mapa FND/END/Cargos Internacionais (só consulta): Sargento de Pessoal e Comando."""
    return user.groups.filter(name__in=[
        'ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal', 'CMD Comandante', 'CMD 2º Comandante',
    ])


def admin_em_sois_efm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS EFM'])


def admin_em_sois_sarg_ois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS Sargento OpInSeg'])


def admin_em_seclog(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção Logística'])


def admin_em_seclog_financeira(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecLog SubSecção Financeira'])


def admin_em_seclog_reabastecimento(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecLog Reabastecimento'])


def acesso_estatistica_deposito(user):
    return (
        admin_em_seclog_reabastecimento(user).exists()
        or admin_comando_cmdt(user).exists()
        or admin_comando_2cmdt(user).exists()
    )


def admin_em_secform(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Formação'])


def admin_em_secform_formacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Secretaria'])


def admin_em_secform_sargento_formacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Sargento de Formação'])


def admin_em_secform_adicionar_utlizadores(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Adicionar Utilizadores'])


def admin_ccs_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Secretaria', 'CCS Adjunto do Comandante', 'CCS MDU Mapa Diário da Unidade'])


def admin_compge_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Secretaria', 'CompGE Adjunto do Comandante', 'CompGE MDU Mapa Diário da Unidade'])


def admin_btm_ccs_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Secretaria', 'BTm CCS Adjunto do Comandante', 'BTm CCS MDU Mapa Diário da Unidade'])


def admin_btm_ctm_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Secretaria', 'BTm CTm Adjunto do Comandante', 'BTm CTm MDU Mapa Diário da Unidade'])


def admin_btm_ctmap_mdu(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'BTm CTmAp Secretaria', 'BTm CTmAp Adjunto do Comandante', 'BTm CTmAp MDU Mapa Diário da Unidade'])


def admin_ccs_adj_cmdt_faltas_civis(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'CCS Adjunto do Comandante', 'FALTAS CIVIS Visualização'])


def admin_secr_comando_sarg_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_secr_comando_sarg_pessoal_gestao_ausencias(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Secretaria de Comando', 'EM SecPes Pessoal Sargento de Pessoal', 'ADMIN Gestão Ausências'])


def admin_requisicoes_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Requisições Administração'])


def admin_requisicoes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Requisições'])


def admin_infoboard_servicos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Serviços'])


def admin_infoboard_ementa(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Ementa'])
