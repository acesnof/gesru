"""Texto de resposta aos convites, sem enviar mensagens nem alterar o evento."""
import re

from django.core.exceptions import ValidationError
from django.db.models import F


def nome_resposta(nome):
    conectores = {'de', 'da', 'do', 'das', 'dos', 'e', 'a', 'o', 'as', 'os', 'd', 'del', 'di', 'du', 'van', 'von'}
    partes = re.split(r"([\s'’\-]+)", ' '.join(nome.split()).lower())
    return ''.join(parte if parte in conectores or not parte.isalpha() else parte.capitalize() for parte in partes)


def identificacao_resposta(pessoa):
    identificacao = pessoa.user.pessoa_vinculada_identificacao
    posto = identificacao.posto_extenso.strip()
    if not posto or not pessoa.nome:
        raise ValidationError('Complete o posto e o nome das pessoas utilizadas na resposta modelo.')
    # Conservar posto/forma/arma da identificação habitual, usando o nome completo.
    habitual = pessoa.posto_forma_arma_primeiro_e_ultimo_nome
    nome_abreviado = ' '.join(filter(None, [pessoa.nome.split()[0], pessoa.apelido_em_uso]))
    prefixo = habitual[:-len(nome_abreviado)].strip() if habitual.endswith(nome_abreviado) else ''
    abreviatura = identificacao.posto_abreviatura.strip()
    if abreviatura and prefixo.startswith(abreviatura):
        prefixo = posto + prefixo[len(abreviatura):]
    elif not prefixo:
        prefixo = posto
    return f'{prefixo} {nome_resposta(pessoa.nome)}'


def resposta_modelo(evento, participantes, externos=''):
    categoria = evento.categoria
    if not categoria or not categoria.cerimonia_externa_comandante:
        raise ValidationError('Escolha uma categoria de Cerimónia Externa Comandante.')
    if not categoria.comandante:
        raise ValidationError('Associe o Comandante à categoria em Categorias de eventos.')
    if not evento.convite_resposta_recebida or not evento.convite_decisao:
        raise ValidationError('Registe primeiro a resposta e a decisão do Comandante.')
    comandante = identificacao_resposta(categoria.comandante)
    pessoas = list(participantes.exclude(pk=categoria.comandante_id).select_related(
        'genero',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_identificacao__situacao_geral',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
    ).order_by(F('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa').asc(nulls_last=True), 'pk'))
    titulo = ' '.join(evento.titulo.split())
    inicio = (f'Boa tarde,\n\nEncarrega-me o Exmo. Comandante do Regimento de Transmissões (RTm), '
              f'{comandante}, de agradecer o convite ')
    if evento.convite_decisao == 'nao_participa':
        corpo = f'e de informar que, por motivos de agenda, não terá disponibilidade para estar presente no evento «{titulo}»'
    elif evento.convite_decisao == 'representante':
        if not pessoas:
            raise ValidationError('Selecione nos Participantes a pessoa da unidade que representará o Comandante.')
        pessoa = pessoas.pop(0)
        representante = identificacao_resposta(pessoa)
        artigo = 'pela' if pessoa.genero and (pessoa.genero.extenso or '').casefold().startswith('femin') else 'pelo'
        corpo = (f'e de informar que, por motivos de agenda, não terá disponibilidade para estar presente no evento '
                 f'«{titulo}», sendo, no entanto, representado {artigo} {representante}')
    else:
        corpo = f'e de confirmar a sua presença no evento «{titulo}»'
    if evento.convite_decisao != 'nao_participa':
        acompanhantes = [
            ('pela ' if p.genero and (p.genero.extenso or '').casefold().startswith('femin') else 'pelo ') + identificacao_resposta(p)
            for p in pessoas
        ]
        acompanhantes += ['por ' + line.strip() for line in externos.splitlines() if line.strip()]
        if acompanhantes:
            lista = ' e '.join(acompanhantes) if len(acompanhantes) < 3 else ', '.join(acompanhantes[:-1]) + ' e ' + acompanhantes[-1]
            corpo += f', fazendo-se acompanhar {lista}'
    return inicio + corpo + '.\n\nCom os melhores cumprimentos,'
