"""Guias de Marcha (novo sistema): pedidos (Área Individual) e guias (Secretaria de Comando).

Lógica partilhada entre a Área Individual (quem pede / quem consta das guias) e a Secretaria de Comando."""
from decimal import Decimal

from django import forms
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from modulos.administracao.models import DestinoGuiasMarcha
from modulos.pessoas.vinculadas.models import (
    GuiaDeMarcha, GuiaDeMarchaAssinante, GuiaDeMarchaAviso, GuiaDeMarchaIndicacao, GuiaDeMarchaOpcao, GuiaDeMarchaPedido,
    GuiaDeMarchaPedidoIndicacao, GuiaDeMarchaPedidoPessoa, GuiaDeMarchaPessoa, PessoaVinculada,
)
from modulos.gestao import guias_de_marcha_opcoes as opcoes
from modulos.pessoas.vinculadas.ordenacao import ordenar_pessoas_por_situacao

SITUACOES_PEDIDO = ('Ativo', 'Adido')
FORMATO_DATA_HORA = '%d/%m/%Y %H:%M'


def pessoas_guia_de_marcha(incluir=None):
    """Pessoal Ativo e Adido com subunidade atribuída, pela ordem do costume
    (Ativos por antiguidade relativa; restantes pelo posto).

    `incluir`: pessoas (ids ou subconsulta) que entram sempre — as já gravadas num registo, mesmo que entretanto
    tenham deixado de estar Ativas/Adidas. Os dados para a identificação vêm na mesma consulta (sem consultas por pessoa)."""
    filtro = Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=SITUACOES_PEDIDO,
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
        conta_administrativa=False,
    )
    if incluir is not None:
        filtro |= Q(pk__in=incluir)
    return ordenar_pessoas_por_situacao(
        PessoaVinculada.objects.filter(filtro).select_related(
            'user',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
    )


def subunidade_pessoa(pessoa):
    colocacao = getattr(pessoa.user, 'pessoa_vinculada_colocacao', None)
    subunidade = getattr(colocacao, 'subunidade', None)
    return (getattr(subunidade, 'abreviatura_interna', None) or getattr(subunidade, 'abreviatura', None) or '') if subunidade else ''


def linha_pessoa(pessoa):
    return {
        'id': pessoa.pk,
        'identificacao': pessoa.nim_posto_forma_arma_nome_completo,
        'subunidade': subunidade_pessoa(pessoa),
    }


def identificacao_pessoa(pessoa):
    """Norma das guias: NIM, posto, nome completo e / subunidade."""
    subunidade = subunidade_pessoa(pessoa)
    nome = pessoa.nim_posto_forma_arma_nome_completo
    return '{} / {}'.format(nome, subunidade) if subunidade else nome


class TitularChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return identificacao_pessoa(obj)


class GuiaDeMarchaPedidoForm(forms.ModelForm):
    titular = TitularChoiceField(queryset=PessoaVinculada.objects.none(), label='Em nome de',
                                 empty_label='Escolha a pessoa...',
                                 widget=forms.Select(attrs={'class': 'form-select', 'id': 'gm-titular'}))
    data_hora_inicio = forms.DateTimeField(
        label='Data/Hora início', input_formats=[FORMATO_DATA_HORA],
        widget=forms.DateTimeInput(format=FORMATO_DATA_HORA, attrs={'class': 'form-control gm-data-hora', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa hh:mm'}))
    data_hora_regresso = forms.DateTimeField(
        label='Data/Hora regresso (previsão)', input_formats=[FORMATO_DATA_HORA], required=False,
        widget=forms.DateTimeInput(format=FORMATO_DATA_HORA, attrs={'class': 'form-control gm-data-hora', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa hh:mm'}))

    class Meta:
        model = GuiaDeMarchaPedido
        fields = [
            'titular', 'referencias', 'destino', 'destino_texto', 'data_hora_inicio', 'so_ida', 'data_hora_regresso', 'a_fim_de',
            'via', 'via_observacoes', 'condutor_opcao', 'condutor', 'custo_primeiro_dia', 'custo_dias_intermedios', 'custo_ultimo_dia',
        ]
        widgets = {
            'referencias': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 500,
                                                  'placeholder': 'Ex.: Despacho n.º …, de dd/mm/aaaa, do …'}),
            'destino': forms.Select(attrs={'class': 'form-select', 'id': 'gm-destino'}),
            'destino_texto': forms.TextInput(attrs={'class': 'form-control', 'id': 'gm-destino-texto',
                                                    'placeholder': 'Ou escreva o destino manualmente'}),
            'a_fim_de': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'maxlength': 500}),
            'so_ida': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'gm-so-ida'}),
            'via': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'via_observacoes': forms.TextInput(attrs={'class': 'form-control',
                                                      'placeholder': 'Informação adicional sobre o meio a seguir (ex.: matrícula)'}),
            'condutor_opcao': forms.RadioSelect(attrs={'class': 'form-check-input gm-condutor-opcao'}),
            'custo_primeiro_dia': forms.NumberInput(attrs={'class': 'form-control text-end gm-custo', 'step': '0.01', 'min': '0'}),
            'custo_dias_intermedios': forms.NumberInput(attrs={'class': 'form-control text-end gm-custo', 'step': '0.01', 'min': '0'}),
            'custo_ultimo_dia': forms.NumberInput(attrs={'class': 'form-control text-end gm-custo', 'step': '0.01', 'min': '0'}),
        }

    def __init__(self, *args, em_nome_proprio=True, pessoa_utilizador=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.em_nome_proprio = em_nome_proprio
        self.pessoa_utilizador = pessoa_utilizador
        self.pessoas_validas = pessoas_guia_de_marcha()
        self.fields['titular'].queryset = self.pessoas_validas
        self.fields['destino'].queryset = DestinoGuiasMarcha.objects.order_by('nome')
        self.fields['destino'].empty_label = 'Escolha um destino da lista...'
        self.fields['destino'].required = False
        self.fields['via'].choices = GuiaDeMarchaPedido.VIAS
        self.fields['condutor_opcao'].choices = GuiaDeMarchaPedido.CONDUTOR_OPCOES
        self.fields['condutor'] = TitularChoiceField(
            queryset=self.pessoas_validas, required=False, label='Condutor', empty_label='Escolha o militar condutor...',
            widget=forms.Select(attrs={'class': 'form-select', 'id': 'gm-condutor'}))
        if em_nome_proprio:
            # O titular é sempre o próprio utilizador: não se escolhe nem se confia no POST.
            self.fields['titular'].required = False
            self.fields['titular'].widget = forms.HiddenInput()
        self.pessoas_adicionais = []
        self.indicacoes = []

    def clean_titular(self):
        if self.em_nome_proprio:
            if self.pessoa_utilizador is None:
                raise forms.ValidationError('O seu utilizador não tem ficha de pessoa vinculada.')
            return self.pessoa_utilizador
        return self.cleaned_data.get('titular')

    def clean_destino_texto(self):
        return (self.cleaned_data.get('destino_texto') or '').strip() or None

    def clean(self):
        dados = super().clean()
        titular = dados.get('titular')

        ids = []
        for valor in self.data.getlist('pessoas'):
            if str(valor).isdigit() and int(valor) not in ids:
                ids.append(int(valor))
        if titular:
            ids = [i for i in ids if i != titular.pk]
        validas = {p.pk: p for p in self.pessoas_validas.filter(pk__in=ids)}
        if len(validas) != len(ids):
            self.add_error(None, 'Há pessoas na identificação que já não estão Ativas ou Adidas. Reveja a lista.')
        self.pessoas_adicionais = [validas[i] for i in ids if i in validas]

        # O condutor só se aplica à Viatura Militar; e só há militar escolhido se o condutor já estiver nomeado
        if dados.get('via') != GuiaDeMarchaPedido.VIA_VM:
            dados['condutor_opcao'] = None
            dados['condutor'] = None
        elif dados.get('condutor_opcao') != GuiaDeMarchaPedido.CONDUTOR_NOMEADO:
            dados['condutor'] = None

        self.indicacoes = [t.strip()[:500] for t in self.data.getlist('indicacoes') if t.strip()]

        if dados.get('so_ida'):
            dados['data_hora_regresso'] = None  # só ida: não há regresso
            self.errors.pop('data_hora_regresso', None)

        custos = [dados.get(c) for c in ('custo_primeiro_dia', 'custo_dias_intermedios', 'custo_ultimo_dia')]
        dados['custo_total'] = sum((c for c in custos if c is not None), Decimal('0')) if any(c is not None for c in custos) else None
        return dados

    @transaction.atomic
    def save(self, criado_por=None):
        pedido = super().save(commit=False)
        pedido.titular = self.cleaned_data['titular']
        pedido.custo_total = self.cleaned_data.get('custo_total')
        if criado_por is not None and not pedido.pk:
            pedido.criado_por = criado_por
        pedido.save()

        pedido.pessoas.all().delete()
        GuiaDeMarchaPedidoPessoa.objects.bulk_create([
            GuiaDeMarchaPedidoPessoa(pedido=pedido, pessoa=pessoa, ordem=ordem,
                                   identificacao=pessoa.nim_posto_forma_arma_nome_completo[:255],
                                   subunidade=subunidade_pessoa(pessoa)[:50])
            for ordem, pessoa in enumerate([pedido.titular] + self.pessoas_adicionais)
        ])
        pedido.indicacoes.all().delete()
        GuiaDeMarchaPedidoIndicacao.objects.bulk_create([
            GuiaDeMarchaPedidoIndicacao(pedido=pedido, ordem=ordem, texto=texto)
            for ordem, texto in enumerate(self.indicacoes)
        ])
        return pedido


# ============================================================
# Guias de Marcha — Secretaria de Comando
# ============================================================
VIA_DO_PEDIDO = {GuiaDeMarchaPedido.VIA_VM: 'VM', GuiaDeMarchaPedido.VIA_VP: 'VP', GuiaDeMarchaPedido.VIA_MP: 'Meios Próprios'}
FORMATO_DATA = '%d/%m/%Y'


def _com_vazio(escolhas, atual=''):
    """Lista de opções com a primeira em branco; mantém um valor gravado que já não exista na lista."""
    lista = [('', '')] + [(v, r) for v, r in escolhas if v != '- Outro -']
    if atual and atual not in {v for v, _ in lista}:
        lista.append((atual, atual))
    return lista


def guias_do_utilizador(user):
    """Guias em que o utilizador consta (titular, pessoal adicional ou averbamentos)."""
    return GuiaDeMarcha.objects.filter(Q(titular__user=user) | Q(pessoas__pessoa__user=user)).distinct()


def avisar(utilizadores, tipo, texto, guia=None, pedido=None):
    GuiaDeMarchaAviso.objects.bulk_create([
        GuiaDeMarchaAviso(user=u, tipo=tipo, texto=texto[:300], guia=guia, pedido=pedido) for u in utilizadores
    ])


def avisar_guia_gerada(guia):
    """Avisa quem pediu e quem consta da guia (só quem ainda não foi avisado desta guia)."""
    ja_avisados = set(guia.avisos.filter(tipo=GuiaDeMarchaAviso.TIPO_GUIA_GERADA).values_list('user_id', flat=True))
    utilizadores = {u.pk: u for u in guia.utilizadores()}
    if guia.pedido_id:
        utilizadores.setdefault(guia.pedido.criado_por_id, guia.pedido.criado_por)
    texto = 'Guia de Marcha n.º {} gerada — {}, {}.'.format(
        guia.numero_ano, guia.destino, timezone.localtime(guia.data_hora_inicio).strftime('%d/%m/%Y %H:%M'))
    avisar([u for pk, u in utilizadores.items() if pk not in ja_avisados], GuiaDeMarchaAviso.TIPO_GUIA_GERADA, texto,
           guia=guia, pedido=guia.pedido)


def valores_iniciais_do_pedido(pedido):
    """Campos da guia pré-preenchidos com os dados do pedido (e o pessoal da 2.ª página)."""
    via = VIA_DO_PEDIDO.get(pedido.via, '')
    iniciais = {
        'em_virtude_de': pedido.referencias or '',
        'destino': pedido.destino_id,
        'a_fim_de': pedido.a_fim_de,
        'titular': pedido.titular_id,
        'subunidade': subunidade_pessoa(pedido.titular),
        'via': via,
        'via_complemento': pedido.via_observacoes or '',
        'data_hora_inicio': pedido.data_hora_inicio,
        'data_hora_fim': pedido.data_hora_regresso,
    }
    adicionais = [{'pessoa': p.pessoa_id, 'nota': ''} for p in pedido.pessoas.order_by('ordem') if p.pessoa_id != pedido.titular_id]
    averbamentos = []
    if pedido.condutor_opcao == GuiaDeMarchaPedido.CONDUTOR_NOMEADO and pedido.condutor_id:
        if pedido.condutor_id != pedido.titular_id and all(a['pessoa'] != pedido.condutor_id for a in adicionais):
            adicionais.append({'pessoa': pedido.condutor_id, 'nota': ''})
        averbamentos.append({'pessoa': pedido.condutor_id, 'nota': '(conduz {})'.format(via or 'VM')})
    indicacoes = list(pedido.indicacoes.order_by('ordem').values_list('texto', flat=True))[:GuiaDeMarchaIndicacao.MAXIMO]
    return iniciais, adicionais, averbamentos, indicacoes


class AssinanteChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        partes = [obj.delegacao, obj.funcao, '{} ({})'.format(obj.nome, obj.posto)]
        return ' · '.join(p for p in partes if p)


def _dados_ordem(pessoa):
    """(situação, código de antiguidade relativa, ordem do posto) da pessoa."""
    ident = getattr(getattr(pessoa, 'user', None), 'pessoa_vinculada_identificacao', None)
    if ident is None:
        return '', None, None
    situacao = getattr(getattr(ident, 'situacao_atual', None), 'situacao_atual', '') or ''
    posto = getattr(getattr(ident, 'posto_categoria_civil', None), 'ordem', None)
    return situacao, ident.codigo_antiguidade_relativa, posto


def ordenar_linhas_por_antiguidade(linhas):
    """Pessoal adicional / averbamentos: Ativos pelo código de antiguidade relativa; cada Adido entra a seguir ao
    último militar do seu posto (se ninguém tiver esse posto, antes do primeiro de posto inferior); o resto no fim.
    `linhas` são pares (pessoa, nota) — a nota acompanha a pessoa."""
    ativos, adidos, outros = [], [], []
    for linha in linhas:
        situacao, codigo, posto = _dados_ordem(linha[0])
        if situacao == 'Ativo':
            ativos.append((codigo if codigo is not None else float('inf'), posto, linha))
        elif situacao == 'Adido' and posto is not None:
            adidos.append((posto, (linha[0].nome or '').lower(), linha))
        else:
            outros.append(linha)
    ordenada = [(posto, linha) for _c, posto, linha in sorted(ativos, key=lambda x: x[0])]
    for posto, _nome, linha in sorted(adidos, key=lambda x: (x[0], x[1])):
        indice = None
        for n, (p, _l) in enumerate(ordenada):
            if p == posto:
                indice = n + 1          # a seguir ao último deste posto
            elif indice is None and p is not None and p > posto:
                indice = n              # antes do primeiro de posto inferior
                break
        ordenada.insert(len(ordenada) if indice is None else indice, (posto, linha))
    return [linha for _p, linha in ordenada] + outros


class GuiaDeMarchaForm(forms.ModelForm):
    numero = forms.IntegerField(min_value=1, label='N.º', widget=forms.NumberInput(attrs={'class': 'form-control gm-doc-input text-center fw-bold', 'id': 'gm-numero'}))
    titular = TitularChoiceField(queryset=PessoaVinculada.objects.none(), label='o/a (e)', empty_label='Escolha a pessoa...',
                                 widget=forms.Select(attrs={'class': 'form-select', 'id': 'gm-titular'}))
    via = forms.ChoiceField(label='pela seguinte via (f)', widget=forms.Select(attrs={'class': 'form-select gm-doc-input', 'id': 'gm-via'}))
    # Lista das guias antigas, mas aceita também texto escrito à mão (o antigo «- Outro -»)
    entidade_suporta_custos = forms.CharField(required=False, max_length=255, label='Entidade que suporta os custos (h)',
                                              widget=forms.Select(attrs={'class': 'form-select gm-select2-livre'}))
    atividade_pa = forms.CharField(required=False, max_length=255, label='Atividade do PA (i)',
                                   widget=forms.Select(attrs={'class': 'form-select gm-select2-livre'}))
    data_hora_inicio = forms.DateTimeField(
        label='Data-hora do início da marcha', input_formats=[FORMATO_DATA_HORA],
        widget=forms.DateTimeInput(format=FORMATO_DATA_HORA, attrs={'class': 'form-control gm-doc-input gm-data-hora', 'autocomplete': 'off'}))
    data_hora_fim = forms.DateTimeField(
        label='Data-hora previsível de fim da marcha', input_formats=[FORMATO_DATA_HORA],
        widget=forms.DateTimeInput(format=FORMATO_DATA_HORA, attrs={'class': 'form-control gm-doc-input gm-data-hora', 'autocomplete': 'off'}))
    data = forms.DateField(
        label='Data', input_formats=[FORMATO_DATA], initial=timezone.localdate,
        widget=forms.DateInput(format=FORMATO_DATA, attrs={'class': 'form-control gm-doc-input gm-data text-center', 'autocomplete': 'off', 'id': 'gm-data'}))
    data_publicacao_marcha = forms.DateField(
        required=False, label='Data (publicação marcha)', input_formats=[FORMATO_DATA],
        widget=forms.DateInput(format=FORMATO_DATA, attrs={'class': 'form-control gm-data-simples', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa'}))
    data_publicacao_regresso = forms.DateField(
        required=False, label='Data (publicação regresso)', input_formats=[FORMATO_DATA],
        widget=forms.DateInput(format=FORMATO_DATA, attrs={'class': 'form-control gm-data-simples', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa'}))
    assinante = AssinanteChoiceField(queryset=GuiaDeMarchaAssinante.objects.none(), required=False, label='Quem assina',
                                     empty_label='— Sem assinante definido —',
                                     widget=forms.Select(attrs={'class': 'form-select form-select-sm', 'id': 'gm-assinante'}))

    class Meta:
        model = GuiaDeMarcha
        fields = [
            'numero', 'numero_autorizacao', 'unidade_superior', 'unidade', 'subunidade', 'em_virtude_de', 'marcha_deste', 'em',
            'destino', 'a_fim_de', 'titular', 'via', 'via_complemento', 'data_hora_inicio', 'data_hora_fim',
            'situacao_administrativa', 'estado_pagamento', 'guia_transferencia_vencimentos', 'entidade_suporta_custos',
            'atividade_pa', 'data', 'triplicado', 'nr_gesdoc', 'publicacao_marcha', 'data_publicacao_marcha',
            'publicacao_regresso', 'data_publicacao_regresso', 'distribuicao_seccao_pessoal', 'distribuicao_financeira',
        ]
        widgets = {
            'numero_autorizacao': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'unidade_superior': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'unidade': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'subunidade': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'em_virtude_de': forms.Textarea(attrs={'class': 'form-control gm-doc-input gm-duas-linhas-campo', 'rows': 2,
                                                   'data-rotulo': 'Em virtude de (a)'}),
            'marcha_deste': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'em': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'destino': forms.Select(attrs={'class': 'form-select', 'id': 'gm-destino'}),
            'a_fim_de': forms.Textarea(attrs={'class': 'form-control gm-doc-input gm-duas-linhas-campo', 'rows': 2,
                                              'data-rotulo': 'A fim de (d)'}),
            'via_complemento': forms.TextInput(attrs={'class': 'form-control gm-doc-input', 'placeholder': 'Complemento (ex.: matrícula)'}),
            'situacao_administrativa': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'estado_pagamento': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'guia_transferencia_vencimentos': forms.TextInput(attrs={'class': 'form-control gm-doc-input'}),
            'triplicado': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'gm-triplicado'}),
            'nr_gesdoc': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'publicacao_marcha': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'publicacao_regresso': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'distribuicao_seccao_pessoal': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'distribuicao_financeira': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # A pessoa já gravada continua escolhível mesmo que tenha deixado de estar Ativa/Adida
        self.pessoas_validas = pessoas_guia_de_marcha(
            incluir=[self.instance.titular_id] + list(self.instance.pessoas.values_list('pessoa_id', flat=True))
            if self.instance.pk else None)
        self.fields['titular'].queryset = self.pessoas_validas
        self.fields['destino'].queryset = DestinoGuiasMarcha.objects.order_by('nome')
        self.fields['destino'].empty_label = 'Escolha o destino...'
        self.fields['destino'].required = True
        atual = self.instance if self.instance.pk else None
        self.fields['via'].choices = _com_vazio(opcoes.VIA, getattr(atual, 'via', '') or self.initial.get('via', ''))
        # Listas editáveis na base de dados (botão verde junto a cada uma)
        for nome, tipo in (('entidade_suporta_custos', GuiaDeMarchaOpcao.TIPO_ENTIDADE), ('atividade_pa', GuiaDeMarchaOpcao.TIPO_ATIVIDADE)):
            valor = self.data.get(nome, '') if self.is_bound else getattr(atual, nome, '')
            lista = [(v, v) for v in GuiaDeMarchaOpcao.objects.filter(tipo=tipo).values_list('valor', flat=True)]
            self.fields[nome].widget.choices = _com_vazio(lista, valor)
        self.fields['assinante'].queryset = GuiaDeMarchaAssinante.objects.order_by('-ativo', 'nome')
        if atual:
            self.ano = atual.ano
            igual = GuiaDeMarchaAssinante.objects.filter(
                delegacao=atual.assinatura_delegacao, funcao=atual.assinatura_funcao,
                nome=atual.assinatura_nome, posto=atual.assinatura_posto).first()
            self.fields['assinante'].initial = igual.pk if igual else None
        else:
            self.ano = timezone.localdate().year
            self.fields['numero'].initial = self.initial.get('numero') or GuiaDeMarcha.proximo_numero(self.ano)
            em_uso = GuiaDeMarchaAssinante.em_uso()
            self.fields['assinante'].initial = em_uso.pk if em_uso else None
        self.adicionais = []
        self.averbamentos = []
        self.indicacoes = []

    def full_clean(self):
        super().full_clean()
        # Campos com erro ficam assinalados na folha (borda vermelha)
        for nome in self.errors:
            if nome in self.fields:
                widget = self.fields[nome].widget
                widget.attrs['class'] = (widget.attrs.get('class', '') + ' is-invalid').strip()

    def clean_numero(self):
        # Sem erro se o número estiver ocupado: ao gravar fica com o seguinte livre (ver GuiaDeMarcha.save)
        self.numero_pedido = self.cleaned_data['numero']
        return self.numero_pedido

    def _linhas(self, prefixo, maximo, rotulo):
        ids = self.data.getlist(prefixo + '_pessoa')
        notas = self.data.getlist(prefixo + '_nota')
        linhas = []
        for indice, valor in enumerate(ids):
            if not str(valor).isdigit():
                continue
            linhas.append((int(valor), (notas[indice] if indice < len(notas) else '').strip()[:150]))
        if len(linhas) > maximo:
            self.add_error(None, '{}: no máximo {} pessoas.'.format(rotulo, maximo))
            linhas = linhas[:maximo]
        validas = {p.pk: p for p in self.pessoas_validas.filter(pk__in=[i for i, _ in linhas]).select_related(
            'user__pessoa_vinculada_identificacao__situacao_atual', 'user__pessoa_vinculada_identificacao__posto_categoria_civil')}
        if len(validas) != len({i for i, _ in linhas}):
            self.add_error(None, '{}: há pessoas que já não podem ser escolhidas. Reveja a lista.'.format(rotulo))
        return ordenar_linhas_por_antiguidade([(validas[i], nota) for i, nota in linhas if i in validas])

    def clean(self):
        dados = super().clean()
        for nome in ('em_virtude_de', 'a_fim_de'):
            # A quebra de linha do formulário é só visual: grava-se o texto corrido (a impressão volta a partir igual)
            if dados.get(nome):
                dados[nome] = ' '.join(dados[nome].split())
        if dados.get('data_hora_inicio') and dados.get('data_hora_fim') and dados['data_hora_fim'] <= dados['data_hora_inicio']:
            self.add_error('data_hora_fim', 'Tem de ser posterior ao início da marcha.')
        self.adicionais = self._linhas('adicional', GuiaDeMarchaPessoa.MAXIMO[GuiaDeMarchaPessoa.TIPO_ADICIONAL], 'Pessoal adicional')
        self.averbamentos = self._linhas('averbamento', GuiaDeMarchaPessoa.MAXIMO[GuiaDeMarchaPessoa.TIPO_AVERBAMENTO], 'Averbamentos')
        indicacoes = [t.strip()[:255] for t in self.data.getlist('indicacoes') if t.strip()]
        if len(indicacoes) > GuiaDeMarchaIndicacao.MAXIMO:
            self.add_error(None, 'Outras indicações: no máximo {} linhas.'.format(GuiaDeMarchaIndicacao.MAXIMO))
        self.indicacoes = indicacoes[:GuiaDeMarchaIndicacao.MAXIMO]
        return dados

    @transaction.atomic
    def save(self, criado_por=None, pedido=None):
        guia = super().save(commit=False)
        nova = guia.pk is None
        if nova:
            guia.ano = self.ano
            guia.criado_por = criado_por
            guia.pedido = pedido
        guia.titular_identificacao = identificacao_pessoa(guia.titular)[:255]
        if not (guia.subunidade or '').strip():
            guia.subunidade = subunidade_pessoa(guia.titular)[:30]
        assinante = self.cleaned_data.get('assinante')
        if assinante:
            guia.assinatura_delegacao, guia.assinatura_funcao = assinante.delegacao, assinante.funcao
            guia.assinatura_nome, guia.assinatura_posto = assinante.nome, assinante.posto
        guia.save()

        guia.pessoas.all().delete()
        GuiaDeMarchaPessoa.objects.bulk_create(
            [GuiaDeMarchaPessoa(guia=guia, tipo=GuiaDeMarchaPessoa.TIPO_ADICIONAL, ordem=o, pessoa=p,
                                identificacao=identificacao_pessoa(p)[:255], nota=n) for o, (p, n) in enumerate(self.adicionais)]
            + [GuiaDeMarchaPessoa(guia=guia, tipo=GuiaDeMarchaPessoa.TIPO_AVERBAMENTO, ordem=o, pessoa=p,
                                  identificacao=identificacao_pessoa(p)[:255], nota=n) for o, (p, n) in enumerate(self.averbamentos)]
        )
        guia.indicacoes.all().delete()
        GuiaDeMarchaIndicacao.objects.bulk_create(
            [GuiaDeMarchaIndicacao(guia=guia, ordem=o, texto=t) for o, t in enumerate(self.indicacoes)])

        if nova and pedido is not None:
            GuiaDeMarchaPedido.objects.filter(pk=pedido.pk).update(estado=GuiaDeMarchaPedido.ESTADO_GERADO)
        avisar_guia_gerada(guia)
        return guia


class GuiaDeMarchaAssinanteForm(forms.ModelForm):
    delegacao = forms.ChoiceField(choices=opcoes.DELEGACAO, required=False, label='Delegação',
                                  widget=forms.Select(attrs={'class': 'form-select form-select-sm'}))
    funcao = forms.ChoiceField(choices=opcoes.FUNCAO_DE_QUEM_ASSINA, label='Quem é (j)',
                               widget=forms.Select(attrs={'class': 'form-select form-select-sm'}))

    class Meta:
        model = GuiaDeMarchaAssinante
        fields = ['delegacao', 'funcao', 'nome', 'posto', 'ativo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Ex.: Fernando António Antunes da Silva'}),
            'posto': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'list': 'gm-postos-assinante', 'placeholder': 'Ex.: Cor Tm'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class AnulacaoForm(forms.Form):
    texto = forms.CharField(max_length=500, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'maxlength': 500}))

    def __init__(self, *args, obrigatorio=True, rotulo='Motivo', **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['texto'].required = obrigatorio
        self.fields['texto'].label = rotulo


class GuiaDeMarchaOpcaoForm(forms.ModelForm):
    class Meta:
        model = GuiaDeMarchaOpcao
        fields = ['valor', 'ordem']
        widgets = {
            'valor': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'maxlength': 255}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 0}),
        }

    def __init__(self, *args, tipo=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tipo = tipo

    def clean_valor(self):
        valor = ' '.join((self.cleaned_data.get('valor') or '').split())
        if GuiaDeMarchaOpcao.objects.filter(tipo=self.tipo, valor__iexact=valor).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Esta opção já existe.')
        return valor
