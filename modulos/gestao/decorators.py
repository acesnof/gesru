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


def admin_infoboard_escalas_servico(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'IB Escalas Serviço'])


# GESTÃO


def admin_adicionar_utilizadores(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores',
                  'ADMIN Adicionar Utilizadores'])


def admin_pesquisas(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'PESQ Pesquisas'])


def admin_pesquisas_total(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'PESQ Pesquisas',
                                        'PESQ Pesquisas Geral',
                                        'PESQ Pesquisas Previsão Efetivo',
                                        'PESQ Pesquisas Previsão Efetivo Global',
                                        'PESQ Pesquisas Previsão Efetivo Férias',
                                        'PESQ Pesquisas Previsão Efetivo Serviços',
                                        'PESQ Alimentação'])


def admin_pesquisas_geral(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'PESQ Pesquisas Geral',
                                        'EM SecPes Pessoal Sargento de Pessoal'])


def admin_pesquisas_lista_antiguidades(user):
    return user.groups.filter(name__in=['ADMIN Administradores',
                                        'PESQ Pesquisas Lista Antiguidades'])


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


def admin_pesquisas_pessoas_vinculadas(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pessoas Vinculadas'])

def admin_pesquisas_alimentacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Alimentação'])


def admin_pesquisas_contactos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Contactos'])


def admin_pesquisas_previsao_efetivo(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo'])


def admin_pesquisas_previsao_efetivo_geral(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo Geral'])


def admin_pesquisas_previsao_efetivo_ferias(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo Férias'])


def admin_pesquisas_previsao_efetivo_escalas_servico(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo Escalas Serviço'])


def admin_pesquisas_previsao_efetivo_ferias_rtm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm'])


def admin_pesquisas_previsao_efetivo_ferias_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo CCS'])


def admin_pesquisas_previsao_efetivo_ferias_compge(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo CompGE'])


def admin_pesquisas_previsao_efetivo_ferias_btm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo BTm'])


def admin_pesquisas_previsao_efetivo_ferias_btm_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo BTm', 'PESQ Pesquisas Previsão Efetivo BTm CCS'])


def admin_pesquisas_previsao_efetivo_ferias_btm_ctm(user):
    return user.groups.filter( name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo BTm', 'PESQ Pesquisas Previsão Efetivo BTm CTm'])


def admin_pesquisas_previsao_efetivo_ferias_btm_ctmap(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo BTm', 'PESQ Pesquisas Previsão Efetivo BTm CTmAp'])


def admin_pesquisas_previsao_efetivo_servicos(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo Serviços'])


def admin_pesquisas_previsao_efetivo_servico_interno(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo Serviço Interno'])


def admin_pesquisas_previsao_efetivo_servico_externo(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PESQ Pesquisas Previsão Efetivo RTm', 'PESQ Pesquisas Previsão Efetivo Serviço Externo'])


def admin_comando(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Comando'])


def admin_comando_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Comandante'])


def admin_comando_2cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD 2º Comandante'])


def admin_comando_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Adjunto do Comandante'])


def admin_comando_secr_cmd(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Secretaria de Comando'])


def admin_comando_chefe_secr_cmd(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Chefe Secretaria de Comando'])


def admin_em(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Estado Maior'])


def admin_em_secpes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Pessoal'])


def admin_em_secpes_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal'])


def admin_em_secpes_matricula(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Matrícula'])


def admin_em_secpes_pessoal_sarg_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_em_secpes_pessoal_sois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal', 'EM SOIS Sargento OpInSeg'])


def admin_em_sois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS'])


def admin_em_sois_efm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS EFM'])


def admin_em_sois_multimedia(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS Multimédia'])


def admin_em_sois_sarg_ois(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SOIS Sargento OpInSeg'])


def admin_em_seclog(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção Logística'])


def admin_em_seclog_logistica(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecLog Logística'])


def admin_em_seclog_financeira(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecLog SubSecção Financeira'])


def admin_em_seclog_reabastecimento(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecLog Reabastecimento'])


def admin_em_secform(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção de Formação'])


def admin_em_secform_formacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Secretaria'])


def admin_em_secform_sargento_formacao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Sargento de Formação'])


def admin_em_secform_adicionar_utlizadores(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecForm Adicionar Utilizadores'])


def admin_be(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Banda do Exército'])


def admin_be_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Secretaria'])


def admin_be_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BE Adjunto do Comandante'])


# Mapa Diário da Unidade

def admin_rtm_mdu(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'EM SecPes Pessoal', 'EM SecPes Pessoal Sargento de Pessoal',
                  'RTm MDU Mapa Diário da Unidade'])


def admin_ccs_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Secretaria', 'CCS Adjunto do Comandante',
                                        'CCS MDU Mapa Diário da Unidade'])


def admin_compge_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Secretaria', 'CompGE Adjunto do Comandante',
                                        'CompGE MDU Mapa Diário da Unidade'])


def admin_btm_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Secretaria', 'BTm Adjunto do Comandante',
                                        'BTm MDU Mapa Diário da Unidade'])


def admin_btm_ccs_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Secretaria', 'BTm CCS Adjunto do Comandante',
                                        'BTm CCS MDU Mapa Diário da Unidade'])


def admin_btm_ctm_mdu(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Secretaria', 'BTm CTm Adjunto do Comandante',
                                        'BTm CTm MDU Mapa Diário da Unidade'])


def admin_btm_ctmap_mdu(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'BTm CTmAp Secretaria', 'BTm CTmAp Adjunto do Comandante',
                  'BTm CTmAp MDU Mapa Diário da Unidade'])


# Companhia de Comando e Serviços

def admin_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Companhia de Comando e Serviços'])


def admin_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Adjunto do Comandante'])


def admin_ccs_adj_cmdt_faltas_civis(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'CCS Adjunto do Comandante', 'FALTAS CIVIS Visualização'])


def admin_ccs_secretaria(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'CCS Secretaria', 'PESQ Mapa Diário', 'PESQ Pedido Alimentação Subunidades'])


def admin_ccs_prs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS Pelotão de Reabastecimento e Serviços'])


def admin_ccs_sec_alim(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS PRS Secção de Alimentação'])


def admin_compge(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Companhia de Guerra Eletrónica'])


def admin_compge_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Secretaria', 'PESQ Mapa Diário',
                                        'PESQ Pedido Alimentação Subunidades'])


def admin_compge_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CompGE Adjunto do Comandante'])


def admin_btm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Batalhão de Transmissões'])


def admin_btm_secretaria(user):
    return user.groups.filter(
        name__in=['ADMIN Administradores', 'BTm Secretaria', 'PESQ Mapa Diário', 'PESQ Pedido Alimentação Subunidades'])


def admin_btm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm Adjunto do Comandante'])


def admin_btm_ccs(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Companhia de Comando e Serviços'])


def admin_btm_ccs_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Secretaria', 'PESQ Mapa Diário',
                                        'PESQ Pedido Alimentação Subunidades'])


def admin_btm_ccs_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CCS Adjunto do Comandante'])


def admin_btm_ctm(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Companhia de Transmissões'])


def admin_btm_ctm_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Secretaria', 'PESQ Mapa Diário',
                                        'PESQ Pedido Alimentação Subunidades'])


def admin_btm_ctm_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Adjunto do Comandante'])


def admin_btm_ctmap(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTm Companhia de Transmissões de Apoio'])


def admin_btm_ctmap_secretaria(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Secretaria', 'PESQ Mapa Diário',
                                        'PESQ Pedido Alimentação Subunidades'])


def admin_btm_ctmap_adj_cmdt(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'BTm CTmAp Adjunto do Comandante'])


def admin_pesquisas_pameex(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'PAMEEx Vizualização'])


def admin_secr_comando_sarg_pessoal(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Secretaria de Comando', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_secr_comando_sarg_pessoal_gestao_ausencias(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Secretaria de Comando', 'EM SecPes Pessoal Sargento de Pessoal', 'ADMIN Gestão Ausências'])


# REQUISIÇÕES

def admin_requisicoes_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Requisições Administração'])

def admin_requisicoes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Requisições'])
