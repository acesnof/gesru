# GERAL

def admin(user):
    return user.groups.filter(name__in=['ADMIN Administradores'])


# GESTÃO PARQUE INFORMÁTICO

def admin_gestao_parque_informatico(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS SCSI Equipa de Sistemas de Informação'])

# GESTÃO LISTA TELEFÓNICA

def admin_gestao_lista_telefonica(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CCS SCSI Equipa de Sistemas de Informação'])


# GESTÃO ALOJAMENTO

def admin_gestao_alojamento_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento Administração'])


def admin_gestao_alojamento(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento'])


# REQUISIÇÕES

def admin_requisicoes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Requisições'])


def admin_gestao_alojamento_messe_oficiais_leitura(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento Messe Oficiais Leitura'])


def admin_gestao_alojamento_messe_oficiais_escrita(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento Messe Sargentos Leitura', 'UNIDADE - Gestão Alojamento Messe Oficiais Escrita'])


def admin_gestao_alojamento_messe_sargentos_leitura(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento Messe Sargentos Leitura'])


def admin_gestao_alojamento_messe_sargentos_escrita(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão Alojamento Messe Sargentos Leitura', 'UNIDADE - Gestão Alojamento Messe Sargentos Escrita'])


def admin_atas_reuniao_comando_escrita(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Atas das Reuniões do Comando Escrita'])


def admin_revista_unidade_escrita(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Revista Unidade Escrita'])


def admin_reuniao_comando_ata_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Reunião do Comando - Ata - Administração'])


def admin_reuniao_comando_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Reunião do Comando - Administração', 'UNIDADE - Atividades Pendentes - Administração'])


def admin_unidade_atividades_pendentes(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Atividades Pendentes', 'UNIDADE - Atividades Pendentes - Administração'])


def admin_unidade_atividades_pendentes_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Atividades Pendentes - Administração'])


# GESTÃO EVENTOS E TAREFAS

def admin_unidade_gestao_eventos_tarefas_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão de Eventos e Tarefas - Administração'])


def admin_unidade_gestao_eventos_tarefas(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Gestão de Eventos e Tarefas'])


# PLANO GERAL MANUTENÇÃO DA UNIDADE

def admin_unidade_pgmun_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Plano Geral Manutenção - Administração'])


def admin_unidade_pgmun(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'UNIDADE - Plano Geral Manutenção'])


def admin_unidade_passar_expediente(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'CMD Comando', 'EM Secção de Pessoal', 'EM SOIS', 'EM Secção Logística', 'EM Secção de Formação', 'CCS Comando', 'CCS Adjunto do Comandante'])


# GESTÃO VIATURAS (Secção Logística)

def admin_gestao_viaturas(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção Logística', 'EM SecLog Logística'])


# GASTOS MENSAIS (contagens: Impressões, Água, Gás e Eletricidade)

GASTOS_GRUPOS_SECLOG = ['ADMIN Administradores', 'EM Secção Logística', 'EM SecLog Logística']
GASTOS_GRUPOS_IMPRESSOES = ['ADMIN Administradores', 'CCS Secção de Comunicações e Sistemas de Informação']


def gastos_pode_validar(user):
    """Secção Logística: verifica, valida e edita as contagens; gere contadores e depósitos."""
    return user.is_authenticated and user.groups.filter(name__in=GASTOS_GRUPOS_SECLOG).exists()


def gastos_pode_impressoes(user):
    """Registo das impressões: CCS Secção de Comunicações e Sistemas de Informação."""
    return user.is_authenticated and user.groups.filter(name__in=GASTOS_GRUPOS_IMPRESSOES).exists()


def gastos_pode_consumos(user):
    """Registo das contagens de água, gás e eletricidade: quem está escalado (hoje) numa escala de serviço
    com «Efetua registo/contagens (água/gás/luz)»."""
    if not user.is_authenticated:
        return False
    if user.groups.filter(name='ADMIN Administradores').exists():
        return True
    from django.db.models import Q
    from django.utils import timezone
    from modulos.pessoas.vinculadas.models import PessoaVinculadaEscalasServico
    hoje = timezone.localdate()
    return (
        PessoaVinculadaEscalasServico.objects
        .filter(pessoa_vinculada__user=user, escala_servico__registo_contagens_consumos=True, data_inicio__lte=hoje)
        .filter(Q(data_fim__isnull=True) | Q(data_fim__gte=hoje))
        .exists()
    )
