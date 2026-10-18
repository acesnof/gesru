import unicodedata

from django.db.models import CharField, F, Value
from django.db.models.functions import Cast, Concat, Lower, Replace
from django.http import JsonResponse
from django.template.loader import render_to_string


def pesquisar_utilizadores(queryset, pesquisa):
    queryset = queryset.select_related(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_identificacao__situacao_geral',
        'user__pessoa_vinculada_identificacao__categoria_militar',
        'user__pessoa_vinculada_identificacao__subcategoria_militar',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        'user__pessoa_vinculada_colocacao__subunidade',
    )
    if not pesquisa.strip():
        return queryset
    campos = ['user__username', 'nome', 'apelido_em_uso',
              'user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura',
              'user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
              'user__pessoa_vinculada_carreira_qualificacao__arma_servico__abreviatura',
              'user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual',
              'user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral',
              'user__pessoa_vinculada_identificacao__categoria_militar__extenso',
              'user__pessoa_vinculada_identificacao__subcategoria_militar__extenso',
              'user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna']
    partes = []
    for campo in campos:
        partes.extend([F(campo), Value(' ')])
    partes.extend([Cast('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', CharField()), Value(' '),
                   Cast('user__pessoa_vinculada_identificacao__numero_ordem', CharField())])
    texto = Lower(Concat(*partes, output_field=CharField()))
    for letra, simples in zip('áàâãäéèêëíìîïóòôõöúùûüç', 'aaaaaeeeeiiiiooooouuuuc'):
        texto = Replace(texto, Value(letra), Value(simples))
    queryset = queryset.annotate(texto_pesquisa_secpes=texto)
    for termo in pesquisa.split():
        termo = ''.join(c for c in unicodedata.normalize('NFD', termo.lower()) if not unicodedata.combining(c))
        queryset = queryset.filter(texto_pesquisa_secpes__contains=termo.replace(',', '.'))
    return queryset


def resposta_lista_ajax(request, context):
    prefixo = 'gestao/em/secpes/pessoal/administracao/utilizadores/'
    return JsonResponse({
        'html': render_to_string(prefixo + '_lista_linhas.html', context),
        'paginacao': render_to_string(prefixo + '_lista_paginacao.html', context),
        'total': context['total_filtrado'],
    })
