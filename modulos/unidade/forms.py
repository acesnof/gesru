from django import forms
from .models import *
from gesru import settings
from modulos.unidade.utils import *


class GastosMensaisImpressaoForm(forms.ModelForm):
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                           widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                           label='Data (data do último dia do mês de contagem)')

    class Meta:
        model = GastosMensaisImpressao
        fields = [
            'data',
            'pb',
            'cores',
        ]


class AtribuicaoAlojamentoMOFIRCForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="MOFI") & Q(andar="RC")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoMOFI1AForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="MOFI") & Q(andar="1A")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoMSARRCForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="MSAR") & Q(andar="RC")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoMSAR1AForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="MSAR") & Q(andar="1A")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoCCTMForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="CCTM")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoCNR8Form(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="CNR8")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoCCCSForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="CCCS")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtribuicaoAlojamentoCCTMAPForm(forms.ModelForm):
    alojamento = forms.ModelChoiceField(queryset=NumeracaoCamas.objects.filter(Q(local="CCTMAP")))
    data_inicio = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                  widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                  label='Início')
    data_fim = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                               widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                               label='Fim')
    isolamento = forms.BooleanField(required=False,
                                    widget=forms.CheckboxInput(attrs={'class': 'checkbox'}),
                                    label="Em Isolamento")

    class Meta:
        model = AtribuicaoAlojamento
        fields = [
            'user',
            'alojamento',
            'data_inicio',
            'data_fim',
            'isolamento',
            'observacoes',
        ]


class AtasReuniaoComandoForm(forms.ModelForm):
    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS, widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}), label='Data')
    observacoes = forms.CharField(required=False, widget=forms.TextInput(attrs={'autocomplete': 'off'}), label='Observações')

    class Meta:
        model = AtasReuniaoComando
        fields = [
            'data',
            'observacoes',
            'datas',
            'agenda',
            'ai_evo',
            'ata',
        ]


from django import forms
from .models import (
    GestaoAlojamentoEdificios,
    GestaoAlojamentoPiso,
    GestaoAlojamentoDependencia,
    GestaoAlojamentoRecursos,
)


class EdificioForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoEdificios
        fields = ["nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class PisoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPiso
        fields = ["edificio", "nome", "planta", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.Select(attrs={"class": "form-control"}),
            # ImageField não precisa widget especial, mas podemos forçar class:
            "planta": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class DependenciaForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoDependencia
        fields = ["edificio_piso", "nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio_piso": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class RecursoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoRecursos
        fields = ["edificio_piso_dependencia", "nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio_piso_dependencia": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.Select(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class AtribuicaoForm(forms.ModelForm):
    pessoa_identificacao = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    genero = forms.ChoiceField(
        choices=GestaoAlojamentoAtribuicao.GENERO,
        required=True,
        widget=forms.Select(attrs={"class": "form-control select2-genero"})
    )

    class Meta:
        model = GestaoAlojamentoAtribuicao
        fields = [
            "pessoa_identificacao",
            "genero",
            "data_inicio",
            "data_fim",
            "permanente",
            "responsavel_dependencia",
            "observacoes"
        ]
        widgets = {
            "data_inicio": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "data_fim": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "permanente": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control"}),
        }

    def clean_observacoes(self):
        return self.cleaned_data.get("observacoes") or ""

    def clean(self):
        cleaned = super().clean()

        permanente = cleaned.get("permanente")
        inicio = cleaned.get("data_inicio")
        fim = cleaned.get("data_fim")
        genero = (cleaned.get("genero") or "").strip()

        if genero not in ("M", "F"):
            self.add_error("genero", "Tem de indicar o género (M ou F).")

        if not permanente:
            if not fim:
                self.add_error("data_fim", "A data de fim é obrigatória se não for permanente.")
            elif inicio and fim and inicio > fim:
                self.add_error("data_fim", "A data de fim não pode ser anterior ao início.")
        else:
            cleaned["data_fim"] = None

        return cleaned


class PrivilegioForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPrivilegio
        fields = ['nome', 'edificios']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'edificios': forms.SelectMultiple(attrs={'class': 'form-control select2'})
        }


class PrivilegioPessoasForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPrivilegioPessoas
        fields = ['privilegio', 'pessoas']
        widgets = {
            'privilegio': forms.Select(attrs={'class': 'form-control'}),
            'pessoas': forms.SelectMultiple(attrs={'class': 'form-control select2', 'multiple': 'multiple'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Aplica filtro das pessoas elegíveis
        self.fields['pessoas'].queryset = pessoas_elegiveis_privilegios()

        # Nome apresentado no dropdown
        self.fields['pessoas'].label_from_instance = lambda obj: (
            obj.user.pessoa_vinculada.nim_posto_forma_arma_primeiro_e_ultimo_nome
        )


class DependenciaOrdemTrabalhoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoDependenciaOrdemTrabalho
        fields = [
            "data_abertura",
            "descricao",
            "nr_ordem_trabalho",
            "nr_gesdoc",
            "data_gesdoc",
            "fechado",
            "data_fecho",
            "observacoes",
        ]
        widgets = {
            "data_abertura": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "descricao": forms.TextInput(attrs={"class": "form-control"}),
            "nr_ordem_trabalho": forms.TextInput(attrs={"class": "form-control"}),
            "nr_gesdoc": forms.TextInput(attrs={"class": "form-control"}),
            "data_gesdoc": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "fechado": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_fecho": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()

        fechado = cleaned.get("fechado")
        data_fecho = cleaned.get("data_fecho")

        if fechado and not data_fecho:
            self.add_error("data_fecho", "Informe a data de fecho.")

        if not fechado:
            cleaned["data_fecho"] = None

        return cleaned


class MaterialInformaticoForm(forms.ModelForm):
    class Meta:
        model = MaterialInformatico
        fields = [
            "tipo", "estado", "situacao_atual", "quantidade",
            "marca", "modelo", "sn", "ram", "processador",
            "disco_1", "disco_2",
            "carga", "data_aumento",
            "nr_proposta_abate", "data_proposta_abate",
            "observacoes",
        ]
        widgets = {
            "data_aumento": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "data_proposta_abate": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
            "nr_proposta_abate": forms.TextInput(attrs={"class": "form-control"}),
            "marca": forms.TextInput(attrs={"class": "form-control"}),
            "modelo": forms.TextInput(attrs={"class": "form-control"}),
            "sn": forms.TextInput(attrs={"class": "form-control"}),
            "ram": forms.TextInput(attrs={"class": "form-control"}),
            "processador": forms.TextInput(attrs={"class": "form-control"}),
            "disco_1": forms.TextInput(attrs={"class": "form-control"}),
            "disco_2": forms.TextInput(attrs={"class": "form-control"}),
            "quantidade": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "tipo": forms.Select(attrs={"class": "form-control"}),
            "estado": forms.Select(attrs={"class": "form-control"}),
            "situacao_atual": forms.Select(attrs={"class": "form-control"}),
        }


class DistribuicaoMaterialInformaticoForm(forms.ModelForm):
    class Meta:
        model = DistribuicaoMaterialInformatico
        fields = [
            "pessoa_atribuicao",
            "local_atribuicao",
            "data_atribuicao",
            "observacoes",
            "em_falta",
        ]
        widgets = {
            "pessoa_atribuicao": forms.Select(attrs={"class": "form-control select2"}),
            "local_atribuicao": forms.Select(attrs={"class": "form-control select2"}),
            "data_atribuicao": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ OBRIGATÓRIO mesmo (server-side)
        self.fields["pessoa_atribuicao"].required = True
        self.fields["data_atribuicao"].required = True

        # (opcional) ajuda visual no HTML
        self.fields["pessoa_atribuicao"].widget.attrs.update({"required": "required"})
        self.fields["data_atribuicao"].widget.attrs.update({"required": "required"})

        # labels mais claros
        self.fields["pessoa_atribuicao"].label = "Pessoa - Atribuição"
        self.fields["data_atribuicao"].label = "Data da Atribuição"

        # queryset ordenado como já tinhas
        self.fields["pessoa_atribuicao"].queryset = (
            PessoaVinculada.objects.filter(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                conta_administrativa=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_colocacao__subunidade",
            )
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        # placeholders (Select2 usa placeholder se tiver option vazio)
        # Se quiseres permitir allowClear, mantém o option vazio mas a validação do form vai bloquear.
        self.fields["pessoa_atribuicao"].empty_label = "Seleciona..."
        self.fields["local_atribuicao"].empty_label = "Seleciona..."

    # ✅ validação explícita (mais robusta que só required)
    def clean_pessoa_atribuicao(self):
        pessoa = self.cleaned_data.get("pessoa_atribuicao")
        if not pessoa:
            raise ValidationError("Tens de selecionar a pessoa.")
        return pessoa

    def clean_data_atribuicao(self):
        data = self.cleaned_data.get("data_atribuicao")
        if not data:
            raise ValidationError("Tens de indicar a data da atribuição.")
        return data


from django import forms
from django.db.models.functions import Lower


class LocaisAtribuicaoForm(forms.ModelForm):
    class Meta:
        model = LocaisAtribuicao
        fields = ["local"]
        widgets = {
            "local": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ex: Armazém, Sala TIC, Posto Rádio"
            })
        }

    def clean_local(self):
        local = self.cleaned_data.get("local", "").strip()

        if not local:
            raise forms.ValidationError("O local é obrigatório.")

        qs = LocaisAtribuicao.objects.annotate(
            local_lower=Lower("local")
        ).filter(local_lower=local.lower())

        # em edição, ignora o próprio registo
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise forms.ValidationError(
                "Este local já existe."
            )

        return local


import re
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from modulos.pessoas.vinculadas.models import PessoaVinculada

_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


class GuiaEntregaForm(forms.ModelForm):
    numero_guia = forms.CharField(
        required=True,
        label="N.º Guia",
        widget=forms.TextInput(attrs={"class": "form-control input-sm", "placeholder": "Ex: 01/2026"})
    )

    class Meta:
        model = GuiaEntrega
        fields = ["pessoa", "arquivado"]
        widgets = {
            "pessoa": forms.Select(attrs={"class": "form-control select2"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ filtro pedido
        self.fields["pessoa"].queryset = PessoaVinculada.objects.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

        # ✅ bloquear alteração da pessoa (UI)
        self.fields["pessoa"].disabled = True

        # pré-preencher numero_guia a partir de ano/numero_seq
        if self.instance and getattr(self.instance, "ano", None) and getattr(self.instance, "numero_seq", None) is not None:
            self.fields["numero_guia"].initial = f"{int(self.instance.numero_seq):02d}/{int(self.instance.ano)}"

    def clean_pessoa(self):
        """
        ✅ Segurança server-side: mesmo que manipulem o HTML,
        a pessoa NÃO muda.
        """
        return self.instance.pessoa

    def clean_numero_guia(self):
        val = (self.cleaned_data.get("numero_guia") or "").strip()
        m = _NUM_RE.match(val)
        if not m:
            raise ValidationError("Número inválido. Exemplo: 01/2026")
        numero_seq = int(m.group(1))
        ano = int(m.group(2))
        if numero_seq <= 0:
            raise ValidationError("O número tem de ser >= 1.")
        return f"{numero_seq}/{ano}"

    def parsed_numero(self):
        val = self.cleaned_data["numero_guia"]
        m = _NUM_RE.match(val)
        return int(m.group(1)), int(m.group(2))


# =========================================================
# Gestão de Eventos e Tarefas
# =========================================================

class GestaoEventosTarefasGrupoForm(forms.ModelForm):
    class Meta:
        model = GestaoEventosTarefasGrupos
        fields = ["nome"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
        }


class GestaoEventosTarefasForm(forms.ModelForm):
    class Meta:
        model = GestaoEventosTarefas
        fields = [
            "numero",
            "tipo",
            "grupo",
            "designacao",
            "local",
            "data_hora_inicio",
            "efetivo_oficiais",
            "efetivo_sargentos",
            "efetivo_pracas",
            "efetivo_civis",
            "meios_empregues",
            "previsao_fim",
            "estado",
            "data_hora_fim",
            "entidade_apoiada",
            "referencias",
            "referencia_externa",
            "link_fotos",
            "publicacao_interna",
            "link_publicacao_interna",
            "publicacao_externa",
            "link_publicacao_externa",
            "observacoes",
        ]
        widgets = {
            "numero": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "tipo": forms.Select(attrs={"class": "form-control"}),
            "grupo": forms.Select(attrs={"class": "form-control"}),
            "designacao": forms.TextInput(attrs={"class": "form-control"}),
            "local": forms.TextInput(attrs={"class": "form-control"}),
            "data_hora_inicio": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "efetivo_oficiais": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "efetivo_sargentos": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "efetivo_pracas": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "efetivo_civis": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "meios_empregues": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "previsao_fim": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "estado": forms.Select(attrs={"class": "form-control"}),
            "data_hora_fim": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "entidade_apoiada": forms.TextInput(attrs={"class": "form-control"}),
            "referencias": forms.TextInput(attrs={"class": "form-control"}),
            "referencia_externa": forms.TextInput(attrs={"class": "form-control"}),
            "link_fotos": forms.TextInput(attrs={"class": "form-control"}),
            "publicacao_interna": forms.Select(attrs={"class": "form-control"}),
            "link_publicacao_interna": forms.TextInput(attrs={"class": "form-control"}),
            "publicacao_externa": forms.Select(attrs={"class": "form-control"}),
            "link_publicacao_externa": forms.TextInput(attrs={"class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class PGMUnAtribuicaoPessoasForm(forms.ModelForm):
    pessoas = forms.ModelMultipleChoiceField(
        queryset=PessoaVinculada.objects.none(),
        required=False,
        label='Utilizadores',
        widget=forms.SelectMultiple(attrs={
            'class': 'form-control select2 pgmun-form-control',
            'multiple': 'multiple'
        })
    )

    class Meta:
        model = PGMUnAtribuicoesPessoas
        fields = ['pessoas']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['pessoas'].queryset = (
            PessoaVinculada.objects
            .filter(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                conta_administrativa=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__subunidade",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            )
            .distinct()
            .order_by(
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
            )
        )

        def label_pessoa(obj):
            valor = getattr(obj, 'identificacao_ordem_servico', None)

            if callable(valor):
                return valor()

            if valor:
                return valor

            return str(obj)

        self.fields['pessoas'].label_from_instance = label_pessoa


class PlanoGeralManutencaoUnidadeForm(forms.ModelForm):
    gravidade = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('gravidade').choices,
        label='Gravidade'
    )

    urgencia = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('urgencia').choices,
        label='Urgência'
    )

    tendencia = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('tendencia').choices,
        label='Tendência'
    )

    remover_imagem = forms.BooleanField(
        required=False,
        label='Remover imagem atual',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-remover-imagem'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidade
        fields = [
            'equipamento',
            'designacao',
            'imagem',
            'periodicidade',
            'nivel_comprometimento',
            'atribuicao',
            'inativo',
            'data_inativo',
        ]

        widgets = {
            'equipamento': forms.Select(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'designacao': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'imagem': forms.FileInput(attrs={
                'class': 'form-control pgmun-form-control pgmun-file-input'
            }),
            'periodicidade': forms.Select(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'nivel_comprometimento': forms.Select(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'atribuicao': forms.Select(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'inativo': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-inativo'
            }),
            'data_inativo': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
        }

        labels = {
            'inativo': 'Inativo',
            'data_inativo': 'Data inativo',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name in ['gravidade', 'urgencia', 'tendencia']:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-control pgmun-form-control'
            })

        if self.instance and self.instance.criticidade:
            self.fields['gravidade'].initial = self.instance.criticidade.gravidade
            self.fields['urgencia'].initial = self.instance.criticidade.urgencia
            self.fields['tendencia'].initial = self.instance.criticidade.tendencia

    def clean(self):
        cleaned_data = super().clean()

        inativo = cleaned_data.get('inativo')
        data_inativo = cleaned_data.get('data_inativo')
        remover_imagem = cleaned_data.get('remover_imagem')

        nova_imagem_upload = self.files.get('imagem')

        if inativo and not data_inativo:
            self.add_error(
                'data_inativo',
                'Se marcar o plano como inativo, tem de indicar a data de inativação.'
            )

        if not inativo:
            cleaned_data['data_inativo'] = None

        if remover_imagem and nova_imagem_upload:
            self.add_error(
                'remover_imagem',
                'Não pode remover a imagem atual e escolher uma nova imagem ao mesmo tempo.'
            )

        return cleaned_data

    def save(self, commit=True):
        plano = super().save(commit=False)

        gravidade = int(self.cleaned_data['gravidade'])
        urgencia = int(self.cleaned_data['urgencia'])
        tendencia = int(self.cleaned_data['tendencia'])

        matriz_gut = MatrizGUT.objects.filter(
            gravidade=gravidade,
            urgencia=urgencia,
            tendencia=tendencia,
        ).first()

        if not matriz_gut:
            matriz_gut = MatrizGUT(
                gravidade=gravidade,
                urgencia=urgencia,
                tendencia=tendencia,
            )
            matriz_gut.save()

        plano.criticidade = matriz_gut

        if not plano.inativo:
            plano.data_inativo = None

        if self.cleaned_data.get('remover_imagem'):
            if plano.pk:
                plano_antigo = PlanoGeralManutencaoUnidade.objects.filter(
                    pk=plano.pk
                ).first()

                if plano_antigo and plano_antigo.imagem:
                    plano_antigo.imagem.delete(save=False)

            plano.imagem = None

        if commit:
            plano.save()

        return plano


class PGMUnComponenteNomeForm(forms.ModelForm):
    class Meta:
        fields = ['nome']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            })
        }


class PGMUnEquipamentoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnEquipamentos


class PGMUnPeriodicidadeForm(forms.ModelForm):
    class Meta:
        model = PGMUnPeriodicidades
        fields = ['nome', 'repeticoes_por_ano']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'repeticoes_por_ano': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '1'
            }),
        }

        labels = {
            'nome': 'Nome',
            'repeticoes_por_ano': 'Total de repetições anuais',
        }


class PGMUnAtribuicaoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnAtribuicoes


class PGMUnEstadoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnEstados


class PGMUnNivelComprometimentoForm(forms.ModelForm):
    class Meta:
        model = PGMUnNiveisComprometimento
        fields = ['nome', 'observacoes']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }


class PlanoGeralManutencaoUnidadePlaneamentoForm(forms.ModelForm):
    aplicar_efetivo_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    aplicar_recursos_observacoes_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    aplicar_cancelamento_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidadePlaneamento
        fields = [
            'ano',
            'plano',
            'ordem_repeticao',
            'efetivo_oficiais',
            'efetivo_sargentos',
            'efetivo_pracas',
            'efetivo_civis',
            'cursos_especificos',
            'material_necessario',
            'data_inicio',
            'data_fim',
            'execucao_entidade_externa',
            'nome_entidade_externa',
            'cancelado',
            'motivo_cancelamento',
            'observacoes',
        ]

        widgets = {
            'ano': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '2026'
            }),
            'plano': forms.Select(attrs={
                'class': 'form-control pgmun-form-control select2'
            }),
            'ordem_repeticao': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '1'
            }),
            'efetivo_oficiais': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_sargentos': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_pracas': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_civis': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'cursos_especificos': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'material_necessario': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'execucao_entidade_externa': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-entidade-externa'
            }),
            'nome_entidade_externa': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'cancelado': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-cancelado'
            }),
            'motivo_cancelamento': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'ordem_repeticao': 'Repetição',
            'execucao_entidade_externa': 'Execução por entidade externa',
            'nome_entidade_externa': 'Nome da entidade externa',
            'cancelado': 'Cancelado',
            'motivo_cancelamento': 'Motivo do cancelamento',
        }

    def __init__(self, *args, **kwargs):
        ano = kwargs.pop('ano', None)
        user = kwargs.pop('user', None)

        super().__init__(*args, **kwargs)

        self.user = user

        planos = (
            PlanoGeralManutencaoUnidade.objects
            .filter(inativo=False)
            .select_related(
                'equipamento',
                'periodicidade',
                'atribuicao',
            )
            .order_by(
                'designacao',
                'atribuicao__nome',
                'periodicidade__nome'
            )
        )

        if user and not self._user_is_admin_pgmun(user):
            planos = (
                planos
                .filter(
                    atribuicao__pgmun_pessoas_atribuicao__pessoas__user=user
                )
                .distinct()
            )

        self.fields['plano'].queryset = planos

        self.fields['plano'].label_from_instance = lambda obj: (
            '{} | {} | {} | {}'.format(
                obj.designacao,
                obj.atribuicao.nome if obj.atribuicao else '',
                obj.periodicidade.nome if obj.periodicidade else '',
                obj.equipamento.nome if obj.equipamento else '',
            )
        )

        if ano and not self.instance.pk:
            self.fields['ano'].initial = ano

    def _user_is_admin_pgmun(self, user):
        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.groups.filter(
            name__in=[
                'UNIDADE - Plano Geral Manutenção - Administração',
                'ADMIN Administradores',
            ]
        ).exists()

    def clean(self):
        cleaned_data = super().clean()

        ano = cleaned_data.get('ano')
        plano = cleaned_data.get('plano')
        ordem_repeticao = cleaned_data.get('ordem_repeticao')
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        execucao_entidade_externa = cleaned_data.get('execucao_entidade_externa')
        cancelado = cleaned_data.get('cancelado')

        if ano and ano < 2026:
            self.add_error('ano', 'O ano não pode ser inferior a 2026.')

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error('data_fim', 'A data de fim não pode ser anterior à data de início.')

        if plano and plano.inativo:
            self.add_error('plano', 'Não pode selecionar um plano inativo.')

        if plano and self.user and not self._user_is_admin_pgmun(self.user):
            pode_usar_plano = (
                PlanoGeralManutencaoUnidade.objects
                .filter(
                    pk=plano.pk,
                    atribuicao__pgmun_pessoas_atribuicao__pessoas__user=self.user
                )
                .exists()
            )

            if not pode_usar_plano:
                self.add_error(
                    'plano',
                    'Não tem permissão para usar este plano no planeamento.'
                )

        if not execucao_entidade_externa:
            cleaned_data['nome_entidade_externa'] = None

        if not cancelado:
            cleaned_data['motivo_cancelamento'] = None

        qs = PlanoGeralManutencaoUnidadePlaneamento.objects.all()

        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if ano and plano and ordem_repeticao:
            if qs.filter(
                    ano=ano,
                    plano=plano,
                    ordem_repeticao=ordem_repeticao
            ).exists():
                self.add_error(
                    'ordem_repeticao',
                    'Já existe esta repetição para este plano neste ano.'
                )

        return cleaned_data


