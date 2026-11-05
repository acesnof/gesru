from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import Group
from modulos.administracao.models import OrganizacaoGruposSeguranca
from modulos.administracao.forms import UserEditForm as ContaEditForm, ChangePasswordForm as ContaPasswordForm

from modulos.gestao.forms import (
    PessoaVinculadaColocacaoGeralForm,
    PessoaVinculadaIdentificacaoSecPesForm,
)


class AntiguidadeRelativaMassaForm(forms.Form):
    codigo_antiguidade_relativa = forms.DecimalField(
        max_digits=6, decimal_places=3, localize=True,
        label='Código de antiguidade relativa',
    )


class PermissoesListaGlobalForm(ContaEditForm):
    desbloquear_nim = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, pode_grupos=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop('password', None)
        desbloqueado = self.is_bound and self.data.get(self.add_prefix('desbloquear_nim')) == '1'
        self.fields['username'].disabled = not desbloqueado
        self.fields['username'].widget.attrs['data-pv-nim-original'] = self.instance.username
        self.fields['username'].widget.attrs.update({'class': 'pv-ed-input', 'autocomplete': 'off'})
        self.fields['role'].disabled = not pode_grupos
        if pode_grupos:
            self.fields['role'].queryset = self.fields['role'].queryset.filter(
                pk__in=OrganizacaoGruposSeguranca.objects.values('grupos_seguranca'),
            )

    def clean_role(self):
        selecionados = self.cleaned_data['role']
        if self.fields['role'].disabled:
            return selecionados
        # Hidden groups are outside this modal's editable scope.
        preservados = self.instance.groups.exclude(pk__in=self.fields['role'].queryset.values('pk'))
        return Group.objects.filter(pk__in=[*selecionados.values_list('pk', flat=True), *preservados.values_list('pk', flat=True)])


class PasswordListaGlobalForm(ContaPasswordForm):
    confirmar_password = forms.CharField(
        label='Confirmar password', max_length=20,
        widget=forms.PasswordInput(attrs={'class': 'pv-ed-input', 'autocomplete': 'new-password'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].widget.attrs.update({'class': 'pv-ed-input', 'autocomplete': 'new-password'})

    def clean_password(self):
        password = self.cleaned_data['password']
        validate_password(password, self.instance)
        return password

    def clean(self):
        dados = super().clean()
        if dados.get('password') and dados.get('confirmar_password') and dados['password'] != dados['confirmar_password']:
            self.add_error('confirmar_password', 'As passwords não coincidem.')
        return dados

    def save(self):
        # Unlike the legacy form, never save the plaintext intermediate value.
        self.instance.set_password(self.cleaned_data['password'])
        self.instance.save(update_fields=['password'])
        return self.instance


class ApagarContaListaGlobalForm(forms.Form):
    confirmar_conta = forms.BooleanField(label='Confirmo que esta é a conta que pretendo apagar.')
    confirmar_dados = forms.BooleanField(label='Compreendo que os dados associados à conta também serão apagados.')
    confirmar_definitivo = forms.BooleanField(label='Confirmo que pretendo apagar definitivamente esta conta.')


class EdicaoListaGlobalMixin:
    """Reuse personnel validation with scoped widgets for AJAX dialogs."""

    def __init__(self, *args, opcoes_dependentes=False, **kwargs):
        super().__init__(*args, **kwargs)
        # The person is determined by the URL, never by a hidden user field.
        self.fields.pop('user', None)
        self.dependencias = {}
        self.opcoes_dependentes = {}
        if opcoes_dependentes:
            self.data = self.data.copy()
        for nome, field in self.fields.items():
            if isinstance(field, forms.DateField):
                field.input_formats = ['%Y-%m-%d', *field.input_formats]
                field.widget = forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})
            elif isinstance(field, forms.ModelChoiceField):
                # Smart Selects binds on document.ready; a dialog loaded later
                # uses our scoped AJAX handler and the same model dependencies.
                field.widget = forms.Select()
                field.widget.choices = field.choices
            if nome == 'observacoes':
                field.widget = forms.Textarea(attrs={'rows': 3})
            field.widget.attrs['class'] = 'pv-ed-checkbox' if isinstance(field.widget, forms.CheckboxInput) else 'pv-ed-input'
            field.widget.attrs['autocomplete'] = 'off'

        # Model order is topological: posto is resolved before its dependents.
        for model_field in self._meta.model._meta.fields:
            nome = model_field.name
            pai = getattr(model_field, 'chained_field', None)
            if nome not in self.fields or not pai:
                continue
            self._dependencia(
                nome, pai, model_field.chained_model_field,
                getattr(model_field, 'auto_choose', False), opcoes_dependentes,
            )

    def _dependencia(self, nome, pai, campo_filtro, auto_choose, resolver):
        field = self.fields[nome]
        self.dependencias[nome] = pai
        field.widget.attrs['data-pv-chain-parent'] = self.add_prefix(pai)
        valor_pai = self.data.get(self.add_prefix(pai)) if self.is_bound else self.initial.get(pai)
        if valor_pai and str(valor_pai).isdecimal():
            field.queryset = field.queryset.filter(**{campo_filtro: valor_pai}).distinct()
        else:
            field.queryset = field.queryset.none()
        field.widget.choices = field.choices
        if resolver:
            opcoes = [{'value': str(obj.pk), 'label': field.label_from_instance(obj), 'abreviatura': getattr(obj, 'abreviatura', '') or ''} for obj in field.queryset]
            atual = str(self.data.get(self.add_prefix(nome), ''))
            if atual not in {opcao['value'] for opcao in opcoes}:
                atual = opcoes[0]['value'] if auto_choose and len(opcoes) == 1 else ''
            self.data[self.add_prefix(nome)] = atual
            self.opcoes_dependentes[self.add_prefix(nome)] = {'options': opcoes, 'value': atual}

    def secoes(self):
        return [
            {'titulo': titulo, 'descricao': descricao, 'campos': [self[nome] for nome in campos]}
            for titulo, descricao, campos in self.grupos
        ]


