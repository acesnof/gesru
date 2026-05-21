def admin_qop_administracao(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'QOP Administração', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_qop_editar(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'QOP Administração', 'QOP Editar'])


def admin_qop_consultas(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'QOP Administração', 'QOP Consultas'])