class PlanoGeralManutencaoUnidadeExecucaoForm(forms.ModelForm):
    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucao
        fields = [
            'efetivo_oficiais',
            'efetivo_sargentos',
            'efetivo_pracas',
            'efetivo_civis',
            'cursos_especificos',
            'material_necessario',
            'data_inicio',
            'data_fim',
            'iniciado',
            'percentagem_concluida',
            'executado',
            'observacoes',
        ]

        widgets = {
            'efetivo_oficiais': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_sargentos': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_pracas': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_civis': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'cursos_especificos': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'material_necessario': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'iniciado': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-iniciado'
            }),
            'percentagem_concluida': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control pgmun-percentagem-input',
                'min': '0',
                'max': '100',
                'step': '10'
            }),
            'executado': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-executado'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'percentagem_concluida': 'Percentagem Concluída',
        }

    def clean(self):
        cleaned_data = super().clean()

        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        iniciado = cleaned_data.get('iniciado')
        executado = cleaned_data.get('executado')
        percentagem_concluida = cleaned_data.get('percentagem_concluida')

        if iniciado and not data_inicio:
            self.add_error(
                'data_inicio',
                'Para iniciar a execução tem de indicar a data de início.'
            )

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error(
                'data_fim',
                'A data de fim não pode ser anterior à data de início.'
            )

        if executado and not data_fim:
            self.add_error(
                'data_fim',
                'Para marcar a execução como executada tem de indicar a data de fim.'
            )

        if percentagem_concluida is not None:
            if percentagem_concluida < 0 or percentagem_concluida > 100:
                self.add_error(
                    'percentagem_concluida',
                    'A percentagem concluída tem de estar entre 0 e 100.'
                )

        if executado:
            cleaned_data['iniciado'] = True

            if percentagem_concluida is None:
                cleaned_data['percentagem_concluida'] = 100

        return cleaned_data


