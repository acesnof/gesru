from django import forms
from datetime import timedelta, time
from modulos.pessoas.vinculadas.models import *
from modulos.alimentacao.models import *
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import UserChangeForm, PasswordChangeForm
from gesru import settings
from django.core.exceptions import NON_FIELD_ERRORS
from django.utils import timezone
from .models import *


class GACCategoriaEventoForm(forms.ModelForm):
    cor = forms.RegexField(regex=r'^#[0-9a-fA-F]{6}$', max_length=7,
                           error_messages={'invalid': 'Escolha uma cor válida.'})

    class Meta:
        model = GACCategoriaEvento
        fields = ['nome', 'cor', 'cerimonia_externa_comandante', 'comandante']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comandante'].queryset = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo', conta_administrativa=False)
            | Q(pk=self.instance.comandante_id))

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        if GACCategoriaEvento.objects.filter(nome__iexact=nome).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Já existe uma categoria com este nome.')
        return nome


class GACEventoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ativos = Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
                   conta_administrativa=False)
        # Conservar associações históricas a pessoas que entretanto saíram.
        existentes = Q(pk__in=self.instance.participantes.values('pk')) if self.instance.pk else Q(pk__in=[])
        self.fields['participantes'].queryset = PessoaVinculada.objects.filter(ativos | existentes)

    class Meta:
        model = GACEvento
        fields = ['titulo', 'descricao', 'local', 'inicio', 'fim', 'dia_inteiro', 'categoria',
                  'participantes', 'participantes_externos', 'tem_guia_marcha', 'guia_marcha_pedida',
                  'guia_marcha_data_pedido', 'guia_marcha_gesdoc', 'observacoes',
                  'convite_entidade', 'convite_gesdoc', 'convite_recebido', 'convite_encaminhado',
                  'convite_resposta_recebida', 'convite_entidade_respondida', 'convite_decisao', 'convite_limite_resposta',
                  'convite_data_envio_resposta', 'convite_via_rececao', 'convite_rececao_observacoes']

    def clean(self):
        data = super().clean()
        categoria = data.get('categoria')
        if categoria and categoria.cerimonia_externa_comandante:
            if data.get('convite_via_rececao') != 'gesdoc':
                data['convite_gesdoc'] = ''
            if data.get('convite_via_rececao') != 'outro':
                data['convite_rececao_observacoes'] = ''
            anteriores_concluidas = True
            for field, label in GACEvento.CONVITE_ETAPAS:
                if data.get(field) and not anteriores_concluidas:
                    self.add_error(field, 'Conclua primeiro as etapas anteriores do convite.')
                anteriores_concluidas = anteriores_concluidas and bool(data.get(field))
            if data.get('convite_resposta_recebida') and not data.get('convite_decisao'):
                self.add_error('convite_decisao', 'Indique se o Comandante participa, não participa ou envia representante.')
            if not data.get('convite_resposta_recebida'):
                data['convite_decisao'] = ''
            if data.get('convite_entidade_respondida'):
                if not data.get('convite_data_envio_resposta'):
                    self.add_error('convite_data_envio_resposta', 'Indique a data em que enviou a resposta à entidade.')
            else:
                data['convite_data_envio_resposta'] = None
        else:
            # Ocultar o fluxo não elimina o histórico ao mudar a categoria.
            for field in ('convite_entidade', 'convite_gesdoc', 'convite_decisao', 'convite_limite_resposta', 'convite_data_envio_resposta',
                          'convite_via_rececao', 'convite_rececao_observacoes',
                          *(name for name, _ in GACEvento.CONVITE_ETAPAS)):
                data[field] = getattr(self.instance, field)
        if not data.get('tem_guia_marcha'):
            data.update(guia_marcha_pedida=False, guia_marcha_data_pedido=None, guia_marcha_gesdoc='')
        elif data.get('guia_marcha_pedida') and not data.get('guia_marcha_data_pedido'):
            self.add_error('guia_marcha_data_pedido', 'Indique a data em que foi pedida a Guia de Marcha.')
        inicio, fim = data.get('inicio'), data.get('fim')
        if inicio and fim and fim <= inicio:
            self.add_error('fim', 'O fim tem de ser posterior ao início.')
        if data.get('dia_inteiro'):
            for field in ('inicio', 'fim'):
                value = data.get(field)
                if value and timezone.localtime(value).time() != time.min:
                    self.add_error(field, 'Os eventos de dia inteiro devem começar e terminar à meia-noite.')
        return data

    def save(self, commit=True):
        now = timezone.now()
        for field, _ in GACEvento.CONVITE_ETAPAS:
            timestamp = field + '_em'
            if not getattr(self.instance, field):
                setattr(self.instance, timestamp, None)
            elif getattr(self.instance, timestamp) is None:
                setattr(self.instance, timestamp, now)
        return super().save(commit=commit)


# TEMA DA APLICAÇÃO

class PessoaVinculadaTemaAplicacaoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaTemaAplicacao
        fields = [
            'user',
            'tema',
        ]


# PESSOAS

class UserForm(forms.ModelForm):
    username = forms.CharField(required=True, label='Nome de Utilizador/ NIM', max_length=8)
    role = forms.ModelMultipleChoiceField(required=False, queryset=Group.objects.all(), widget=forms.CheckboxSelectMultiple, label='Grupo(s) de Segurança')
    password = forms.CharField(max_length=20, label='Password')

    class Meta:
        model = User
        ordering = ['role']
        fields = [
            'username',
            'role',
            'password']

    def __init__(self, *args, **kwargs):
        if kwargs.get('instance'):
            initial = kwargs.setdefault('initial', {})
            if kwargs['instance'].groups.all():
                initial['role'] = kwargs['instance'].groups.all()[0]
            else:
                initial['role'] = None

        forms.ModelForm.__init__(self, *args, **kwargs)

    def save(self):
        password = self.cleaned_data.pop('password')
        role = self.cleaned_data.pop('role')
        u = super().save()
        u.groups.set(role)

        u.set_password(password)
        u.save()
        return u


class UserEditForm(UserChangeForm):
    username = forms.CharField(required=True, label='Nome de Utilizador/ NIM', max_length=8)
    role = forms.ModelMultipleChoiceField(required=False, queryset=Group.objects.all(), widget=forms.CheckboxSelectMultiple, label='Grupo(s) de Segurança')

    class Meta:
        model = User
        fields = [
            'username',
            'role',
            'password']

    def __init__(self, *args, **kwargs):
        if kwargs.get('instance'):
            initial = kwargs.setdefault('initial', {})
            if kwargs['instance'].groups.all():
                initial['role'] = kwargs['instance'].groups.all()
            else:
                initial['role'] = None

        forms.ModelForm.__init__(self, *args, **kwargs)

    def save(self):
        role = self.cleaned_data.pop('role')
        u = super().save()
        u.groups.set(role)

        u.save()
        return u


class ChangePasswordForm(forms.ModelForm):
    password = forms.CharField(max_length=20, widget=forms.PasswordInput, label='Nova Password')

    class Meta:
        model = User
        fields = ['password']

    def save(self):
        password = self.cleaned_data.pop('password')
        u = super().save()

        u.set_password(password)
        u.save()
        return u


class AlterarPasswordForm(PasswordChangeForm):
    old_password = forms.CharField(max_length=20, widget=forms.PasswordInput, label='Password antiga')
    new_password1 = forms.CharField(max_length=20, widget=forms.PasswordInput, label='Nova Password')
    new_password2 = forms.CharField(max_length=20, widget=forms.PasswordInput, label='Confirmar')

    class Meta:
        model = User
        fields = [
            'old_password',
            'new_password1',
            'new_password2',
        ]


class PessoaVinculadaForm(forms.ModelForm):
    nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Nome')
    apelido_em_uso = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Apelido em Uso')

    class Meta:
        model = PessoaVinculada
        fields = [
            'user',
            'nome',
            'apelido_em_uso',
            'genero',
            'acesso_a_aplicacao',
        ]


class PessoaVinculadaSFForm(forms.ModelForm):
    nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Nome Completo')
    apelido_em_uso = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Apelido em Uso')

    class Meta:
        model = PessoaVinculada
        fields = [
            'user',
            'nome',
            'apelido_em_uso',
            'genero',
            'acesso_a_aplicacao',
        ]


class PessoaVinculadaIdentificacaoForm(forms.ModelForm):
    data_inicio_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início da Situação Atual')
    data_fim_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim da Situação Atual')
    data_posto_categoria_civil = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Antiguidade')
    numero_ordem = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'readonly': 'readonly'}), label="Nº de Ordem")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')

    class Meta:
        model = PessoaVinculadaIdentificacao
        fields = [
            'user',
            'ramo',
            'situacao_geral',
            'situacao_atual',
            'data_inicio_situacao',
            'data_fim_situacao',
            'posto_categoria_civil',
            'extensao_posto',
            'categoria_militar',
            'subcategoria_militar',
            'forma_prestacao_servico',
            'codigo_antiguidade_relativa',
            'data_posto_categoria_civil',
            'numero_ordem_servico_posto_categoria_civil',
            'classificacao',
            'numero_ordem',
            'em_formacao',
            'observacoes',
        ]


class PessoaVinculadaIdentificacaoSecPesForm(forms.ModelForm):
    data_inicio_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início da Situação Atual')
    data_fim_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim da Situação Atual')
    data_posto_categoria_civil = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Antiguidade')
    numero_ordem = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Nº de Ordem")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')

    class Meta:
        model = PessoaVinculadaIdentificacao
        fields = [
            'user',
            'ramo',
            'situacao_geral',
            'situacao_atual',
            'data_inicio_situacao',
            'data_fim_situacao',
            'posto_categoria_civil',
            'extensao_posto',
            'categoria_militar',
            'subcategoria_militar',
            'forma_prestacao_servico',
            'codigo_antiguidade_relativa',
            'data_posto_categoria_civil',
            'numero_ordem_servico_posto_categoria_civil',
            'classificacao',
            'numero_ordem',
            'em_formacao',
            'observacoes',
        ]


class PessoaVinculadaIdentificacaoSFForm(forms.ModelForm):
    data_inicio_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início da Situação Atual')
    data_fim_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim da Situação Atual')
    data_posto_categoria_civil = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Antiguidade')
    numero_ordem = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Nº de Ordem")
    situacao_atual = forms.ModelChoiceField(queryset=SituacoesAtuais.objects.filter(situacao_atual="Adido"), initial={'situacao_atual': 'Adido'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')

    class Meta:
        model = PessoaVinculadaIdentificacao
        fields = [
            'user',
            'ramo',
            'situacao_geral',
            'situacao_atual',
            'data_inicio_situacao',
            'data_fim_situacao',
            'posto_categoria_civil',
            'extensao_posto',
            'categoria_militar',
            'subcategoria_militar',
            'forma_prestacao_servico',
            'codigo_antiguidade_relativa',
            'data_posto_categoria_civil',
            'numero_ordem_servico_posto_categoria_civil',
            'classificacao',
            'numero_ordem',
            'em_formacao',
            'observacoes',
        ]


class PessoaVinculadaFotoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaFoto
        fields = ['foto', 'foto_lateral']
        widgets = {
            'foto': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'foto_lateral': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class PessoaVinculadaFiliacaoForm(forms.ModelForm):
    data_nascimento_pai = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Nascimento do Pai')
    data_nascimento_mae = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Nascimento da Mãe')

    class Meta:
        model = PessoaVinculadaFiliacao
        fields = [
            'user',
            'nome_pai',
            'nome_mae',
            'data_nascimento_pai',
            'data_nascimento_mae',
        ]


class PessoaVinculadaNaturalidadeForm(forms.ModelForm):
    data_nascimento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Nascimento')

    class Meta:
        model = PessoaVinculadaNaturalidade
        fields = [
            'user',
            'data_nascimento',
            'pais',
            'posto_consular',
            'distrito',
            'concelho',
            'freguesia',
        ]


class PessoaVinculadaEstadoCivilForm(forms.ModelForm):
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início')

    class Meta:
        model = PessoaVinculadaEstadoCivil
        fields = [
            'user',
            'estado_civil',
            'data_inicio',
            'nome_conjuge',
        ]


class PessoaVinculadaDescendentesForm(forms.ModelForm):
    data_nascimento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Nascimento')
    data_obito = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Óbito')

    class Meta:
        model = PessoaVinculadaDescendentes
        fields = [
            'user',
            'genero',
            'nome',
            'data_nascimento',
            'data_obito',
        ]


class PessoaVinculadaResidenciaForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaResidencia
        fields = [
            'user',
            'distrito',
            'concelho',
            'freguesia',
            'morada',
            'codigo_postal',
        ]


class PessoaVinculadaContactosForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaContactos
        fields = [
            'user',
            'email',
            'numero_telefone',
            'numero_telemovel',
            'emergencia_nome_contatar',
            'emergencia_numero_telefone',
            'emergencia_numero_telemovel',
            'emergencia_morada',
            'emergencia_codigo_postal',
            'emergencia_localidade',
        ]


class PessoaVinculadaOutrosDadosForm(forms.ModelForm):
    data_validade_cartao_cidadao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    data_validade_bim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    data_validade_cim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    data_validade_cartao_adm = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    data_validade_carta_conducao_civil = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    data_validade_carta_conducao_militar = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    numero_cartao_cidadao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_identificacao_fiscal = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_seguranca_social = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_utente_saude = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_adm = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_carta_conducao_civil = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_carta_conducao_militar = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    numero_identificacao_bancaria = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)

    class Meta:
        model = PessoaVinculadaOutrosDados
        fields = [
            'user',
            'numero_cartao_cidadao',
            'data_validade_cartao_cidadao',
            'numero_identificacao_fiscal',
            'numero_seguranca_social',
            'numero_utente_saude',
            'data_validade_bim',
            'data_validade_cim',
            'numero_adm',
            'data_validade_cartao_adm',
            'numero_carta_conducao_civil',
            'data_validade_carta_conducao_civil',
            'numero_carta_conducao_militar',
            'data_validade_carta_conducao_militar',
            'numero_identificacao_bancaria',
        ]


class PessoaVinculadaFormacaoAcademicaForm(forms.ModelForm):
    HABILITACOES = (
        ("", ""),
        ("MENOS DE 4 ANOS DE ESCOLARIDADE", "MENOS DE 4 ANOS DE ESCOLARIDADE"),
        ("4 ANOS DE ESCOLARIDADE (1.º ciclo do ensino básico)", "4 ANOS DE ESCOLARIDADE (1.º ciclo do ensino básico)"),
        ("6 ANOS DE ESCOLARIDADE (2.º ciclo do ensino básico)", "6 ANOS DE ESCOLARIDADE (2.º ciclo do ensino básico)"),
        ("9.º ANO (3.º ciclo do ensino básico)", "9.º ANO (3.º ciclo do ensino básico)"),
        ("11.º ANO", "11.º ANO"),
        ("12.º ANO", "12.º ANO"),
        ("CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível III)", "CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível III)"),
        ("BACHARELATO", "BACHARELATO"),
        ("LICENCIATURA", "LICENCIATURA"),
        ("PÓS-GRADUAÇÃO", "PÓS-GRADUAÇÃO"),
        ("MESTRADO", "MESTRADO"),
        ("DOUTORAMENTO", "DOUTORAMENTO"),
        ("CURSO DE ESPECIALIZAÇÃO TECNOLÓGICA", "CURSO DE ESPECIALIZAÇÃO TECNOLÓGICA"),
        ("HABILITAÇÃO IGNORADA", "HABILITAÇÃO IGNORADA"),
    )

    habilitacoes_literarias = forms.ChoiceField(choices=HABILITACOES, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Habilitações Literárias')
    estabelecimento_ensino = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Estabelecimento de Ensino')
    curso = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Curso')
    via_ensino = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Via de Ensino')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')

    class Meta:
        model = PessoaVinculadaFormacaoAcademica
        fields = [
            'user',
            'habilitacoes_literarias',
            'area',
            'estuda',
            'estatuto_trabalhador_estudante',
            'dispensa_horas',
            'horas_pedidas',
            'estabelecimento_ensino',
            'curso',
            'via_ensino',
            'observacoes',
        ]


class PessoaVinculadaColocacaoGeralForm(forms.ModelForm):
    data_colocacao_unidade_estabelecimento_orgao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_colocacao_btm = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data colocação no BTm (se aplicável)')
    data_colocacao_subunidade = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    ordem_servico_colocacao_unidade_estabelecimento_orgao = forms.CharField(required=False, label='Nº da OS')
    ordem_servico_colocacao_btm = forms.CharField(required=False, label='Nº da OS')
    ordem_servico_colocacao_subunidade = forms.CharField(required=False, label='Nº da OS')

    class Meta:
        model = PessoaVinculadaColocacaoGeral
        fields = [
            'user',
            'unidade_estabelecimento_orgao',
            'data_colocacao_unidade_estabelecimento_orgao',
            'ordem_servico_colocacao_unidade_estabelecimento_orgao',
            'subunidade',
            'data_colocacao_btm',
            'ordem_servico_colocacao_btm',
            'data_colocacao_subunidade',
            'ordem_servico_colocacao_subunidade',
            'gmp',
            'agps',
            'cmd_seccmd',
            'cenge',
            'compge_cmd_seccmd',
            'compge_pel1',
            'compge_pel2',
            'compge_pel3',
        ]


class PessoaVinculadaColocacaoGeralSFForm(forms.ModelForm):
    data_colocacao_unidade_estabelecimento_orgao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_colocacao_subunidade = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de apresentação')
    ordem_servico_colocacao_unidade_estabelecimento_orgao = forms.CharField(required=False, label='Nº da OS')
    ordem_servico_colocacao_subunidade = forms.CharField(required=False, label='Nº da OS')
    unidade_estabelecimento_orgao = forms.ModelChoiceField(queryset=UnidadesEstabelecimentosOrgaos.objects.filter(extenso="Regimento de Transmissões"), initial={'extenso': 'Regimento de Transmissões'})
    ordem_servico_colocacao_btm = forms.CharField(required=False, label='Nº da OS')
    data_colocacao_btm = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data colocação no BTm (se aplicável)')

    class Meta:
        model = PessoaVinculadaColocacaoGeral
        fields = [
            'user',
            'unidade_estabelecimento_orgao',
            'data_colocacao_unidade_estabelecimento_orgao',
            'ordem_servico_colocacao_unidade_estabelecimento_orgao',
            'subunidade',
            'data_colocacao_subunidade',
            'ordem_servico_colocacao_subunidade',
            'gmp',
            'agps',
            'cmd_seccmd',
            'cenge',
            'compge_cmd_seccmd',
            'compge_pel1',
            'compge_pel2',
            'compge_pel3',
            'data_colocacao_btm',
            'ordem_servico_colocacao_btm',
        ]


class PessoaVinculadaCarreiraGeralForm(forms.ModelForm):
    data_incorporacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de incorporação')

    class Meta:
        model = PessoaVinculadaCarreiraGeral
        fields = [
            'user',
            'data_incorporacao',
            'turno',
        ]


class PessoaVinculadaCarreiraQualificacaoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaCarreiraQualificacao
        fields = [
            'user',
            'arma_servico',
            'area_funcional',
            'qualificacao_oficial_qp',
            'qualificacao_sargento_qp',
            'qualificacao_praca_qp',
            'qualificacao_oficial_rc_rv',
            'qualificacao_sargento_rc_rv',
            'qualificacao_praca_rc_rv',
        ]


class PessoaVinculadaCarreiraCursosForm(forms.ModelForm):
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início')
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Local')

    class Meta:
        model = PessoaVinculadaCarreiraCursos
        fields = [
            'user',
            'curso',
            'data_inicio',
            'data_fim',
            'numero_ordem_servico',
            'data_ordem_servico',
            'observacoes',
        ]


class PessoaVinculadaCarreiraCertificacoesForm(forms.ModelForm):
    certificacao = forms.ModelChoiceField(required=True, queryset=Certificacoes.objects.filter(Q(estado=True)), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_carreira_certificacao'}), label="Certificação")
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data da Certificação')
    validade = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Validade')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')

    class Meta:
        model = PessoaVinculadaCarreiraCertificacoes
        fields = [
            'user',
            'certificacao',
            'data',
            'validade',
            'certificado',
            'observacoes',
        ]


# SITUAÇÕES DIÁRIAS INDIVIDUAIS

# SERVIÇOS

# EXTERNO

class SituacaoDiariaServicoExternoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=19), initial={'id': '19'})
    autorizacao = forms.CharField(initial=True)
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local'
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# INTERNO

class SituacaoDiariaServicoInternoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(
        queryset=SituacoesDiarias.objects.filter(tipo="Interno"),
        label='Serviço')
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# LICENÇAS

class SituacaoDiariaLicencasForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(
        queryset=SituacoesDiarias.objects.filter(id__in=[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13]))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias',
            'continuacao_licenca',
            'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo', 'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(Q(ordenacao_site="Licença - Para férias") & Q(aplicavel_a="Militares")))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo', 'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
            'artigo',
            'data_hora_inicio',
            'data_hora_fim',
            'numero_dias',
            'continuacao_licenca',
            'observacoes',
            'alteracao',
            'alteracao_referencias',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasAnoAnteriorForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=3), initial={'id': '3'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasAnoCorrenteForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=1), initial={'id': '1'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasTempoDeServicoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=2), initial={'id': '2'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasOutrosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=5), initial={'id': '5'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasAnoAnteriorCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=9), initial={'id': '9'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasAnoCorrenteCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=8), initial={'id': '8'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasTempoDeServicoCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=10), initial={'id': '10'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaFeriasCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=1), initial={'id': '1'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[8, 9, 10]))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaPorMeritoComDispensaServicosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=2), initial={'id': '2'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Por mérito"))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaPorMeritoSemDispensaServicosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=3), initial={'id': '3'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Por mérito"))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaPorJuntaMedicaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=4), initial={'id': '4'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - De junta médica"))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    autorizacao = forms.CharField(initial=True)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaFalecimentoFamiliarForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=5), initial={'id': '5'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Por falecimento de familiar"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaCasamentoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=6), initial={'id': '6'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Por casamento"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaRegistadaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=7), initial={'id': '7'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Registada"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaProtecaoParentalidadeForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=8), initial={'id': '8'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Proteção na parentalidade"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaMotivoTransferenciaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=9), initial={'id': '9'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Por motivo de transferência"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaParaEstudosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=10), initial={'id': '10'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Para estudos"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaEspecialForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=11), initial={'id': '11'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Especial"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaIlimitadaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=12), initial={'id': '12'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Ilimitada"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaLicencaOutrasForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=13), initial={'id': '13'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Outras"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# DISPENSAS

class SituacaoDiariaDispensaComDispensaServicosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=14), initial={'id': '14'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Dispensa"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaDispensaSemDispensaServicosForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=15), initial={'id': '15'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Dispensa"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# GUIA DE MARCHA

class SituacaoDiariaGuiaDeMarchaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=30), initial={'id': '30'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# DILIGÊNCIA

class SituacaoDiariaDiligenciaOutrasForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=35), initial={'id': '35'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': '( destino - motivo - nota de refêrencia )'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaDiligenciaFNDForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=16), initial={'id': '16'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': '( destino - motivo - nota de refêrencia )'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaDiligenciaCursoEstagioForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=34), initial={'id': '34'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'placeholder': '( destino - motivo - nota de refêrencia )'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CURSO/ESTÁGIO EXTERNO

class SituacaoDiariaCursoEstagioExternoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=26), initial={'id': '26'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CURSO/ESTÁGIO INTERNO

class SituacaoDiariaCursoEstagioInternoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=25), initial={'id': '25'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    formacao_em_curso = forms.ModelChoiceField(required=False, queryset=FormacaoEmCurso.objects.filter(
        Q(pfa__pfa__ativo=True)
    ), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}))
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# FND

class SituacaoDiariaFNDForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=28), initial={'id': '28'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CONVALESCENÇA NO DOMICÍLIO

class SituacaoDiariaConvalescencaDomicilioForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=18), initial={'id': '18'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Convalescença - Domicílio"))
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CONVALESCENÇA NA UNIDADE

class SituacaoDiariaConvalescencaUnidadeForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=17), initial={'id': '17'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CIT - Militares

class SituacaoDiariaCITForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=27), initial={'id': '27'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[15]), initial={'id': '15'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CIT - Civis

class SituacaoDiariaCITCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=27), initial={'id': '27'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[42]), initial={'id': '42'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# CONSULTA EXTERNA

class SituacaoDiariaConsultaExternaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=32), initial={'id': '32'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# BAIXA HOSPITALAR

class SituacaoDiariaBaixaHospitalarForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=40), initial={'id': '40'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id=55), initial={'id': '55'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# AUSENTE SEM LICENÇA

class SituacaoDiariaAusenteSemLicencaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=33), initial={'id': '33'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# PRESO/DETIDO

class SituacaoDiariaPresoDetidoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=42), initial={'id': '42'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# FALTAS CIVIS

class SituacaoDiariaFaltasCivisForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=41), initial={'id': '41'})
    autorizacao = forms.CharField(initial=True)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class PessoaVinculadaGestaoDiasMeritoForm(forms.ModelForm):
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = PessoaVinculadaGestaoDiasMerito
        fields = [
            'user',
            'tipo',
            'numero_dias',
            'data',
            'ordem_servico',
            'observacoes',
            'fechado',
        ]


class SituacaoDiariaGestaoDiaMeritoForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=3), initial={'id': '3'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[18]), initial={'id': '18'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaGestaoDiaMeritoFNDForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=3), initial={'id': '3'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[34, 38]))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class SituacaoDiariaGestaoDiaDispensaForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.filter(id=15), initial={'id': '15'})
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(id__in=[19]), initial={'id': '19'})
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class PessoaVinculadaSituacaoDiariaIndividualForm(forms.ModelForm):
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.order_by('situacao'))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    formacao_em_curso = forms.ModelChoiceField(required=False, queryset=FormacaoEmCurso.objects.filter(Q(pfa__pfa__ativo=True)), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}))
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class PessoaVinculadaSituacaoDiariaIndividualLicencaParaFeriasForm(forms.ModelForm):
    artigo = forms.ModelChoiceField(queryset=ArtigosPassaportes.objects.filter(ordenacao_site="Licença - Para férias"))
    situacao_diaria = forms.ModelChoiceField(queryset=SituacoesDiarias.objects.order_by('situacao'))
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    alteracao_referencias = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Refêrencia(s)')
    lancamento_os_inicio_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    lancamento_os_apresentacao_nr_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label=False)
    formacao_em_curso = forms.ModelChoiceField(required=False, queryset=FormacaoEmCurso.objects.filter(
        Q(pfa__pfa__ativo=True)
    ), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}))
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'artigo',
            'numero_dias',
            'observacoes',
            'autorizacao',
            'verificacao',
            'lancamento_os_inicio',
            'lancamento_os_inicio_nr_os',
            'lancamento_os_apresentacao',
            'lancamento_os_apresentacao_nr_os',
            'alteracao',
            'alteracao_referencias', 'continuacao_licenca', 'gestao_dia_merito', 'artigo_faltas_civis', 'pameex_tipo',
            'pameex_local', 'anulado', 'lancado_sig', 'anulado_motivo', 'transitar', 'transitar_motivo', 'secform', 'formacao_em_curso',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


class PessoaVinculadaGestaoLicencaParaFeriasDiasAnuaisForm(forms.ModelForm):
    class Meta:
        error_messages = {
            NON_FIELD_ERRORS: {
                'unique_together': "Já tem dias adicionados a esse ano!",
            },
        }
        model = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais
        fields = [
            'user',
            'ano',
            'dias_ferias_ano_anterior',
            'dias_ferias_ano_corrente',
            'dias_ferias_tempo_servico',
            'dias_ferias_outros',
        ]


# ALIMENTAÇÃO

# SEMANAS

class AlimentacaoSemanasForm(forms.ModelForm):
    data_inicio = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_inicio_mais_um = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_inicio_mais_dois = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_inicio_mais_tres = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_inicio_mais_quatro = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_inicio_mais_cinco = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_fim = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = AlimentacaoSemanas
        fields = [
            'data_inicio',
            'primeira_refeicao_data_inicio',
            'segunda_refeicao_sopa_data_inicio',
            'segunda_refeicao_prato_data_inicio',
            'terceira_refeicao_sopa_data_inicio',
            'terceira_refeicao_prato_data_inicio',

            'data_inicio_mais_um',
            'primeira_refeicao_data_inicio_mais_um',
            'segunda_refeicao_sopa_data_inicio_mais_um',
            'segunda_refeicao_prato_data_inicio_mais_um',
            'terceira_refeicao_sopa_data_inicio_mais_um',
            'terceira_refeicao_prato_data_inicio_mais_um',

            'data_inicio_mais_dois',
            'primeira_refeicao_data_inicio_mais_dois',
            'segunda_refeicao_sopa_data_inicio_mais_dois',
            'segunda_refeicao_prato_data_inicio_mais_dois',
            'terceira_refeicao_sopa_data_inicio_mais_dois',
            'terceira_refeicao_prato_data_inicio_mais_dois',

            'data_inicio_mais_tres',
            'primeira_refeicao_data_inicio_mais_tres',
            'segunda_refeicao_sopa_data_inicio_mais_tres',
            'segunda_refeicao_prato_data_inicio_mais_tres',
            'terceira_refeicao_sopa_data_inicio_mais_tres',
            'terceira_refeicao_prato_data_inicio_mais_tres',

            'data_inicio_mais_quatro',
            'primeira_refeicao_data_inicio_mais_quatro',
            'segunda_refeicao_sopa_data_inicio_mais_quatro',
            'segunda_refeicao_prato_data_inicio_mais_quatro',
            'terceira_refeicao_sopa_data_inicio_mais_quatro',
            'terceira_refeicao_prato_data_inicio_mais_quatro',

            'data_inicio_mais_cinco',
            'primeira_refeicao_data_inicio_mais_cinco',
            'segunda_refeicao_sopa_data_inicio_mais_cinco',
            'segunda_refeicao_prato_data_inicio_mais_cinco',
            'terceira_refeicao_sopa_data_inicio_mais_cinco',
            'terceira_refeicao_prato_data_inicio_mais_cinco',

            'data_fim',
            'primeira_refeicao_data_fim',
            'segunda_refeicao_sopa_data_fim',
            'segunda_refeicao_prato_data_fim',
            'terceira_refeicao_sopa_data_fim',
            'terceira_refeicao_prato_data_fim',

            'ativa',
            'validacao',
        ]


class AlimentacaoMarcacoesSemanaisForm(forms.ModelForm):
    data_inicio_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_inicio_mais_um_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_mais_um_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_mais_um_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_inicio_mais_dois_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_mais_dois_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_mais_dois_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_inicio_mais_tres_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_mais_tres_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_mais_tres_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_inicio_mais_quatro_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_mais_quatro_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_mais_quatro_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_inicio_mais_cinco_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_inicio_mais_cinco_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_inicio_mais_cinco_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)
    data_fim_primeira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}),
        label=False)
    data_fim_segunda_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'segunda option-input checkbox'}),
        label=False)
    data_fim_terceira_refeicao = forms.BooleanField(
        required=False, widget=forms.CheckboxInput(attrs={'class': 'terceira option-input checkbox'}),
        label=False)

    class Meta:
        model = AlimentacaoMarcacoesSemanais
        fields = [
            'user',
            'semana',
            'data_inicio_primeira_refeicao',
            'data_inicio_segunda_refeicao',
            'data_inicio_terceira_refeicao',
            'data_inicio_mais_um_primeira_refeicao',
            'data_inicio_mais_um_segunda_refeicao',
            'data_inicio_mais_um_terceira_refeicao',
            'data_inicio_mais_dois_primeira_refeicao',
            'data_inicio_mais_dois_segunda_refeicao',
            'data_inicio_mais_dois_terceira_refeicao',
            'data_inicio_mais_tres_primeira_refeicao',
            'data_inicio_mais_tres_segunda_refeicao',
            'data_inicio_mais_tres_terceira_refeicao',
            'data_inicio_mais_quatro_primeira_refeicao',
            'data_inicio_mais_quatro_segunda_refeicao',
            'data_inicio_mais_quatro_terceira_refeicao',
            'data_inicio_mais_cinco_primeira_refeicao',
            'data_inicio_mais_cinco_segunda_refeicao',
            'data_inicio_mais_cinco_terceira_refeicao',
            'data_fim_primeira_refeicao',
            'data_fim_segunda_refeicao',
            'data_fim_terceira_refeicao',
            'observacoes',
        ]


class AlimentacaoMarcacoesSemanaisColetivasForm(forms.ModelForm):
    data_inicio_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_inicio_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_inicio_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_inicio_mais_um_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_mais_um_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_um_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_um_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_inicio_mais_dois_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_mais_dois_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_dois_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_dois_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_inicio_mais_tres_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_mais_tres_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_tres_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_tres_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_inicio_mais_quatro_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_mais_quatro_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_quatro_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_quatro_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_inicio_mais_cinco_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_inicio_mais_cinco_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_cinco_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control'}), label=False)
    data_inicio_mais_cinco_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    data_fim_primeira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(
        attrs={'class': 'form-control', 'style': 'text-align=center'}), label=False)
    data_fim_segunda_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_fim_terceira_refeicao = forms.IntegerField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label=False)
    data_fim_observacoes = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'autocomplete': 'off'}), label=False)

    class Meta:
        model = AlimentacaoMarcacoesSemanaisColetivas
        fields = [
            'user',
            'semana',
            'data_inicio_primeira_refeicao',
            'data_inicio_segunda_refeicao',
            'data_inicio_terceira_refeicao',
            'data_inicio_observacoes',
            'data_inicio_mais_um_primeira_refeicao',
            'data_inicio_mais_um_segunda_refeicao',
            'data_inicio_mais_um_terceira_refeicao',
            'data_inicio_mais_um_observacoes',
            'data_inicio_mais_dois_primeira_refeicao',
            'data_inicio_mais_dois_segunda_refeicao',
            'data_inicio_mais_dois_terceira_refeicao',
            'data_inicio_mais_dois_observacoes',
            'data_inicio_mais_tres_primeira_refeicao',
            'data_inicio_mais_tres_segunda_refeicao',
            'data_inicio_mais_tres_terceira_refeicao',
            'data_inicio_mais_tres_observacoes',
            'data_inicio_mais_quatro_primeira_refeicao',
            'data_inicio_mais_quatro_segunda_refeicao',
            'data_inicio_mais_quatro_terceira_refeicao',
            'data_inicio_mais_quatro_observacoes',
            'data_inicio_mais_cinco_primeira_refeicao',
            'data_inicio_mais_cinco_segunda_refeicao',
            'data_inicio_mais_cinco_terceira_refeicao',
            'data_inicio_mais_cinco_observacoes',
            'data_fim_primeira_refeicao',
            'data_fim_segunda_refeicao',
            'data_fim_terceira_refeicao',
            'data_fim_observacoes',
        ]


class PessoaVinculadaAlimentacaoDinheiroForm(forms.ModelForm):
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = PessoaVinculadaAlimentacaoDinheiro
        fields = [
            'user',
            'estado',
            'data',
            'ordem_servico',
            'observacoes',
        ]


# ESCALAS DE SERVICO

class PessoaVinculadaServicoInternoUnidadeForm(forms.ModelForm):
    escala_1 = forms.ModelChoiceField(required=False, queryset=EscalasServicoUnidade.objects.filter(estado=True))
    escala_2 = forms.ModelChoiceField(required=False, queryset=EscalasServicoUnidade.objects.filter(estado=True))
    escala_3 = forms.ModelChoiceField(required=False, queryset=EscalasServicoUnidade.objects.filter(estado=True))

    class Meta:
        model = PessoaVinculadaServicoInternoUnidade
        fields = [
            'user',
            'escala_1',
            'escala_2',
            'escala_3',
        ]


class PessoaVinculadaServicoExternoForm(forms.ModelForm):
    escala_1 = forms.ModelChoiceField(required=False, queryset=EscalaServicoExternoFuncoes.objects.filter(escala__estado=True))
    escala_2 = forms.ModelChoiceField(required=False, queryset=EscalaServicoExternoFuncoes.objects.filter(escala__estado=True))
    escala_3 = forms.ModelChoiceField(required=False, queryset=EscalaServicoExternoFuncoes.objects.filter(escala__estado=True))

    class Meta:
        model = PessoaVinculadaServicoExterno
        fields = [
            'user',
            'escala_1',
            'escala_2',
            'escala_3',
        ]


class PessoaVinculadaDispensaServicoForm(forms.ModelForm):
    ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="O.S.")
    data_ordem_servico = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º GesDoc")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    data_hora_inicio = forms.DateTimeField(required=False, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora de Início')
    data_hora_fim = forms.DateTimeField(required=False, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora de Fim')

    class Meta:
        model = PessoaVinculadaDispensaServico
        exclude = ['user']
        fields = [
            'data_hora_inicio',
            'data_hora_fim',
            'ordem_servico',
            'data_ordem_servico',
            'nr_gesdoc',
            'observacoes',
        ]


# Gestão PAFs

class PessoaVinculadaGestaoPAFForm(forms.ModelForm):
    data = forms.DateField(
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "autocomplete": "off",
                "class": "form-control jsPafData",  # 👈 alvo certo
            }
        ),
        label="Data",
        required=False
    )
    user = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label="Militar",
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ anos dinâmicos: 2020 -> ano atual + 10
        ano_atual = timezone.now().year
        anos = [(str(y), str(y)) for y in range(2020, ano_atual + 10 + 1)]
        self.fields["ano"].widget = forms.Select(choices=anos)

        # ✅ APENAS militares válidos para o dropdown
        qs = (
            User.objects
            .filter(
                pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar",
                pessoa_vinculada_identificacao__em_formacao=False,
                pessoa_vinculada_colocacao__subunidade__isnull=False,
                pessoa_vinculada__conta_administrativa=False,
            )
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada_identificacao",
                "pessoa_vinculada_identificacao__situacao_atual",
                "pessoa_vinculada_identificacao__situacao_geral",
                "pessoa_vinculada_colocacao",
                "pessoa_vinculada_colocacao__subunidade",
            )
            .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
            .distinct()
        )

        self.fields["user"].queryset = qs

        self.fields["user"].label_from_instance = lambda u: (
                getattr(getattr(u, "pessoa_vinculada", None), "nim_posto_forma_arma_nome_completo", None)
                or u.get_username()
        )

        if self.instance and self.instance.pk:
            self.fields["user"].disabled = True

    class Meta:
        model = PessoaVinculadaGestaoPAF
        fields = [
            'user',
            'ano',
            'semestre',
            'dispensa',
            'observacoes_subunidade',
            'realizacao',
            'data',
            'classificacao',
            'observacoes_efm',
        ]
        error_messages = {
            forms.models.NON_FIELD_ERRORS: {
                'unique_together': "O controlo do ano/semestre para este militar já existe!",
            }
        }


# INDICAÇÕES PARA MARCAR FÉRIAS - CCS

class IndicacoesParaMarcarFeriasCCSForm(forms.ModelForm):
    subunidade = forms.ModelChoiceField(queryset=Subunidades.objects.filter(id=2), initial={'subunidade_id': '2'})

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data / Início')

    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    indicacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}))

    class Meta:
        model = IndicacoesParaMarcarFerias
        fields = [
            'subunidade',
            'autorizacao',
            'data_inicio',
            'data_fim',
            'indicacao',
        ]


# INDICAÇÕES PARA MARCAR FÉRIAS - CompGE

class IndicacoesParaMarcarFeriasCompGEForm(forms.ModelForm):
    subunidade = forms.ModelChoiceField(queryset=Subunidades.objects.filter(id=3), initial={'subunidade_id': '3'})

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data / Início')

    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    indicacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}))

    class Meta:
        model = IndicacoesParaMarcarFerias
        fields = [
            'subunidade',
            'autorizacao',
            'data_inicio',
            'data_fim',
            'indicacao',
        ]


# INDICAÇÕES PARA MARCAR FÉRIAS - BTm/CTm

class IndicacoesParaMarcarFeriasBTmCCSForm(forms.ModelForm):
    subunidade = forms.ModelChoiceField(queryset=Subunidades.objects.filter(id=4), initial={'subunidade_id': '4'})

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data / Início')

    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    indicacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}))

    class Meta:
        model = IndicacoesParaMarcarFerias
        fields = [
            'subunidade',
            'autorizacao',
            'data_inicio',
            'data_fim',
            'indicacao',
        ]


# INDICAÇÕES PARA MARCAR FÉRIAS - BTm/CTm

class IndicacoesParaMarcarFeriasBTmCTmForm(forms.ModelForm):
    subunidade = forms.ModelChoiceField(queryset=Subunidades.objects.filter(id=5), initial={'subunidade_id': '5'})

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data / Início')

    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    indicacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}))

    class Meta:
        model = IndicacoesParaMarcarFerias
        fields = [
            'subunidade',
            'autorizacao',
            'data_inicio',
            'data_fim',
            'indicacao',
        ]


# INDICAÇÕES PARA MARCAR FÉRIAS - BTm/CTmAp

class IndicacoesParaMarcarFeriasBTmCTmApForm(forms.ModelForm):
    subunidade = forms.ModelChoiceField(queryset=Subunidades.objects.filter(id=6), initial={'subunidade_id': '6'})

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data / Início')

    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    indicacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}))

    class Meta:
        model = IndicacoesParaMarcarFerias
        fields = [
            'subunidade',
            'autorizacao',
            'data_inicio',
            'data_fim',
            'indicacao',
        ]


class PessoaVinculadaGestaoContratualForm(forms.ModelForm):
    data_incorporacao = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Incorporação')

    data_fim_instrucao_complementar = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim da IC')
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data da indicação')

    class Meta:
        model = PessoaVinculadaGestaoContratual
        fields = [
            'user',
            'data_incorporacao',
            'data_fim_instrucao_complementar',
            'regime_inicial',
            'total_dias_licenca_registada_primeiro_contrato',
            'total_dias_licenca_registada_segundo_contrato',
            'total_dias_licenca_registada_terceiro_contrato',
            'total_dias_licenca_registada_quarto_contrato',
            'total_dias_licenca_registada_quinto_contrato',
            'check_primeiro_contrato',
            'check_segundo_contrato',
            'check_terceiro_contrato',
            'check_quarto_contrato',
            'check_quinto_contrato',
            'check_fav_primeiro_contrato',
            'check_fav_segundo_contrato',
            'check_fav_terceiro_contrato',
            'check_fav_quarto_contrato',
            'check_fav_quinto_contrato',
            'check_os_primeiro_contrato',
            'check_os_segundo_contrato',
            'check_os_terceiro_contrato',
            'check_os_quarto_contrato',
            'check_os_quinto_contrato',
            'os_primeiro_contrato',
            'os_segundo_contrato',
            'os_terceiro_contrato',
            'os_quarto_contrato',
            'os_quinto_contrato',
            'nao_vai_renovar',
            'data',
            'observacoes',
            'ultimo_contrato_nota',
        ]
        widgets = {
            'os_primeiro_contrato': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'padding-left:5px; background-color: transparent;'}),
            'os_segundo_contrato': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'padding-left:5px; background-color: transparent;'}),
            'os_terceiro_contrato': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'padding-left:5px; background-color: transparent;'}),
            'os_quarto_contrato': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'padding-left:5px; background-color: transparent;'}),
            'os_quinto_contrato': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'padding-left:5px; background-color: transparent;'}),
        }


class PessoaVinculadaLembretesForm(forms.ModelForm):
    primeiro_lembrete = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}), max_length=70)
    segundo_lembrete = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}), max_length=70)
    terceiro_lembrete = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}), max_length=70)
    quarto_lembrete = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}), max_length=70)
    quinto_lembrete = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}), max_length=70)

    class Meta:
        model = PessoaVinculadaLembretes
        fields = [
            'user',
            'primeiro_lembrete',
            'segundo_lembrete',
            'terceiro_lembrete',
            'quarto_lembrete',
            'quinto_lembrete',
        ]


# IMPEDIMENTO / FUNÇÃO NÃO ORGÂNICA


class PessoaVinculadaImpedimentoFuncaoCargoForm(forms.ModelForm):
    funcao = forms.ModelChoiceField(required=True, queryset=ImpedimentoFuncaoCargo.objects.all().order_by('ordem'))
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Início')
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Fim')

    class Meta:
        model = PessoaVinculadaImpedimentoFuncaoCargo
        fields = [
            'user',
            'funcao',
            'data_inicio',
            'ordem_servico',
            'data_fim',
        ]


# THRESHOLD PLANEAMENTO DAS FÉRIAS


class GestaoEfetivosPlaneamentoFeriasThresholdsForm(forms.ModelForm):
    class Meta:
        model = GestaoEfetivosPlaneamentoFeriasThresholds
        fields = [
            'minimo_graduados',
            'minimo_pracas',
        ]


# GUIAS DE MARCHA

# CAMPOS - DROPDOWN

motivo = GuiasMarchaRequisicaoTransporteMotivos.objects.all().order_by('id')

destino_gm = DestinoGuiasMarcha.objects.all().order_by('nome')

