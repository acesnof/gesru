"""Leitura e revisão de nomeações, sem gravar durante a análise."""
import csv
import re
import unicodedata
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from modulos.administracao.models import (
    Generos, SituacoesGerais, SituacoesAtuais, PostosCategoriasCivis,
    FormasPrestacaoServico, CategoriasMilitares, SubCategoriasMilitares,
    UnidadesEstabelecimentosOrgaos,
)
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada, PessoaVinculadaIdentificacao, PessoaVinculadaColocacaoGeral,
)

MAX_ROWS = 500
MAX_FILE_SIZE = 10 * 1024 * 1024


def normalizar(value):
    value = unicodedata.normalize('NFKD', str(value or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', value.lower())


def resolver_abreviatura(value, objetos):
    chave = normalizar(value)
    # Uma abreviatura ambígua exige escolha humana.
    encontrados = [o for o in objetos if chave and chave in {
        normalizar(o.abreviatura), normalizar(o.extenso),
    }]
    return encontrados[0] if len(encontrados) == 1 else None


def ler_fonte(ficheiro=None, texto=''):
    if ficheiro:
        if ficheiro.size > MAX_FILE_SIZE:
            raise ValidationError('O ficheiro excede o limite de 10 MB.')
        extensao = Path(ficheiro.name).suffix.lower()
        if extensao == '.pdf':
            try:
                from pypdf import PdfReader
            except ImportError as exc:
                raise ValidationError('A leitura de PDF não está disponível neste servidor. É necessário instalar a dependência pypdf no ambiente da aplicação.') from exc
            try:
                reader = PdfReader(ficheiro)
                if len(reader.pages) > 40:
                    raise ValidationError('O PDF excede o limite de 40 páginas.')
                texto = '\n'.join(p.extract_text(extraction_mode='layout') or '' for p in reader.pages)
            except ValidationError:
                raise
            except Exception as exc:
                raise ValidationError('Não foi possível ler o PDF. Verifique se está válido e sem palavra-passe.') from exc
            if not texto.strip():
                raise ValidationError('O PDF não contém texto selecionável. Cole o texto obtido por OCR.')
        elif extensao == '.xlsx':
            from openpyxl import load_workbook
            try:
                with ZipFile(ficheiro) as archive:
                    if sum(i.file_size for i in archive.infolist()) > 40 * 1024 * 1024:
                        raise ValidationError('O Excel descomprimido excede 40 MB.')
                ficheiro.seek(0)
                workbook = load_workbook(ficheiro, read_only=True, data_only=True)
                linhas = []
                try:
                    for sheet in workbook:
                        if (sheet.max_row or 0) > 3000:
                            raise ValidationError('O Excel excede o limite de 3000 linhas.')
                        for row in sheet.iter_rows(max_col=40):
                            if len(linhas) >= 3000:
                                raise ValidationError('O Excel excede o limite de 3000 linhas.')
                            valores = []
                            for cell in row[:40]:
                                value = cell.value
                                if isinstance(value, (int, float)) and not isinstance(value, bool) and value == int(value):
                                    value = str(int(value))
                                    if re.fullmatch(r'0{8}', cell.number_format or ''):
                                        value = value.zfill(8)
                                valores.append(str(value or '').strip())
                            linhas.append(valores)
                finally:
                    workbook.close()
                return linhas
            except ValidationError:
                raise
            except Exception as exc:
                raise ValidationError('Não foi possível ler o Excel. Utilize um ficheiro .xlsx válido.') from exc
        elif extensao in {'.csv', '.txt'}:
            try:
                texto = ficheiro.read().decode('utf-8-sig')
            except UnicodeDecodeError:
                ficheiro.seek(0)
                texto = ficheiro.read().decode('cp1252')
        else:
            raise ValidationError('Utilize PDF, Excel (.xlsx), CSV ou TXT.')
    if len(texto) > 500000:
        raise ValidationError('O texto excede o limite de 500 000 caracteres.')
    primeiras = texto.splitlines()[:5]
    if any('nim' in [normalizar(c) for c in l.split(',')] and
           'nome' in [normalizar(c) for c in l.split(',')] for l in primeiras):
        return list(csv.reader(texto.splitlines()))
    return [re.split(r'\t|;|\s{2,}', linha.strip()) for linha in texto.splitlines() if linha.strip()]


def extrair_candidatos(linhas, postos, formas):
    candidatos, vistos, avisos = [], set(), []
    regimes_por_posto = {}
    for forma in formas:
        relacao = getattr(forma, 'postos_categorias_civis', None)
        if relacao is not None:
            for posto in relacao.all():
                regimes_por_posto.setdefault(posto.pk, []).append(forma)
    cabecalho = None
    aliases = {'nim': {'nim', 'username', 'numeromecanografico'},
               'nome': {'nome', 'nomecompleto'}, 'posto': {'posto', 'postocategoriacivil'},
               'forma': {'regime', 'fps', 'formaprestacaoservico', 'formadeprestacaodeservico'}}
    for cells in linhas:
        chaves = [normalizar(c) for c in cells]
        mapa = {key: next((i for i, c in enumerate(chaves) if c in values), None)
                for key, values in aliases.items()}
        if mapa['nim'] is not None and mapa['nome'] is not None:
            cabecalho = mapa
            continue
        linha = ' '.join(cells)
        match = re.search(r'(?<!\d)(\d{8})(?!\d)', linha)
        if cabecalho:
            get = lambda key: cells[cabecalho[key]].strip() if cabecalho[key] is not None and cabecalho[key] < len(cells) else ''
            nim = get('nim')
            if not re.fullmatch(r'\d{8}', nim):
                if any(cells):
                    avisos.append('Linha ignorada: NIM ausente ou diferente de 8 dígitos. Verifique os zeros iniciais no Excel.')
                continue
            nome, posto_texto, forma_texto = get('nome'), get('posto'), get('forma')
        elif match:
            nim = match.group(1)
            antes, depois = linha[:match.start()], linha[match.end():]
            antes = re.sub(r'^\s*[a-z]{1,3}[.)]\s*', '', antes, flags=re.I)
            antes = re.sub(r'\bNIM\s*[:.-]?\s*$', '', antes, flags=re.I).strip()
            tokens = antes.split()
            posto_texto = next((t for t in tokens if resolver_abreviatura(t, postos)), tokens[0] if tokens else '')
            forma_texto = next((t for t in tokens if resolver_abreviatura(t, formas)), '')
            nome = re.split(r',\s*(?:do|da|dos|das)\s+', depois.lstrip(' ,;:–-'), flags=re.I)[0].strip(' ;,.')
        else:
            continue
        if nim in vistos:
            avisos.append(f'NIM {nim} repetido na origem; foi mantida a primeira ocorrência.')
            continue
        vistos.add(nim)
        posto = resolver_abreviatura(posto_texto, postos)
        forma = resolver_abreviatura(forma_texto, formas)
        if not forma_texto and posto:
            permitidos = regimes_por_posto.get(posto.pk, [])
            if len(permitidos) == 1 and normalizar(permitidos[0].abreviatura) == 'qp':
                forma = permitidos[0]
        nome = nome.upper()
        candidatos.append({'nim': nim, 'nome': nome, 'apelido_em_uso': nome.split()[-1] if nome.split() else '',
                           'posto_categoria_civil': posto.pk if posto else '',
                           'situacao_geral': posto.situacao_geral_id if posto else '',
                           'forma_prestacao_servico': forma.pk if forma else '',
                           'origem': linha, 'posto_origem': posto_texto, 'forma_origem': forma_texto})
        if len(candidatos) > MAX_ROWS:
            raise ValidationError('Analise no máximo 500 militares de cada vez.')
    if not candidatos:
        raise ValidationError('Não foram encontrados militares com NIM de 8 dígitos. No Excel, use colunas NIM, Nome, Posto e Regime; no texto, use «SOLD RC NIM 01234567, NOME COMPLETO».')
    return candidatos, list(dict.fromkeys(avisos))


def identificacao_ativa(identificacao):
    situacao = getattr(identificacao, 'situacao_atual', None)
    return normalizar(getattr(situacao, 'situacao_atual', '')) == 'ativo'


class PostoRamoChoiceField(forms.ModelChoiceField):
    ramo = 'Exército'

    def label_from_instance(self, obj):
        if self.ramo == 'Marinha':
            return (obj.equiv_marinha_abreviatura or '').strip()
        return obj.designacao_para_ramo(self.ramo)


class FormandoImportacaoForm(forms.Form):
    nim = forms.CharField(label='NIM', max_length=User._meta.get_field('username').max_length)
    nome = forms.CharField(label='Nome completo', max_length=200)
    apelido_em_uso = forms.CharField(label='Apelido em uso', max_length=20)
    genero = forms.ModelChoiceField(Generos.objects.all(), label='Género')
    ramo = forms.ChoiceField(choices=PessoaVinculadaIdentificacao.RAMO_CHOICES, initial='Exército', label='Ramo')
    situacao_geral = forms.ModelChoiceField(SituacoesGerais.objects.all(), label='Situação geral')
    situacao_atual = forms.ModelChoiceField(SituacoesAtuais.objects.all(), label='Situação atual')
    posto_categoria_civil = PostoRamoChoiceField(PostosCategoriasCivis.objects.all(), label='Posto')
    forma_prestacao_servico = forms.ModelChoiceField(FormasPrestacaoServico.objects.all(), label='Regime')
    data_colocacao_subunidade = forms.DateField(label='Data de apresentação na subunidade', input_formats=['%Y-%m-%d'], widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}))
    unidade_estabelecimento_orgao = forms.ModelChoiceField(UnidadesEstabelecimentosOrgaos.objects.all(), label='U/E/O')

    def __init__(self, *args, existente=False, **kwargs):
        kwargs.setdefault('auto_id', False)
        super().__init__(*args, **kwargs)
        self.existente = existente
        self.fields['posto_categoria_civil'].ramo = (
            self.data.get('ramo', 'Exército') if self.is_bound else self.initial.get('ramo', 'Exército')
        )
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control form-control-sm'
        for name in ('nome', 'apelido_em_uso'):
            self.fields[name].widget.attrs.update({
                'aria-label': self.fields[name].label,
                'placeholder': self.fields[name].label,
            })
        if existente:
            self.fields['nim'].widget.attrs['readonly'] = True

    def clean(self):
        data = super().clean()
        for name in ('nome', 'apelido_em_uso'):
            if data.get(name):
                data[name] = data[name].upper()
        if data.get('nim') and not self.existente:
            data['nim'] = data['nim'].strip().upper()
        posto, forma = data.get('posto_categoria_civil'), data.get('forma_prestacao_servico')
        if posto and data.get('ramo') == 'Marinha' and not (posto.equiv_marinha_abreviatura or '').strip():
            self.add_error('posto_categoria_civil', 'Este posto não tem equivalência da Marinha configurada. Escolha um posto da Marinha disponível.')
        if posto and posto.situacao_geral_id != getattr(data.get('situacao_geral'), 'pk', None):
            self.add_error('posto_categoria_civil', 'O posto não pertence à situação geral escolhida.')
        if posto and forma and data.get('ramo') != 'Marinha' and not forma.postos_categorias_civis.filter(pk=posto.pk).exists():
            self.add_error('forma_prestacao_servico', 'O regime não é válido para este posto.')
        if not self.existente:
            atual = data.get('situacao_atual')
            unidade = data.get('unidade_estabelecimento_orgao')
            if atual and normalizar(atual.situacao_atual) != 'adido':
                self.add_error('situacao_atual', 'Os novos formandos são registados como Adido.')
            if unidade and normalizar(unidade.extenso) != 'regimentodetransmissoes':
                self.add_error('unidade_estabelecimento_orgao', 'Os novos formandos são colocados no Regimento de Transmissões.')
        if posto:
            for model in (CategoriasMilitares, SubCategoriasMilitares):
                if model.objects.filter(postos_categorias_civis=posto).count() > 1:
                    self.add_error('posto_categoria_civil', 'O posto tem categorias ambíguas na configuração. Corrija a associação antes de gravar.')
        return data


