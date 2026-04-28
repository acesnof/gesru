def admin_qop(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'EM SecPes Pessoal Sargento de Pessoal'])


def admin_qop_consultas(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'QOP Consultas'])


def admin_qop_editar(user):
    return user.groups.filter(name__in=['ADMIN Administradores', 'QOP Editar'])