class IdentificacaoListaGlobalForm(EdicaoListaGlobalMixin, PessoaVinculadaIdentificacaoSecPesForm):
    grupos = [
        ('Situação', 'Situação geral, situação atual e respetivo período.', [
            'ramo', 'situacao_geral', 'situacao_atual', 'data_inicio_situacao',
        ]),
        ('Posto e antiguidade', 'O posto é filtrado pela situação geral.', [
            'posto_categoria_civil', 'extensao_posto', 'data_posto_categoria_civil',
            'numero_ordem_servico_posto_categoria_civil', 'codigo_antiguidade_relativa', 'classificacao',
        ]),
        ('Carreira e enquadramento', 'As opções dependem do posto selecionado.', [
            'categoria_militar', 'subcategoria_militar', 'forma_prestacao_servico', 'numero_ordem',
        ]),
        ('Formação e observações', 'Informação complementar da identificação.', ['em_formacao', 'observacoes']),
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Omitted from this modal so edits preserve the existing end date.
        self.fields.pop('data_fim_situacao', None)
        self.fields['classificacao'].label = 'Classificação (Nota do curso ingresso/promoção)'


class SubunidadeListaGlobalSelect(forms.Select):
    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        instance = getattr(value, 'instance', None)
        if instance:
            option['attrs']['data-abreviatura'] = instance.abreviatura or ''
        return option


class ColocacaoListaGlobalForm(EdicaoListaGlobalMixin, PessoaVinculadaColocacaoGeralForm):
    regras_organicas = {
        'cmd_seccmd': ('CCS', 'BTm/CCS'),
        'cenge': ('CCS',),
        'compge_cmd_seccmd': ('CompGE',),
        'compge_pel1': ('CompGE',),
        'compge_pel2': ('CompGE',),
        'compge_pel3': ('CompGE',),
    }
    subunidades_batalhao = ('BTm/CCS', 'BTm/CTm', 'BTm/CTmAp')
    grupos = [
        ('Unidade', 'Unidade de colocação, data e ordem de serviço.', [
            'unidade_estabelecimento_orgao', 'data_colocacao_unidade_estabelecimento_orgao',
            'ordem_servico_colocacao_unidade_estabelecimento_orgao',
        ]),
        ('Subunidade', 'Subunidade atribuída e respetiva colocação.', [
            'subunidade', 'data_colocacao_subunidade', 'ordem_servico_colocacao_subunidade',
        ]),
        ('Enquadramento orgânico', 'Comando, CenGE e colocação interna.', [
            'cmd_seccmd', 'cenge', 'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3',
        ]),
        ('Batalhão', 'Preencher quando aplicável.', ['data_colocacao_btm', 'ordem_servico_colocacao_btm']),
        ('GMP e AGPS', 'Grupos associados à colocação.', ['gmp', 'agps']),
    ]

    def __init__(self, *args, opcoes_dependentes=False, **kwargs):
        super().__init__(*args, opcoes_dependentes=opcoes_dependentes, **kwargs)
        self._dependencia('subunidade', 'unidade_estabelecimento_orgao', 'unidade_estabelecimento_orgao', False, opcoes_dependentes)
        field = self.fields['subunidade']
        field.widget = SubunidadeListaGlobalSelect(choices=field.choices, attrs=field.widget.attrs)
        selecionada = self.data.get(self.add_prefix('subunidade')) if self.is_bound else self.initial.get('subunidade')
        subunidade = field.queryset.filter(pk=selecionada).first() if selecionada and str(selecionada).isdecimal() else None
        self.abreviatura_subunidade = subunidade.abreviatura if subunidade else ''
        mudou_subunidade = self.is_bound and str(selecionada or '') != str(self.instance.subunidade_id or '')
        for nome, permitidas in self.regras_organicas.items():
            field = self.fields[nome]
            field.widget.attrs['data-pv-colocacao-subunidades'] = '|'.join(permitidas)
            if self.abreviatura_subunidade not in permitidas:
                field.disabled = True
                if mudou_subunidade:
                    self.initial[nome] = False
        if self.abreviatura_subunidade not in self.subunidades_batalhao:
            for nome in ('data_colocacao_btm', 'ordem_servico_colocacao_btm'):
                self.fields[nome].disabled = True
        identificacao = getattr(self.instance.user, 'pessoa_vinculada_identificacao', None)
        forma = identificacao.forma_prestacao_servico if identificacao else None
        self.e_qp = bool(forma and forma.abreviatura == 'QP')
        self.fields['agps' if self.e_qp else 'gmp'].disabled = True

    def secoes(self):
        secoes = super().secoes()
        for secao in secoes:
            if secao['titulo'] == 'Enquadramento orgânico':
                secao['condicao'] = 'organico'
                secao['oculta'] = not any(self.abreviatura_subunidade in permitidas for permitidas in self.regras_organicas.values())
            elif secao['titulo'] == 'Batalhão':
                secao['condicao'] = 'batalhao'
                secao['oculta'] = self.abreviatura_subunidade not in self.subunidades_batalhao
            elif secao['titulo'] == 'GMP e AGPS':
                nome = 'gmp' if self.e_qp else 'agps'
                secao['titulo'] = 'GMP' if self.e_qp else 'AGPS'
                secao['campos'] = [self[nome]]
        return secoes