pessoas = PessoaVinculada.objects.filter(
    Q(user__pessoa_vinculada__conta_administrativa=False) &
    Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
    (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
     Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
    (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
     Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
     Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

ano_atual = timezone.now().year

guias_marcha = GuiasMarcha.objects.filter(ano=ano_atual).order_by('-ano', '-numero')

entidade_que_assina = NomeEntidadeGuiasMarcha.objects.all().order_by('id')

MOTIVO = tuple((x, x) for x in motivo)

INDIVIDUAL = tuple((x, x) for x in pessoas)

# INDIVIDUAL = (("", ""),)

GUIAS_MARCHA = tuple((x, x) for x in guias_marcha)

# GUIAS_MARCHA = (("", ""),)

DESTINO = tuple((x, x) for x in destino_gm)

# DESTINO = (("", ""),)

ENTIDADE_QUE_ASSINA = tuple((x, x) for x in entidade_que_assina)

ESTADO_ATUAL_VAP = (
    ("", ""),
    ("Em processamento", "Em processamento"),
    ("Processado", "Processado"),
    ("Anulado", "Anulado"),
)

TIPO_GUIA_MARCHA = (
    ("Individual", "Individual"),
    ("Coletiva", "Coletiva"),
)

MARCHA_DESTE = (
    ("Regimento de Transmissões", "Regimento de Transmissões"),
)

EM = (
    ("Porto", "Porto"),
)

FUNCAO_DE_QUEM_ASSINA = (
    ("(j) O Comandante", "(j) O Comandante"),
    ("(j) O 2º Comandante", "(j) O 2º Comandante"),
    ("(j) O Comandante em exercício de funções", "(j) O Comandante em exercício de funções"),
    ("(j) O Comandante em suplência", "(j) O Comandante em suplência"),
    ("(j) O 2º Comandante em suplência", "(j) O 2º Comandante em suplência"),
)

FUNCAO_DE_QUEM_ASSINA_2 = (
    ("O Comandante", "O Comandante"),
    ("O 2º Comandante", "O 2º Comandante"),
    ("O Comandante em exercício de funções", "O Comandante em exercício de funções"),
    ("O Comandante em suplência", "O Comandante em suplência"),
    ("O 2º Comandante em suplência", "O 2º Comandante em suplência"),
)

POSTO_DE_QUEM_ASSINA = (
    ("Cor Tm (Engº)", "Cor Tm (Engº)"),
    ("Cor Tm", "Cor Tm"),
    ("TCor Tm (Engº)", "TCor Tm (Engº)"),
    ("TCor Tm", "TCor Tm"),
)

DELEGACAO = (
    ("", ""),
    ("Por delegação do Comandante", "Por delegação do Comandante"),
)

SUBUNIDADE = (
    ("CCS", "CCS"),
    ("CompGE", "CompGE"),
    ("CCS/BTm", "CCS/BTm"),
    ("CTm/BTm", "CTm/BTm"),
    ("CTmAp/BTm", "CTmAp/BTm"),
)

UNIDADE_SUPERIOR = (
    ("CFT", "CFT"),
)

UNIDADE = (
    ("RTm", "RTm"),
)

SUPORTA_CUSTOS = (
    ("- Outro -", "- Outro -"),
    ("E001/Chefe do Estado-Maior do Exército (CEME)", "E001/Chefe do Estado-Maior do Exército (CEME)"),
    ("E002/Vice-Chefe do Estado-Maior do Exército (VCEME)", "E002/Vice-Chefe do Estado-Maior do Exército (VCEME)"),
    ("E003/Ajudante-General do Exército (Cmd Pess)", "E003/Ajudante-General do Exército (Cmd Pess)"),
    ("E004/Comandante da Logística (Cmd Log)", "E004/Comandante da Logística (Cmd Log)"),
    ("E005/Diretor de Finanças (DFin)", "E005/Diretor de Finanças (DFin)"),
    ("E006/Comandante das Forças Terrestres (CFT)", "E006/Comandante das Forças Terrestres (CFT)"),
    ("E007/Presidente do Conselho Sup. de Disciplina do Exército", "E007/Presidente do Conselho Sup. de Disciplina do Exército"),
    ("E008/Inspetor Geral do Exército (IGE)", "E008/Inspetor Geral do Exército (IGE)"),
    ("E009/Comandante da Academia Militar (AM)", "E009/Comandante da Academia Militar (AM)"),
    ("E010/Diretor da Formação (DF)", "E010/Diretor da Formação (DF)"),
    ("E011/Diretor da Direção de Admin. de Recursos Humanos (DARH)", "E011/Diretor da Direção de Admin. de Recursos Humanos (DARH)"),
    ("E012/Chefe Rep. Pessoal Militar/Direção de Admin. de Rec. Humanos", "E012/Chefe Rep. Pessoal Militar/Direção de Admin. de Rec. Humanos"),
)

VIA = (
    ("VAM", "VAM"),
    ("VAP", "VAP"),
    ("Via Férrea", "Via Férrea"),
    ("Rodoviária", "Rodoviária"),
    ("Aérea", "Aérea"),
    ("Meios Próprios", "Meios Próprios"),
)

ATIVIDADE_PA = (
    ("- Outro -", "- Outro -"),
    ("A001/Movimentos Administrativos / Logísticos", "A001/Movimentos Administrativos / Logísticos"),
    ("A002/Cerimónias", "A002/Cerimónias"),
    ("A003/Reuniões de Comando", "A003/Reuniões de Comando"),
    ("A004/Reuniões Case", "A004/Reuniões Case"),
    ("A005/Inspeções / Creval", "A005/Inspeções / Creval"),
    ("A006/Relações Publicas", "A006/Relações Publicas"),
    ("A007/Escoltas", "A007/Escoltas"),
    ("A008/Atividades de Educação Física Militar", "A008/Atividades de Educação Física Militar"),
    ("A009/Realização Testes Linguísticos", "A009/Realização Testes Linguísticos"),
    ("A010/Apoio Às Populações - Anepc", "A010/Apoio Às Populações - Anepc"),
    ("A011/Apoio Às Populações - Icnf", "A011/Apoio Às Populações - Icnf"),
    ("A012/Apoio Às Populações - Frentes de Trabalho", "A012/Apoio Às Populações - Frentes de Trabalho"),
    ("A013/Apoio Às Populações - Municipios", "A013/Apoio Às Populações - Municipios"),
    ("A014/Exercício Nível Exército", "A014/Exercício Nível Exército"),
    ("A015/Exercício Nível Brigada", "A015/Exercício Nível Brigada"),
    ("A016/Exercício Nível Zm", "A016/Exercício Nível Zm"),
    ("A017/Exercício Nível Ueb e Uec Brig", "A017/Exercício Nível Ueb e Uec Brig"),
    ("A018/Exercícios de Âmbito Nacional - Outros", "A018/Exercícios de Âmbito Nacional - Outros"),
    ("A019/Exercícios Conjuntos e Combinados", "A019/Exercícios Conjuntos e Combinados"),
    ("A020/Exercícios Internacionais", "A020/Exercícios Internacionais"),
    ("A021/Plano de Missões Ao Estrangeiro", "A021/Plano de Missões Ao Estrangeiro"),
    ("A022/Mobilização e Convocação", "A022/Mobilização e Convocação"),
    ("A023/Curso Formação Praças", "A023/Curso Formação Praças"),
    ("A024/Curso Formação Sargentos", "A024/Curso Formação Sargentos"),
    ("A025/Curso Formação Oficiais", "A025/Curso Formação Oficiais"),
    ("A026/Curso Promoção a Cabo", "A026/Curso Promoção a Cabo"),
    ("A027/Curso Promoção a Sargento-Ajudante", "A027/Curso Promoção a Sargento-Ajudante"),
    ("A028/Curso Promoção a Sargento-Chefe", "A028/Curso Promoção a Sargento-Chefe"),
    ("A029/Curso Promoção a Capitão", "A029/Curso Promoção a Capitão"),
    ("A030/Curso Promoção a Oficial Superior", "A030/Curso Promoção a Oficial Superior"),
    ("A031/Curso de Estado-Maior (Capmt/ Cem-C)", "A031/Curso de Estado-Maior (Capmt/ Cem-C)"),
    ("A032/Curso de Promoção a Oficial General", "A032/Curso de Promoção a Oficial General"),
    ("A033/Cursos PFA - Oficiais", "A033/Cursos PFA - Oficiais"),
    ("A034/Cursos PFA - Sargentos", "A034/Cursos PFA - Sargentos"),
    ("A035/Cursos PFA - Praças", "A035/Cursos PFA - Praças"),
    ("A036/Cursos PFA - Civis", "A036/Cursos PFA - Civis"),
    ("A037/Cursos no Estrangeiro - Oficiais", "A037/Cursos no Estrangeiro - Oficiais"),
    ("A038/Cursos no Estrangeiro - Sargentos", "A038/Cursos no Estrangeiro - Sargentos"),
    ("A039/Cursos no Estrangeiro - Praças", "A039/Cursos no Estrangeiro - Praças"),
    ("A040/Cursos no Estrangeiro - Civis", "A040/Cursos no Estrangeiro - Civis"),
    ("A041/Hospitalização", "A041/Hospitalização"),
    ("A042/Desinfeção e Desinfestação", "A042/Desinfeção e Desinfestação"),
    ("A043/Higiene e Segurança Alimentar", "A043/Higiene e Segurança Alimentar"),
    ("A044/Veterinária", "A044/Veterinária"),
)

ANO = (
    ("2021", "2021"),
    ("2022", "2022"),
    ("2023", "2023"),
    ("2024", "2024"),
    ("2025", "2025"),
    ("2026", "2026"),
    ("2027", "2027"),
    ("2028", "2028"),
    ("2029", "2029"),
    ("2030", "2030"),
    ("2031", "2031"),
    ("2032", "2032"),
    ("2033", "2033"),
    ("2034", "2034"),
    ("2035", "2035"),
    ("2036", "2036"),
    ("2037", "2037"),
    ("2038", "2038"),
    ("2039", "2039"),
    ("2040", "2040"),
    ("2041", "2041"),
    ("2042", "2042"),
    ("2043", "2043"),
    ("2044", "2044"),
    ("2045", "2045"),
    ("2046", "2046"),
    ("2047", "2047"),
    ("2048", "2048"),
    ("2049", "2049"),
    ("2050", "2050"),
    ("2051", "2051"),
    ("2052", "2052"),
    ("2053", "2053"),
    ("2054", "2054"),
    ("2055", "2055"),
    ("2056", "2056"),
    ("2057", "2057"),
    ("2058", "2058"),
    ("2059", "2059"),
    ("2060", "2060"),
)


# GUIA DE MARCHA

class GuiasMarchaForm(forms.ModelForm):
    ano_get = timezone.now().year
    ano_atual = str(ano_get)
    INDIVIDUAL = [("-------------------------------------------------------------------------- TRANCADO --------------------------------------------------------------------------", "-------------------------------------------------------------------------- TRANCADO --------------------------------------------------------------------------")]
    INDIVIDUAL += [(x, x) for x in PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')]
    tipo = forms.ChoiceField(choices=TIPO_GUIA_MARCHA, initial='Coletiva', required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label=False)
    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'text-align: center'}), label=False)
    ano = forms.ChoiceField(choices=ANO, initial=ano_atual, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_ano_guia_marcha', 'style': 'font-weight: normal;'}), label=False)
    numero_aut = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'text-align: center'}), label=False)
    unidade_superior = forms.ChoiceField(choices=UNIDADE_SUPERIOR, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_unidade_superior_guia_marcha'}), label=False)
    unidade = forms.ChoiceField(choices=UNIDADE, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_unidade_guia_marcha'}), label=False)
    subunidade = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'style': 'font-size: 16px;', 'readonly': 'readonly'}), label=False)
    em_virtude_de_l1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    em_virtude_de_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    para = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label=False)
    a_fim_de_l1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    a_fim_de_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    individual = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label=False)
    individual_pedido = PessoaVinculadaChoiceField(queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_guia_marcha_individual'}), label=False)
    para_pedido = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'escolha_militar_guia_marcha_destino'}), label=False)
    pela_seguinte_via = forms.ChoiceField(choices=VIA, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_seguinte_via_guia_marcha'}), label=False)
    pela_seguinte_via_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    situacao_administrativa = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    estado_pagamento = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    guia_transferencia_vencimentos = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    entidade_suporta_custos = forms.ChoiceField(required=False, choices=SUPORTA_CUSTOS, widget=forms.Select(attrs={'class': 'escolha_suporta_custos_guia_marcha'}), label=False)
    atividade_pa_l1 = forms.ChoiceField(choices=ATIVIDADE_PA, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_atividade_guia_marcha'}), label=False)
    marcha_deste = forms.ChoiceField(choices=MARCHA_DESTE, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_marcha_deste_guia_marcha'}), label=False)
    em = forms.ChoiceField(choices=EM, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_em_guia_marcha'}), label=False)
    atividade_pa_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    atividade_pa_l10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    publicacao_marcha = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    publicacao_regresso = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    pameex = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="PAMEEx")
    destino_interno_1 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="Secção Pessoal")
    destino_interno_2 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="Matrícula")
    destino_interno_3 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="Financeira")
    delegacao = forms.ChoiceField(choices=DELEGACAO, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_delegacao_guia_marcha'}), label=False)
    funcao_quem_assina = forms.ChoiceField(choices=FUNCAO_DE_QUEM_ASSINA, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_funcao_guia_marcha'}), label=False)
    nome_quem_assina = forms.ChoiceField(choices=ENTIDADE_QUE_ASSINA, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_nome_guia_marcha'}), label=False)
    posto_quem_assina = forms.ChoiceField(choices=POSTO_DE_QUEM_ASSINA, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_posto_guia_marcha'}), label=False)
    coletiva_1 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_2 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_3 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_4 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_5 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_6 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_7 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_8 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_9 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_10 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_11 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_12 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_13 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_14 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_15 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_16 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_17 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_18 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_19 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_20 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_21 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_22 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_23 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_24 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_25 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_26 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_27 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_28 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_29 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_30 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_31 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_32 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_33 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_34 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_35 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_36 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_37 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_38 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_39 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_40 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_41 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_42 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_43 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_44 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_45 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_46 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_47 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_48 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_49 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_50 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_51 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_52 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_53 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_54 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_55 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_56 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_57 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_58 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_59 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_60 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_61 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_62 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_63 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_64 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_65 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_66 = forms.ChoiceField(choices=INDIVIDUAL, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_coletiva_marcha'}), label=False)
    coletiva_observacoes_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_18 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_19 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_20 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_21 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_22 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_23 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_24 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_25 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_26 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_27 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_28 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_29 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_30 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_31 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_32 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_33 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_34 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_35 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_36 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_37 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_38 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_39 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_40 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_41 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_42 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_43 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_44 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_45 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_46 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_47 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_48 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_49 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_50 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_51 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_52 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_53 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_54 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_55 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_56 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_57 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_58 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_59 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_60 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_61 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_62 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_63 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_64 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_65 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    coletiva_observacoes_66 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_18 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_19 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_20 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_21 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_22 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_23 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_24 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_25 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_26 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_27 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_28 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_29 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_30 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_31 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_32 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_33 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_34 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_35 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_36 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_37 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_38 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_39 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_40 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_41 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_42 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_43 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_44 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_45 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_46 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_47 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_48 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_49 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    anexos_50 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data_hora_inicio = forms.DateTimeField(required=True, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'font-size: 18px; background-color: rgba(255, 241, 133, 1);'}))
    data_hora_fim = forms.DateTimeField(required=True, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'font-size: 18px; background-color: rgba(255, 241, 133, 1);'}))
    colocacao_transfererencia = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label=False)
    ignorar_alertas = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label=False)

    class Meta:
        model = GuiasMarcha
        fields = [
            'ignorar_alertas',
            'colocacao_transfererencia',
            'nr_gesdoc',
            'pameex',
            'destino_interno_1',
            'destino_interno_2',
            'destino_interno_3',
            'publicacao_marcha',
            'data_publicacao_marcha',
            'publicacao_regresso',
            'data_publicacao_regresso',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
            'tipo',
            'numero',
            'ano',
            'numero_aut',
            'unidade_superior',
            'unidade',
            'subunidade',
            'marcha_deste',
            'em',
            'individual',
            'individual_pedido',
            'para_pedido',
            'coletiva_1',
            'coletiva_2',
            'coletiva_3',
            'coletiva_4',
            'coletiva_5',
            'coletiva_6',
            'coletiva_7',
            'coletiva_8',
            'coletiva_9',
            'coletiva_10',
            'coletiva_11',
            'coletiva_12',
            'coletiva_13',
            'coletiva_14',
            'coletiva_15',
            'coletiva_16',
            'coletiva_17',
            'coletiva_18',
            'coletiva_19',
            'coletiva_20',
            'coletiva_21',
            'coletiva_22',
            'coletiva_23',
            'coletiva_24',
            'coletiva_25',
            'coletiva_26',
            'coletiva_27',
            'coletiva_28',
            'coletiva_29',
            'coletiva_30',
            'coletiva_31',
            'coletiva_32',
            'coletiva_33',
            'coletiva_34',
            'coletiva_35',
            'coletiva_36',
            'coletiva_37',
            'coletiva_38',
            'coletiva_39',
            'coletiva_40',
            'coletiva_41',
            'coletiva_42',
            'coletiva_43',
            'coletiva_44',
            'coletiva_45',
            'coletiva_46',
            'coletiva_47',
            'coletiva_48',
            'coletiva_49',
            'coletiva_50',
            'coletiva_51',
            'coletiva_52',
            'coletiva_53',
            'coletiva_54',
            'coletiva_55',
            'coletiva_56',
            'coletiva_57',
            'coletiva_58',
            'coletiva_59',
            'coletiva_60',
            'coletiva_61',
            'coletiva_62',
            'coletiva_63',
            'coletiva_64',
            'coletiva_65',
            'coletiva_66',
            'coletiva_observacoes_1',
            'coletiva_observacoes_2',
            'coletiva_observacoes_3',
            'coletiva_observacoes_4',
            'coletiva_observacoes_5',
            'coletiva_observacoes_6',
            'coletiva_observacoes_7',
            'coletiva_observacoes_8',
            'coletiva_observacoes_9',
            'coletiva_observacoes_10',
            'coletiva_observacoes_11',
            'coletiva_observacoes_12',
            'coletiva_observacoes_13',
            'coletiva_observacoes_14',
            'coletiva_observacoes_15',
            'coletiva_observacoes_16',
            'coletiva_observacoes_17',
            'coletiva_observacoes_18',
            'coletiva_observacoes_19',
            'coletiva_observacoes_20',
            'coletiva_observacoes_21',
            'coletiva_observacoes_22',
            'coletiva_observacoes_23',
            'coletiva_observacoes_24',
            'coletiva_observacoes_25',
            'coletiva_observacoes_26',
            'coletiva_observacoes_27',
            'coletiva_observacoes_28',
            'coletiva_observacoes_29',
            'coletiva_observacoes_30',
            'coletiva_observacoes_31',
            'coletiva_observacoes_32',
            'coletiva_observacoes_33',
            'coletiva_observacoes_34',
            'coletiva_observacoes_35',
            'coletiva_observacoes_36',
            'coletiva_observacoes_37',
            'coletiva_observacoes_38',
            'coletiva_observacoes_39',
            'coletiva_observacoes_40',
            'coletiva_observacoes_41',
            'coletiva_observacoes_42',
            'coletiva_observacoes_43',
            'coletiva_observacoes_44',
            'coletiva_observacoes_45',
            'coletiva_observacoes_46',
            'coletiva_observacoes_47',
            'coletiva_observacoes_48',
            'coletiva_observacoes_49',
            'coletiva_observacoes_50',
            'coletiva_observacoes_51',
            'coletiva_observacoes_52',
            'coletiva_observacoes_53',
            'coletiva_observacoes_54',
            'coletiva_observacoes_55',
            'coletiva_observacoes_56',
            'coletiva_observacoes_57',
            'coletiva_observacoes_58',
            'coletiva_observacoes_59',
            'coletiva_observacoes_60',
            'coletiva_observacoes_61',
            'coletiva_observacoes_62',
            'coletiva_observacoes_63',
            'coletiva_observacoes_64',
            'coletiva_observacoes_65',
            'coletiva_observacoes_66',
            'anexos_1',
            'anexos_2',
            'anexos_3',
            'anexos_4',
            'anexos_5',
            'anexos_6',
            'anexos_7',
            'anexos_8',
            'anexos_9',
            'anexos_10',
            'anexos_11',
            'anexos_12',
            'anexos_13',
            'anexos_14',
            'anexos_15',
            'anexos_16',
            'anexos_17',
            'anexos_18',
            'anexos_19',
            'anexos_20',
            'anexos_21',
            'anexos_22',
            'anexos_23',
            'anexos_24',
            'anexos_25',
            'anexos_26',
            'anexos_27',
            'anexos_28',
            'anexos_29',
            'anexos_30',
            'anexos_31',
            'anexos_32',
            'anexos_33',
            'anexos_34',
            'anexos_35',
            'anexos_36',
            'anexos_37',
            'anexos_38',
            'anexos_39',
            'anexos_40',
            'anexos_41',
            'anexos_42',
            'anexos_43',
            'anexos_44',
            'anexos_45',
            'anexos_46',
            'anexos_47',
            'anexos_48',
            'anexos_49',
            'anexos_50',
            'em_virtude_de_l1',
            'em_virtude_de_l2',
            'para',
            'a_fim_de_l1',
            'a_fim_de_l2',
            'pela_seguinte_via',
            'pela_seguinte_via_observacoes',
            'data_hora_inicio',
            'data_hora_fim',
            'situacao_administrativa',
            'estado_pagamento',
            'guia_transferencia_vencimentos',
            'entidade_suporta_custos',
            'atividade_pa_l1',
            'atividade_pa_l2',
            'atividade_pa_l3',
            'atividade_pa_l4',
            'atividade_pa_l5',
            'atividade_pa_l6',
            'atividade_pa_l7',
            'atividade_pa_l8',
            'atividade_pa_l9',
            'atividade_pa_l10',
        ]

    def __init__(self, *args, **kwargs):
        super(GuiasMarchaForm, self).__init__(*args, **kwargs)

        ano_atual = str(now().year)
        self.fields['ano'].initial = ano_atual  # Define o ano inicial como o ano atual

        # Obtém o último número do ano atual
        ultimo_numero = GuiasMarcha.objects.filter(ano=ano_atual).order_by('-numero').first()
        proximo_numero = (ultimo_numero.numero + 1) if ultimo_numero else 1

        self.fields['numero'].initial = proximo_numero  # Define o próximo número no formulário


