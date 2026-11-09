from django.utils import timezone


def periodos_formacao(curso):
    if not curso:
        return []
    if curso.pfa and curso.pfa.data_inicio and curso.pfa.data_fim:
        return [(curso.pfa.data_inicio, curso.pfa.data_fim)]
    return sorted((getattr(curso, f'p{i}_data_inicio'), getattr(curso, f'p{i}_data_fim'))
                  for i in range(1, 10) if getattr(curso, f'p{i}_data_inicio') and getattr(curso, f'p{i}_data_fim'))


def estado_formacao(inscricao, hoje=None):
    hoje = hoje or timezone.localdate()
    periodos = periodos_formacao(inscricao.formacao_em_curso)
    inicio = periodos[0][0] if periodos else None
    fim = max(p[1] for p in periodos) if periodos else None
    if inscricao.aumento_abate == 'Abate':
        return {'label': 'Abatido', 'tipo': 'neutral', 'inicio': inicio, 'fim': fim, 'prioridade': 3}
    if any(a <= hoje <= b for a, b in periodos):
        tipo, label, prioridade = 'current', 'Em curso', 0
    elif any(a > hoje for a, b in periodos):
        tipo, label, prioridade = 'upcoming', 'Próxima formação', 1
        inicio = min(a for a, b in periodos if a > hoje)
    elif fim and fim < hoje:
        tipo, label, prioridade = 'past', 'Concluída', 2
    else:
        tipo, label, prioridade = 'neutral', 'Sem datas', 3
    return {'tipo': tipo, 'label': label, 'prioridade': prioridade, 'inicio': inicio, 'fim': fim}


def resumo_requisicao(inscricao, hoje=None):
    hoje = hoje or timezone.localdate()
    requisicao = getattr(inscricao, 'controlo_requisicoes', None)
    estado = estado_formacao(inscricao, hoje)
    cartoes = []
    for tipo, label, prefix in (('acesso', 'Cartão de acesso', 'ca'), ('parqueamento', 'Cartão de parqueamento', 'cp')):
        if not requisicao or not getattr(requisicao, 'cartao_' + tipo):
            continue
        devolvido = getattr(requisicao, prefix + '_devolvido')
        if devolvido:
            badge, cor = 'Entregue', 'success'
        elif (estado['fim'] and estado['fim'] < hoje) or inscricao.aumento_abate == 'Abate':
            badge, cor = 'Não Entregue', 'danger'
        elif estado['tipo'] == 'upcoming':
            badge, cor = 'Requisitado', 'warning'
        else:
            badge, cor = 'Em uso', 'warning'
        cartoes.append({'label': label, 'categoria': tipo, 'numero': requisicao.numero_cartao if tipo == 'acesso' else None,
                        'estado': badge, 'tipo': cor, 'devolvido': devolvido})
    if not cartoes:
        return {'cartoes': [], 'label': 'Sem requisição', 'tipo': 'neutral', 'pendentes': 0}
    pendentes = sum(not c['devolvido'] for c in cartoes)
    if any(c['tipo'] == 'danger' for c in cartoes):
        label, tipo = 'Não Entregue', 'danger'
    elif not pendentes:
        label, tipo = 'Entregue', 'success'
    else:
        label, tipo = ('Requisitado' if estado['tipo'] == 'upcoming' else 'Em uso'), 'warning'
    return {'cartoes': cartoes, 'label': label, 'tipo': tipo, 'pendentes': pendentes}
