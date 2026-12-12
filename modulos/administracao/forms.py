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


# SITUAÇÕES DIÁRIAS INDIVIDUAIS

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
            'registo_contagens_consumos',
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


# IMPEDIMENTOS/FUNÇÕES/CARGOS (catálogo)

from django.db.models import Q  # noqa: E402
from modulos.administracao.models import DependenciasInternas, ImpedimentoFuncaoCargo  # noqa: E402


class ImpedimentoFuncaoCargoForm(forms.ModelForm):
    class Meta:
        model = ImpedimentoFuncaoCargo
        fields = ['dependencia', 'tipo', 'nome', 'chefe_servico', 'observacoes', 'ordem']
        widgets = {
            'dependencia': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'chefe_servico': forms.Select(attrs={'class': 'form-select js-select2', 'data-placeholder': 'Pesquisar por NIM, posto ou nome...'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nome'].required = True
        self.fields['dependencia'].queryset = DependenciasInternas.objects.order_by('ordem')
        self.fields['dependencia'].empty_label = '— Sem dependência —'
        self.fields['tipo'].choices = [('', '—')] + list(ImpedimentoFuncaoCargo.TIPO)
        filtro = Q(
            pessoa_vinculada__conta_administrativa=False,
            pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
        )
        if self.instance.chefe_servico_id:
            filtro |= Q(pk=self.instance.chefe_servico_id)
        chefe = self.fields['chefe_servico']
        chefe.queryset = (
            User.objects.filter(filtro).distinct()
            .select_related(
                'pessoa_vinculada',
                'pessoa_vinculada_identificacao__posto_categoria_civil',
                'pessoa_vinculada_identificacao__forma_prestacao_servico',
                'pessoa_vinculada_carreira_qualificacao__arma_servico',
            )
            .order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'username')
        )
        chefe.empty_label = '— Sem chefe de serviço —'
        chefe.label_from_instance = lambda u: (
            u.pessoa_vinculada.nim_posto_forma_arma_nome_completo if hasattr(u, 'pessoa_vinculada') else u.username
        )