class PlanoGeralManutencaoUnidadeExecucaoAtualizacaoForm(forms.ModelForm):
    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucaoAtualizacao
        fields = [
            'data',
            'atualizacao',
        ]

        widgets = {
            'data': forms.DateInput(attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'atualizacao': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }


class PlanoGeralManutencaoUnidadeExecucaoRelatorioForm(forms.ModelForm):
    remover_relatorio = forms.BooleanField(
        required=False,
        label='Remover relatório atual',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-remover-relatorio'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucao
        fields = [
            'relatorio',
        ]

        widgets = {
            'relatorio': forms.FileInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'relatorio': 'Relatório',
        }

    def clean(self):
        cleaned_data = super().clean()

        remover_relatorio = cleaned_data.get('remover_relatorio')
        novo_relatorio = self.files.get('relatorio')

        if remover_relatorio and novo_relatorio:
            self.add_error(
                'remover_relatorio',
                'Não pode remover o relatório atual e escolher um novo relatório ao mesmo tempo.'
            )

        return cleaned_data

    def save(self, commit=True):
        execucao = super().save(commit=False)

        if self.cleaned_data.get('remover_relatorio'):
            if execucao.pk:
                execucao_antiga = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
                    pk=execucao.pk
                ).first()

                if execucao_antiga and execucao_antiga.relatorio:
                    execucao_antiga.relatorio.delete(save=False)

            execucao.relatorio = None

        if commit:
            execucao.save()

        return execucao


from django import forms
from django.core.exceptions import ValidationError

from modulos.unidade.models import ServicoDiarioPASSAR
from modulos.administracao.models import EscalasServico, SeccaoGrupo


class ServicoDiarioPASSARForm(forms.ModelForm):
    acoes = forms.ModelMultipleChoiceField(
        queryset=EscalasServico.objects.none(),
        required=True,
        widget=forms.CheckboxSelectMultiple,
        label='Ação / Escala de Serviço'
    )

    class Meta:
        model = ServicoDiarioPASSAR
        fields = [
            'seccao_grupo',
            'assunto',
            'acoes',
            'descricao',
            'data_hora_inicio',
            'data_hora_fim',
        ]

        widgets = {
            'seccao_grupo': forms.Select(attrs={
                'class': 'form-control passar-input'
            }),
            'assunto': forms.TextInput(attrs={
                'class': 'form-control passar-input',
                'placeholder': 'Assunto da PASSAR'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control passar-input',
                'rows': 4,
                'placeholder': 'Descrição / informação complementar'
            }),
            'data_hora_inicio': forms.TextInput(attrs={
                'class': 'form-control passar-input js-passar-datetime',
                'placeholder': 'dd/mm/aaaa hh:mm',
                'autocomplete': 'off'
            }),
            'data_hora_fim': forms.TextInput(attrs={
                'class': 'form-control passar-input js-passar-datetime',
                'placeholder': 'dd/mm/aaaa hh:mm',
                'autocomplete': 'off'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['seccao_grupo'].queryset = SeccaoGrupo.objects.all().order_by('ordem', 'nome')

        self.fields['acoes'].queryset = (
            EscalasServico.objects
            .filter(
                ativa=True,
                espelho_os=True,
                tipo_servico__nome='Serviço Interno'
            )
            .order_by('ordem', 'nome')
        )

        self.fields['data_hora_inicio'].input_formats = [
            '%d/%m/%Y %H:%M',
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
        ]

        self.fields['data_hora_fim'].input_formats = [
            '%d/%m/%Y %H:%M',
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
        ]

    def clean(self):
        cleaned_data = super().clean()
        data_hora_inicio = cleaned_data.get('data_hora_inicio')
        data_hora_fim = cleaned_data.get('data_hora_fim')

        if data_hora_inicio and data_hora_fim and data_hora_fim < data_hora_inicio:
            raise ValidationError('A data/hora de fim não pode ser anterior à data/hora de início.')

        return cleaned_data