class GuiasMarchaEditarForm(forms.ModelForm):
    publicacao_marcha = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    publicacao_regresso = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    individual_pedido = PessoaVinculadaChoiceField(queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), required=False, widget=forms.Select(attrs={'class': 'escolha_individual_pedido'}), label=False)
    para_pedido = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), required=False, widget=forms.Select(attrs={'class': 'escolha_para_pedido'}), label=False)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'font-size: 18px; background-color: rgba(255, 241, 133, 1); text-align: center;'}))
    data_hora_inicio = forms.DateTimeField(required=True, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'font-size: 18px; background-color: rgba(255, 241, 133, 1);'}))
    data_hora_fim = forms.DateTimeField(required=True, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'font-size: 18px; background-color: rgba(255, 241, 133, 1);'}))
    colocacao_transfererencia = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label=False)
    ignorar_alertas = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label='Ignorar Alertas')

    class Meta:
        model = GuiasMarcha
        fields = [
            'ignorar_alertas',
            'colocacao_transfererencia',
            'nr_gesdoc',
            'pameex',
            'destino_interno_1',
            'destino_interno_2',
            'destino_interno_3',
            'publicacao_marcha',
            'data_publicacao_marcha',
            'publicacao_regresso',
            'data_publicacao_regresso',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
            'tipo',
            'numero',
            'ano',
            'numero_aut',
            'unidade_superior',
            'unidade',
            'subunidade',
            'marcha_deste',
            'em',
            'individual',
            'individual_pedido',
            'para_pedido',
            'coletiva_1',
            'coletiva_2',
            'coletiva_3',
            'coletiva_4',
            'coletiva_5',
            'coletiva_6',
            'coletiva_7',
            'coletiva_8',
            'coletiva_9',
            'coletiva_10',
            'coletiva_11',
            'coletiva_12',
            'coletiva_13',
            'coletiva_14',
            'coletiva_15',
            'coletiva_16',
            'coletiva_17',
            'coletiva_18',
            'coletiva_19',
            'coletiva_20',
            'coletiva_21',
            'coletiva_22',
            'coletiva_23',
            'coletiva_24',
            'coletiva_25',
            'coletiva_26',
            'coletiva_27',
            'coletiva_28',
            'coletiva_29',
            'coletiva_30',
            'coletiva_31',
            'coletiva_32',
            'coletiva_33',
            'coletiva_34',
            'coletiva_35',
            'coletiva_36',
            'coletiva_37',
            'coletiva_38',
            'coletiva_39',
            'coletiva_40',
            'coletiva_41',
            'coletiva_42',
            'coletiva_43',
            'coletiva_44',
            'coletiva_45',
            'coletiva_46',
            'coletiva_47',
            'coletiva_48',
            'coletiva_49',
            'coletiva_50',
            'coletiva_51',
            'coletiva_52',
            'coletiva_53',
            'coletiva_54',
            'coletiva_55',
            'coletiva_56',
            'coletiva_57',
            'coletiva_58',
            'coletiva_59',
            'coletiva_60',
            'coletiva_61',
            'coletiva_62',
            'coletiva_63',
            'coletiva_64',
            'coletiva_65',
            'coletiva_66',
            'coletiva_observacoes_1',
            'coletiva_observacoes_2',
            'coletiva_observacoes_3',
            'coletiva_observacoes_4',
            'coletiva_observacoes_5',
            'coletiva_observacoes_6',
            'coletiva_observacoes_7',
            'coletiva_observacoes_8',
            'coletiva_observacoes_9',
            'coletiva_observacoes_10',
            'coletiva_observacoes_11',
            'coletiva_observacoes_12',
            'coletiva_observacoes_13',
            'coletiva_observacoes_14',
            'coletiva_observacoes_15',
            'coletiva_observacoes_16',
            'coletiva_observacoes_17',
            'coletiva_observacoes_18',
            'coletiva_observacoes_19',
            'coletiva_observacoes_20',
            'coletiva_observacoes_21',
            'coletiva_observacoes_22',
            'coletiva_observacoes_23',
            'coletiva_observacoes_24',
            'coletiva_observacoes_25',
            'coletiva_observacoes_26',
            'coletiva_observacoes_27',
            'coletiva_observacoes_28',
            'coletiva_observacoes_29',
            'coletiva_observacoes_30',
            'coletiva_observacoes_31',
            'coletiva_observacoes_32',
            'coletiva_observacoes_33',
            'coletiva_observacoes_34',
            'coletiva_observacoes_35',
            'coletiva_observacoes_36',
            'coletiva_observacoes_37',
            'coletiva_observacoes_38',
            'coletiva_observacoes_39',
            'coletiva_observacoes_40',
            'coletiva_observacoes_41',
            'coletiva_observacoes_42',
            'coletiva_observacoes_43',
            'coletiva_observacoes_44',
            'coletiva_observacoes_45',
            'coletiva_observacoes_46',
            'coletiva_observacoes_47',
            'coletiva_observacoes_48',
            'coletiva_observacoes_49',
            'coletiva_observacoes_50',
            'coletiva_observacoes_51',
            'coletiva_observacoes_52',
            'coletiva_observacoes_53',
            'coletiva_observacoes_54',
            'coletiva_observacoes_55',
            'coletiva_observacoes_56',
            'coletiva_observacoes_57',
            'coletiva_observacoes_58',
            'coletiva_observacoes_59',
            'coletiva_observacoes_60',
            'coletiva_observacoes_61',
            'coletiva_observacoes_62',
            'coletiva_observacoes_63',
            'coletiva_observacoes_64',
            'coletiva_observacoes_65',
            'coletiva_observacoes_66',
            'anexos_1',
            'anexos_2',
            'anexos_3',
            'anexos_4',
            'anexos_5',
            'anexos_6',
            'anexos_7',
            'anexos_8',
            'anexos_9',
            'anexos_10',
            'anexos_11',
            'anexos_12',
            'anexos_13',
            'anexos_14',
            'anexos_15',
            'anexos_16',
            'anexos_17',
            'anexos_18',
            'anexos_19',
            'anexos_20',
            'anexos_21',
            'anexos_22',
            'anexos_23',
            'anexos_24',
            'anexos_25',
            'anexos_26',
            'anexos_27',
            'anexos_28',
            'anexos_29',
            'anexos_30',
            'anexos_31',
            'anexos_32',
            'anexos_33',
            'anexos_34',
            'anexos_35',
            'anexos_36',
            'anexos_37',
            'anexos_38',
            'anexos_39',
            'anexos_40',
            'anexos_41',
            'anexos_42',
            'anexos_43',
            'anexos_44',
            'anexos_45',
            'anexos_46',
            'anexos_47',
            'anexos_48',
            'anexos_49',
            'anexos_50',
            'em_virtude_de_l1',
            'em_virtude_de_l2',
            'para',
            'a_fim_de_l1',
            'a_fim_de_l2',
            'pela_seguinte_via',
            'pela_seguinte_via_observacoes',
            'data_hora_inicio',
            'data_hora_fim',
            'situacao_administrativa',
            'estado_pagamento',
            'guia_transferencia_vencimentos',
            'entidade_suporta_custos',
            'atividade_pa_l1',
            'atividade_pa_l2',
            'atividade_pa_l3',
            'atividade_pa_l4',
            'atividade_pa_l5',
            'atividade_pa_l6',
            'atividade_pa_l7',
            'atividade_pa_l8',
            'atividade_pa_l9',
            'atividade_pa_l10',
        ]


class GuiasMarchaImprimirForm(forms.ModelForm):
    individual_pedido = PessoaVinculadaChoiceField(queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'form-control'}), label=False)
    para_pedido = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label=False)
    numero = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: right;', 'size': '10'}), label=False)
    ano = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: left;', 'size': '10'}), label=False)

    unidade_superior = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: left;'}), label=False)
    unidade = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    subunidade = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    numero_aut = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)

    em_virtude_de_l1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    em_virtude_de_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    marcha_deste = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    em = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    a_fim_de_l1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    a_fim_de_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    situacao_administrativa = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    coletiva_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_18 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_19 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_20 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_21 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_22 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_23 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_24 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_25 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_26 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_27 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_28 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_29 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_30 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_31 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_32 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_33 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_34 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_35 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_36 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_37 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_38 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_39 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_40 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_41 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_42 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_43 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_44 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_45 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_46 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_47 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_48 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_49 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_50 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_18 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_19 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_20 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_21 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_22 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_23 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_24 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_25 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_26 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_27 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_28 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_29 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_30 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_31 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_32 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_33 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_34 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_35 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_36 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_37 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_38 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_39 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_40 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_41 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_42 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_43 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_44 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_45 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_46 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_47 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_48 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_49 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    coletiva_observacoes_50 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_18 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_19 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_20 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_21 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_22 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_23 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_24 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_25 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_26 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_27 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_28 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_29 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_30 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_31 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_32 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_33 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_34 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_35 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_36 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_37 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_38 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_39 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_40 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_41 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_42 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_43 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_44 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_45 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_46 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_47 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_48 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_49 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    anexos_50 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    pela_seguinte_via = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    pela_seguinte_via_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    estado_pagamento = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    guia_transferencia_vencimentos = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    entidade_suporta_custos = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    atividade_pa_l10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    para = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    individual = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    delegacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    funcao_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    nome_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    posto_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = GuiasMarcha
        fields = [
            'nr_gesdoc',
            'pameex',
            'destino_interno_1',
            'destino_interno_2',
            'destino_interno_3',
            'publicacao_marcha',
            'data_publicacao_marcha',
            'publicacao_regresso',
            'data_publicacao_regresso',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
            'tipo',
            'numero',
            'ano',
            'numero_aut',
            'unidade_superior',
            'unidade',
            'subunidade',
            'marcha_deste',
            'em',
            'individual',
            'individual_pedido',
            'para_pedido',
            'coletiva_1',
            'coletiva_2',
            'coletiva_3',
            'coletiva_4',
            'coletiva_5',
            'coletiva_6',
            'coletiva_7',
            'coletiva_8',
            'coletiva_9',
            'coletiva_10',
            'coletiva_11',
            'coletiva_12',
            'coletiva_13',
            'coletiva_14',
            'coletiva_15',
            'coletiva_16',
            'coletiva_17',
            'coletiva_18',
            'coletiva_19',
            'coletiva_20',
            'coletiva_21',
            'coletiva_22',
            'coletiva_23',
            'coletiva_24',
            'coletiva_25',
            'coletiva_26',
            'coletiva_27',
            'coletiva_28',
            'coletiva_29',
            'coletiva_30',
            'coletiva_31',
            'coletiva_32',
            'coletiva_33',
            'coletiva_34',
            'coletiva_35',
            'coletiva_36',
            'coletiva_37',
            'coletiva_38',
            'coletiva_39',
            'coletiva_40',
            'coletiva_41',
            'coletiva_42',
            'coletiva_43',
            'coletiva_44',
            'coletiva_45',
            'coletiva_46',
            'coletiva_47',
            'coletiva_48',
            'coletiva_49',
            'coletiva_50',
            'coletiva_51',
            'coletiva_52',
            'coletiva_53',
            'coletiva_54',
            'coletiva_55',
            'coletiva_56',
            'coletiva_57',
            'coletiva_58',
            'coletiva_59',
            'coletiva_60',
            'coletiva_61',
            'coletiva_62',
            'coletiva_63',
            'coletiva_64',
            'coletiva_65',
            'coletiva_66',
            'coletiva_observacoes_1',
            'coletiva_observacoes_2',
            'coletiva_observacoes_3',
            'coletiva_observacoes_4',
            'coletiva_observacoes_5',
            'coletiva_observacoes_6',
            'coletiva_observacoes_7',
            'coletiva_observacoes_8',
            'coletiva_observacoes_9',
            'coletiva_observacoes_10',
            'coletiva_observacoes_11',
            'coletiva_observacoes_12',
            'coletiva_observacoes_13',
            'coletiva_observacoes_14',
            'coletiva_observacoes_15',
            'coletiva_observacoes_16',
            'coletiva_observacoes_17',
            'coletiva_observacoes_18',
            'coletiva_observacoes_19',
            'coletiva_observacoes_20',
            'coletiva_observacoes_21',
            'coletiva_observacoes_22',
            'coletiva_observacoes_23',
            'coletiva_observacoes_24',
            'coletiva_observacoes_25',
            'coletiva_observacoes_26',
            'coletiva_observacoes_27',
            'coletiva_observacoes_28',
            'coletiva_observacoes_29',
            'coletiva_observacoes_30',
            'coletiva_observacoes_31',
            'coletiva_observacoes_32',
            'coletiva_observacoes_33',
            'coletiva_observacoes_34',
            'coletiva_observacoes_35',
            'coletiva_observacoes_36',
            'coletiva_observacoes_37',
            'coletiva_observacoes_38',
            'coletiva_observacoes_39',
            'coletiva_observacoes_40',
            'coletiva_observacoes_41',
            'coletiva_observacoes_42',
            'coletiva_observacoes_43',
            'coletiva_observacoes_44',
            'coletiva_observacoes_45',
            'coletiva_observacoes_46',
            'coletiva_observacoes_47',
            'coletiva_observacoes_48',
            'coletiva_observacoes_49',
            'coletiva_observacoes_50',
            'coletiva_observacoes_51',
            'coletiva_observacoes_52',
            'coletiva_observacoes_53',
            'coletiva_observacoes_54',
            'coletiva_observacoes_55',
            'coletiva_observacoes_56',
            'coletiva_observacoes_57',
            'coletiva_observacoes_58',
            'coletiva_observacoes_59',
            'coletiva_observacoes_60',
            'coletiva_observacoes_61',
            'coletiva_observacoes_62',
            'coletiva_observacoes_63',
            'coletiva_observacoes_64',
            'coletiva_observacoes_65',
            'coletiva_observacoes_66',
            'anexos_1',
            'anexos_2',
            'anexos_3',
            'anexos_4',
            'anexos_5',
            'anexos_6',
            'anexos_7',
            'anexos_8',
            'anexos_9',
            'anexos_10',
            'anexos_11',
            'anexos_12',
            'anexos_13',
            'anexos_14',
            'anexos_15',
            'anexos_16',
            'anexos_17',
            'anexos_18',
            'anexos_19',
            'anexos_20',
            'anexos_21',
            'anexos_22',
            'anexos_23',
            'anexos_24',
            'anexos_25',
            'anexos_26',
            'anexos_27',
            'anexos_28',
            'anexos_29',
            'anexos_30',
            'anexos_31',
            'anexos_32',
            'anexos_33',
            'anexos_34',
            'anexos_35',
            'anexos_36',
            'anexos_37',
            'anexos_38',
            'anexos_39',
            'anexos_40',
            'anexos_41',
            'anexos_42',
            'anexos_43',
            'anexos_44',
            'anexos_45',
            'anexos_46',
            'anexos_47',
            'anexos_48',
            'anexos_49',
            'anexos_50',
            'em_virtude_de_l1',
            'em_virtude_de_l2',
            'para',
            'a_fim_de_l1',
            'a_fim_de_l2',
            'pela_seguinte_via',
            'pela_seguinte_via_observacoes',
            'data_hora_inicio',
            'data_hora_fim',
            'situacao_administrativa',
            'estado_pagamento',
            'guia_transferencia_vencimentos',
            'entidade_suporta_custos',
            'atividade_pa_l1',
            'atividade_pa_l2',
            'atividade_pa_l3',
            'atividade_pa_l4',
            'atividade_pa_l5',
            'atividade_pa_l6',
            'atividade_pa_l7',
            'atividade_pa_l8',
            'atividade_pa_l9',
            'atividade_pa_l10',
        ]


class GuiasMarchaPedidoVAPForm(forms.ModelForm):
    despacho = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    transporta_1 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_1_individual'}), label=False)
    transporta_2 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_2_individual'}), label=False)
    transporta_3 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_3_individual'}), label=False)
    transporta_4 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_4_individual'}), label=False)
    transporta_5 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_5_individual'}), label=False)
    transporta_6 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_6_individual'}), label=False)
    guia_marcha_transporta_1 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_1_individual'}), label=False)
    guia_marcha_transporta_2 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_2_individual'}), label=False)
    guia_marcha_transporta_3 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_3_individual'}), label=False)
    guia_marcha_transporta_4 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_4_individual'}), label=False)
    guia_marcha_transporta_5 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_5_individual'}), label=False)
    guia_marcha_transporta_6 = forms.ChoiceField(required=False, choices=GUIAS_MARCHA, widget=forms.Select(attrs={'class': 'guia_marcha_transporta_6_individual'}), label=False)
    opcao_1 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    opcao_2 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    opcao_3 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    opcao_4 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    opcao_5 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    opcao_6 = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox groupCheckbox'}), label=False)
    ida_volta = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox isolatedCheckbox'}), label=False)
    estado = forms.ChoiceField(required=False, choices=ESTADO_ATUAL_VAP, widget=forms.Select(attrs={'class': 'form-control'}), label="Estado")
    conta_corrente = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Conta Corrente")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = GuiasMarchaPedidoVAP
        fields = [
            'distancia_manual',
            'nr_gesdoc',
            'ida_volta',
            'data_regresso_gm',
            'guia_marcha',
            'despacho',
            'matricula',
            'transporta_1',
            'transporta_2',
            'transporta_3',
            'transporta_4',
            'transporta_5',
            'transporta_6',
            'guia_marcha_transporta_1',
            'guia_marcha_transporta_2',
            'guia_marcha_transporta_3',
            'guia_marcha_transporta_4',
            'guia_marcha_transporta_5',
            'guia_marcha_transporta_6',
            'opcao_1',
            'opcao_2',
            'opcao_3',
            'opcao_4',
            'opcao_5',
            'opcao_6',
            'data',
            'estado',
            'data_estado',
            'conta_corrente',
            'observacoes',
        ]

    def clean_guia_marcha(self):
        guia_marcha = self.cleaned_data['guia_marcha']
        if GuiasMarchaPedidoVAP.objects.filter(guia_marcha=guia_marcha).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe um pedido de utilização de VP associada a esta GM!")
        return guia_marcha


class GuiasMarchaPedidoVAPEstadoForm(forms.ModelForm):
    estado = forms.ChoiceField(required=False, choices=ESTADO_ATUAL_VAP, widget=forms.Select(attrs={'class': 'form-control'}), label="Estado")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    transporta_1 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_1_individual'}), label=False)
    transporta_2 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_2_individual'}), label=False)
    transporta_3 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_3_individual'}), label=False)
    transporta_4 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_4_individual'}), label=False)
    transporta_5 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_5_individual'}), label=False)
    transporta_6 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_6_individual'}), label=False)

    class Meta:
        model = GuiasMarchaPedidoVAP
        fields = [
            'distancia_manual',
            'nr_gesdoc',
            'ida_volta',
            'data_regresso_gm',
            'guia_marcha',
            'despacho',
            'matricula',
            'transporta_1',
            'transporta_2',
            'transporta_3',
            'transporta_4',
            'transporta_5',
            'transporta_6',
            'guia_marcha_transporta_1',
            'guia_marcha_transporta_2',
            'guia_marcha_transporta_3',
            'guia_marcha_transporta_4',
            'guia_marcha_transporta_5',
            'guia_marcha_transporta_6',
            'opcao_1',
            'opcao_2',
            'opcao_3',
            'opcao_4',
            'opcao_5',
            'opcao_6',
            'data',
            'estado',
            'data_estado',
            'conta_corrente',
            'observacoes',
        ]


class GuiasMarchaPedidoVAPContaCorrenteForm(forms.ModelForm):
    conta_corrente = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label="Conta Corrente")
    data_regresso_gm = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control2'}), label="Data de Regresso")
    distancia_manual = forms.IntegerField(required=False, widget=forms.TextInput(attrs={'style': 'font-size:12px; width:100%;'}), label="Distância (manual)")
    transporta_1 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_1_individual'}), label=False)
    transporta_2 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_2_individual'}), label=False)
    transporta_3 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_3_individual'}), label=False)
    transporta_4 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_4_individual'}), label=False)
    transporta_5 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_5_individual'}), label=False)
    transporta_6 = PessoaVinculadaChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_militar_transporta_6_individual'}), label=False)

    class Meta:
        model = GuiasMarchaPedidoVAP
        fields = [
            'distancia_manual',
            'nr_gesdoc',
            'ida_volta',
            'data_regresso_gm',
            'guia_marcha',
            'despacho',
            'matricula',
            'transporta_1',
            'transporta_2',
            'transporta_3',
            'transporta_4',
            'transporta_5',
            'transporta_6',
            'guia_marcha_transporta_1',
            'guia_marcha_transporta_2',
            'guia_marcha_transporta_3',
            'guia_marcha_transporta_4',
            'guia_marcha_transporta_5',
            'guia_marcha_transporta_6',
            'opcao_1',
            'opcao_2',
            'opcao_3',
            'opcao_4',
            'opcao_5',
            'opcao_6',
            'data',
            'estado',
            'data_estado',
            'conta_corrente',
            'observacoes',
        ]


