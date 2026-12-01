import json

from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from modulos.unidade.decorators import admin
from modulos.unidade.models import ListaTelefonica, ListaTelefonicaEditavel


def lista_inicial():
    def contacto(nome, militar='', fixo='', movel=''):
        return dict(nome=nome, militar=militar, fixo=fixo, movel=movel)

    return normalizar_lista({
        'operador': '9',
        'central': {
            'nome': 'Central',
            'contactos': [
                contacto('Telefone', militar='432000', fixo='228348380'),
                contacto('FAX', militar='432297', fixo='228348397'),
                contacto('GSM', movel='916124856 / 916125057'),
                contacto('GSM', movel='916125224 / 919461900'),
            ],
            'subgrupos': [],
        },
        'grupos': [],
    })


def normalizar_lista(dados):
    """Formato atual: o Operador e a Central são elementos da lista de grupos (movíveis e editáveis).
    Listas antigas (operador/central fixos no topo) são convertidas mantendo a posição de sempre."""
    grupos = list(dados.get('grupos') or [])
    folhas = dados.get('folhas')
    if any(isinstance(g, dict) and g.get('tipo') == 'operador' for g in grupos):
        return {'grupos': grupos, **({'folhas': folhas} if type(folhas) is int else {})}
    operador = {'tipo': 'operador', 'nome': 'Operador', 'numero': str(dados.get('operador') or '9'), 'folha': 0, 'coluna': 0}
    central = dict(dados.get('central') or {'nome': 'Central', 'contactos': [], 'subgrupos': []})
    central.update({'nome': central.get('nome') or 'Central', 'folha': 0, 'coluna': 1})
    return {'grupos': [operador, central] + grupos}


def validar_lista(dados):
    def texto(valor, limite, obrigatorio=False):
        if not isinstance(valor, str) or len(valor) > limite or (obrigatorio and not valor.strip()):
            raise ValidationError('Verifique as designações e os números introduzidos.')
        return valor.strip()

    def conjunto(valor, limite):
        if not isinstance(valor, list) or len(valor) > limite:
            raise ValidationError('O documento excede o limite de elementos permitido.')
        return valor

    def registo(valor):
        if not isinstance(valor, dict):
            raise ValidationError('Estrutura de lista inválida.')
        return valor

    def contactos(valores):
        return [
            {
                'nome': texto(item.get('nome'), 160, obrigatorio=True),
                **{campo: texto(item.get(campo, ''), 80) for campo in ('militar', 'fixo', 'movel')},
            }
            for valor in conjunto(valores, 120)
            for item in [registo(valor)]
        ]

    def secao(valor):
        item = registo(valor)
        return {
            'nome': texto(item.get('nome'), 120, obrigatorio=True),
            'contactos': contactos(item.get('contactos', [])),
            'subgrupos': [
                {
                    'nome': texto(sub.get('nome'), 120, obrigatorio=True),
                    'contactos': contactos(sub.get('contactos', [])),
                }
                for valor in conjunto(item.get('subgrupos', []), 50)
                for sub in [registo(valor)]
            ],
        }

    dados = registo(dados)
    grupos = []
    operadores = 0
    for valor in conjunto(dados.get('grupos'), 250):
        grupo = registo(valor)
        folha, coluna = grupo.get('folha'), grupo.get('coluna')
        if type(folha) is not int or not 0 <= folha < 100 or type(coluna) is not int or coluna not in range(3):
            raise ValidationError('A posição de um grupo é inválida.')
        if grupo.get('tipo') == 'operador':
            operadores += 1
            grupos.append({
                'tipo': 'operador',
                'nome': texto(grupo.get('nome'), 40, obrigatorio=True),
                'numero': texto(grupo.get('numero'), 40, obrigatorio=True),
                'folha': folha, 'coluna': coluna,
            })
        else:
            grupos.append({**secao(grupo), 'folha': folha, 'coluna': coluna})
    if operadores != 1:
        raise ValidationError('A lista tem de ter um (e só um) quadro do Operador.')
    # número de folhas (inclui folhas ainda sem grupos; a última tem sempre a assinatura)
    folhas = dados.get('folhas', 1)
    if type(folhas) is not int or not 1 <= folhas <= 100:
        raise ValidationError('O número de folhas é inválido.')
    return {'grupos': grupos, 'folhas': folhas}


@login_required(login_url='/login/')
@user_passes_test(admin, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def unidade_lista_telefonica_administracao(request):
    if request.method == 'GET':
        lista = ListaTelefonicaEditavel.objects.filter(pk='unidade').first()
        return render(request, 'unidade/passar/situacao/lista_telefonica/administracao.html', {
            'documento': normalizar_lista(lista.conteudo) if lista else lista_inicial(),
            'revisao': lista.revisao if lista else 0,
            'data_lista_publicada': ListaTelefonica.objects.order_by('-data', '-id').values_list('data', flat=True).first(),
        })

    try:
        pedido = json.loads(request.body)
        if not isinstance(pedido, dict) or type(pedido.get('revisao')) is not int:
            raise ValidationError('Revisão inválida.')
        conteudo = validar_lista(pedido.get('documento'))
    except (ValueError, UnicodeError):
        return JsonResponse({'erro': 'Pedido inválido.'}, status=400)
    except ValidationError as exc:
        return JsonResponse({'erro': exc.messages[0]}, status=400)

    revisao = pedido['revisao']
    with transaction.atomic():
        ListaTelefonicaEditavel.objects.get_or_create(pk='unidade', defaults={'conteudo': lista_inicial()})
        atualizado = ListaTelefonicaEditavel.objects.filter(pk='unidade', revisao=revisao).update(
            conteudo=conteudo, revisao=revisao + 1,
        )
    if not atualizado:
        return JsonResponse({'erro': 'A lista foi alterada noutra janela. Copie as alterações antes de recarregar.'}, status=409)
    return JsonResponse({'revisao': revisao + 1})
