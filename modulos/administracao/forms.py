from django import forms
from modulos.pessoas.vinculadas.models import *
from modulos.alimentacao.models import *
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import UserChangeForm, PasswordChangeForm
from gesru import settings


# PESSOAS

class UserForm(forms.ModelForm):
    username = forms.CharField(required=True, label='Nome de Utilizador/ NIM', max_length=8)
    role = forms.ModelMultipleChoiceField(required=False, queryset=Group.objects.all().order_by('name'),
                                          widget=forms.CheckboxSelectMultiple,
                                          label='Grupo(s) de Segurança')
    password = forms.CharField(max_length=20, label='Password', initial="Porto123#", disabled=True)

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
    role = forms.ModelMultipleChoiceField(required=False, queryset=Group.objects.all().order_by('name'), widget=forms.CheckboxSelectMultiple, label='Grupo(s) de Segurança')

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
            'conta_administrativa',
        ]


class PessoaVinculadaIdentificacaoForm(forms.ModelForm):
    data_inicio_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                           widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                           label='Data de Início da Situação Atual')
    data_fim_situacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                        widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                        label='Data de Fim da Situação Atual')
    data_posto_categoria_civil = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                                 label='Data da Promoção')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label='Observações')

    class Meta:
        model = PessoaVinculadaIdentificacao
        fields = [
            'user',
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
        fields = [
            'user',
            'foto',
        ]


class PessoaVinculadaFiliacaoForm(forms.ModelForm):
    data_nascimento_pai = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                          widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                          label='Data de Nascimento do Pai')
    data_nascimento_mae = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                          widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                          label='Data de Nascimento da Mãe')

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
    data_nascimento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                      widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                      label='Data de Nascimento')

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
    data_inicio = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Data de Início')

    class Meta:
        model = PessoaVinculadaEstadoCivil
        fields = [
            'user',
            'estado_civil',
            'data_inicio',
            'nome_conjuge',
        ]


class PessoaVinculadaDescendentesForm(forms.ModelForm):
    data_nascimento = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                      widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                      label='Data de Nascimento')
    data_obito = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                 widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                 label='Data de Óbito')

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


class PessoaVinculadaColocacaoGeralForm(forms.ModelForm):
    data_colocacao_unidade_estabelecimento_orgao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    data_colocacao_btm = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data colocação no BTm (se aplicável)')
    data_colocacao_subunidade = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    ordem_servico_colocacao_unidade_estabelecimento_orgao = forms.CharField(required=False, label='Nº da OS')
    ordem_servico_colocacao_subunidade = forms.CharField(required=False, label='Nº da OS')
    ordem_servico_colocacao_btm = forms.CharField(required=False, label='Nº da OS')

    class Meta:
        model = PessoaVinculadaColocacaoGeral
        fields = [
            'user',
            'unidade_estabelecimento_orgao',
            'data_colocacao_unidade_estabelecimento_orgao',
            'ordem_servico_colocacao_unidade_estabelecimento_orgao',
            'subunidade',
            'cmd_seccmd',
            'data_colocacao_subunidade',
            'ordem_servico_colocacao_subunidade',
            'data_colocacao_btm',
            'ordem_servico_colocacao_btm',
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
            'qualificacao_oficial_rc_rv',
            'qualificacao_sargento_rc_rv',
            'qualificacao_praca_rc_rv',
        ]


# SITUAÇÕES DIÁRIAS INDIVIDUAIS

class PessoaVinculadaSituacaoDiariaIndividualForm(forms.ModelForm):
    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = [
            'user',
            'situacao_diaria',
            'data_hora_inicio',
            'data_hora_fim',
            'observacoes',
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
        }


# ALIMENTAÇÃO

# SEMANAS