class GuiasMarchaRequisicaoTransporteForm(forms.ModelForm):
    exemplar_nr = forms.CharField(required=True, initial="1", widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    requisicao_nr_1 = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    requisicao_nr_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False, max_length=1)
    requisicao_nr_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;;'}), label=False, max_length=1)
    requisita_se_a = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'text-align: center;'}), label=False)
    via_ferea_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    utente_1 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_militar_utente_1_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    utente_2 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_militar_utente_2_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    utente_3 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_militar_utente_3_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    motivo = forms.ChoiceField(required=False, choices=MOTIVO, widget=forms.Select(attrs={'class': 'escolha_militar_motivo_requisicao_transporte', 'style': 'text-align: left; padding-left: 5px;'}), label=False)
    pessoal = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox pessoal', 'checked': 'checked'}), label=False)
    familiar = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox pessoal'}), label=False)
    quadro = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox quadro', 'checked': 'checked'}), label=False)
    obrigatorio = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox quadro'}), label=False)
    despacho_que_autoriza = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: left; padding-left: 5px;'}), label=False)
    delegacao = forms.ChoiceField(choices=DELEGACAO, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_militar_delegacao_requisicao_transporte'}), label=False)
    funcao_quem_assina = forms.ChoiceField(choices=FUNCAO_DE_QUEM_ASSINA_2, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_funcao_requisicao_transporte'}), label=False)
    nome_quem_assina = forms.ChoiceField(required=False, choices=ENTIDADE_QUE_ASSINA, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_nome_requisicao_transporte'}), label=False)
    posto_quem_assina = forms.ChoiceField(required=False, choices=POSTO_DE_QUEM_ASSINA, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_posto_requisicao_transporte'}), label=False)

    class Meta:
        model = GuiasMarchaRequisicaoTransporte
        fields = [
            'exemplar_nr',
            'requisicao_nr_1',
            'requisicao_nr_2',
            'requisicao_nr_3',
            'requisita_se_a',
            'via_ferea_c1',
            'via_ferea_c2',
            'via_ferea_c3',
            'via_ferea_c4',
            'via_ferea_c5',
            'via_ferea_c6',
            'via_ferea_c7',
            'via_ferea_c8',
            'via_ferea_c9',
            'via_rodoviaria_c1',
            'via_rodoviaria_c2',
            'via_rodoviaria_c3',
            'via_rodoviaria_c4',
            'via_rodoviaria_c5',
            'via_rodoviaria_c6',
            'via_rodoviaria_c7',
            'via_rodoviaria_c8',
            'via_rodoviaria_c9',
            'via_rodoviaria_c10',
            'via_rodoviaria_c11',
            'via_rodoviaria_c12',
            'via_rodoviaria_c13',
            'via_rodoviaria_c14',
            'via_rodoviaria_c15',
            'via_rodoviaria_c16',
            'via_rodoviaria_c17',
            'via_fluvial_maritima_c1',
            'via_fluvial_maritima_c2',
            'via_fluvial_maritima_c3',
            'via_fluvial_maritima_c4',
            'via_fluvial_maritima_c5',
            'via_fluvial_maritima_c6',
            'via_fluvial_maritima_c7',
            'via_fluvial_maritima_c8',
            'via_fluvial_maritima_c9',
            'utente_1',
            'utente_2',
            'utente_3',
            'motivo',
            'pessoal',
            'familiar',
            'quadro',
            'obrigatorio',
            'despacho_que_autoriza',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
        ]


class GuiasMarchaRequisicaoTransporteEditarForm(forms.ModelForm):
    exemplar_nr = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    requisicao_nr_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False, max_length=1)
    requisicao_nr_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False, max_length=1)
    requisicao_nr_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;;'}), label=False, max_length=1)
    requisita_se_a = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'text-align: center;'}), label=False)
    via_ferea_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_ferea_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_rodoviaria_c17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    via_fluvial_maritima_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: center;'}), label=False)
    utente_1 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_editar_militar_utente_1_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    utente_2 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_editar_militar_utente_2_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    utente_3 = forms.ChoiceField(required=False, choices=INDIVIDUAL, widget=forms.Select(attrs={'class': 'escolha_editar_militar_utente_3_requisicao_transporte', 'style': 'text-align: left'}), label=False)
    motivo = forms.ChoiceField(required=False, choices=MOTIVO, widget=forms.Select(attrs={'class': 'escolha_editar_militar_motivo_requisicao_transporte', 'style': 'text-align: left; padding-left: 5px;'}), label=False)
    pessoal = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox pessoal'}), label=False)
    familiar = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox pessoal'}), label=False)
    quadro = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox quadro'}), label=False)
    obrigatorio = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox quadro'}), label=False)
    despacho_que_autoriza = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'size': '7', 'style': 'text-align: left; padding-left: 5px;'}), label=False)
    delegacao = forms.ChoiceField(choices=DELEGACAO, required=False, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_editar_militar_delegacao_requisicao_transporte'}), label=False)
    funcao_quem_assina = forms.ChoiceField(choices=FUNCAO_DE_QUEM_ASSINA_2, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_editar_funcao_requisicao_transporte'}), label=False)
    nome_quem_assina = forms.ChoiceField(required=False, choices=ENTIDADE_QUE_ASSINA, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_editar_nome_requisicao_transporte'}), label=False)
    posto_quem_assina = forms.ChoiceField(required=False, choices=POSTO_DE_QUEM_ASSINA, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_editar_posto_requisicao_transporte'}), label=False)

    class Meta:
        model = GuiasMarchaRequisicaoTransporte
        fields = [
            'exemplar_nr',
            'requisicao_nr_1',
            'requisicao_nr_2',
            'requisicao_nr_3',
            'requisita_se_a',
            'via_ferea_c1',
            'via_ferea_c2',
            'via_ferea_c3',
            'via_ferea_c4',
            'via_ferea_c5',
            'via_ferea_c6',
            'via_ferea_c7',
            'via_ferea_c8',
            'via_ferea_c9',
            'via_rodoviaria_c1',
            'via_rodoviaria_c2',
            'via_rodoviaria_c3',
            'via_rodoviaria_c4',
            'via_rodoviaria_c5',
            'via_rodoviaria_c6',
            'via_rodoviaria_c7',
            'via_rodoviaria_c8',
            'via_rodoviaria_c9',
            'via_rodoviaria_c10',
            'via_rodoviaria_c11',
            'via_rodoviaria_c12',
            'via_rodoviaria_c13',
            'via_rodoviaria_c14',
            'via_rodoviaria_c15',
            'via_rodoviaria_c16',
            'via_rodoviaria_c17',
            'via_fluvial_maritima_c1',
            'via_fluvial_maritima_c2',
            'via_fluvial_maritima_c3',
            'via_fluvial_maritima_c4',
            'via_fluvial_maritima_c5',
            'via_fluvial_maritima_c6',
            'via_fluvial_maritima_c7',
            'via_fluvial_maritima_c8',
            'via_fluvial_maritima_c9',
            'utente_1',
            'utente_2',
            'utente_3',
            'motivo',
            'pessoal',
            'familiar',
            'quadro',
            'obrigatorio',
            'despacho_que_autoriza',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
        ]


class GuiasMarchaRequisicaoTransporteImprimirForm(forms.ModelForm):
    exemplar_nr = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    requisicao_nr_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    requisicao_nr_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    requisicao_nr_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    requisita_se_a = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_ferea_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c11 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c12 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c13 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c14 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c15 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c16 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_rodoviaria_c17 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    via_fluvial_maritima_c9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    utente_1 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    utente_2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    utente_3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    motivo = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    pessoal = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    familiar = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    quadro = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    obrigatorio = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    despacho_que_autoriza = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    data = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    delegacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px; text-align: center;'}), label=False)
    funcao_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    nome_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)
    posto_quem_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'border: 1px solid transparent; background-color: rgba(255, 241, 133, 1); color: rgba(68, 68, 68, 1); color: rgba(68, 68, 68, 1); border-radius: 4px;'}), label=False)

    class Meta:
        model = GuiasMarchaRequisicaoTransporte
        fields = [
            'exemplar_nr',
            'requisicao_nr_1',
            'requisicao_nr_2',
            'requisicao_nr_3',
            'requisita_se_a',
            'via_ferea_c1',
            'via_ferea_c2',
            'via_ferea_c3',
            'via_ferea_c4',
            'via_ferea_c5',
            'via_ferea_c6',
            'via_ferea_c7',
            'via_ferea_c8',
            'via_ferea_c9',
            'via_rodoviaria_c1',
            'via_rodoviaria_c2',
            'via_rodoviaria_c3',
            'via_rodoviaria_c4',
            'via_rodoviaria_c5',
            'via_rodoviaria_c6',
            'via_rodoviaria_c7',
            'via_rodoviaria_c8',
            'via_rodoviaria_c9',
            'via_rodoviaria_c10',
            'via_rodoviaria_c11',
            'via_rodoviaria_c12',
            'via_rodoviaria_c13',
            'via_rodoviaria_c14',
            'via_rodoviaria_c15',
            'via_rodoviaria_c16',
            'via_rodoviaria_c17',
            'via_fluvial_maritima_c1',
            'via_fluvial_maritima_c2',
            'via_fluvial_maritima_c3',
            'via_fluvial_maritima_c4',
            'via_fluvial_maritima_c5',
            'via_fluvial_maritima_c6',
            'via_fluvial_maritima_c7',
            'via_fluvial_maritima_c8',
            'via_fluvial_maritima_c9',
            'utente_1',
            'utente_2',
            'utente_3',
            'motivo',
            'pessoal',
            'familiar',
            'quadro',
            'obrigatorio',
            'despacho_que_autoriza',
            'data',
            'delegacao',
            'funcao_quem_assina',
            'nome_quem_assina',
            'posto_quem_assina',
        ]


class NomeEntidadeGuiasMarchaForm(forms.ModelForm):
    nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = NomeEntidadeGuiasMarcha
        fields = [
            'nome',
        ]


class DestinoGuiasMarchaDistanciasForm(forms.ModelForm):
    destino = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Nome')

    class Meta:
        model = DestinoGuiasMarchaDistancias
        fields = [
            'destino',
            'distancia',
        ]


class DestinoGuiasMarchaForm(forms.ModelForm):
    nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Nome')

    class Meta:
        model = DestinoGuiasMarcha
        fields = [
            'nome',
            'morada',
            'codigo_postal',
            'localidade',
            'distancia_vap',
        ]


# SECÇAO FORMAÇÃO

class FormandosUEOOrigemForm(forms.ModelForm):
    PREPOSICAO = (
        ('do', 'do'),
        ('da', 'da')
    )
    nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    abreviatura = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    preposicao_contraida = forms.ChoiceField(required=False, choices=PREPOSICAO, initial="do", widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = FormandosUEOOrigem
        fields = [
            'nome',
            'abreviatura',
            'preposicao_contraida',
        ]


class FormandosEntidadeAssinaCertificadosForm(forms.ModelForm):
    entidade_que_assina = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    cmdt_nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    cmdt_posto = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    scmdt_nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    scmdt_posto = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    outro_nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    outro_posto = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    assina_cmdt = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox entidade'}), label="")
    assina_2cmdt = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox entidade'}), label="")
    assina_outro = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox entidade'}), label="")

    class Meta:
        model = EntidadeAssinaCertificados
        fields = [
            'entidade_que_assina',
            'cmdt_nome',
            'cmdt_posto',
            'scmdt_nome',
            'scmdt_posto',
            'outro_nome',
            'outro_posto',
            'assina_cmdt',
            'assina_2cmdt',
            'assina_outro',
        ]


# SOIS


class PessoaVinculadaFuncoesForm(forms.ModelForm):
    funcao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Função - Abreviada")
    funcao_extenso = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Função - Extenso")
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data início")
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data fim")
    chefe_hierarquico = forms.ModelChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Chefe hierárquico")

    class Meta:
        model = PessoaVinculadaFuncoes
        fields = [
            'user',
            'funcao',
            'funcao_extenso',
            'chefe_hierarquico',
            'data_inicio',
            'data_fim',
        ]


class PessoaVinculadaCredenciacoesForm(forms.ModelForm):
    aguardar_despacho = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="Aguarda despacho")
    data_inicio_processo = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data início do processo")
    data_inicio_funcao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data de início da função")
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data início")
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data fim")
    data_despacho = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data do despacho")
    alteracoes_obs = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Alterações/Obs.")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = PessoaVinculadaCredenciacoes
        fields = [
            'user',
            'funcao',
            'data_inicio_funcao',
            'aguardar_despacho',
            'data_inicio_processo',
            'grau',
            'data_inicio',
            'data_fim',
            'nr_certificado',
            'data_despacho',
            'despacho',
            'alteracoes_obs',
            'observacoes',
            'abaixamento',
        ]


class SOISDadosCredenciacaoForm(forms.ModelForm):
    nome_cmdt = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'dados_nome', 'style': 'font-size: 11px; font-weight: bold;'}), label="Nome")
    posto_cmdt = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'dados_posto', 'style': 'font-size: 11px; font-weight: bold;'}), label="Posto")
    nome_of_seg = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'dados_nome', 'style': 'font-size: 11px; font-weight: bold;'}), label="Nome")
    posto_of_seg = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'dados_posto', 'style': 'font-size: 11px; font-weight: bold;'}), label="Posto")

    class Meta:
        model = SOISDadosCredenciacao
        fields = [
            'nome_cmdt',
            'posto_cmdt',
            'nome_of_seg',
            'posto_of_seg',
        ]


class SOISRegistoCorrespondenciaForm(forms.ModelForm):
    TIPO_CORRESPONDENCIA = (
        ("Entrada", "Entrada"),
        ("Saída", "Saída"),
    )

    CLASSIFICACAO_SEGURANCA = (
        ("", ""),
        ("Não Classificado", "Não Classificado"),
        ("Reservado", "Reservado"),
        ("Confidencial", "Confidencial"),
        ("Secreto", "Secreto"),
        ("Muito Secreto", "Muito Secreto"),
    )

    tipo = forms.ChoiceField(
        required=True,
        choices=TIPO_CORRESPONDENCIA,
        widget=forms.Select(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Tipo",
    )
    numero = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="N.º",
    )
    numero_gesdoc = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="N.º GesDoc",
    )
    data = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "autocomplete": "off",
                "class": "form-control js-corr-datepicker",
                "placeholder": "dd/mm/aaaa",
            },
        ),
        label="Data",
    )
    assunto = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Assunto",
    )
    remetente = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Remetente",
    )
    classificacao_seguranca = forms.ChoiceField(
        required=False,
        choices=CLASSIFICACAO_SEGURANCA,
        widget=forms.Select(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Classificação de Segurança",
    )
    numero_correspondencia = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="N.º Correspondência",
    )
    data_correspondencia = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "autocomplete": "off",
                "class": "form-control js-corr-datepicker",
                "placeholder": "dd/mm/aaaa",
            },
        ),
        label="Data da Correspondência",
    )
    processo = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Processo",
    )
    destino = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Destino",
    )
    recepcao = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "class": "form-control"}),
        label="Receção",
    )
    observacoes = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={"autocomplete": "off", "class": "form-control", "rows": 3}
        ),
        label="Observações",
    )

    class Meta:
        model = SOISRegistoCorrespondencia
        fields = [
            "tipo",
            "numero",
            "numero_gesdoc",
            "data",
            "assunto",
            "remetente",
            "classificacao_seguranca",
            "numero_correspondencia",
            "data_correspondencia",
            "processo",
            "destino",
            "recepcao",
            "observacoes",
        ]


class SOISEstadoAlertaForm(forms.ModelForm):
    ESTADO_ALERTA = (
        ("A", "Alfa"),
        ("B", "Bravo"),
        ("C", "Charlie"),
        ("D", "Delta"),
    )

    estado_alerta = forms.ChoiceField(required=True, choices=ESTADO_ALERTA, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Estado de Alerta")
    medidas = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Com as medidas:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')

    class Meta:
        model = SOISEstadoAlerta
        fields = [
            'estado_alerta',
            'data_hora_inicio',
            'medidas',
            'observacoes',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
        }


class SOISEstadoPameexForm(forms.ModelForm):
    ESTADO_PAMEEX = (
        ("Desativado", "Desativado"),
        ("Verde", "Verde"),
        ("Azul", "Azul"),
        ("Amarelo", "Amarelo"),
        ("Laranja", "Laranja"),
        ("Vermelho", "Vermelho"),
    )

    grau_prontidao = forms.ChoiceField(required=True, choices=ESTADO_PAMEEX, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Estado de Alerta/Grau de prontidão")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')

    class Meta:
        model = SOISEstadoPameex
        fields = [
            'grau_prontidao',
            'data_hora_inicio',
            'observacoes',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
        }


class SOISRequerimentosForm(forms.ModelForm):
    FINALIDADE = (
        ("", ""),
        ("Utilização das infraestruturas desportivas", "Utilização das infraestruturas desportivas"),
        ("Outra", "Outra"),
    )

    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data do requerimento/autorização")
    finalidade = forms.ChoiceField(required=True, choices=FINALIDADE, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Finalidade")
    finalidade_outra = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Caso a finalidade seja "Outra"')
    nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Nome do requerente")
    nr_cc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º do CC")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = SOISRequerimentos
        fields = [
            'numero',
            'ano',
            'data',
            'finalidade',
            'finalidade_outra',
            'nome',
            'nr_cc',
            'data_hora_inicio',
            'data_hora_fim',
            'observacoes',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
        }


class SOISPedidoParqueamentoForm(forms.ModelForm):
    numero = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Nr.º Cartão")
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    frequencia_curso_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Frequência Curso - Início")
    frequencia_curso_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Frequência Curso - Fim")
    diligencia_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Diligência - Início")
    diligencia_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Diligência - Fim")
    infracao_1_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    infracao_2_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    infracao_3_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    infracao_4_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    infracao_5_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    bloqueado_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data Início")
    bloqueado_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data Fim")
    viatura_1_marca = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Marca")
    viatura_1_matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Matrícula")
    viatura_2_marca = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Marca")
    viatura_2_matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Matrícula")
    viatura_3_marca = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Marca")
    viatura_3_matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Matrícula")
    viatura_4_marca = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Marca")
    viatura_4_matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Matrícula")
    viatura_5_marca = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Marca")
    viatura_5_matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Matrícula")
    outra_situacao_descricao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Descrição")
    infracao_1_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    infracao_2_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    infracao_3_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    infracao_4_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    infracao_5_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    bloqueado_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")

    frequencia_curso = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    colocacao_unidade = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    diligencia = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    outra_situacao = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    bloqueado = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'option-input checkbox'}), label="")

    imp_viatura_1_matricula = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="")
    imp_viatura_2_matricula = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="")
    imp_viatura_3_matricula = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="")
    imp_viatura_4_matricula = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="")
    imp_viatura_5_matricula = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="")

    class Meta:
        model = SOISPedidoParqueamento
        fields = [
            'user_interno',
            'user_externo',
            'numero',
            'data',
            'viatura_1_marca',
            'viatura_1_matricula',
            'viatura_2_marca',
            'viatura_2_matricula',
            'viatura_3_marca',
            'viatura_3_matricula',
            'viatura_4_marca',
            'viatura_4_matricula',
            'viatura_5_marca',
            'viatura_5_matricula',
            'imp_viatura_1_matricula',
            'imp_viatura_2_matricula',
            'imp_viatura_3_matricula',
            'imp_viatura_4_matricula',
            'imp_viatura_5_matricula',
            'frequencia_curso',
            'frequencia_curso_data_inicio',
            'frequencia_curso_data_fim',
            'colocacao_unidade',
            'diligencia',
            'diligencia_data_inicio',
            'diligencia_data_fim',
            'outra_situacao',
            'outra_situacao_descricao',
            'dua_livrete',
            'infracao_1_data',
            'infracao_1_observacoes',
            'infracao_2_data',
            'infracao_2_observacoes',
            'infracao_3_data',
            'infracao_3_observacoes',
            'infracao_4_data',
            'infracao_4_observacoes',
            'infracao_5_data',
            'infracao_5_observacoes',
            'bloqueado',
            'bloqueado_data_inicio',
            'bloqueado_data_fim',
            'bloqueado_observacoes',
        ]


class SOISCartoesMagneticosForm(forms.ModelForm):
    numero = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Nr.º Cartão")
    cartao_iden = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label="Cartão ID")
    sicave_iden = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label="SICAVE ID")
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    frequencia_curso_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Frequência Curso - Início")
    frequencia_curso_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Frequência Curso - Fim")
    diligencia_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Diligência - Início")
    diligencia_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Diligência - Fim")
    outra_situacao_descricao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Descrição")
    frequencia_curso = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    colocacao_unidade = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    diligencia = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    outra_situacao = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'motivos option-input checkbox'}), label="")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = SOISCartoesMagneticos
        fields = [
            'user_interno',
            'user_externo',
            'numero',
            'cartao_iden',
            'sicave_iden',
            'data',
            'frequencia_curso',
            'frequencia_curso_data_inicio',
            'frequencia_curso_data_fim',
            'colocacao_unidade',
            'diligencia',
            'diligencia_data_inicio',
            'diligencia_data_fim',
            'outra_situacao',
            'outra_situacao_descricao',
            'observacoes',
        ]


class SOISMaterialForm(forms.ModelForm):
    material = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Material")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = SOISMaterial
        fields = [
            'material',
            'foto',
            'observacoes',
        ]


class SOISRequisicaoMaterialForm(forms.ModelForm):
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = SOISRequisicaoMaterial
        fields = [
            'material',
            'quantidade_requisitada',
            'data',
            'quantidade_recebida',
            'observacoes',
        ]


class SOISEntregaMaterialForm(forms.ModelForm):
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data")
    entregue_nim = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="NIM")
    entregue_posto = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Posto")
    entregue_nome = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Nome")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    user = forms.ModelChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno', 'style': 'height: 35px;'}, ), label="Entregue a:")
    entregue_posto = forms.ModelChoiceField(required=False, queryset=PostosCategoriasCivis.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 36px;'}, ), label="Posto")

    class Meta:
        model = SOISEntregaMaterial
        fields = [
            'material',
            'quantidade_entregue',
            'data',
            'user',
            'entregue_nim',
            'entregue_posto',
            'entregue_nome',
            'observacoes',
        ]


# SECÇÃO DE FORMAÇÃO


class CertificacoesForm(forms.ModelForm):
    designacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    entidade_certificadora = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Entidade Certificadora")
    referencia = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Referência")
    estado = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label="Ativa")

    class Meta:
        model = Certificacoes
        fields = [
            'designacao',
            'entidade_certificadora',
            'referencia',
            'estado',
        ]


class FormadoresInternosForm(forms.ModelForm):
    formador = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Formador")
    tipo = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    gabinete = forms.ModelMultipleChoiceField(required=False, queryset=OfertaFormativaGabinetes.objects.all(), widget=forms.SelectMultiple(attrs={'autocomplete': 'off', 'class': 'escolha_formadores_gabinetes', 'multiple': 'multiple'}), label="Gabinete")

    class Meta:
        model = FormadoresInternos
        fields = [
            'formador',
            'tipo',
            'gabinete',
        ]


class FormadoresExternosForm(forms.ModelForm):
    grau = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Grau")
    cc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Cartão de Cidadão")
    nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Nome")
    area = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Área")
    telefone = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Telefone")
    email = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'type': 'email'}), label="Email")
    formacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Formação")

    class Meta:
        model = FormadoresExternos
        fields = [
            'grau',
            'cc',
            'nome',
            'area',
            'foto',
            'telefone',
            'email',
            'formacao',
        ]


class OfertaFormativaForm(forms.ModelForm):
    TIPO_VALOR = (
        ("%", "%"),
        ("Valores", "Valores"),
    )

    tipo = forms.ModelChoiceField(required=True, queryset=OfertaFormativaTipo.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Tipo")
    gabinete = forms.ModelChoiceField(required=True, queryset=OfertaFormativaGabinetes.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Gabinete")
    designacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    designacao_abreviada = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação abreviada")
    finalidade = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Finalidade")
    objetivos_gerais = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Objetivos Gerais")
    publico_alvo = forms.ModelMultipleChoiceField(required=False, queryset=OfertaFormativaPublicoAlvo.objects.all(), widget=forms.SelectMultiple(attrs={'autocomplete': 'off', 'class': 'oferta_formativa_publico_alvo', 'multiple': 'multiple'}), label="Público Alvo")
    com_classificacao = forms.CharField(required=False, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0', 'style': 'height: 35px;'}), label=False)
    tipo_valor = forms.ChoiceField(required=True, choices=TIPO_VALOR, initial="%", widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 35px;'}), label=False)
    ativa = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}), label="")
    com_certificado_melhor_classificado = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}), label="")
    dividido = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'primeira option-input checkbox'}), label="")

    class Meta:
        model = OfertaFormativa
        fields = [
            'tipo',
            'gabinete',
            'designacao',
            'designacao_abreviada',
            'finalidade',
            'objetivos_gerais',
            'publico_alvo',
            'com_classificacao',
            'tipo_valor',
            'sem_classificacao',
            'ativa',
            'duf',
            'com_certificado_melhor_classificado',
            'dividido',
        ]


class OfertaFormativaModulosForm(forms.ModelForm):
    area_curricular_formacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Área Curricular de Formação")
    codigo = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Código")
    designacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    tempo_formacao_diurno_teoria = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Tempo de Formação - Diurno - Teoria")
    tempo_formacao_diurno_pratica = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Tempo de Formação - Diurno - Prática")
    tempo_formacao_noturno_teoria = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Tempo de Formação - Noturno - Teoria")
    tempo_formacao_noturno_pratica = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Tempo de Formação - Noturno - Prática")
    tempo_formacao_nao_presencial = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Tempo de Formação - Não Presencial")
    dias_instrucao = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Dias de Instrução")
    dias_campo = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Dias de Campo")
    horas_diurnas = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Horas Diurnas")
    horas_noturnas = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'value': '0'}), label="Horas Noturnas")

    class Meta:
        model = Modulos
        fields = [
            'oferta_formativa',
            'area_curricular_formacao',
            'codigo',
            'designacao',
            'tempo_formacao_diurno_teoria',
            'tempo_formacao_diurno_pratica',
            'tempo_formacao_noturno_teoria',
            'tempo_formacao_noturno_pratica',
            'tempo_formacao_nao_presencial',
            'dias_instrucao',
            'dias_campo',
            'horas_diurnas',
            'horas_noturnas',
        ]


