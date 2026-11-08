from django.db.models import Prefetch, Q

from modulos.qop.models import QOPCargoPostoPessoal, QOPReferenciaOrgao


def _referencia_qop_completa(referencia, referencias):
    partes = []
    visitadas = set()
    while referencia and referencia.pk not in visitadas:
        visitadas.add(referencia.pk)
        partes.append(' '.join(parte for parte in (
            f'[{referencia.referencia}]' if referencia.referencia else '',
            referencia.subunidade_orgao or '',
        ) if parte))
        referencia = referencias.get(referencia.referencia_superior_id)
    return '\n'.join(reversed([parte for parte in partes if parte]))


def funcoes_qop_pessoa(pessoa):
    atribuicoes = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada=pessoa)
    cargos = (
        QOPCargoPostoPessoal.objects.filter(qop__ativo=True)
        .filter(Q(pessoa_vinculada=pessoa) | Q(acumulacao__pessoa_vinculada=pessoa))
        .select_related('qop', 'referencia')
        .prefetch_related(Prefetch(
            'acumulacao', queryset=atribuicoes.order_by('numero_ordem', 'pk'),
            to_attr='atribuicoes_da_pessoa',
        ))
        .distinct().order_by('qop__referencia', 'numero_ordem', 'pk')
    )
    cargos = list(cargos)
    referencias = {
        referencia.pk: referencia
        for referencia in QOPReferenciaOrgao.objects.filter(qop_id__in={cargo.qop_id for cargo in cargos})
    }
    registos = []
    for cargo in cargos:
        direta = cargo.pessoa_vinculada_id == pessoa.pk
        if not direta:
            # Uma atribuição manual na linha prevalece sobre a acumulação orgânica.
            if cargo.tipo_funcao_organica in ('Primária', 'Em Acumulação'):
                continue
            origens = [origem for origem in cargo.atribuicoes_da_pessoa if origem.qop_id == cargo.qop_id]
            if not origens:
                continue
            origem = origens[0]
        else:
            origem = cargo
        referencia = cargo.referencia
        inicio_funcoes = origem.data_inicio_funcoes.strftime('%d/%m/%Y') if origem.data_inicio_funcoes else ''
        ordem_servico = (origem.os_data_inicio_funcoes or '').strip()
        if ordem_servico:
            inicio_funcoes = f'{inicio_funcoes} (O.S. {ordem_servico})'.strip()
        valores = [
            ('QOP', str(cargo.qop)),
            ('Subunidade/Órgão', _referencia_qop_completa(referencia, referencias)),
            ('Nº de Ordem', cargo.numero_ordem),
            ('Cargo/Função', cargo.cargo),
            ('Data de início de funções', inicio_funcoes),
        ]
        campos = [{'label': label, 'valor': str(valor), 'url': ''}
                  for label, valor in valores if valor is not None and valor != '']
        registos.append({'titulo': cargo.cargo or 'Função em QOP',
                         'celulas': [str(valor) if valor is not None else '' for _, valor in valores],
                         'linhas': [campos[i:i + 2] for i in range(0, len(campos), 2)]})
    return registos


