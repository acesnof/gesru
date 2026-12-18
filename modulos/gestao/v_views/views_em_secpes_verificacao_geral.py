"""Verificação Geral: compara o ficheiro Excel exportado do SIG com o pessoal do GesRUD.

O universo do GesRUD é o pessoal com situação atual «Ativo» e subunidade atribuída.
A chave de comparação é o NIM (username). Verifica-se o nome e o posto.
O relatório fica na sessão para sobreviver a um refresh e para poder ser exportado.
"""
import io
import re
import unicodedata

import openpyxl
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from modulos.administracao.models import PostosCategoriasCivis
from modulos.gestao.models import PessoaVinculada
from modulos.permissoes import admin_em_secpes_pessoal_sarg_pessoal

CHAVE_SESSAO = 'em_secpes_verificacao_geral'
TAMANHO_MAXIMO = 10 * 1024 * 1024

# Abreviaturas do SIG que não coincidem com as do GesRUD (o resto compara-se sem espaços e sem maiúsculas)
POSTOS_SIG = {
    'CORTIR': 'Cor Tir', 'SAR': 'Sarg', '1SAR': '1Sarg', '2SAR': '2Sarg', 'FUR': 'Furr', '2FUR': '2Furr',
    'CMOR': 'CbMor', 'CABMOR': 'CbMor', 'CSEC': 'CbSec', 'CABSEC': 'CbSec', 'CADJ': 'CbAdj', 'CABADJ': 'CbAdj',
    '1CAB': '1Cb', '2CAB': '2Cb', 'SOLDCAD': 'Sold Cad', 'ASSTEC': 'AssTec', 'ASSOPE': 'AssOp', 'ASSOP': 'AssOp',
    'TECNSISTTECNINF': 'TSTI', 'TECINFADJ': 'TIA', 'TECNINFADJ': 'TIA',
}

ESTADOS = {
    'falta': {'ordem': 0, 'rotulo': 'Falta no GesRUD', 'cor': 'danger', 'icone': 'ti-user-x'},
    'mais': {'ordem': 1, 'rotulo': 'A mais no GesRUD', 'cor': 'warning', 'icone': 'ti-user-plus'},
    'divergente': {'ordem': 2, 'rotulo': 'Com diferenças', 'cor': 'info', 'icone': 'ti-arrows-diff'},
    'ok': {'ordem': 3, 'rotulo': 'Coincide', 'cor': 'success', 'icone': 'ti-circle-check'},
    'invalida': {'ordem': 4, 'rotulo': 'Linha inválida', 'cor': 'secondary', 'icone': 'ti-alert-triangle'},
}