class PFAForm(forms.ModelForm):
    ano = forms.IntegerField(required=True, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Ano")
    oferta_formativa = forms.ModelChoiceField(required=False, queryset=OfertaFormativa.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_oferta_formativa'}), label="Designação do Curso")
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data de aprovação")
    data_os = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Data da OS")
    ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Nr.º da OS")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = PFA
        fields = [
            'ano',
            'estado',
            'ativo',
            'data_aprovacao',
            'data_os',
            'ordem_servico',
            'observacoes',
        ]


class PFACursosForm(forms.ModelForm):
    ESTADO_CURSO_PFA = (
        ("Confirmado", "Confirmado"),
        ("Suspenso", "Suspenso"),
        ("Cancelado", "Cancelado"),
        ("Adiado", "Adiado"),
        ("Pendente", "Pendente"),
    )

    numero = forms.CharField(required=False, widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label="Número")
    oferta_formativa = forms.ModelChoiceField(required=False, queryset=OfertaFormativa.objects.all(), widget=forms.Select(attrs={'style': 'font-size:12px; height: 24px; width:100%;'}), label="Designação do Curso")
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'style': 'text-align:center; font-size:12px; width:100%;'}), label="Data de início")
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'style': 'text-align:center; font-size:12px; width:100%;'}), label="Data de fim")
    necessidades_a = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; width:100%; font-size:12px; width:100%;', 'value': '0'}), label=False)
    necessidades_b = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label=False)
    necessidades_c = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label=False)
    necessidades_d = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label=False)
    necessidades_e = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label=False)
    necessidades_f = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label=False)
    efetivo_min = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label="Efetivo minímo")
    efetivo_max = forms.IntegerField(required=False, initial="0", widget=forms.TextInput(attrs={'style': 'text-align:center; font-size:12px; width:100%;', 'value': '0'}), label="Efetivo máximo")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'style': 'text-align:left; width:100%; font-size:12px; width:100%;'}), label="Observações")
    estado = forms.ChoiceField(required=True, choices=ESTADO_CURSO_PFA, initial="Pendente", widget=forms.Select(attrs={'style': 'font-size:12px; height: 24px; width:100%;'}), label="Estado")

    class Meta:
        model = PFACursos
        fields = [
            'numero',
            'pfa',
            'oferta_formativa',
            'data_inicio',
            'data_fim',
            'necessidades_a',
            'necessidades_b',
            'necessidades_c',
            'necessidades_d',
            'necessidades_e',
            'necessidades_f',
            'efetivo_min',
            'efetivo_max',
            'observacoes',
            'estado',
        ]


class FormacaoEmCursoPFAForm(forms.ModelForm):
    OBJETIVOS_RELATORIO = (
        ("foram", "foram"),
        ("não foram", "não foram"),
    )

    FORMACAO_EM_CURSO_TIPO = (
        ("PFA", "PFA"),
        ("Estágio", "Estágio"),
        ("Inopinado", "Inopinado"),
        ("Outro", "Outro"),
    )

    PERIODO_MODO = (
        ("", ""),
        ("Presencial", "Presencial"),
        ("eLearning", "eLearning"),
        ("Suspenso", "Suspenso"),
    )

    PROVENIENCIA_AUMENTOS = (
        ("", ""),
        ("VM", "VM - Mancebos"),
        ("VR", "VR - Reclassificação"),
        ("VF", "VF - Fileiras Exército"),
        ("VE", "VE - Curso Anterior"),
        ("VU", "VU - De Outras Unidades"),
        ("VO", "VO - Outras Proviniências"),
        ("VC", "VC - Rec/Inst Repetentes"),
    )

    ANO = (
        ("2021", "2021"),
        ("2022", "2022"),
        ("2023", "2023"),
        ("2024", "2024"),
        ("2025", "2025"),
        ("2026", "2026"),
        ("2027", "2027"),
        ("2028", "2028"),
        ("2029", "2029"),
        ("2030", "2030"),
        ("2031", "2031"),
        ("2032", "2032"),
        ("2033", "2033"),
        ("2034", "2034"),
        ("2035", "2035"),
        ("2036", "2036"),
        ("2037", "2037"),
        ("2038", "2038"),
        ("2039", "2039"),
        ("2040", "2040"),
        ("2041", "2041"),
        ("2042", "2042"),
        ("2043", "2043"),
        ("2044", "2044"),
        ("2045", "2045"),
        ("2046", "2046"),
        ("2047", "2047"),
        ("2048", "2048"),
        ("2049", "2049"),
        ("2050", "2050"),
    )

    ano_get = timezone.now().year
    ano_atual = str(ano_get)

    tipo = forms.ChoiceField(required=True, choices=FORMACAO_EM_CURSO_TIPO, initial="PFA", widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    codigo_curso = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Código do Curso")
    pfa = forms.ModelChoiceField(required=True, queryset=PFACursos.objects.filter(Q(pfa__ativo=True)).order_by('-pfa__ano', 'oferta_formativa'), widget=forms.Select(attrs={'class': 'form-control escolha_carreira_certificacao'}), label="Designação do Curso")
    oferta_formativa = forms.ModelChoiceField(required=False, queryset=OfertaFormativa.objects.all().order_by('tipo', 'gabinete'), widget=forms.Select(attrs={'class': 'form-control'}), label="Oferta Formativa")
    ano = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Ano")
    p1_data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p1_data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p1_modo = forms.ChoiceField(required=True, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p1_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p2_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p2_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p2_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p2_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p3_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p3_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p3_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p3_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p4_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p4_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p4_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p4_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p5_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p5_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p5_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p5_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p6_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p6_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p6_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p6_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p7_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p7_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p7_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p7_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p8_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p8_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p8_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p8_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p9_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p9_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p9_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p9_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p10_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p10_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p10_modo = forms.ChoiceField(required=False, choices=PERIODO_MODO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    p10_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    proveniencia_aumentos = forms.ChoiceField(required=True, choices=PROVENIENCIA_AUMENTOS, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Proveniência")
    numero_ordem_mci1 = forms.IntegerField(required=True, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control', 'style': 'height: 30px;'}), label=False)
    numero_ordem_mci1_ano = forms.ChoiceField(choices=ANO, initial=ano_atual, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px;'}), label=False)
    diretor_curso = forms.ModelChoiceField(required=False, queryset=FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'), widget=forms.Select(attrs={'class': 'form-control escolha_carreira_certificacao'}), label="Diretor de Curso")
    objetivos_aprendizagem = forms.ChoiceField(required=False, choices=OBJETIVOS_RELATORIO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    objetivos_finais = forms.ChoiceField(required=False, choices=OBJETIVOS_RELATORIO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    proposta_sugestoes = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'form-control', 'rows': '3'}), label=False)

    class Meta:
        model = FormacaoEmCurso
        fields = [
            'tipo',
            'codigo_curso',
            'ano',
            'pfa',
            'oferta_formativa',
            'p1_data_inicio',
            'p1_data_fim',
            'p1_modo',
            'p1_observacoes',
            'p2_data_inicio',
            'p2_data_fim',
            'p2_modo',
            'p2_observacoes',
            'p3_data_inicio',
            'p3_data_fim',
            'p3_modo',
            'p3_observacoes',
            'p4_data_inicio',
            'p4_data_fim',
            'p4_modo',
            'p4_observacoes',
            'p5_data_inicio',
            'p5_data_fim',
            'p5_modo',
            'p5_observacoes',
            'p6_data_inicio',
            'p6_data_fim',
            'p6_modo',
            'p6_observacoes',
            'p7_data_inicio',
            'p7_data_fim',
            'p7_modo',
            'p7_observacoes',
            'p8_data_inicio',
            'p8_data_fim',
            'p8_modo',
            'p8_observacoes',
            'p9_data_inicio',
            'p9_data_fim',
            'p9_modo',
            'p9_observacoes',
            'p10_data_inicio',
            'p10_data_fim',
            'p10_modo',
            'p10_observacoes',
            'proveniencia_aumentos',
            'numero_ordem_mci1',
            'numero_ordem_mci1_ano',
            'diretor_curso',
            'objetivos_aprendizagem',
            'objetivos_finais',
            'proposta_sugestoes',
        ]


class FormacaoEmCursoFormadoresForm(forms.ModelForm):
    ANO = (
        ("2021", "2021"),
        ("2022", "2022"),
        ("2023", "2023"),
        ("2024", "2024"),
        ("2025", "2025"),
        ("2026", "2026"),
        ("2027", "2027"),
        ("2028", "2028"),
        ("2029", "2029"),
        ("2030", "2030"),
        ("2031", "2031"),
        ("2032", "2032"),
        ("2033", "2033"),
        ("2034", "2034"),
        ("2035", "2035"),
        ("2036", "2036"),
        ("2037", "2037"),
        ("2038", "2038"),
        ("2039", "2039"),
        ("2040", "2040"),
        ("2041", "2041"),
        ("2042", "2042"),
        ("2043", "2043"),
        ("2044", "2044"),
        ("2045", "2045"),
        ("2046", "2046"),
        ("2047", "2047"),
        ("2048", "2048"),
        ("2049", "2049"),
        ("2050", "2050"),
    )

    ano_get = timezone.now().year
    ano_atual = str(ano_get)

    formador_interno = forms.ModelChoiceField(required=False, queryset=FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'), widget=forms.Select(attrs={'class': 'form-control escolha_carreira_certificacao'}), label="Formador Interno")
    formador_externo = forms.ModelChoiceField(required=False, queryset=FormadoresExternos.objects.all(), widget=forms.Select(attrs={'class': 'form-control escolha_carreira_certificacao'}), label="Formador Externo")
    ano = forms.ChoiceField(choices=ANO, initial=ano_atual, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Data da OS')

    class Meta:
        model = FormacaoEmCursoFormadores
        fields = [
            'formacao_em_curso',
            'formador_interno',
            'formador_externo',
            'modulos',
            'ano',
            'data',
            'ordem_servico',
        ]


# forms.py
class FormandosFormacaoEmCursoForm(forms.ModelForm):
    hoje = timezone.now().date()

    APROVEITAMENTO = (
        ("", ""),
        ("Com Aproveitamento", "Com Aproveitamento"),
        ("Sem Aproveitamento", "Sem Aproveitamento"),
    )
    DIPLOMA_CERTIFICADO = (
        ("Nota Classificativa", "Nota Classificativa"),
        ("Com Aproveitamento", "Com Aproveitamento"),
        ("Frequência", "Frequência"),
    )
    AUMENTO_ABATE = (
        ("", ""),
        ("Aumento", "Aumento"),
        ("Abate", "Abate"),
    )
    AUMENTO_ABATE_MOTIVOS = (
        ("", ""),
        ("EE", "EE - Deficiências Académicas"),
        ("EC", "EC - Motivos Disciplinares"),
        ("EP", "EP - Desistência do Próprio"),
        ("EF", "EF - Causas Médicas/Físicas"),
        ("ER", "ER - Reclassificação"),
        ("ED", "ED - Deserção"),
        ("EO", "EO - Objector de Consciência"),
        ("EA", "EA - Amparo"),
        ("EM", "EM - Outros Motivos"),
        ("EU", "EU - Transferidos P/ Outras Unidades"),
    )

    formacao_em_curso = forms.ModelChoiceField(
        required=False,
        queryset=FormacaoEmCurso.objects.none(),  # definimos depois no __init__
        widget=forms.Select(
            attrs={
                'autocomplete': 'off',
                'class': 'form-control formandos_formacao_em_curso',
                'style': 'font-size: 12px;',
            }
        ),
        label=False
    )

    classificacao = forms.DecimalField(
        required=False,
        initial="0",
        widget=forms.NumberInput(
            attrs={'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    classificacao_ib = forms.DecimalField(
        required=False,
        initial="0",
        widget=forms.NumberInput(
            attrs={'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    aproveitamento = forms.ChoiceField(
        required=False,
        choices=APROVEITAMENTO,
        widget=forms.Select(
            attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    diploma_certificado = forms.ChoiceField(
        required=False,
        choices=DIPLOMA_CERTIFICADO,
        widget=forms.Select(
            attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    numero_diploma_certificado = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    aumento_abate = forms.ChoiceField(
        required=False,
        choices=AUMENTO_ABATE,
        widget=forms.Select(
            attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    aumento_abate_motivo = forms.ChoiceField(
        required=False,
        choices=AUMENTO_ABATE_MOTIVOS,
        widget=forms.Select(
            attrs={'autocomplete': 'off', 'class': 'form-control', 'style': 'height: 30px; font-size: 12px; border-radius: 5px;'}
        ),
        label=False
    )

    data_fim_ib = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}),
        label=False
    )
    data_inicio_ic = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}),
        label=False
    )

    nr_guia_marcha = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='N.º Guia Marcha')
    data_apresentacao = forms.DateTimeField(required=False, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Data/Hora de Apresentação')
    data_fecho = forms.DateTimeField(required=False, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Data/Hora de Fecho')
    guia_marcha_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    secr_cmd_fecho = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label=False)
    secr_cmd_fecho_os = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    secr_cmd_fecho_os_data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = FormandosFormacaoEmCurso
        fields = [
            'user',
            'user_nao_vinculado',
            'formacao_em_curso',
            'classificacao',
            'classificacao_ib',
            'data_fim_ib',
            'data_inicio_ic',
            'aproveitamento',
            'diploma_certificado',
            'numero_diploma_certificado',
            'aumento_abate',
            'aumento_abate_motivo',
            'nr_guia_marcha',
            'data_apresentacao',
            'data_fecho',
            'guia_marcha_observacoes',
            'secr_cmd_fecho',
            'secr_cmd_fecho_os',
            'secr_cmd_fecho_os_data',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Se for edição, o instance existe
        if self.instance and self.instance.pk:
            # Mostra todas as formações (inclusive antigas/inativas)
            self.fields['formacao_em_curso'].queryset = FormacaoEmCurso.objects.all().order_by('-pfa__data_inicio')
        else:
            # Só cursos confirmados e ativos (caso seja novo)
            self.fields['formacao_em_curso'].queryset = FormacaoEmCurso.objects.filter(
                Q(pfa__estado="Confirmado") & Q(pfa__pfa__ativo=True)
            ).order_by('-pfa__data_inicio')


class FormandosPerfilForm(forms.ModelForm):
    RAMO = (
        ("", ""),
        ("Exército", "Exército"),
        ("Força Aérea", "Força Aérea"),
        ("Marinha", "Marinha"),
        ("GNR", "GNR"),
        ("GF", "GF"),
        ("PSP", "PSP"),
    )
    ARMA_SERVICO = (
        ("", ""),
        ("INF", "INF"),
        ("ART", "ART"),
        ("CAV", "CAV"),
        ("ENG", "ENG"),
        ("TM", "TM"),
        ("ADM MIL", "ADM MIL"),
        ("S.SAÚDE", "S.SAÚDE"),
        ("S.MAT", "S.MAT"),
        ("SGE", "SGE"),
        ("BFANF", "BFANF"),
        ("PQ", "PQ"),
        ("PESSEC", "PESSEC"),
        ("OUTRO", "OUTRO"),
    )
    PROVENIENCIA_AUMENTOS = (
        ("", ""),
        ("VM", "VM - Mancebos"),
        ("VR", "VR - Reclassificação"),
        ("VF", "VF - Fileiras Exército"),
        ("VE", "VE - Curso Anterior"),
        ("VU", "VU - De Outras Unidades"),
        ("VO", "VO - Outras Proviniências"),
        ("VC", "VC - Rec/Inst Repetentes"),
    )
    ca_data_devolvido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    cp_data_devolvido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label=False)
    ca_devolvido = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Devolvido")
    cp_devolvido = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Devolvido")
    tipo_cartao = forms.CharField(required=False, widget=forms.TextInput(attrs={'value': 'F'}), label=False)
    matricula = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Matrícula')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    ueo = forms.ModelChoiceField(required=False, queryset=FormandosUEOOrigem.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_carreira_certificacao'}), label=False)
    ramo_fonte = forms.ChoiceField(required=False, choices=RAMO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_carreira_certificacao'}), label=False)
    arma_servico = forms.ChoiceField(required=False, choices=ARMA_SERVICO, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_carreira_certificacao'}), label=False)
    proveniencia_aumentos = forms.ChoiceField(required=False, choices=PROVENIENCIA_AUMENTOS, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_carreira_certificacao'}), label=False)
    nr_cfs = forms.CharField(required=False, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = FormandosPerfil
        fields = [
            'user',
            'user_nao_vinculado',
            'ueo',
            'numero_cartao',
            'tipo_cartao',
            'cartao_acesso',
            'cartao_parqueamento',
            'marca',
            'matricula',
            'ca_devolvido',
            'ca_data_devolvido',
            'cp_devolvido',
            'cp_data_devolvido',
            'observacoes',
            'tpo',
            'cfs',
            'nr_cfs',
            'ramo_fonte',
            'arma_servico',
            'proveniencia_aumentos',
        ]


class FeriasEscolaresForm(forms.ModelForm):
    designacao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label=False)

    class Meta:
        model = FeriasEscolares
        fields = [
            'designacao',
            'data_inicio',
            'data_fim',
            'observacoes',
        ]


class IntrevaloParaMarcarFeriasForm(forms.ModelForm):
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = IntrevaloParaMarcarFerias
        fields = [
            'data_hora_inicio',
            'data_hora_fim',
            'aprovado',
            'observacoes',
        ]


class ControloMarcacaoFeriasForm(forms.ModelForm):
    class Meta:
        model = ControloMarcacaoFerias
        fields = [
            'estado',
        ]


TIPO_MATERIAL = (
    ("MATERIAL DE GUERRA - ARMA", "MATERIAL DE GUERRA - ARMA"),
    ("MATERIAL DE GUERRA - OUTRO", "MATERIAL DE GUERRA - OUTRO"),
    ("EQUIPAMENTO", "EQUIPAMENTO"),
    ("FARDAMENTO", "FARDAMENTO"),
    ("OUTRO", "OUTRO"),
)


class PessoaVinculadaMaterialAtribuidoForm(forms.ModelForm):
    tipo = forms.ChoiceField(choices=TIPO_MATERIAL, required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Tipo')
    descricao = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Descrição')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    numero = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Número/Identificação')
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Data de Atribuíção')

    class Meta:
        model = PessoaVinculadaMaterialAtribuido
        fields = [
            'user',
            'tipo',
            'descricao',
            'observacoes',
            'numero',
            'data',
        ]


class PessoaVinculadaCondecoracoesMedalhasForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaCondecoracoesMedalhas
        fields = [
            'user',
            'medalha',
            'classe',
            'despacho_nota',
            'data_rececao',
            'data_imposicao',
            'notificacao',
            'data_treino',
            'data_cerimonia',
            'observacoes',
            'disponibilidade',
            'impor_dia_unidade',
        ]


class PessoaVinculadaCondecoracoesDescontosTempoMCEForm(forms.ModelForm):
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label="Data Início")
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label="Data Fim")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = PessoaVinculadaCondecoracoesDescontosTempoMCE
        fields = [
            'user',
            'data_inicio',
            'data_fim',
            'observacoes',
        ]


class PessoaVinculadaCondecoracoesMCEForm(forms.ModelForm):
    data_ouro = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label="")
    data_prata = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label="")
    data_cobre = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label="")
    observacoes_ouro = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    observacoes_prata = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    observacoes_cobre = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="")
    ouro = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'option-input checkbox'}), label="")
    prata = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'option-input checkbox'}), label="")
    cobre = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'option-input checkbox'}), label="")

    class Meta:
        model = PessoaVinculadaCondecoracoesMCE
        fields = [
            'user',
            'ouro',
            'data_ouro',
            'observacoes_ouro',
            'prata',
            'data_prata',
            'observacoes_prata',
            'cobre',
            'data_cobre',
            'observacoes_cobre',
        ]


class PessoaVinculadaRequerimentosForm(forms.ModelForm):
    data_requerimento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data do Requerimento')
    data_entrada = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Entrada')
    data_saida = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Saída')

    class Meta:
        model = PessoaVinculadaRequerimentos
        fields = [
            'user',
            'numero',
            'ano',
            'data_requerimento',
            'data_entrada',
            'assunto',
            'processo',
            'saida',
            'nao_saiu',
            'curso',
            'data_inicio_curso',
            'data_fim_curso',
            'data_saida',
            'observacoes',
        ]


class ControloCursosFormacoesForm(forms.ModelForm):
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de início')
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de fim')
    pre_requisitos = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Pré-requisitos")
    aprovado = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprovado para divulgação?")

    class Meta:
        model = ControloCursosFormacoes
        fields = [
            'data_inicio',
            'data_fim',
            'edicao',
            'curso',
            'pre_requisitos',
            'local',
            'aprovado',
        ]


DESPACHO = (
    ("", ""),
    ("Deferimento", "Deferimento"),
    ("Indeferimento", "Indeferimento"),
    ("Condicionado", "Condicionado"),
)


class PessoaVinculadaOferecimentoCursosFormacoesCCSForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(user__pessoa_vinculada_identificacao__em_formacao=False) | Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True)))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data do requerimento')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesCompGEForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesBTmForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesBTmEditarForm(forms.ModelForm):
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesCCSBTmForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesCTmForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class PessoaVinculadaOferecimentoCursosFormacoesCTmApForm(forms.ModelForm):
    user = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_formador_interno'}), label="Militar/Civil")
    data_oferecimento = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'height: 29px; border-radius: 4px;'}), label='Data')
    preenche_pre_requisitos = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="O Militar/Civil preenche os pré-requisitos? (se o curso os tiver)")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')
    despacho = forms.ChoiceField(choices=DESPACHO, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Proposta despacho')

    class Meta:
        model = PessoaVinculadaOferecimentoCursosFormacoes
        fields = [
            'user',
            'curso',
            'data_oferecimento',
            'nr_mod16',
            'preenche_pre_requisitos',
            'despacho',
            'prioridade',
            'observacoes',
        ]


class VerificacaoLouvorForm(forms.ModelForm):
    texto = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'textarea form-control', 'cols': '40', 'rows': '20', 'style': 'text-align: justify;'}), label=False)

    class Meta:
        model = VerificacaoLouvor
        fields = [
            'texto',
        ]


