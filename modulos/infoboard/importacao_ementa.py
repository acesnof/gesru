import re
from datetime import date, datetime, timedelta
from pathlib import Path
from unicodedata import normalize
from zipfile import ZipFile

import pdfplumber
from openpyxl import load_workbook

from .models import Ementa

CAMPOS = {campo.name: campo.max_length for campo in Ementa._meta.fields if campo.max_length}
TIPOS = ("sopa", "prato", "dieta", "vegetariano")
ROTULOS = (*TIPOS, "sobremesa")
SEMANA = re.compile(r"semana\s+de\s+(\d{1,2})(?:\s*/\s*(\d{1,2}))?\s+a\s+(\d{1,2})\s*/\s*(\d{1,2})(?:\s*/\s*(\d{4}))?", re.I)


def texto(valor):
    return "" if valor in (None, 0, "0") else " ".join(str(valor).replace("\x00", "").split())


def chave(valor):
    ascii_texto = normalize("NFKD", texto(valor)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_texto.lower()).strip("_")


def texto_refeicao(valor):
    valor = texto(valor)
    return valor[:1].upper() + valor[1:]


def datas_semana(intervalo, ano):
    dia, mes, ultimo, mes_final, ano_final = intervalo.groups()
    fim = date(int(ano_final or ano), int(mes_final), int(ultimo))
    inicio = fim - timedelta(days=6)
    if inicio.day != int(dia) or inicio.month != int(mes or mes_final):
        raise ValueError("O cabeçalho semanal deve indicar um intervalo de sete dias.")
    return [inicio + timedelta(days=i) for i in range(7)]


def linhas_pdf(zona):
    for linha in zona.extract_text_lines(y_tolerance=2):
        centros = [(c["top"] + c["bottom"]) / 2 for c in linha["chars"]]
        yield sum(centros) / len(centros), linha["text"]


def pequenos_almocos_pdf(pagina, celulas):
    x0, topo, x1, _ = celulas[0]
    fundo = celulas[-1][3]
    blocos = []
    anterior = None
    # A ordem dos caracteres no PDF ajuda a recuperar texto que cruza a borda do dia.
    for char in pagina.chars:
        posicao = char["top"]
        if not (char["upright"] and x0 <= (char["x0"] + char["x1"]) / 2 <= x1
                and topo - 2 <= posicao <= fundo + 2):
            continue
        if anterior is None or posicao < anterior - 1 or posicao - anterior > 1.65 * char["height"]:
            blocos.append((posicao, []))
        elif posicao > anterior + 1:
            blocos[-1][1].append(" ")
        blocos[-1][1].append(char["text"])
        anterior = posicao
    if len(blocos) == len(celulas):
        return ["".join(chars) for _, chars in sorted(blocos)]
    return [pagina.crop(celula).extract_text() for celula in celulas]


def ler_pdf(ficheiro, ano):
    with pdfplumber.open(ficheiro) as pdf:
        if len(pdf.pages) > 54:
            raise ValueError("O PDF pode ter até 54 páginas.")
        for pagina in pdf.pages:
            intervalo = SEMANA.search(texto(pagina.extract_text()))
            tabela = next((t for t in pagina.find_tables() if len(t.cells) == 7
                           and len({c[0] for c in t.cells}) == 1), None)
            if not intervalo or tabela is None:
                raise ValueError(f"A página {pagina.page_number} não segue o modelo semanal da ementa.")
            datas = datas_semana(intervalo, ano)
            celulas = sorted(tabela.cells, key=lambda celula: celula[1])
            _, topo, esquerda, _ = celulas[0]
            fundo = celulas[-1][3]
            bordas = [e for e in pagina.horizontal_edges if e["width"] > 250 and abs(e["top"] - topo) < 2]
            if not bordas:
                raise ValueError(f"Não foi possível localizar as colunas da página {pagina.page_number}.")
            direita = max(e["x1"] for e in bordas)
            meio = (esquerda + direita) / 2
            palavras = pagina.crop((esquerda, topo, direita, fundo)).extract_words()
            rotulos = [p for p in palavras if chave(p["text"]) in ROTULOS
                       and abs((p["x0"] + p["x1"]) / 2 - meio) < 24]
            if not rotulos:
                raise ValueError(f"Não foi possível identificar as refeições da página {pagina.page_number}.")
            colunas = {
                "almoco": (esquerda, min(p["x0"] for p in rotulos) - .5),
                "jantar": (max(p["x1"] for p in rotulos) + .5, direita),
            }
            pequenos_almocos = pequenos_almocos_pdf(pagina, celulas)
            fracoes = {}
            for i, (_, y0, _, y1) in enumerate(celulas):
                altura = y1 - y0
                centros = {
                    chave(p["text"]): (p["top"] + p["bottom"]) / 2
                    for p in rotulos if y0 <= (p["top"] + p["bottom"]) / 2 < y1
                }
                tipos = TIPOS if i < 5 or centros.keys() & {"vegetariano", "dieta"} else TIPOS[:2]
                if all(tipo in centros for tipo in TIPOS):
                    fracoes = {tipo: (centros[tipo] - y0) / altura for tipo in TIPOS}
                if "sopa" in centros and "prato" in centros:
                    passo = centros["prato"] - centros["sopa"]
                    for indice, tipo in enumerate(tipos):
                        centros.setdefault(tipo, centros["sopa"] + indice * passo)
                else:
                    for indice, tipo in enumerate(tipos):
                        centros.setdefault(tipo, y0 + altura * fracoes.get(tipo, (indice + .5) / len(tipos)))
                linha = {"data": datas[i], "pequeno_almoco": pequenos_almocos[i]}
                for refeicao, (inicio, fim) in colunas.items():
                    grupos = {tipo: [] for tipo in centros}
                    for posicao, conteudo in linhas_pdf(pagina.within_bbox((inicio, y0 - 1, fim, y1 + 1))):
                        tipo = min(centros, key=lambda nome: abs(centros[nome] - posicao))
                        grupos[tipo].append(conteudo)
                    for tipo in grupos.keys() - {"dieta"}:
                        linha[f"{tipo}_{refeicao}"] = " ".join(grupos[tipo])
                yield linha