class AlimentacaoSemanasForm(forms.ModelForm):
    data_inicio = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Data de Início')
    data_fim = forms.DateField(input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Data de Fim')

    class Meta:
        model = AlimentacaoSemanas
        fields = [
            'data_inicio',
            'data_fim',
            'ativa',
            'validacao',
        ]


# ESCALAS DE SERVIÇO

class EscalasServicoUnidadeForm(forms.ModelForm):
    class Meta:
        model = EscalasServicoUnidade
        fields = [
            'codigo',
            'ordem',
            'escala',
            'estado',
        ]


class EscalasServicoExternoForm(forms.ModelForm):
    class Meta:
        model = EscalasServicoExterno
        fields = [
            'codigo',
            'ordem',
            'escala',
            'estado',
        ]


class ControloSemanasSubunidadesCCSForm(forms.ModelForm):
    subunidade = "CCS"

    class Meta:
        model = ControloSemanasSubunidades
        fields = [
            'subunidade',
            'semana_1',
            'semana_2',
            'semana_3',
            'semana_4',
            'semana_5',
            'semana_6',
            'semana_7',
            'semana_8',
            'semana_9',
            'semana_10',
            'semana_11',
            'semana_12',
            'semana_13',
            'semana_14',
            'semana_15',
            'semana_16',
            'semana_17',
            'semana_18',
            'semana_19',
            'semana_20',
            'semana_21',
            'semana_22',
            'semana_23',
            'semana_24',
            'semana_25',
            'semana_26',
            'semana_27',
            'semana_28',
            'semana_29',
            'semana_30',
            'semana_31',
            'semana_32',
            'semana_33',
            'semana_34',
            'semana_35',
            'semana_36',
            'semana_37',
            'semana_38',
            'semana_39',
            'semana_40',
            'semana_41',
            'semana_42',
            'semana_43',
            'semana_44',
            'semana_45',
            'semana_46',
            'semana_47',
            'semana_48',
            'semana_49',
            'semana_50',
            'semana_51',
            'semana_52',
            'semana_53',
        ]


class ControloSemanasSubunidadesCompGEForm(forms.ModelForm):
    class Meta:
        model = ControloSemanasSubunidades
        fields = [
            'subunidade',
            'semana_1',
            'semana_2',
            'semana_3',
            'semana_4',
            'semana_5',
            'semana_6',
            'semana_7',
            'semana_8',
            'semana_9',
            'semana_10',
            'semana_11',
            'semana_12',
            'semana_13',
            'semana_14',
            'semana_15',
            'semana_16',
            'semana_17',
            'semana_18',
            'semana_19',
            'semana_20',
            'semana_21',
            'semana_22',
            'semana_23',
            'semana_24',
            'semana_25',
            'semana_26',
            'semana_27',
            'semana_28',
            'semana_29',
            'semana_30',
            'semana_31',
            'semana_32',
            'semana_33',
            'semana_34',
            'semana_35',
            'semana_36',
            'semana_37',
            'semana_38',
            'semana_39',
            'semana_40',
            'semana_41',
            'semana_42',
            'semana_43',
            'semana_44',
            'semana_45',
            'semana_46',
            'semana_47',
            'semana_48',
            'semana_49',
            'semana_50',
            'semana_51',
            'semana_52',
            'semana_53',
        ]


class ControloSemanasSubunidadesBTmCCSForm(forms.ModelForm):
    class Meta:
        model = ControloSemanasSubunidades
        fields = [
            'subunidade',
            'semana_1',
            'semana_2',
            'semana_3',
            'semana_4',
            'semana_5',
            'semana_6',
            'semana_7',
            'semana_8',
            'semana_9',
            'semana_10',
            'semana_11',
            'semana_12',
            'semana_13',
            'semana_14',
            'semana_15',
            'semana_16',
            'semana_17',
            'semana_18',
            'semana_19',
            'semana_20',
            'semana_21',
            'semana_22',
            'semana_23',
            'semana_24',
            'semana_25',
            'semana_26',
            'semana_27',
            'semana_28',
            'semana_29',
            'semana_30',
            'semana_31',
            'semana_32',
            'semana_33',
            'semana_34',
            'semana_35',
            'semana_36',
            'semana_37',
            'semana_38',
            'semana_39',
            'semana_40',
            'semana_41',
            'semana_42',
            'semana_43',
            'semana_44',
            'semana_45',
            'semana_46',
            'semana_47',
            'semana_48',
            'semana_49',
            'semana_50',
            'semana_51',
            'semana_52',
            'semana_53',
        ]


class ControloSemanasSubunidadesBTmCTmForm(forms.ModelForm):
    class Meta:
        model = ControloSemanasSubunidades
        fields = [
            'subunidade',
            'semana_1',
            'semana_2',
            'semana_3',
            'semana_4',
            'semana_5',
            'semana_6',
            'semana_7',
            'semana_8',
            'semana_9',
            'semana_10',
            'semana_11',
            'semana_12',
            'semana_13',
            'semana_14',
            'semana_15',
            'semana_16',
            'semana_17',
            'semana_18',
            'semana_19',
            'semana_20',
            'semana_21',
            'semana_22',
            'semana_23',
            'semana_24',
            'semana_25',
            'semana_26',
            'semana_27',
            'semana_28',
            'semana_29',
            'semana_30',
            'semana_31',
            'semana_32',
            'semana_33',
            'semana_34',
            'semana_35',
            'semana_36',
            'semana_37',
            'semana_38',
            'semana_39',
            'semana_40',
            'semana_41',
            'semana_42',
            'semana_43',
            'semana_44',
            'semana_45',
            'semana_46',
            'semana_47',
            'semana_48',
            'semana_49',
            'semana_50',
            'semana_51',
            'semana_52',
            'semana_53',
        ]


class ControloSemanasSubunidadesBTmCTmApForm(forms.ModelForm):
    class Meta:
        model = ControloSemanasSubunidades
        fields = [
            'subunidade',
            'semana_1',
            'semana_2',
            'semana_3',
            'semana_4',
            'semana_5',
            'semana_6',
            'semana_7',
            'semana_8',
            'semana_9',
            'semana_10',
            'semana_11',
            'semana_12',
            'semana_13',
            'semana_14',
            'semana_15',
            'semana_16',
            'semana_17',
            'semana_18',
            'semana_19',
            'semana_20',
            'semana_21',
            'semana_22',
            'semana_23',
            'semana_24',
            'semana_25',
            'semana_26',
            'semana_27',
            'semana_28',
            'semana_29',
            'semana_30',
            'semana_31',
            'semana_32',
            'semana_33',
            'semana_34',
            'semana_35',
            'semana_36',
            'semana_37',
            'semana_38',
            'semana_39',
            'semana_40',
            'semana_41',
            'semana_42',
            'semana_43',
            'semana_44',
            'semana_45',
            'semana_46',
            'semana_47',
            'semana_48',
            'semana_49',
            'semana_50',
            'semana_51',
            'semana_52',
            'semana_53',
        ]


class PessoaNaoVinculadaForm(forms.ModelForm):
    nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Nome')
    apelido_em_uso = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Apelido em Uso')

    class Meta:
        model = PessoaNaoVinculada
        fields = [
            'nome',
            'apelido_em_uso',
            'genero',
            'situacao_geral_temp',
            'situacao_geral',
            'nim',
            'funcao_cargo',
            'posto_categoria_civil',
            'categoria_militar',
            'extensao_posto',
            'unidade_estabelecimento_orgao',
            'pronome_tratamento',
            'distrito',
            'concelho',
            'morada',
            'codigo_postal',
            'freguesia',
            'localidade',
            'numero_telemovel',
            'codigo_antiguidade',
            'ativo',
            'foto',
            'chefe_da_bmp',
        ]


class PessoaVinculadaReserva10Form(forms.ModelForm):
    class Meta:
        model = Reserva10
        fields = [
            'user',
            'barcode',
        ]


class AlertaForm(forms.ModelForm):
    cor = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control cp_alertas colorpicker-element', 'style': 'width: 180px;'}), label='Cor')

    class Meta:
        model = Alertas
        fields = [
            'tipo',
            'descricao',
            'dia_de_inicio',
            'dia_de_fim',
            'data_hora_inicio',
            'data_hora_fim',
            'hora_inicio',
            'hora_fim',
            'cor',
            'seg',
            'ter',
            'qua',
            'qui',
            'sex',
            'sab',
            'dom',
        ]


class ValorKmVAPForm(forms.ModelForm):
    class Meta:
        model = ValorKmVAP
        fields = [
            'ordem',
            'motivo',
            'motivo_codigo',
            'percentagem',
            'valor',
        ]


class EscalasServicoForm(forms.ModelForm):
    class Meta:
        model = EscalasServico
        fields = [
            'ordem',
            'tipo_servico',
            'nome',
            'abreviatura',
            'total_efetivo',
            'ativa',
            'espelho_os',
            'infoboard',
            'infoboard_posicao',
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


class ArtigosPassaportesForm(forms.ModelForm):
    APLICAVEL_A = (
        ("Militares", "Militares"),
        ("Civis", "Civis"),
        ("Militares/Civis", "Militares/Civis"),
    )
    OBSERVACOES = (
        ("Artigo referidos a toque de ordem do dia útil anterior",
         "Artigo referidos a toque de ordem do dia útil anterior"),
        ("Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)",
         "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)"),
        ("Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)",
         "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)"),
    )
    ORDENACAO_NO_SITE = (
        ("Anulado", "Anulado"),
        ("Licença - Para férias", "Licença - Para férias"),
        ("Licença - Por mérito", "Licença - Por mérito"),
        ("Licença - De junta médica", "Licença - De junta médica"),
        ("Licença - Por falecimento de familiar", "Licença - Por falecimento de familiar"),
        ("Licença - Por casamento", "Licença - Por casamento"),
        ("Licença - Registada", "Licença - Registada"),
        ("Licença - Proteção na parentalidade", "Licença - Proteção na parentalidade"),
        ("Licença - Por motivo de transferência", "Licença - Por motivo de transferência"),
        ("Licença - Para estudos", "Licença - Para estudos"),
        ("Licença - Especial", "Licença - Especial"),
        ("Licença - Ilimitada", "Licença - Ilimitada"),
        ("Licença - Outras", "Licença - Outras"),
        ("Dispensa", "Dispensa"),
        ("Convalescença - Domicílio", "Convalescença - Domicílio"),
        ("CIT", "CIT"),
    )

    aplicavel_a = forms.ChoiceField(choices=APLICAVEL_A, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Aplicável:")
    codigo_artigo = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control', 'onkeyup': 'this.value = this.value.toUpperCase();'}), label='Código Interno')
    tipo = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Descrição")
    observacoes = forms.ChoiceField(choices=OBSERVACOES, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Observações")
    artigo = forms.CharField(required=True, widget=forms.TextInput(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Artigo")
    ordenacao_site = forms.ChoiceField(choices=ORDENACAO_NO_SITE, required=True, widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'form-control'}), label="Ordenação no GesRU")
    anulado = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput(attrs={'autocomplete': 'off'}), label="Anulado")

    class Meta:
        model = ArtigosPassaportes
        fields = [
            'aplicavel_a',
            'codigo_artigo',
            'tipo',
            'observacoes',
            'artigo',
            'ordenacao_site',
            'anulado',
        ]


from datetime import date, datetime
from django import forms
from .models import EscalasServicoRegistoEscala


class EscalasServicoRegistoEscalaForm(forms.ModelForm):
    class Meta:
        model = EscalasServicoRegistoEscala
        fields = ['dia', 'tipo_escala', 'saiu_os', 'efetivado', 'numero_os', 'observacoes']
        widgets = {
            'dia': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_data_livro_escala',
                'autocomplete': 'off',
            }),
            'tipo_escala': forms.Select(
                attrs={'class': 'form-control', 'id': 'id_tipo_escala'},
                choices=[('A', 'A'), ('B', 'B')]
            ),
            'saiu_os': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'efetivado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'numero_os': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ✅ Mantém tudo o que já tinhas (data e display_dia)
        if not self.initial.get('dia'):
            if self.instance and self.instance.dia:
                self.initial['dia'] = self.instance.dia.strftime("%d/%m/%Y")
            else:
                self.initial['dia'] = date.today().strftime("%d/%m/%Y")

        valor_inicial = self.initial.get('dia')
        if valor_inicial:
            self.fields['dia'].widget.attrs['value'] = valor_inicial

        if self.instance and getattr(self.instance, 'pk', None):
            self.fields['dia'].widget = forms.HiddenInput()
            data_obj = self.instance.dia
            dias_semana = [
                "Segunda-Feira", "Terça-Feira", "Quarta-Feira",
                "Quinta-Feira", "Sexta-Feira", "Sábado", "Domingo"
            ]
            meses_pt = [
                "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
            ]
            self.display_dia = (
                f"{dias_semana[data_obj.weekday()]}, "
                f"{data_obj.day} de {meses_pt[data_obj.month - 1]} de {data_obj.year}"
            )
        else:
            self.display_dia = None

    def clean_dia(self):
        """Converte dd/mm/yyyy em objeto date, e evita duplicados se for criação."""
        data_txt = self.cleaned_data.get('dia')
        if not data_txt:
            raise forms.ValidationError("A data é obrigatória.")

        if isinstance(data_txt, str):
            try:
                data_obj = datetime.strptime(data_txt, "%d/%m/%Y").date()
            except ValueError:
                raise forms.ValidationError("Formato de data inválido. Usa DD/MM/AAAA.")
        else:
            data_obj = data_txt

        if not self.instance.pk and EscalasServicoRegistoEscala.objects.filter(dia=data_obj).exists():
            raise forms.ValidationError(f"Já existe um registo para o dia {data_obj.strftime('%d/%m/%Y')}.")

        return data_obj

    def clean(self):
        """Validação combinada entre campos."""
        cleaned_data = super().clean()
        efetivado = cleaned_data.get("efetivado")
        numero_os = (cleaned_data.get("numero_os") or "").strip()  # ✅ seguro mesmo se for None

        if efetivado and not numero_os:
            self.add_error("numero_os", "Tem de colocar o n.º da O.S.")
        return cleaned_data


class EscalasServicoRegistoEscalaItemForm(forms.ModelForm):
    class Meta:
        model = EscalasServicoRegistoEscalaItem
        fields = [
            'efetivo',
            'pt_pd',
            'efetivo_pt_pd',
            'reserva',
            'efetivo_inopinado'
        ]
        widgets = {
            'efetivo': forms.TextInput(attrs={'class': 'form-control'}),
            'pt_pd': forms.TextInput(attrs={'class': 'form-control'}),
            'efetivo_pt_pd': forms.TextInput(attrs={'class': 'form-control'}),
            'reserva': forms.TextInput(attrs={'class': 'form-control'}),
            'efetivo_inopinado': forms.TextInput(attrs={'class': 'form-control'}),
        }


# forms.py
class EfetivoInopinadoControloForm(forms.ModelForm):
    class Meta:
        model = EfetivoInopinadoControlo
        fields = ['lancado_em_os', 'data_os', 'numero_os']
        widgets = {
            'lancado_em_os': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_lancado_em_os'}),
            'data_os': forms.DateInput(format='%d/%m/%Y', attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'numero_os': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_numero_os'}),
        }
    def clean(self):
        cleaned = super().clean()
        lancado = cleaned.get('lancado_em_os')
        data_os = cleaned.get('data_os')
        numero_os = (cleaned.get('numero_os') or '').strip()

        # Se marcar como lançado, obriga a data + n.º O.S.
        if lancado:
            if not data_os:
                self.add_error('data_os', 'Indique a data da O.S.')
            if not numero_os:
                self.add_error('numero_os', 'Indique o n.º da O.S.')
        # Guarda o n.º O.S. normalizado
        cleaned['numero_os'] = numero_os
        return cleaned