class PessoaVinculadaCarreiraJDLouvoresForm(forms.ModelForm):
    ELEGIVEL_PARA = (
        ("", ""),
        ("MSD", "Medalha de Serviços Distintos"),
        ("MMM", "Medalha de Mérito Militar"),
        ("MCSJ", "Medalha da Cruz de São Jorge"),
        ("MDAH", "Medalha de Dom Afonso Henriques"),
        ("OUTRA", "Outra"),
    )
    entidade = forms.ModelChoiceField(required=True, queryset=EntidadesLouvores.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off'}), label="Entidade")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data do Louvor')
    ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Ordem de Serviço')
    texto = forms.CharField(required=False, widget=forms.Textarea(attrs={'autocomplete': 'off', 'class': 'textarea form-control', 'cols': '40', 'rows': '20', 'style': 'text-align: justify;'}), label='Texto do Louvor')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    elegivel_para = forms.ChoiceField(choices=ELEGIVEL_PARA, required=False, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Elegível para:')
    verificacao = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Verificado")
    louvor_fora_un = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Não concedido pelo RTm")
    observacoes_fora_un = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Concedido por: (FND, Outra Un, etc...)')

    class Meta:
        model = PessoaVinculadaCarreiraJDLouvores
        fields = [
            'user',
            'entidade',
            'data',
            'ordem_servico',
            'texto',
            'observacoes',
            'elegivel_para',
            'verificacao',
            'louvor_fora_un',
            'observacoes_fora_un',
        ]


class PessoaVinculadaCarreiraJDCondecoracoesForm(forms.ModelForm):
    condecoracao = forms.ModelChoiceField(required=True, queryset=TiposCondecoracoes.objects.all(), widget=forms.Select(attrs={'autocomplete': 'off'}), label="Condecoração")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data da Condecoração')
    ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Ordem de Serviço')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')

    class Meta:
        model = PessoaVinculadaCarreiraJDCondecoracoes
        fields = [
            'user',
            'condecoracao',
            'louvores_cativos',
            'data',
            'ordem_servico',
            'observacoes',
        ]


class CadeiaComandoForm(forms.ModelForm):
    ordem = forms.CharField(required=True, widget=forms.NumberInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Ordem")
    entidade = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Função")
    abreviatura = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Abreviatura")
    militar = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ), widget=forms.Select(attrs={'autocomplete': 'off', 'class': ''}), label="Militar")
    ativo = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Ativo")
    interino = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Interino?")

    class Meta:
        model = CadeiaComando
        fields = [
            'ordem',
            'entidade',
            'abreviatura',
            'militar',
            'ativo',
            'interino',
        ]


class CadeiaComandoGestaoAusenciasForm(forms.ModelForm):
    TIPO_SUBSTITUICAO = (
        ("Em suplência", "Em suplência"),
        ("Em exercício de funções", "Em exercício de funções"),
        ("No impedimento de", "No impedimento de"),
    )

    tipo_substituicao = forms.ChoiceField(choices=TIPO_SUBSTITUICAO, required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Tipo:')
    motivo = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Motivo")
    substituto = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ), widget=forms.Select(attrs={'autocomplete': 'off', 'class': ''}), label="Substituto")
    data_hora_inicio = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Início')
    data_hora_fim = forms.DateTimeField(input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora Fim')

    class Meta:
        model = CadeiaComandoGestaoAusencias
        fields = [
            'entidade',
            'data_hora_inicio',
            'data_hora_fim',
            'motivo',
            'substituto',
            'tipo_substituicao',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
        }


class RequisicoesForm(forms.ModelForm):
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    para_levantamento = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Pronto para levantar")
    data_para_levantamento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Levantar em:')
    concluida = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Concluída")
    data_concluida = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Concluído em:')
    numero_interno = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'readonly': 'readonly'}), label='N.º Interno')
    entidade_requisitante = forms.ModelChoiceField(required=True, queryset=EntidadeRequisitante.objects.all(), widget=forms.Select(attrs={'autocomplete': 'on'}), label='Entidade requisitante')
    aprovada_1 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprovada")
    aprovada_2 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprovada")
    aprovada_3 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprovada")
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º GesDoc")
    cancelada = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Cancelada")
    data_cancelada = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Cancelada em:')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    levantamento_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    concluida_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    cancelada_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    recebida_observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')
    data_recebida = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    recebida = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Recebida")
    pronta_para_aprovacao = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Pronta para aprovação")

    class Meta:
        model = Requisicao
        exclude = ['data_aprovada_1', 'pessoa_aprovada_1', 'data_aprovada_2', 'pessoa_aprovada_2', 'data_aprovada_3', 'pessoa_aprovada_3', 'criado_por', 'atualizado_por', 'criado_em', 'atualizado_em', 'pessoa_recebida', 'pessoa_concluida', 'pessoa_cancelada']
        fields = [
            'data',
            'numero_interno',
            'entidade_requisitante',
            'aprovada_1',
            'aprovada_2',
            'aprovada_3',
            'nr_gesdoc',
            'para_levantamento',
            'data_para_levantamento',
            'concluida',
            'data_concluida',
            'cancelada',
            'data_cancelada',
            'observacoes',
            'levantamento_observacoes',
            'concluida_observacoes',
            'cancelada_observacoes',
            'recebida',
            'data_recebida',
            'recebida_observacoes',
            'pronta_para_aprovacao',
        ]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)  # Obtém o usuário que está criando o formulário
        super(RequisicoesForm, self).__init__(*args, **kwargs)

        if user:
            # Obter a pessoa vinculada ao usuário
            pessoa_vinculada = PessoaVinculada.objects.get(user=user)

            # Filtrar as entidades que a pessoa tem permissão de acessar
            entidades_acessiveis = AcessosRequisitante.objects.filter(
                pessoa=pessoa_vinculada
            ).values_list('entidade_requisitante', flat=True)

            # Ajustar o queryset do campo entidade_requisitante para apenas as entidades acessíveis
            self.fields['entidade_requisitante'].queryset = EntidadeRequisitante.objects.filter(
                id__in=entidades_acessiveis
            )

            # Verificar se há apenas uma entidade acessível
            if self.fields['entidade_requisitante'].queryset.count() == 1:
                # Preencher automaticamente o campo com a única opção disponível
                self.fields['entidade_requisitante'].initial = self.fields['entidade_requisitante'].queryset.first()

                # Definir o campo como somente leitura, se quiser
                self.fields['entidade_requisitante'].widget.attrs['readonly'] = True


class EntidadeRequisitanteForm(forms.ModelForm):
    nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Nome')
    abreviatura = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Abreviatura')
    ativa = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Ativa")
    niveis_aprovacao = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Níveis de aprovação (Max. 3)")
    dependencia = forms.ModelChoiceField(required=False, queryset=EntidadeRequisitante.objects.all(), widget=forms.Select(attrs={}), label='Dependência (se aplicável)')

    class Meta:
        model = EntidadeRequisitante
        fields = [
            'nome',
            'abreviatura',
            'niveis_aprovacao',
            'ativa',
            'dependencia',
        ]


class AcessosRequisitanteForm(forms.ModelForm):
    aprova_1 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprova - Nível 1")
    aprova_2 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprova - Nível 2")
    aprova_3 = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'class': 'checkbox'}), label="Aprova - Nível 3")
    entidade_requisitante = forms.ModelChoiceField(required=True, queryset=EntidadeRequisitante.objects.filter(ativa=True).order_by('abreviatura'), widget=forms.Select(attrs={'class': 'escolha_acessos_requisitante'}))
    pessoa = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'), widget=forms.Select(attrs={'class': 'escolha_acessos_requisitante'}))

    class Meta:
        model = AcessosRequisitante
        fields = [
            'entidade_requisitante',
            'pessoa',
            'aprova_1',
            'aprova_2',
            'aprova_3',
        ]


class ElementosRequisicaoForm(forms.ModelForm):
    material = ModelChoiceField(queryset=MaterialRequisicao.objects.filter(ativo=True
                                                                           ).order_by('tipo', 'designacao'), widget=forms.Select(attrs={'class': 'escolha_elementos_requisicao'}), label="Material")

    class Meta:
        model = ElementosRequisicao
        fields = [
            'requisicao',
            'material',
            'quantidade',
            'observacoes',
        ]


class SaidasForm(forms.ModelForm):
    quantidade_saida = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Quantidade a fornecer")
    vpo_aviso = forms.BooleanField(required=False, widget=forms.HiddenInput(), initial=False)  # Campo oculto para aviso de VPO

    class Meta:
        model = Saidas
        exclude = ['criado_por', 'atualizado_por', 'criado_em', 'atualizado_em', 'data_saida']
        fields = [
            'requisicao',
            'elemento_requisicao',
            'ajuste',
            'material',
            'quantidade_saida',
        ]

    def __init__(self, *args, **kwargs):
        elemento_requisicao = kwargs.pop('elemento_requisicao', None)
        super(SaidasForm, self).__init__(*args, **kwargs)

        if elemento_requisicao:
            # Obtém o tipo e designação do material do elemento de requisição
            tipo_material = elemento_requisicao.material.tipo
            designacao_material = elemento_requisicao.material.designacao

            # Filtra os materiais com base no tipo, designação e quantidade em depósito
            self.fields['material'].queryset = Material.objects.filter(
                material_requisicao__tipo=tipo_material,
                material_requisicao__designacao=designacao_material,
                deposito__existencias_finais__gt=0  # Apenas materiais com estoque maior que 0
            )

            # Adiciona a quantidade disponível no depósito ao nome de cada material
            materiais_com_estoque = []
            total_existencias = 0
            for material in self.fields['material'].queryset:
                deposito = Deposito.objects.filter(material=material).first()
                existencias_finais = deposito.existencias_finais if deposito else 0
                total_existencias += existencias_finais
                if existencias_finais > 0:  # Verifica se o estoque é maior que 0
                    label_material = f"{material.designacao} [{material.valor_com_iva} €] (Depósito: {existencias_finais})"
                    materiais_com_estoque.append((material.id, label_material))

            self.fields['material'].choices = materiais_com_estoque

            # Verifica se o total de existências do grupo está abaixo do VPO, e o VPO não é nulo
            vpo = elemento_requisicao.material.vpo  # Valor do VPO do grupo
            if vpo is not None and total_existencias < vpo:
                self.fields['vpo_aviso'].initial = True  # Define o aviso como True se o estoque estiver abaixo do VPO
            else:
                self.fields['vpo_aviso'].initial = False  # Se não há VPO, o aviso não é ativado


class EntradasForm(forms.ModelForm):
    hoje = timezone.now().date()
    codigo = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Código')
    fornecedor = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Fornecedor')
    material = ModelChoiceField(queryset=Material.objects.filter(Q(data_fim_uso__isnull=True) | Q(data_fim_uso__gte=hoje)).order_by('material_requisicao__tipo', 'designacao'), widget=forms.Select(attrs={'class': 'escolha_elementos_requisicao'}), label="Material")
    data_entrada = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = Entradas
        exclude = ['criado_por', 'atualizado_por', 'criado_em', 'atualizado_em']
        fields = [
            'codigo',
            'fornecedor',
            'material',
            'quantidade_entrada',
            'data_entrada',
        ]


class GuiasMarchaExternaForm(forms.ModelForm):
    ARQUIVAMENTO = (
        ("RTm", "RTm"),
        ("Unidade Origem", "Unidade Origem"),
    )

    tipo = forms.ChoiceField(choices=TIPO_GUIA_MARCHA, initial='RTm', required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label="Tipo")
    numero = forms.CharField(
        required=True,
        min_length=4,  # Define um mínimo de 4 caracteres
        max_length=4,  # Define um máximo de 4 caracteres
        validators=[RegexValidator(regex=r'^\d{4}$')],
        widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}),
        label="Número (formato 4 dígitos)"
    )
    origem = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label="Unidade Origem")
    identificacao = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Identificação do Militar")
    arquivamento = forms.ChoiceField(choices=ARQUIVAMENTO, initial='Individual', required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label="Arquivamento")
    data_hora_apresentacao = forms.DateTimeField(required=True, input_formats=settings.DATETIME_INPUT_FORMATS, widget=forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={'autocomplete': 'off'}), label='Data/Hora de Apresentação')
    pedido_vp = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Tem pedido de uso de VP")
    envio_copia_vp = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Cópia enviada para Unidade de Origem")
    data_envio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Envio')
    publicada_os = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Publicada em O.S.")
    entregue = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Entregue ao Militar")
    data_entrega = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data da Entrega')
    ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º da O.S.")
    data_ordem_servico = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    conclusao = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Concluído")
    data_conclusao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data da Conclusão')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    curso_formacao = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label='Curso/Formação')
    ignorar_alertas = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off', 'class': 'checkbox'}), label='Ignorar Alertas')

    class Meta:
        model = GuiasMarchaExternas
        fields = [
            'tipo',
            'numero',
            'origem',
            'identificacao',
            'data_hora_apresentacao',
            'arquivamento',
            'pedido_vp',
            'envio_copia_vp',
            'data_envio',
            'publicada_os',
            'entregue',
            'data_entrega',
            'ordem_servico',
            'data_ordem_servico',
            'conclusao',
            'data_conclusao',
            'observacoes',
            'publicada_os_regresso',
            'ordem_servico_regresso',
            'data_ordem_servico_regresso',
            'curso_formacao',
            'ignorar_alertas',
        ]


class GuiasMarchaExternasSinopsesAnoAtualForm(forms.ModelForm):
    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Número")
    destino = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label="Destino", empty_label=None)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º Entrada GesDoc")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    via_a_devolver = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Devolver depois de assinada pela seguinte via:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    guias_marcha = forms.ModelMultipleChoiceField(queryset=GuiasMarchaExternas.objects.filter(data_hora_apresentacao__year=ano_atual), widget=forms.SelectMultiple(attrs={'class': 'form-control select2'}), label="Guias de Marcha")
    data_recebido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = GuiasMarchaExternasSinopses
        fields = [
            'numero',
            'destino',
            'nr_gesdoc',
            'data',
            'via_a_devolver',
            'observacoes',
            'guias_marcha',
            'recebido',
            'data_recebido',
        ]


class GuiasMarchaExternasSinopsesGlobalForm(forms.ModelForm):
    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Número")
    destino = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label="Destino", empty_label=None)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º Entrada GesDoc")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    via_a_devolver = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Devolver depois de assinada pela seguinte via:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    guias_marcha = forms.ModelMultipleChoiceField(queryset=GuiasMarchaExternas.objects.all(), widget=forms.SelectMultiple(attrs={'class': 'form-control'}), label="Guias de Marcha")
    data_recebido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = GuiasMarchaExternasSinopses
        fields = [
            'numero',
            'destino',
            'nr_gesdoc',
            'data',
            'via_a_devolver',
            'observacoes',
            'guias_marcha',
            'recebido',
            'data_recebido',
        ]


class GuiasMarchaInternasSinopsesAnoAtualForm(forms.ModelForm):
    class Meta:
        model = GuiasMarchaInternasSinopses
        fields = [
            'numero',
            'destino',
            'nr_gesdoc',
            'data',
            'via_a_devolver',
            'observacoes',
            'guias_marcha',
            'recebido',
            'data_recebido',
        ]

    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Número")
    destino = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label="Destino", empty_label=None)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º Entrada GesDoc")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    via_a_devolver = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Devolver depois de assinada pela seguinte via:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    guias_marcha = forms.ModelMultipleChoiceField(queryset=GuiasMarcha.objects.all(), widget=forms.SelectMultiple(attrs={'class': 'form-control select2'}), label="Guias de Marcha")
    data_recebido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')


class GuiasMarchaInternasSinopsesGlobalForm(forms.ModelForm):
    class Meta:
        model = GuiasMarchaInternasSinopses
        fields = [
            'numero',
            'destino',
            'nr_gesdoc',
            'data',
            'via_a_devolver',
            'observacoes',
            'guias_marcha',
            'recebido',
            'data_recebido',
        ]

    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Número")
    destino = forms.ModelChoiceField(queryset=DestinoGuiasMarcha.objects.all().order_by('nome'), widget=forms.Select(attrs={'class': 'form-control'}), label="Destino", empty_label=None)
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º Entrada GesDoc")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    via_a_devolver = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Devolver depois de assinada pela seguinte via:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    guias_marcha = forms.ModelMultipleChoiceField(queryset=GuiasMarcha.objects.all(), widget=forms.SelectMultiple(attrs={'class': 'form-control select2'}), label="Guias de Marcha")
    data_recebido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')


class SinopsesManuaisForm(forms.ModelForm):
    numero = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'readonly': 'readonly'}), label="Número")
    destino = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Destino")
    nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º Entrada GesDoc")
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    via_a_devolver = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Devolver depois de assinada pela seguinte via:")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    item1 = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 1")
    item2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 2")
    item3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 3")
    item4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 4")
    item5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 5")
    item6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 6")
    item7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 7")
    item8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 8")
    item9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 9")
    item10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Item 10")
    observacoes1 = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 1")
    observacoes2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 2")
    observacoes3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 3")
    observacoes4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 4")
    observacoes5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 5")
    observacoes6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 6")
    observacoes7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 7")
    observacoes8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 8")
    observacoes9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 9")
    observacoes10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações 10")
    quantidade1 = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 1")
    quantidade2 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 2")
    quantidade3 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 3")
    quantidade4 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 4")
    quantidade5 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 5")
    quantidade6 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 6")
    quantidade7 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 7")
    quantidade8 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 8")
    quantidade9 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 9")
    quantidade10 = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Quantidade 10")
    data_recebido = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')

    class Meta:
        model = SinopsesManuais
        fields = [
            'numero',
            'destino',
            'nr_gesdoc',
            'morada',
            'codigo_postal',
            'localidade',
            'data',
            'via_a_devolver',
            'observacoes',
            'item1',
            'item2',
            'item3',
            'item4',
            'item5',
            'item6',
            'item7',
            'item8',
            'item9',
            'item10',
            'observacoes1',
            'observacoes2',
            'observacoes3',
            'observacoes4',
            'observacoes5',
            'observacoes6',
            'observacoes7',
            'observacoes8',
            'observacoes9',
            'observacoes10',
            'quantidade1',
            'quantidade2',
            'quantidade3',
            'quantidade4',
            'quantidade5',
            'quantidade6',
            'quantidade7',
            'quantidade8',
            'quantidade9',
            'quantidade10',
            'recebido',
            'data_recebido',
        ]


class DepositosEntidadesRequisitantesSaidasForm(forms.ModelForm):
    data_saida = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de saída')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    quantidade_saida = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Quantidade")

    class Meta:
        model = DepositosEntidadesRequisitantesSaidas
        fields = [
            'entidade_requisitante',
            'material',
            'quantidade_saida',
            'data_saida',
            'observacoes',
        ]


class SecLogMaterialRequisicaoForm(forms.ModelForm):
    TIPO_MATERIAL_REQUISICAO = (
        ("Escritório", "Escritório"),
        ("Cave", "Cave"),
        ("Limpeza", "Limpeza"),
        ("Diversos", "Diversos"),
    )
    tipo = forms.ChoiceField(choices=TIPO_MATERIAL_REQUISICAO, required=True, widget=forms.Select(attrs={'autocomplete': 'off'}), label='Tipo')
    designacao = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    aviso_minimo = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Aviso mínimo")
    vpo = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control'}), label="VPO (Deixar em branco se não aplicável)")
    ativo = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Ativo")

    class Meta:
        model = MaterialRequisicao
        fields = [
            'tipo',
            'designacao',
            'aviso_minimo',
            'vpo',
            'ativo',
        ]


class SecLogMaterialForm(forms.ModelForm):
    codigo = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Código")
    designacao = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Designação")
    valor_com_iva = forms.DecimalField(required=False, initial="0", widget=forms.NumberInput(attrs={'class': 'form-control'}), label="Valor com IVA")
    data_adicao = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de adição')
    data_fim_uso = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de fim de uso')
    material_requisicao = forms.ModelChoiceField(queryset=MaterialRequisicao.objects.all().order_by('tipo', 'designacao'), widget=forms.Select(attrs={'class': 'form-control'}), label="Material (Requisição)", empty_label=None)

    class Meta:
        model = Material
        fields = [
            'codigo',
            'designacao',
            'material_requisicao',
            'valor_com_iva',
            'data_adicao',
            'data_fim_uso',
        ]


class PessoaVinculadaEscalasServicoForm(forms.ModelForm):
    pessoa_vinculada = forms.ModelChoiceField(required=True, queryset=PessoaVinculada.objects.filter(Q(conta_administrativa=False) & Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) | Q(user__pessoa_vinculada_identificacao__em_formacao=False))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'),
                                              widget=forms.Select(attrs={'class': 'escolha_acessos_requisitante'}))

    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de início')
    data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de fim')
    dias_ate_primeiro_servico = forms.IntegerField(
        required=False,
        initial=7,
        min_value=0,
        widget=forms.NumberInput(attrs={'min': 0, 'autocomplete': 'off'}),
        label='Dias até 1.º serviço',
    )

    escala_a = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Escala A")
    escala_b = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Escala B")
    escala_outra = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Escala Outra")
    seg = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Segunda-Feira")
    ter = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Terça-Feira")
    qua = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Quarta-Feira")
    qui = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Quinta-Feira")
    sex = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Sexta-Feira")
    sab = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Sábado")
    dom = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Domingo")

    class Meta:
        model = PessoaVinculadaEscalasServico
        fields = [
            'pessoa_vinculada',
            'escala_servico',
            'data_inicio',
            'data_fim',
            'dias_ate_primeiro_servico',
            'observacoes',
            'escala_a',
            'escala_b',
            'escala_outra',
            'seg',
            'ter',
            'qua',
            'qui',
            'sex',
            'sab',
            'dom',
        ]

    def clean_dias_ate_primeiro_servico(self):
        valor = self.cleaned_data.get('dias_ate_primeiro_servico')
        return 7 if valor in (None, '') else valor


class PessoaVinculadaEscalasServicoDispensasForm(forms.ModelForm):
    dispensa_data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Início')
    dispensa_data_fim = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de Fim')
    dispensa_data_ordem_servico = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data de publicação em OS')
    dispensa_ordem_servico = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Ordem Serviço")
    dispensa_nr_gesdoc = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="N.º GesDoc")
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")

    class Meta:
        model = PessoaVinculadaEscalasServicoDispensas
        fields = [
            'escalamento',
            'dispensa_data_inicio',
            'dispensa_data_fim',
            'dispensa_ordem_servico',
            'dispensa_data_ordem_servico',
            'dispensa_nr_gesdoc',
            'observacoes',
        ]


from django import forms
from django.conf import settings
from .models import PessoaVinculadaEscalasServicoLivrosEscala, PessoaVinculada, PessoaVinculadaEscalasServico