def data_excel(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto(valor), formato).date()
        except ValueError:
            pass
    raise ValueError(f"Data inválida no Excel: {texto(valor)}.")


def ler_semana_excel(linhas, datas):
    dias = ("segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo")
    for indice, linha in enumerate(linhas):
        nomes = [chave(v) for v in linha]
        pequeno = next((i for i, nome in enumerate(nomes)
                        if nome in ("peq_almoco", "pequeno_almoco")), None)
        if pequeno is not None and "almoco" in nomes and "jantar" in nomes:
            almoco, jantar = nomes.index("almoco"), nomes.index("jantar")
            break
    else:
        raise ValueError("A semana do Excel deve ter os cabeçalhos das refeições.")
    blocos = []
    for linha in linhas[indice + 1:]:
        dia = next((chave(v).split("_")[0] for v in linha[:pequeno]
                    if chave(v).split("_")[0] in dias), None)
        if dia:
            if len(blocos) == 7 or dia != dias[len(blocos)]:
                raise ValueError("Os dias da semana do Excel devem estar ordenados de segunda a domingo.")
            blocos.append([])
        if blocos:
            blocos[-1].append(linha)
    if len(blocos) != 7:
        raise ValueError("Cada semana do Excel deve ter os sete dias identificados.")
    for data, bloco in zip(datas, blocos):
        linha = {"data": data, "pequeno_almoco": next((r[pequeno] for r in bloco if texto(r[pequeno])), "")}
        indice_tipo = 0
        for registo in bloco:
            tipo = next((chave(v) for v in registo[almoco + 1:jantar] if chave(v) in ROTULOS), None)
            if not tipo and not texto(registo[almoco]) and not texto(registo[jantar]):
                continue
            if tipo is None and indice_tipo < len(TIPOS):
                tipo = TIPOS[indice_tipo]
            indice_tipo += 1
            if tipo and tipo != "dieta":
                linha[f"{tipo}_almoco"] = registo[almoco]
                linha[f"{tipo}_jantar"] = registo[jantar]
        yield linha


def ler_excel(ficheiro, ano):
    with ZipFile(ficheiro) as arquivo:
        if sum(item.file_size for item in arquivo.infolist()) > 32 * 1024 * 1024:
            raise ValueError("O conteúdo do Excel é demasiado grande.")
    ficheiro.seek(0)
    livro = load_workbook(ficheiro, read_only=True, data_only=True)
    try:
        for folha in livro.worksheets:
            if (folha.max_row or 0) > 3000 or (folha.max_column or 0) > 128:
                raise ValueError("O Excel excede as dimensões do modelo de ementa.")
            linhas = list(folha.iter_rows(max_col=folha.max_column or 32, max_row=folha.max_row or 3000,
                                          values_only=True))
            semanas = []
            for indice, valores in enumerate(linhas):
                colunas = {}
                for coluna, valor in enumerate(valores):
                    nome = chave(valor)
                    tipo, _, refeicao = nome.rpartition("_")
                    if f"{refeicao}_{tipo}" in CAMPOS:
                        nome = f"{refeicao}_{tipo}"
                    if nome in ("data", *CAMPOS):
                        colunas[nome] = coluna
                if "data" in colunas and len(colunas) > 1:
                    for dados in linhas[indice + 1:]:
                        linha = {campo: dados[coluna] for campo, coluna in colunas.items()}
                        if any(texto(v) for v in linha.values()):
                            linha["data"] = data_excel(linha["data"])
                            yield linha
                    break
                intervalo = next((SEMANA.search(texto(v)) for v in valores if SEMANA.search(texto(v))), None)
                if intervalo:
                    semanas.append((indice, datas_semana(intervalo, ano)))
            for (inicio, datas), (fim, _) in zip(semanas, semanas[1:] + [(len(linhas), None)]):
                yield from ler_semana_excel(linhas[inicio + 1:fim], datas)
    finally:
        livro.close()


def ler_ementa(ficheiro, ano):
    leitores = {".pdf": ler_pdf, ".xlsx": ler_excel}
    extensao = Path(ficheiro.name).suffix.lower()
    if extensao not in leitores or ficheiro.size > 10 * 1024 * 1024:
        raise ValueError("Escolhe um ficheiro PDF ou Excel (.xlsx) até 10 MB.")
    linhas = {}
    for linha in leitores[extensao](ficheiro, ano):
        data = linha["data"]
        valores = {campo: texto_refeicao(linha.get(campo)) for campo in CAMPOS}
        if not any(valores.values()):
            continue
        if data in linhas:
            raise ValueError(f"O ficheiro contém mais de uma ementa para {data:%d/%m/%Y}.")
        linhas[data] = valores
    if not linhas or len(linhas) > 366:
        raise ValueError("O ficheiro deve conter entre 1 e 366 ementas com data.")
    return dict(sorted(linhas.items()))