def _sem_acentos(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')


def _normalizar(texto):
    return re.sub(r'\s+', ' ', str(texto or '')).strip().casefold()


def _chave_posto(texto):
    return re.sub(r'[^0-9A-Z]', '', _sem_acentos(str(texto or '')).upper())


def _chave_nim(valor):
    """Devolve (chave, nim apresentado). A chave ignora zeros à esquerda (o Excel às vezes perde-os)."""
    if valor is None:
        return '', ''
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    texto = re.sub(r'\s+', '', str(valor))
    if not texto:
        return '', ''
    if texto.isdigit():
        return texto.lstrip('0') or '0', texto.zfill(8)
    return texto.upper(), texto


def _limpar_nsap(valor):
    """NSAP (coluna «Pernr» do SIG): só dígitos, sem espaços; '' se vazio ou inválido."""
    if valor is None:
        return ''
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    texto = re.sub(r'\s+', '', str(valor))
    return texto if texto.isdigit() and len(texto) <= 10 else ''


def _comparar_nomes(nome_sig, nome_gesru):
    """'igual', 'acentos' (só difere em acentuação/maiúsculas) ou 'diferente'."""
    a, b = _normalizar(nome_sig), _normalizar(nome_gesru)
    if a == b:
        return 'igual'
    if _sem_acentos(a) == _sem_acentos(b):
        return 'acentos'
    return 'diferente'


def _palavras_em_falta(origem, destino):
    """Palavras do nome `origem` que não aparecem no nome `destino` (para explicar a diferença)."""
    destino_palavras = set(_sem_acentos(_normalizar(destino)).split())
    return [p for p in str(origem or '').split() if _sem_acentos(p.casefold()) not in destino_palavras]


def _ler_excel(ficheiro):
    """Lê o Excel do SIG. Devolve a lista de linhas {linha, nim, nome, posto, situacao} ou levanta ValueError."""
    try:
        livro = openpyxl.load_workbook(io.BytesIO(ficheiro.read()), read_only=True, data_only=True)
    except Exception as erro:
        raise ValueError('Não foi possível abrir o ficheiro. Confirme que é um Excel (.xlsx) exportado do SIG.') from erro

    try:
        folha = livro.worksheets[0]
        linhas = folha.iter_rows(values_only=True)
        colunas = None
        numero_linha = 0
        # O cabeçalho é a primeira linha (até à 10.ª) que tenha NIM, Nome e Posto
        for numero_linha, linha in enumerate(linhas, start=1):
            cabecalhos = [_sem_acentos(_normalizar(c)) for c in linha]
            nim = next((i for i, c in enumerate(cabecalhos) if c.startswith('nim')), None)
            if nim is not None and 'nome' in cabecalhos and 'posto' in cabecalhos:
                colunas = {
                    'nim': nim,
                    'nome': cabecalhos.index('nome'),
                    'posto': cabecalhos.index('posto'),
                    'situacao': cabecalhos.index('subgrupo') if 'subgrupo' in cabecalhos else None,
                    'posicao': cabecalhos.index('posicao') if 'posicao' in cabecalhos else None,
                    'nsap': cabecalhos.index('pernr') if 'pernr' in cabecalhos else None,
                    'data_posto': cabecalhos.index('data posto') if 'data posto' in cabecalhos else None,
                }
                break
            if numero_linha >= 10:
                break
        if not colunas:
            raise ValueError('O ficheiro não tem as colunas «NIM / NII / NIP», «Nome» e «Posto».')

        def valor(linha, coluna):
            if coluna is None or coluna >= len(linha) or linha[coluna] is None:
                return ''
            if hasattr(linha[coluna], 'strftime'):
                return linha[coluna].strftime('%d/%m/%Y')
            return str(linha[coluna]).strip()

        registos = []
        for numero_linha, linha in enumerate(linhas, start=numero_linha + 1):
            if not linha or all(c in (None, '') for c in linha):
                continue
            chave, nim = _chave_nim(linha[colunas['nim']] if colunas['nim'] < len(linha) else None)
            registos.append({
                'linha': numero_linha,
                'chave': chave,
                'nim': nim,
                'nome': valor(linha, colunas['nome']),
                'posto': valor(linha, colunas['posto']),
                'situacao': valor(linha, colunas['situacao']),
                'nsap': _limpar_nsap(linha[colunas['nsap']] if colunas['nsap'] is not None and colunas['nsap'] < len(linha) else None),
                'posicao': valor(linha, colunas['posicao']),
                'data_posto': valor(linha, colunas['data_posto']),
            })
    finally:
        livro.close()

    if not registos:
        raise ValueError('O ficheiro não tem linhas de dados.')
    return registos


def _pessoas(queryset):
    return queryset.select_related(
        'user',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_colocacao__subunidade',
    )


def _dados_pessoa(pessoa):
    ident = getattr(pessoa.user, 'pessoa_vinculada_identificacao', None)
    colocacao = getattr(pessoa.user, 'pessoa_vinculada_colocacao', None)
    subunidade = colocacao.subunidade if colocacao and colocacao.subunidade_id else None
    return {
        'user_id': pessoa.user_id,
        'nim': pessoa.user.username,
        'nome': pessoa.nome or '',
        'nsap': pessoa.nsap or '',
        'posto': ident.posto_abreviatura if ident else '',
        'posto_id': ident.posto_categoria_civil_id if ident else None,
        'posto_ordem': int(ident.posto_categoria_civil.ordem) if ident and ident.posto_categoria_civil and ident.posto_categoria_civil.ordem is not None else 9999,
        'situacao': str(ident.situacao_atual) if ident and ident.situacao_atual_id else '',
        'subunidade': (subunidade.abreviatura_interna or subunidade.abreviatura) if subunidade else '',
        'data_antiguidade': ident.data_posto_categoria_civil.strftime('%d/%m/%Y') if ident and ident.data_posto_categoria_civil else '',
        'codigo': float(ident.codigo_antiguidade_relativa) if ident and ident.codigo_antiguidade_relativa is not None else None,
    }


def _formatar_codigo(codigo):
    return f'{codigo:.3f}'.replace('.', ',') if codigo is not None else '—'


def _verificar_antiguidade(linhas):
    """O Excel do SIG vem por antiguidade. Compara essa ordem com o código de antiguidade relativa do GesRUD.

    Calcula a maior sequência (pela ordem do SIG) cujos códigos já estão em ordem crescente: quem fica de fora
    é o conjunto mínimo de pessoas a reposicionar. Para cada uma sugere o intervalo de código pela posição no SIG.
    """
    comuns = [l for l in linhas if l['estado'] in ('ok', 'divergente')]
    for linha in comuns:
        linha['antiguidade'] = ''
        if linha['gesru']['codigo'] is None:
            linha['antiguidade'] = 'sem_codigo'
            linha['notas'].append('Sem código de antiguidade relativa no GesRUD.')
    com_codigo = [l for l in comuns if l['gesru']['codigo'] is not None]
    codigos = [l['gesru']['codigo'] for l in com_codigo]

    # Maior subsequência estritamente crescente (O(n²) chega para algumas centenas de linhas)
    n = len(codigos)
    comprimento, anterior = [1] * n, [-1] * n
    for i in range(n):
        for j in range(i):
            if codigos[j] < codigos[i] and comprimento[j] + 1 > comprimento[i]:
                comprimento[i], anterior[i] = comprimento[j] + 1, j
    em_ordem = set()
    i = max(range(n), key=lambda k: comprimento[k]) if n else -1
    while i != -1:
        em_ordem.add(i)
        i = anterior[i]

    def descrever(linha):
        pessoa = linha['gesru']
        return f"{_formatar_codigo(pessoa['codigo'])} ({pessoa['posto']} {pessoa['nome']})"

    for i, linha in enumerate(com_codigo):
        if i in em_ordem:
            continue
        linha['antiguidade'] = 'fora_ordem'
        antes = next((com_codigo[k] for k in range(i - 1, -1, -1) if k in em_ordem), None)
        depois = next((com_codigo[k] for k in range(i + 1, n) if k in em_ordem), None)
        if antes and depois:
            sugestao = f"código entre {descrever(antes)} e {descrever(depois)}"
        elif antes:
            sugestao = f"código superior a {descrever(antes)}"
        elif depois:
            sugestao = f"código inferior a {descrever(depois)}"
        else:
            sugestao = ''
        linha['notas'].append(
            f"Antiguidade fora da ordem do SIG (código atual {_formatar_codigo(linha['gesru']['codigo'])})"
            + (f"; pelo SIG devia ter {sugestao}" if sugestao else '') + '.'
        )
    return sum(1 for l in comuns if l['antiguidade'] == 'fora_ordem'), sum(1 for l in comuns if l['antiguidade'] == 'sem_codigo')


def _comparar_nsap(linha, pessoa, nsap_em_uso, nsap_vistos):
    """Estado do NSAP («Pernr» do SIG) face ao GesRUD: igual, gravar (GesRUD sem NSAP), diferente ou conflito.
    Não altera o estado geral da linha nem as contagens."""
    sig = linha['sig_nsap']
    if not sig:
        return
    repetido = sig in nsap_vistos
    nsap_vistos.add(sig)
    if pessoa['nsap'] == sig:
        linha['nsap_estado'] = 'igual'
    elif repetido or nsap_em_uso.get(sig, pessoa['user_id']) != pessoa['user_id']:
        linha['nsap_estado'] = 'conflito'
        linha['notas'].append(f'NSAP {sig} já está atribuído a outra pessoa (ou repetido no ficheiro).')
    elif pessoa['nsap']:
        linha['nsap_estado'] = 'diferente'
        linha['notas'].append(f"NSAP diferente: SIG {sig}, GesRUD {pessoa['nsap']}.")
    else:
        linha['nsap_estado'] = 'gravar'


def _comparar(registos_sig):
    postos = list(PostosCategoriasCivis.objects.all())
    postos_por_chave = {_chave_posto(p.abreviatura): p for p in postos if p.abreviatura}
    postos_por_chave.update({_chave_posto(p.equiv_marinha_abreviatura): p for p in postos if p.equiv_marinha_abreviatura})

    def posto_gesru(posto_sig):
        chave = _chave_posto(posto_sig)
        return postos_por_chave.get(_chave_posto(POSTOS_SIG.get(chave, chave)))

    universo = _pessoas(PessoaVinculada.objects.filter(
        conta_administrativa=False,
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
    ))
    gesru = {}
    for pessoa in universo:
        chave, _ = _chave_nim(pessoa.user.username)
        gesru[chave] = _dados_pessoa(pessoa)

    # NIM do SIG que não estão no universo: ver se existem no GesRUD noutra situação
    em_falta = {r['chave'] for r in registos_sig if r['chave'] and r['chave'] not in gesru}
    fora_universo = {}
    if em_falta:
        candidatos = {}
        for r in registos_sig:
            if r['chave'] in em_falta:
                candidatos[r['nim']] = r['chave']
                candidatos[r['chave']] = r['chave']
        for pessoa in _pessoas(PessoaVinculada.objects.filter(conta_administrativa=False, user__username__in=list(candidatos))):
            chave, _ = _chave_nim(pessoa.user.username)
            fora_universo[chave] = _dados_pessoa(pessoa)

    linhas, vistos, postos_desconhecidos = [], {}, set()
    nsap_em_uso = {n: u for n, u in PessoaVinculada.objects.filter(nsap__isnull=False).values_list('nsap', 'user_id')}
    nsap_vistos = set()
    for r in registos_sig:
        linha = {
            'linha_excel': r['linha'], 'nim': r['nim'], 'sig_nome': r['nome'], 'sig_posto': r['posto'],
            'sig_situacao': r['situacao'], 'sig_nsap': r.get('nsap', ''), 'nsap_estado': '', 'sig_posicao': r['posicao'], 'sig_data_posto': r.get('data_posto', ''), 'gesru': None, 'notas': [],
            'dif_nome': '', 'dif_posto': False,
        }
        if not r['chave']:
            linha.update(estado='invalida', notas=['Linha sem NIM.'])
            linhas.append(linha)
            continue
        if r['chave'] in vistos:
            linha.update(estado='invalida', notas=[f"NIM repetido no ficheiro (ver linha {vistos[r['chave']]})."])
            linhas.append(linha)
            continue
        vistos[r['chave']] = r['linha']

        pessoa = gesru.get(r['chave'])
        if not pessoa:
            linha['estado'] = 'falta'
            outra = fora_universo.get(r['chave'])
            if outra:
                linha['gesru'] = outra
                motivos = []
                if outra['situacao'] != 'Ativo':
                    motivos.append(f"situação «{outra['situacao'] or 'sem situação'}»")
                if not outra['subunidade']:
                    motivos.append('sem subunidade')
                linha['notas'].append('Existe no GesRUD mas fora do universo: ' + (', '.join(motivos) or 'verificar') + '.')
            else:
                linha['notas'].append('NIM não existe no GesRUD.')
            linhas.append(linha)
            continue

        linha['gesru'] = pessoa
        linha['dif_nome'] = _comparar_nomes(r['nome'], pessoa['nome'])
        if linha['dif_nome'] == 'acentos':
            linha['notas'].append('Nome difere só na acentuação.')
        elif linha['dif_nome'] == 'diferente':
            so_sig = _palavras_em_falta(r['nome'], pessoa['nome'])
            so_gesru = _palavras_em_falta(pessoa['nome'], r['nome'])
            partes = []
            if so_sig:
                partes.append('no SIG mas não no GesRUD: ' + ' '.join(so_sig))
            if so_gesru:
                partes.append('no GesRUD mas não no SIG: ' + ' '.join(so_gesru))
            linha['notas'].append('Nome diferente' + (' (' + '; '.join(partes) + ')' if partes else '') + '.')

        posto = posto_gesru(r['posto'])
        if not posto:
            linha['dif_posto'] = True
            postos_desconhecidos.add(r['posto'] or '(vazio)')
            linha['notas'].append(f"Posto do SIG «{r['posto']}» não reconhecido.")
        elif posto.pk != pessoa['posto_id']:
            linha['dif_posto'] = True
            linha['notas'].append(f"Posto: SIG {posto.abreviatura}, GesRUD {pessoa['posto'] or 'sem posto'}.")
        linha['sig_posto_gesru'] = posto.abreviatura if posto else ''
        linha['estado'] = 'divergente' if linha['dif_posto'] or linha['dif_nome'] == 'diferente' else 'ok'
        _comparar_nsap(linha, pessoa, nsap_em_uso, nsap_vistos)
        linhas.append(linha)

    for chave, pessoa in gesru.items():
        if chave not in vistos:
            linhas.append({
                'linha_excel': None, 'nim': pessoa['nim'], 'sig_nome': '', 'sig_posto': '', 'sig_situacao': '',
                'sig_posicao': '', 'gesru': pessoa, 'estado': 'mais', 'dif_nome': '', 'dif_posto': False,
                'notas': ['Ativo com subunidade no GesRUD mas não consta no ficheiro do SIG.'],
            })

    fora_ordem, sem_codigo = _verificar_antiguidade(linhas)

    def ordem(linha):
        # Dentro de cada resultado mantém-se a ordem do SIG (antiguidade); quem não está no SIG vai pelo código
        pessoa = linha['gesru'] or {}
        codigo = pessoa.get('codigo')
        return (ESTADOS[linha['estado']]['ordem'], linha['linha_excel'] or 10 ** 6,
                pessoa.get('posto_ordem', 9999), codigo if codigo is not None else 10 ** 6, linha['nim'])

    linhas.sort(key=ordem)
    contagens = {estado: 0 for estado in ESTADOS}
    for linha in linhas:
        contagens[linha['estado']] += 1
    acentos = sum(1 for l in linhas if l['dif_nome'] == 'acentos')
    return {
        'linhas': linhas,
        'contagens': contagens,
        'acentos': acentos,
        'fora_ordem': fora_ordem,
        'sem_codigo': sem_codigo,
        'total_sig': len(registos_sig),
        'total_gesru': len(gesru),
        'postos_desconhecidos': sorted(postos_desconhecidos),
    }


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secpes_pessoal_administracao_verificacao_geral(request):
    if request.method == 'POST':
        if request.POST.get('acao') == 'descartar':
            request.session.pop(CHAVE_SESSAO, None)
            return redirect('em_secpes_pessoal_administracao_verificacao_geral')
        if request.POST.get('acao') == 'reverificar':
            # Volta a comparar o mesmo ficheiro do SIG com o estado atual do GesRUD (ex.: depois de ajustar antiguidades)
            anterior = request.session.get(CHAVE_SESSAO)
            if not anterior or not anterior.get('sig'):
                messages.error(request, 'Carregue de novo o ficheiro do SIG.')
            else:
                resultado = _comparar(anterior['sig'])
                resultado.update(sig=anterior['sig'], ficheiro=anterior['ficheiro'],
                                 data=timezone.localtime().strftime('%d/%m/%Y %H:%M'))
                request.session[CHAVE_SESSAO] = resultado
                messages.success(request, 'Relatório atualizado com os dados atuais do GesRUD.')
            return redirect('em_secpes_pessoal_administracao_verificacao_geral')

        ficheiro = request.FILES.get('ficheiro')
        if not ficheiro:
            messages.error(request, 'Escolha o ficheiro Excel exportado do SIG.')
        elif not ficheiro.name.lower().endswith(('.xlsx', '.xlsm')):
            messages.error(request, 'O ficheiro tem de ser Excel (.xlsx).')
        elif ficheiro.size > TAMANHO_MAXIMO:
            messages.error(request, 'O ficheiro é demasiado grande (máximo 10 MB).')
        else:
            try:
                registos = _ler_excel(ficheiro)
                resultado = _comparar(registos)
            except ValueError as erro:
                messages.error(request, str(erro))
            else:
                resultado['sig'] = registos
                resultado['ficheiro'] = ficheiro.name
                resultado['data'] = timezone.localtime().strftime('%d/%m/%Y %H:%M')
                request.session[CHAVE_SESSAO] = resultado
        return redirect('em_secpes_pessoal_administracao_verificacao_geral')

    relatorio = request.session.get(CHAVE_SESSAO)
    if relatorio:
        for linha in relatorio['linhas']:
            linha['info'] = ESTADOS[linha['estado']]
    estados = [{'chave': chave, 'total': relatorio['contagens'][chave], **info} for chave, info in ESTADOS.items()] if relatorio else []
    return render(request, 'gestao/em/secpes/pessoal/administracao/verificacao_geral.html', {
        'relatorio': relatorio,
        'estados': estados,
        'nsap_por_gravar': sum(1 for l in relatorio['linhas'] if l.get('nsap_estado') == 'gravar') if relatorio else 0,
        'nsap_diferentes': sum(1 for l in relatorio['linhas'] if l.get('nsap_estado') == 'diferente') if relatorio else 0,
        **(_listas_comparacao_antiguidade(relatorio) if relatorio else {}),
    })


def _plano_antiguidade(relatorio):
    """Novos códigos de antiguidade relativa para o GesRUD ficar pela ordem do SIG.

    Só mexe em quem está fora da ordem (ou sem código): os restantes mantêm o código e servem de âncora.
    Cada grupo de pessoas a mover recebe códigos repartidos entre o código da âncora anterior e o da seguinte,
    com 3 casas decimais e sem repetir códigos já usados por pessoal ativo.
    Devolve (alteracoes {user_id: (antigo, novo)}, falhas [texto]).
    """
    from decimal import Decimal, ROUND_HALF_UP
    from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao

    milesimo = Decimal('0.001')
    comuns = sorted((l for l in relatorio['linhas'] if l['estado'] in ('ok', 'divergente')), key=lambda l: l['linha_excel'] or 0)

    def codigo(linha):
        valor = linha['gesru'].get('codigo')
        return Decimal(str(valor)).quantize(milesimo) if valor is not None else None

    fixo = [bool(codigo(l) is not None and not l.get('antiguidade')) for l in comuns]
    a_mover = {l['gesru']['user_id'] for l, f in zip(comuns, fixo) if not f}
    usados = {
        Decimal(c).quantize(milesimo) for u, c in PessoaVinculadaIdentificacao.objects.filter(
            situacao_atual__situacao_atual='Ativo', codigo_antiguidade_relativa__isnull=False,
        ).values_list('user_id', 'codigo_antiguidade_relativa') if u not in a_mover
    }

    alteracoes, falhas, i = {}, [], 0
    while i < len(comuns):
        if fixo[i]:
            i += 1
            continue
        fim = i
        while fim + 1 < len(comuns) and not fixo[fim + 1]:
            fim += 1
        grupo = comuns[i:fim + 1]
        antes = codigo(comuns[i - 1]) if i > 0 else None
        depois = codigo(comuns[fim + 1]) if fim + 1 < len(comuns) else None
        m = len(grupo)
        if antes is None and depois is None:
            antes, depois = Decimal('0'), Decimal(m + 1)
        elif antes is None:
            antes = max(Decimal('0'), depois - (m + 1))
        elif depois is None:
            depois = antes + (m + 1)
        passo = (depois - antes) / (m + 1)
        novos, anterior = [], antes
        for k, linha in enumerate(grupo, start=1):
            novo = (antes + passo * k).quantize(milesimo, rounding=ROUND_HALF_UP)
            while novo <= anterior or novo in usados:
                novo += milesimo
            if novo >= depois:
                novos = None
                break
            novos.append(novo)
            anterior = novo
        if novos is None:
            falhas.append('Sem espaço entre os códigos ' + _formatar_codigo(float(antes)) + ' e ' + _formatar_codigo(float(depois))
                          + ' para ' + ', '.join(l['nim'] for l in grupo) + '.')
        else:
            for linha, novo in zip(grupo, novos):
                alteracoes[linha['gesru']['user_id']] = (codigo(linha), novo)
                usados.add(novo)
        i = fim + 1
    return alteracoes, falhas


def _listas_comparacao_antiguidade(relatorio):
    """Pessoas que estão no SIG e no GesRUD, pela ordem do SIG e pela ordem do código do GesRUD (modal «Comparação»)."""
    comuns = [l for l in relatorio['linhas'] if l['estado'] in ('ok', 'divergente')]
    lista_sig = sorted(comuns, key=lambda l: l['linha_excel'] or 0)
    posicao_sig = {l['nim']: i for i, l in enumerate(lista_sig, start=1)}
    lista_gesru = sorted(comuns, key=lambda l: (l['gesru']['codigo'] is None, l['gesru']['codigo'] or 0, l['nim']))
    posicao_gesru = {l['nim']: i for i, l in enumerate(lista_gesru, start=1)}

    def item(linha, posicao, outra_posicao):
        pessoa = linha['gesru']
        return {
            'posicao': posicao, 'outra_posicao': outra_posicao, 'nim': linha['nim'], 'user_id': pessoa['user_id'],
            'posto': pessoa['posto'], 'nome': pessoa['nome'], 'sig_posto': linha['sig_posto'], 'sig_nome': linha['sig_nome'],
            'codigo': pessoa['codigo'], 'mal': bool(linha.get('antiguidade')),
            'sig_data': linha.get('sig_data_posto', ''), 'gesru_data': pessoa.get('data_antiguidade', ''),
            'dif_data': bool(linha.get('sig_data_posto')) and linha.get('sig_data_posto') != pessoa.get('data_antiguidade', ''),
        }

    comparacao_gesru = [item(l, i, posicao_sig[l['nim']]) for i, l in enumerate(lista_gesru, start=1)]

    # «Ajustar ao SIG»: código que cada pessoa a reposicionar passa a ter (aplicado na tabela pelo browser)
    plano, falhas = _plano_antiguidade(relatorio) if relatorio.get('fora_ordem') or relatorio.get('sem_codigo') else ({}, [])
    for dados in comparacao_gesru:
        alteracao = plano.get(dados['user_id'])
        dados['codigo_plano'] = float(alteracao[1]) if alteracao else None
    return {
        'plano_antiguidade': len(plano),
        'plano_antiguidade_falhas': falhas,
        'comparacao_sig': [item(l, i, posicao_gesru[l['nim']]) for i, l in enumerate(lista_sig, start=1)],
        'comparacao_gesru': comparacao_gesru,
        'datas_diferentes': sum(1 for p in comparacao_gesru if p['dif_data']),
    }


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_verificacao_geral_exportar(request):
    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        messages.error(request, 'Não há relatório para exportar. Carregue primeiro o ficheiro do SIG.')
        return redirect('em_secpes_pessoal_administracao_verificacao_geral')

    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    livro = openpyxl.Workbook()
    folha = livro.active
    folha.title = 'Verificação Geral'
    folha.append([f"Verificação Geral SIG × GesRUD — {relatorio['ficheiro']} — {relatorio['data']}"])
    folha['A1'].font = Font(bold=True, size=12)
    folha.append([
        f"SIG: {relatorio['total_sig']} linhas · GesRUD (ativos com subunidade): {relatorio['total_gesru']} · "
        + ' · '.join(f"{ESTADOS[e]['rotulo']}: {n}" for e, n in relatorio['contagens'].items() if n)
    ])
    folha.append([])
    cabecalho = ['Resultado', 'NIM', 'Posto SIG', 'Posto GesRUD', 'Código antiguidade', 'Nome SIG', 'Nome GesRUD', 'Subunidade GesRUD',
                 'Situação GesRUD', 'Situação SIG', 'Posição SIG', 'Linha Excel', 'Observações']
    folha.append(cabecalho)
    for celula in folha[4]:
        celula.font = Font(bold=True)
        celula.fill = PatternFill('solid', fgColor='E9ECEF')
    cores = {'falta': 'F8D7DA', 'mais': 'FFF3CD', 'divergente': 'CFF4FC', 'invalida': 'E2E3E5'}
    for linha in relatorio['linhas']:
        pessoa = linha['gesru'] or {}
        folha.append([
            ESTADOS[linha['estado']]['rotulo'], linha['nim'], linha['sig_posto'], pessoa.get('posto', ''),
            pessoa.get('codigo'),
            linha['sig_nome'], pessoa.get('nome', ''), pessoa.get('subunidade', ''), pessoa.get('situacao', ''),
            linha['sig_situacao'], linha['sig_posicao'], linha['linha_excel'] or '', ' '.join(linha['notas']),
        ])
        if linha['estado'] in cores:
            folha.cell(row=folha.max_row, column=1).fill = PatternFill('solid', fgColor=cores[linha['estado']])
        folha.cell(row=folha.max_row, column=5).number_format = '0.000'
        if linha.get('antiguidade'):
            folha.cell(row=folha.max_row, column=5).fill = PatternFill('solid', fgColor='F8D7DA')
    larguras = [18, 11, 12, 12, 12, 42, 42, 14, 16, 22, 30, 10, 70]
    for indice, largura in enumerate(larguras, start=1):
        folha.column_dimensions[get_column_letter(indice)].width = largura
    for linha in folha.iter_rows(min_row=5, min_col=13, max_col=13):
        linha[0].alignment = Alignment(wrap_text=True, vertical='top')
    folha.freeze_panes = 'A5'
    folha.auto_filter.ref = f"A4:{get_column_letter(len(cabecalho))}{folha.max_row}"

    resposta = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    nome = timezone.localtime().strftime('verificacao_geral_%Y%m%d_%H%M.xlsx')
    resposta['Content-Disposition'] = f'attachment; filename="{nome}"'
    livro.save(resposta)
    return resposta


def _aplicar_nome_sig(relatorio, linha, pessoa=None):
    """Grava o nome do SIG (em maiúsculas) no GesRUD e atualiza a linha e as contagens do relatório.
    Devolve uma mensagem de erro ou None."""
    user_id = linha['gesru']['user_id']
    pessoa = pessoa or PessoaVinculada.objects.filter(user_id=user_id, conta_administrativa=False).first()
    if not pessoa:
        return 'A pessoa já não existe no GesRUD.'
    novo_nome = re.sub(r'\s+', ' ', linha['sig_nome']).strip().upper()
    if len(novo_nome) > PessoaVinculada._meta.get_field('nome').max_length:
        return 'O nome do SIG é demasiado comprido.'
    pessoa.nome = novo_nome
    pessoa.save(update_fields=['nome'])

    if linha['dif_nome'] == 'acentos':
        relatorio['acentos'] -= 1
    linha['gesru']['nome'] = novo_nome
    linha['dif_nome'] = 'igual'
    linha['nome_atualizado'] = True
    linha['notas'] = [n for n in linha['notas'] if not n.startswith('Nome ')]
    novo_estado = 'divergente' if linha['dif_posto'] else 'ok'
    if novo_estado != linha['estado']:
        relatorio['contagens'][linha['estado']] -= 1
        relatorio['contagens'][novo_estado] += 1
        linha['estado'] = novo_estado
    return None


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_pessoal_administracao_verificacao_geral_copiar_nome(request):
    """Põe o nome do GesRUD igual ao do SIG, em maiúsculas. O nome vem do relatório na sessão, não do browser."""
    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        return JsonResponse({'success': False, 'message': 'O relatório expirou. Carregue de novo o ficheiro do SIG.'}, status=400)
    try:
        user_id = int(request.POST.get('user_id', ''))
    except ValueError:
        return JsonResponse({'success': False, 'message': 'Pessoa inválida.'}, status=400)

    linha = next((l for l in relatorio['linhas']
                  if l['estado'] in ('ok', 'divergente') and (l['gesru'] or {}).get('user_id') == user_id), None)
    if not linha or not linha['sig_nome'] or linha['dif_nome'] not in ('acentos', 'diferente'):
        return JsonResponse({'success': False, 'message': 'Este nome não tem diferenças para corrigir.'}, status=400)

    erro = _aplicar_nome_sig(relatorio, linha)
    if erro:
        return JsonResponse({'success': False, 'message': erro}, status=400)
    request.session.modified = True

    linha['info'] = ESTADOS[linha['estado']]
    html = render_to_string('gestao/em/secpes/pessoal/administracao/_verificacao_geral_linha.html', {'linha': linha}, request=request)
    return JsonResponse({'success': True, 'html': html, 'contagens': relatorio['contagens'], 'acentos': relatorio['acentos']})


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_pessoal_administracao_verificacao_geral_copiar_nomes_acentos(request):
    """Aplica o nome do SIG (em maiúsculas) a todos os nomes que diferem só na acentuação."""
    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        return JsonResponse({'success': False, 'message': 'O relatório expirou. Carregue de novo o ficheiro do SIG.'}, status=400)
    linhas = [l for l in relatorio['linhas']
              if l['estado'] in ('ok', 'divergente') and l['dif_nome'] == 'acentos' and l['sig_nome'] and (l['gesru'] or {}).get('user_id')]
    pessoas = PessoaVinculada.objects.filter(conta_administrativa=False, user_id__in=[l['gesru']['user_id'] for l in linhas]).in_bulk(field_name='user_id')
    atualizados, falhas = 0, []
    with transaction.atomic():
        for linha in linhas:
            pessoa = pessoas.get(linha['gesru']['user_id'])
            erro = _aplicar_nome_sig(relatorio, linha, pessoa) if pessoa else 'A pessoa já não existe no GesRUD.'
            if erro:
                falhas.append(f"{linha['nim']}: {erro}")
            else:
                atualizados += 1
    request.session.modified = True
    mensagem = f"{atualizados} nome{'s' if atualizados != 1 else ''} atualizado{'s' if atualizados != 1 else ''} a partir do SIG."
    if falhas:
        messages.warning(request, mensagem + ' Não foi possível atualizar: ' + '; '.join(falhas))
    else:
        messages.success(request, mensagem)
    return JsonResponse({'success': True, 'atualizados': atualizados})


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_pessoal_administracao_verificacao_geral_copiar_datas(request):
    """Põe a data de antiguidade do GesRUD igual à «Data Posto» do SIG, para todas as pessoas em que difere."""
    from datetime import datetime
    from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao

    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        messages.error(request, 'O relatório expirou. Carregue de novo o ficheiro do SIG.')
        return redirect('em_secpes_pessoal_administracao_verificacao_geral')

    alteracoes = {}
    for linha in relatorio['linhas']:
        data_sig = linha.get('sig_data_posto')
        if linha['estado'] in ('ok', 'divergente') and data_sig and data_sig != linha['gesru'].get('data_antiguidade', ''):
            try:
                alteracoes[linha['gesru']['user_id']] = (linha, datetime.strptime(data_sig, '%d/%m/%Y').date())
            except ValueError:
                pass
    if not alteracoes:
        messages.info(request, 'Não há datas de antiguidade diferentes para corrigir.')
        return redirect('em_secpes_pessoal_administracao_verificacao_geral')

    atualizadas = 0
    with transaction.atomic():
        for ident in PessoaVinculadaIdentificacao.objects.filter(user_id__in=alteracoes):
            linha, data = alteracoes[ident.user_id]
            ident.data_posto_categoria_civil = data
            ident.save(update_fields=['data_posto_categoria_civil'])
            linha['gesru']['data_antiguidade'] = data.strftime('%d/%m/%Y')
            atualizadas += 1

    if relatorio.get('sig'):
        # Recalcula o relatório com os dados atuais do GesRUD
        novo = _comparar(relatorio['sig'])
        novo.update(sig=relatorio['sig'], ficheiro=relatorio['ficheiro'], data=timezone.localtime().strftime('%d/%m/%Y %H:%M'))
        request.session[CHAVE_SESSAO] = novo
    else:
        request.session.modified = True
    messages.success(request, f"{atualizadas} data{'s' if atualizadas != 1 else ''} de antiguidade atualizada{'s' if atualizadas != 1 else ''} a partir do SIG.")
    return redirect('em_secpes_pessoal_administracao_verificacao_geral')


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_pessoal_administracao_verificacao_geral_gravar_nsap(request):
    """Grava o NSAP («Pernr» do SIG).
    modo «novos» (por omissão): só em quem ainda não tem NSAP, nunca substitui um existente.
    modo «diferentes»: substitui o NSAP de quem já tem um diferente do SIG (o pedido de confirmação é feito no ecrã)."""
    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        messages.error(request, 'O relatório expirou. Carregue de novo o ficheiro do SIG.')
        return redirect('em_secpes_pessoal_administracao_verificacao_geral')
    substituir = request.POST.get('modo') == 'diferentes'
    estado = 'diferente' if substituir else 'gravar'
    candidatos = {l['gesru']['user_id']: l['sig_nsap'] for l in relatorio['linhas'] if l.get('nsap_estado') == estado}
    gravados, ignorados = 0, 0
    with transaction.atomic():
        pessoas = (PessoaVinculada.objects.select_for_update(of=('self',)).order_by().filter(user_id__in=candidatos)
                   .filter(nsap__isnull=False) if substituir else
                   PessoaVinculada.objects.select_for_update(of=('self',)).order_by().filter(user_id__in=candidatos, nsap__isnull=True))
        for pessoa in pessoas:
            nsap = candidatos[pessoa.user_id]
            if pessoa.nsap == nsap or PessoaVinculada.objects.filter(nsap=nsap).exclude(pk=pessoa.pk).exists():
                ignorados += 1
                continue
            pessoa.nsap = nsap
            pessoa.save(update_fields=['nsap'])
            gravados += 1
    if relatorio.get('sig'):
        novo = _comparar(relatorio['sig'])
        novo.update(sig=relatorio['sig'], ficheiro=relatorio['ficheiro'], data=timezone.localtime().strftime('%d/%m/%Y %H:%M'))
        request.session[CHAVE_SESSAO] = novo
    verbo = 'atualizado' if substituir else 'gravado'
    mensagem = f"{gravados} NSAP {verbo}{'s' if gravados != 1 else ''} a partir do SIG."
    if ignorados:
        messages.warning(request, mensagem + f' {ignorados} ignorado{"s" if ignorados != 1 else ""} por já existir noutra pessoa.')
    else:
        messages.success(request, mensagem)
    return redirect('em_secpes_pessoal_administracao_verificacao_geral')


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_pessoal_administracao_verificacao_geral_ajustar_antiguidades(request):
    """Grava de uma vez os códigos de antiguidade relativa alterados na «Comparação/Correção»
    (arrastados à mão e/ou vindos do «Ajustar ao SIG»). Recebe `alteracoes` = [{user_id, codigo}] em JSON."""
    import json
    from decimal import Decimal, InvalidOperation
    from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao

    relatorio = request.session.get(CHAVE_SESSAO)
    if not relatorio:
        return JsonResponse({'success': False, 'message': 'O relatório expirou. Carregue de novo o ficheiro do SIG.'}, status=400)
    try:
        recebidas = json.loads(request.POST.get('alteracoes', ''))
        alteracoes = {}
        for item in recebidas:
            codigo = Decimal(str(item['codigo']).replace(',', '.')).quantize(Decimal('0.001'))
            if not Decimal('0') < codigo < Decimal('1000'):
                raise ValueError
            alteracoes[int(item['user_id'])] = codigo
    except (ValueError, TypeError, KeyError, InvalidOperation):
        return JsonResponse({'success': False, 'message': 'Alterações inválidas.'}, status=400)
    if not alteracoes:
        return JsonResponse({'success': False, 'message': 'Não há alterações para gravar.'}, status=400)

    # Só pessoas que estão na comparação (no SIG e no GesRUD)
    permitidos = {l['gesru']['user_id'] for l in relatorio['linhas'] if l['estado'] in ('ok', 'divergente')}
    if not set(alteracoes) <= permitidos:
        return JsonResponse({'success': False, 'message': 'Há pessoas que não fazem parte da comparação.'}, status=400)

    with transaction.atomic():
        for ident in PessoaVinculadaIdentificacao.objects.select_for_update(of=('self',)).filter(user_id__in=alteracoes).order_by():
            ident.codigo_antiguidade_relativa = alteracoes[ident.user_id]
            ident.save(update_fields=['codigo_antiguidade_relativa'])

    if relatorio.get('sig'):
        novo = _comparar(relatorio['sig'])
        novo.update(sig=relatorio['sig'], ficheiro=relatorio['ficheiro'], data=timezone.localtime().strftime('%d/%m/%Y %H:%M'))
        request.session[CHAVE_SESSAO] = novo
        restantes = novo['fora_ordem'] + novo['sem_codigo']
    else:
        restantes = None
    n = len(alteracoes)
    mensagem = f"{n} código{'s' if n != 1 else ''} de antiguidade relativa gravado{'s' if n != 1 else ''}."
    if restantes:
        messages.warning(request, mensagem + f" Ainda há {restantes} pessoa{'s' if restantes != 1 else ''} fora da ordem do SIG.")
    else:
        messages.success(request, mensagem + (' O GesRUD está pela ordem do SIG.' if restantes == 0 else ''))
    return JsonResponse({'success': True})