class PessoaVinculadaEscalasServicoLivrosEscalaForm(forms.ModelForm):
    data_livro_escala = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(
            format='%d/%m/%Y',
            attrs={'autocomplete': 'off'}
        ),
        label='Data'
    )

    class Meta:
        model = PessoaVinculadaEscalasServicoLivrosEscala
        fields = [
            'livro_escala',
            'data_livro_escala',
            'escala',
            'efetivo',
            'pt_pd',
            'efetivo_pt_pd',
            'reserva',
            'ordem_servico',
            'observacoes',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✳️ classes para Select2
        self.fields['efetivo'].widget.attrs.update({'class': 'escolha_efetivo'})
        self.fields['reserva'].widget.attrs.update({'class': 'escolha_reserva'})
        self.fields['efetivo_pt_pd'].widget.attrs.update({'class': 'escolha_pt_pd'})

        # Guardar valores atuais da instância (se existir) para repor no final
        inst = getattr(self, 'instance', None)
        efetivo_val = getattr(inst, 'efetivo_id', None)
        efetivo_pt_pd_val = getattr(inst, 'efetivo_pt_pd_id', None)
        reserva_val = getattr(inst, 'reserva_id', None)

        # Descobrir o livro_escala atual (pela instância ou pelos initials)
        if inst and inst.pk and getattr(inst, 'livro_escala_id', None):
            livro_escala = inst.livro_escala
        else:
            livro_escala = self.initial.get('livro_escala') or self.data.get('livro_escala')

        # Garantir querysets coerentes com a escala de serviço do livro
        if livro_escala and getattr(livro_escala, 'escala_servico', None):
            escala_servico = livro_escala.escala_servico

            pessoas_ids = (PessoaVinculadaEscalasServico.objects
                           .filter(escala_servico=escala_servico)
                           .values_list('pessoa_vinculada', flat=True))

            base_qs = PessoaVinculada.objects.filter(id__in=pessoas_ids)

            # Se o valor atual não estiver no qs, inclui-o (para conseguir mostrar o selected)
            def ensure_in_qs(qs, pk):
                if pk:
                    return qs | PessoaVinculada.objects.filter(pk=pk)
                return qs

            self.fields['efetivo'].queryset = ensure_in_qs(base_qs, efetivo_val)
            self.fields['efetivo_pt_pd'].queryset = ensure_in_qs(base_qs, efetivo_pt_pd_val)
            self.fields['reserva'].queryset = ensure_in_qs(base_qs, reserva_val)
        else:
            self.fields['efetivo'].queryset = PessoaVinculada.objects.none()
            self.fields['efetivo_pt_pd'].queryset = PessoaVinculada.objects.none()
            self.fields['reserva'].queryset = PessoaVinculada.objects.none()

        # ✳️ Repõe os valores selecionados (muito importante quando se mexe no queryset)
        if efetivo_val:
            self.fields['efetivo'].initial = efetivo_val
        if efetivo_pt_pd_val:
            self.fields['efetivo_pt_pd'].initial = efetivo_pt_pd_val
        if reserva_val:
            self.fields['reserva'].initial = reserva_val

        # (Opcional) Bloquear o campo livro_escala no form — é definido na view no save()
        self.fields['livro_escala'].widget = forms.HiddenInput()


class PessoaVinculadaGestaoContratualPedidoAvaliacaoForm(forms.ModelForm):
    data = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    pedir_fav = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Pedir FAv")
    fav_criada = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="FAv Criada")
    motivo = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Motivo")

    class Meta:
        model = PessoaVinculadaGestaoContratualPedidoAvaliacao
        fields = [
            'user',
            'pedir_fav',
            'motivo',
            'fav_criada',
            'data',
        ]


class AtribuirEstatutoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaFormacaoAcademica
        fields = [
            "user",
            "habilitacoes_literarias",
            "area",
            "estuda",
            "estatuto_trabalhador_estudante",
            "dispensa_horas",
            "horas_pedidas",
            "estabelecimento_ensino",
            "curso",
            "via_ensino",
            "observacoes",
        ]
        widgets = {
            "user": forms.HiddenInput(),
            "habilitacoes_literarias": forms.HiddenInput(),
            "area": forms.HiddenInput(),
            "estuda": forms.CheckboxInput(),
            "estatuto_trabalhador_estudante": forms.CheckboxInput(),
            "dispensa_horas": forms.CheckboxInput(),
            "horas_pedidas": forms.NumberInput(attrs={"class": "form-control"}),
            "estabelecimento_ensino": forms.TextInput(attrs={"class": "form-control"}),
            "curso": forms.TextInput(attrs={"class": "form-control"}),
            "via_ensino": forms.TextInput(attrs={"class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dispensa_horas"].required = False
        self.fields["habilitacoes_literarias"].required = False
        self.fields["area"].required = False
        self.fields["via_ensino"].required = False
        self.fields["observacoes"].required = False
        self.fields["horas_pedidas"].required = False


class EstatutoDisciplinaForm(forms.ModelForm):
    class Meta:
        model = EstatutoTrabalhadorEstudante
        fields = ["pessoa", "disciplina", "observacoes"]
        widgets = {
            "pessoa": forms.HiddenInput(),
            "disciplina": forms.TextInput(attrs={"class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class EstatutoDiaForm(forms.ModelForm):
    class Meta:
        model = EstatutoTrabalhadorEstudanteAtribuicaoDias
        fields = ["disciplina", "data", "observacoes"]
        widgets = {
            "disciplina": forms.HiddenInput(),
            "data": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class NomeacaoPessoaTipoForm(forms.ModelForm):
    class Meta:
        model = NomeacaoPessoaTipo
        fields = ["tipo", "observacoes"]
        widgets = {
            "tipo": forms.TextInput(attrs={"autocomplete": "off"}),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }


class NomeacaoPessoaDesignacaoForm(forms.ModelForm):
    class Meta:
        model = NomeacaoPessoaDesignacao
        fields = ["tipo", "designacao", "observacoes", "nr_elementos"]
        widgets = {
            "designacao": forms.TextInput(attrs={"autocomplete": "off"}),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }


class NomeacaoPessoaAtribuicaoForm(forms.ModelForm):
    class Meta:
        model = NomeacaoPessoaAtribuicao
        fields = ["pessoa", "data", "ordem_servico", "observacoes"]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}),
            "ordem_servico": forms.TextInput(attrs={"autocomplete": "off"}),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["pessoa"].queryset = (
            PessoaVinculada.objects
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__situacao_atual",
            )
            .filter(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                conta_administrativa=False,
            )
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        self.fields["pessoa"].widget.attrs.update({
            "class": "form-control select2",
            "data-placeholder": "Escreve para pesquisar…",
            "style": "width: 100%;",
        })


from django import forms
from .models import PessoaVinculadaControloAtavioApresentacao


class PessoaVinculadaControloAtavioApresentacaoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaControloAtavioApresentacao
        fields = ["data", "infracao", "observacoes"]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date", "class": "form-control form-control-sm"}),
            "infracao": forms.TextInput(attrs={"class": "form-control form-control-sm", "maxlength": "255"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control form-control-sm", "maxlength": "255"}),
        }


class PessoaVinculadaControloAtavioApresentacaoEditForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaControloAtavioApresentacao
        fields = ["data", "infracao", "observacoes", "arquivada"]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date", "class": "form-control form-control-sm"}),
            "infracao": forms.TextInput(attrs={"class": "form-control form-control-sm", "maxlength": "255"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control form-control-sm", "maxlength": "255"}),
            "arquivada": forms.CheckboxInput(attrs={"class": "i-checks"}),
        }


# modulos/gestao/forms.py
from django import forms
from django.forms import ModelForm

from modulos.pessoas.vinculadas.models import PessoaVinculadaAlteracoesIndividuais
from modulos.administracao.models import TiposAlteracaoIndividual


class TiposAlteracaoIndividualForm(ModelForm):
    class Meta:
        model = TiposAlteracaoIndividual
        fields = ["ordem", "nome"]
        widgets = {
            "ordem": forms.NumberInput(attrs={"class": "form-control"}),
            "nome": forms.TextInput(attrs={"class": "form-control", "maxlength": 255}),
        }


class PessoaVinculadaAlteracoesIndividuaisForm(ModelForm):
    """
    NOTA:
      - 'identificacao' e 'forma_prestacao_servico' são TextField no model,
        mas no UI vão ser <select> com select2 + tags (permitir escrever e gravar texto).
    """

    class Meta:
        model = PessoaVinculadaAlteracoesIndividuais
        fields = [
            "tipo",
            "data",
            "identificacao",
            "forma_prestacao_servico",
            "subunidade",
            "gesdoc_externa",
            "gesdoc_interno",
            "motivo",
            "ordem_servico",
            "referencias",
            "observacoes",
        ]
        widgets = {
            "tipo": forms.Select(attrs={"class": "form-control"}),
            "data": forms.DateInput(attrs={"class": "form-control", "type": "date"}),

            # fallback (no template substituímos por select2)
            "identificacao": forms.TextInput(attrs={"class": "form-control"}),
            "forma_prestacao_servico": forms.TextInput(attrs={"class": "form-control"}),

            "subunidade": forms.TextInput(attrs={"class": "form-control"}),
            "gesdoc_externa": forms.TextInput(attrs={"class": "form-control"}),
            "gesdoc_interno": forms.TextInput(attrs={"class": "form-control"}),
            "motivo": forms.TextInput(attrs={"class": "form-control"}),
            "ordem_servico": forms.TextInput(attrs={"class": "form-control"}),
            "referencias": forms.TextInput(attrs={"class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


## NOVA GESTÃO CONTRATUAL


class GestaoContratualMilitarForm(forms.ModelForm):
    class Meta:
        model = GestaoContratualMilitar
        fields = [
            'data_incorporacao',
            'data_fim_instrucao_complementar',
            'regime_inicial',
            'transita_para_rce',
            'data_inicio_rce',
            'rce_total_anos_maximos_transicao',
            'nao_vai_renovar',
            'data_indicacao_nao_renova',
            'nota_ultimo_contrato',
            'observacoes',
        ]
        widgets = {
            'data_incorporacao': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'data_fim_instrucao_complementar': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'regime_inicial': forms.Select(attrs={'class': 'form-control'}),
            'transita_para_rce': forms.CheckboxInput(attrs={'class': 'form-check-input gc-check-input'}),
            'data_inicio_rce': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'rce_total_anos_maximos_transicao': forms.Select(attrs={'class': 'form-control'}),
            'nao_vai_renovar': forms.CheckboxInput(attrs={'class': 'form-check-input gc-check-input'}),
            'data_indicacao_nao_renova': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'nota_ultimo_contrato': forms.TextInput(attrs={'class': 'form-control'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ContratoMilitarForm(forms.ModelForm):
    class Meta:
        model = ContratoMilitar
        fields = [
            'data_inicio_manual',
            'declaracao_ok',
            'fav_ok',
            'publicacao_os_ok',
            'numero_ordem_servico',
            'data_interrupcao',
            'observacoes',
        ]
        widgets = {
            'data_inicio_manual': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
            'declaracao_ok': forms.CheckboxInput(attrs={'class': 'form-check-input gc-check-input'}),
            'fav_ok': forms.CheckboxInput(attrs={'class': 'form-check-input gc-check-input'}),
            'publicacao_os_ok': forms.CheckboxInput(attrs={'class': 'form-check-input gc-check-input'}),
            'numero_ordem_servico': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
            'data_interrupcao': forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
        }

    def clean(self):
        cleaned = super().clean()
        contrato = self.instance
        inicio = cleaned.get('data_inicio_manual')
        if not contrato.pk:
            return cleaned
        gestao = contrato.gestao_contratual
        anteriores = gestao.contratos.filter(ordem_visualizacao__lt=contrato.ordem_visualizacao)
        anterior = anteriores.order_by('ordem_visualizacao', 'id').last()
        minimo = (anterior.fim_visual + timedelta(days=1)) if anterior else gestao._inicio_primeiro_regime()
        if contrato.regime == 'RCE' and contrato.numero_contrato == 1 and gestao.data_inicio_rce:
            minimo = max(minimo, gestao.data_inicio_rce) if minimo else gestao.data_inicio_rce
        inicio = inicio or minimo
        if not inicio:
            return cleaned
        if minimo and inicio < minimo:
            self.add_error('data_inicio_manual', 'O início não pode ser anterior ao início previsto nem sobrepor o contrato anterior.')
        fim = gestao._calcular_fim_contrato(inicio, contrato.duracao_anos, contrato.duracao_meses, contrato.duracao_dias)
        fim += timedelta(days=contrato.total_dias_intervalos)
        interrupcao = cleaned.get('data_interrupcao')
        if interrupcao:
            if not inicio <= interrupcao <= fim:
                self.add_error('data_interrupcao', 'A interrupção tem de estar dentro das datas do contrato.')
            fim = min(fim, interrupcao)
        # Verifica também os contratos seguintes, cujas datas automáticas vão mudar.
        seguintes = gestao.contratos.filter(ordem_visualizacao__gt=contrato.ordem_visualizacao).prefetch_related('intervalos')
        cadeia = [(contrato, inicio, fim)]
        for seguinte in seguintes:
            inicio_seguinte = seguinte.data_inicio_manual or (fim + timedelta(days=1))
            if seguinte.regime == 'RCE' and seguinte.numero_contrato == 1 and gestao.data_inicio_rce:
                inicio_seguinte = seguinte.data_inicio_manual or gestao.data_inicio_rce
            if inicio_seguinte <= fim:
                self.add_error('data_inicio_manual', f'A alteração sobrepõe o início do {seguinte.designacao_curta}.')
                break
            fim = gestao._calcular_fim_contrato(inicio_seguinte, seguinte.duracao_anos, seguinte.duracao_meses, seguinte.duracao_dias)
            fim += timedelta(days=seguinte.total_dias_intervalos)
            if seguinte.data_interrupcao:
                if not inicio_seguinte <= seguinte.data_interrupcao <= fim:
                    self.add_error('data_inicio_manual', f'A alteração invalida a interrupção do {seguinte.designacao_curta}.')
                fim = min(fim, seguinte.data_interrupcao)
            cadeia.append((seguinte, inicio_seguinte, fim))
        for item, inicio_item, fim_item in cadeia:
            for intervalo in item.intervalos.all():
                if intervalo.data_inicio < inicio_item or intervalo.data_inicio > fim_item:
                    self.add_error('data_inicio_manual', f'A alteração invalida um intervalo do {item.designacao_curta}.')
        return cleaned


class ContratoMilitarIntervaloForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.contrato = kwargs.pop('contrato', None)
        super().__init__(*args, **kwargs)

    class Meta:
        model = ContratoMilitarIntervalo
        fields = ['data_inicio', 'data_fim', 'observacoes']
        widgets = {
            'data_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'data_fim': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()

        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')

        if not data_inicio or not data_fim:
            return cleaned_data

        if data_fim < data_inicio:
            raise forms.ValidationError(
                'A data de fim do intervalo não pode ser anterior à data de início.'
            )

        if not self.contrato:
            return cleaned_data

        contrato_inicio = self.contrato.data_inicio
        contrato_fim_atual = self.contrato.fim_visual

        if not contrato_inicio or not contrato_fim_atual:
            raise forms.ValidationError(
                'Não foi possível validar o intervalo porque o contrato não tem datas válidas.'
            )

        if data_inicio < contrato_inicio or data_inicio > contrato_fim_atual:
            raise forms.ValidationError(
                f'A data de início do intervalo tem de estar entre {contrato_inicio.strftime("%d/%m/%Y")} '
                f'e {contrato_fim_atual.strftime("%d/%m/%Y")} (fim atual do contrato).'
            )

        return cleaned_data


from django import forms
from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao, SituacoesAtuais
from modulos.pessoas.vinculadas.models import PessoaVinculadaColocacaoGeral


class PessoaVinculadaSituacaoAtualEmMassaForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaIdentificacao
        fields = ['situacao_atual']
        widgets = {
            'situacao_atual': forms.Select(attrs={
                'class': 'form-control',
                'autocomplete': 'off',
            }),
        }
        labels = {
            'situacao_atual': 'Situação Atual',
        }


class PessoaVinculadaColocacaoGeralModalForm(PessoaVinculadaColocacaoGeralForm):
    class Meta(PessoaVinculadaColocacaoGeralForm.Meta):
        model = PessoaVinculadaColocacaoGeral
        fields = [
            'unidade_estabelecimento_orgao',
            'data_colocacao_unidade_estabelecimento_orgao',
            'ordem_servico_colocacao_unidade_estabelecimento_orgao',
            'subunidade',
            'data_colocacao_btm',
            'ordem_servico_colocacao_btm',
            'data_colocacao_subunidade',
            'ordem_servico_colocacao_subunidade',
            'gmp',
            'agps',
            'cmd_seccmd',
            'cenge',
            'compge_cmd_seccmd',
            'compge_pel1',
            'compge_pel2',
            'compge_pel3',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for nome, field in self.fields.items():
            widget = field.widget

            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.update({
                    'class': 'form-check-input'
                })
            else:
                classes = widget.attrs.get('class', '')
                widget.attrs['class'] = f'{classes} form-control'.strip()
                widget.attrs['autocomplete'] = 'off'


from django import forms
from django.forms import inlineformset_factory

from modulos.pessoas.vinculadas.models import (
    PessoaVinculadaHorarioCivis,
    PessoaVinculadaHorarioCivisPeriodo,
)


class PessoaVinculadaHorarioCivisForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaHorarioCivis
        fields = [
            'modalidade',
            'data_inicio',
            'data_fim',
            'ordem_servico',
        ]
        widgets = {
            'modalidade': forms.Select(attrs={
                'class': 'form-control',
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control campo-data-horario-civil',
                'autocomplete': 'off',
                'placeholder': 'dd/mm/aaaa',
            }, format='%d/%m/%Y'),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control campo-data-horario-civil',
                'autocomplete': 'off',
                'placeholder': 'dd/mm/aaaa',
            }, format='%d/%m/%Y'),
            'ordem_servico': forms.TextInput(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, **kwargs):
        self.user_civil = kwargs.pop('user_civil', None)
        super().__init__(*args, **kwargs)

        self.fields['data_inicio'].input_formats = ['%d/%m/%Y', '%Y-%m-%d']
        self.fields['data_fim'].input_formats = ['%d/%m/%Y', '%Y-%m-%d']

    def clean(self):
        cleaned_data = super().clean()

        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')

        if data_inicio and data_fim and data_inicio > data_fim:
            raise forms.ValidationError("A Data de Início não pode ser maior que a Data de Fim.")

        if self.user_civil and data_inicio and data_fim:
            qs = PessoaVinculadaHorarioCivis.objects.exclude(id=self.instance.id).filter(
                user=self.user_civil,
                data_inicio__lte=data_fim,
                data_fim__gte=data_inicio
            )

            if qs.exists():
                raise forms.ValidationError("Já existe um horário registado para esta pessoa dentro deste período.")

        return cleaned_data


class PessoaVinculadaHorarioCivisPeriodoForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaHorarioCivisPeriodo
        fields = [
            'hora_inicio',
            'hora_fim',
        ]
        widgets = {
            'hora_inicio': forms.TimeInput(attrs={
                'class': 'form-control campo-hora-horario-civil',
                'autocomplete': 'off',
            }, format='%H:%M'),
            'hora_fim': forms.TimeInput(attrs={
                'class': 'form-control campo-hora-horario-civil',
                'autocomplete': 'off',
            }, format='%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['hora_inicio'].input_formats = ['%H:%M']
        self.fields['hora_fim'].input_formats = ['%H:%M']

    def clean(self):
        cleaned_data = super().clean()

        hora_inicio = cleaned_data.get('hora_inicio')
        hora_fim = cleaned_data.get('hora_fim')

        if hora_inicio and hora_fim and hora_inicio >= hora_fim:
            raise forms.ValidationError("A Hora de Início tem de ser menor que a Hora de Fim.")

        return cleaned_data


PessoaVinculadaHorarioCivisPeriodoFormSet = inlineformset_factory(
    PessoaVinculadaHorarioCivis,
    PessoaVinculadaHorarioCivisPeriodo,
    form=PessoaVinculadaHorarioCivisPeriodoForm,
    extra=2,
    can_delete=True,
    min_num=1,
    validate_min=True
)


class PessoaAutorizadoraChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.nim_posto_forma_arma_nome


class PessoaVinculadaPedidoAutorizacaoForm(forms.ModelForm):
    quem_autoriza = PessoaAutorizadoraChoiceField(
        queryset=PessoaVinculada.objects.none(),
        label='Quem autoriza',
        empty_label='Selecione a entidade responsável...',
        widget=forms.Select(attrs={'class': 'form-control pa-autorizador-select-native'}),
    )

    class Meta:
        model = PessoaVinculadaPedidosAutorizacao
        fields = ['tipo', 'descricao', 'data_hora_inicio', 'data_hora_fim', 'quem_autoriza']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'maxlength': 255,
                'rows': 5,
                'placeholder': 'Descreva de forma clara o motivo e o âmbito da autorização solicitada...',
            }),
            'data_hora_inicio': forms.DateTimeInput(
                attrs={'class': 'form-control pa-datetimepicker', 'autocomplete': 'off'},
                format='%d/%m/%Y %H:%M'),
            'data_hora_fim': forms.DateTimeInput(
                attrs={'class': 'form-control pa-datetimepicker', 'autocomplete': 'off'},
                format='%d/%m/%Y %H:%M'),
        }

    def __init__(self, *args, **kwargs):
        utilizador = kwargs.pop('utilizador', None)
        super().__init__(*args, **kwargs)
        self.fields['tipo'].queryset = TiposPedidosAutorizacao.objects.filter(ativa=True)
        self.fields['quem_autoriza'].queryset = PessoaVinculada.objects.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        ).filter(
            Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
            Q(user__pessoa_vinculada_identificacao__em_formacao=False)
        ).select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_carreira_qualificacao',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        ).distinct().order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        if self.instance and self.instance.pk and self.instance.quem_autoriza_id:
            try:
                self.initial['quem_autoriza'] = self.instance.quem_autoriza.pessoa_vinculada.pk
            except PessoaVinculada.DoesNotExist:
                pass
        self.fields['data_hora_inicio'].input_formats = ['%d/%m/%Y %H:%M', '%Y-%m-%dT%H:%M']
        self.fields['data_hora_fim'].input_formats = ['%d/%m/%Y %H:%M', '%Y-%m-%dT%H:%M']

    def clean_quem_autoriza(self):
        pessoa = self.cleaned_data['quem_autoriza']
        return pessoa.user


class SubunidadePedidoAutorizacaoForm(PessoaVinculadaPedidoAutorizacaoForm):
    militar = PessoaAutorizadoraChoiceField(
        queryset=PessoaVinculada.objects.none(), label='Pessoa Vinculada',
        empty_label='Selecione a Pessoa Vinculada...',
        widget=forms.Select(attrs={'class': 'form-control pa-autorizador-select-native'}),
    )

    def __init__(self, *args, pessoas, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['militar'].queryset = pessoas
        if self.instance.pk:
            self.initial['militar'] = pessoas.filter(
                user_id=self.instance.quem_pede_autorizacao_id
            ).values_list('pk', flat=True).first()

    def save(self, commit=True):
        self.instance.quem_pede_autorizacao = self.cleaned_data['militar'].user
        return super().save(commit=commit)