def dados_existentes(user):
    pessoa = getattr(user, 'pessoa_vinculada', None)
    identificacao = getattr(user, 'pessoa_vinculada_identificacao', None)
    colocacao = getattr(user, 'pessoa_vinculada_colocacao', None)
    dados = {'nim': user.username, 'nome': (pessoa.nome or '').upper() if pessoa else '',
             'apelido_em_uso': (pessoa.apelido_em_uso or '').upper() if pessoa else '',
             'genero': pessoa.genero_id if pessoa else ''}
    dados['ramo'] = getattr(identificacao, 'ramo', 'Exército')
    for campo in ('situacao_geral', 'situacao_atual', 'posto_categoria_civil', 'forma_prestacao_servico'):
        dados[campo] = getattr(identificacao, campo + '_id', None)
    for campo in ('subunidade', 'unidade_estabelecimento_orgao'):
        dados[campo] = getattr(colocacao, campo + '_id', None)
    dados['data_colocacao_subunidade'] = getattr(colocacao, 'data_colocacao_subunidade', None)
    return dados


@transaction.atomic
def guardar_formando(form, user_id=None):
    data = form.cleaned_data
    if user_id:
        user = User.objects.select_for_update().get(pk=user_id)
        # Revalidar na BD dentro da transação, mesmo se o modal foi aberto antes
        # de uma alteração de situação. Bloquear também a identificação.
        # A ordenação do modelo atravessa uma relação inversa opcional e gera
        # LEFT OUTER JOIN, incompatível com FOR UPDATE no PostgreSQL.
        identificacao_atual = PessoaVinculadaIdentificacao.objects.select_for_update().filter(user=user).order_by('pk').first()
        if identificacao_ativa(identificacao_atual):
            raise PermissionDenied('Os militares Ativos são apenas de consulta nesta página.')
        if user.username != data['nim']:
            raise ValidationError('Não é permitido alterar o NIM de um utilizador existente.')
    else:
        if User.objects.filter(username=data['nim']).exists():
            raise ValidationError('Este NIM já existe. Volte a analisar a lista para editar o registo existente.')
        user = User.objects.create_user(username=data['nim'], password=None)
    pessoa, _ = PessoaVinculada.objects.get_or_create(user=user)
    identificacao, _ = PessoaVinculadaIdentificacao.objects.get_or_create(user=user)
    colocacao, _ = PessoaVinculadaColocacaoGeral.objects.get_or_create(user=user)
    for campo in ('nome', 'apelido_em_uso', 'genero'):
        setattr(pessoa, campo, data[campo])
    if not user_id:
        pessoa.acesso_a_aplicacao, pessoa.conta_administrativa = True, False
    identificacao.ramo = data['ramo']
    identificacao.codigo_antiguidade_relativa = Decimal('999.000')
    adido = SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first()
    if not adido:
        raise ValidationError('Configure a situação Adido antes de guardar formandos.')
    identificacao.situacao_atual = adido
    for campo in ('situacao_geral', 'posto_categoria_civil', 'forma_prestacao_servico'):
        setattr(identificacao, campo, data[campo])
    posto = data['posto_categoria_civil']
    identificacao.categoria_militar = CategoriasMilitares.objects.filter(postos_categorias_civis=posto).first()
    identificacao.subcategoria_militar = SubCategoriasMilitares.objects.filter(postos_categorias_civis=posto).first()
    for campo in ('unidade_estabelecimento_orgao', 'data_colocacao_subunidade'):
        setattr(colocacao, campo, data[campo])
    colocacao.data_colocacao_unidade_estabelecimento_orgao = data['data_colocacao_subunidade']
    pessoa.save()
    identificacao.save()
    colocacao.save()
    # Os sinais de criação de User deixam relações em cache com valores vazios.
    return User.objects.select_related(
        'pessoa_vinculada', 'pessoa_vinculada_identificacao', 'pessoa_vinculada_colocacao',
    ).get(pk=user.pk)
