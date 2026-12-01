from .models import *
from django.db.models import Q
from gesru import settings
from django import forms
from .models import QOP, QOPNotas, QOPReferenciaOrgao, QOPCargoPostoPessoal


class QOPForm(forms.ModelForm):
    class Meta:
        model = QOP
        fields = [
            "referencia",
            "nome",
            "data_aprovacao",
            "ativo",
        ]
        widgets = {
            "referencia": forms.TextInput(attrs={"class": "form-control"}),
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "data_aprovacao": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                },
                format="%Y-%m-%d",
            ),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class QOPNotasForm(forms.ModelForm):
    class Meta:
        model = QOPNotas
        fields = [
            "nota_label",
            "descricao",
        ]
        widgets = {
            "nota_label": forms.TextInput(attrs={"class": "form-control"}),
            "descricao": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                }
            ),
        }


class QOPReferenciaOrgaoForm(forms.ModelForm):
    class Meta:
        model = QOPReferenciaOrgao
        fields = [
            "referencia_superior",
            "referencia",
            "subunidade_orgao",
            "notas",
        ]
        widgets = {
            "referencia_superior": forms.Select(attrs={"class": "form-select"}),
            "referencia": forms.TextInput(attrs={"class": "form-control"}),
            "subunidade_orgao": forms.TextInput(attrs={"class": "form-control"}),
            "notas": forms.SelectMultiple(attrs={"class": "form-select select2"}),
        }

    def __init__(self, *args, **kwargs):
        qop = kwargs.pop("qop", None)
        referencia_superior = kwargs.pop("referencia_superior", None)
        super().__init__(*args, **kwargs)

        if qop:
            self.fields["referencia_superior"].queryset = QOPReferenciaOrgao.objects.filter(qop=qop)
            self.fields["notas"].queryset = QOPNotas.objects.filter(qop=qop)

        if referencia_superior:
            self.fields["referencia_superior"].initial = referencia_superior

        if self.instance and self.instance.pk:
            self.fields["referencia_superior"].queryset = self.fields["referencia_superior"].queryset.exclude(
                pk=self.instance.pk
            )


class QOPCargoPostoPessoalForm(forms.ModelForm):
    class Meta:
        model = QOPCargoPostoPessoal
        fields = [
            "numero_ordem",
            "cargo",
            "posto",
            "qe_af_esp_cat_car",
            "oficiais",
            "sargentos",
            "pracas",
            "civis",
            "notas",
            "acumulacao",
            "posicao_primaria",
            "desativado",
            "descricao_completa",
            "descricao_abreviada",
            "competencia",
        ]

        widgets = {
            "numero_ordem": forms.NumberInput(attrs={"class": "form-control"}),
            "cargo": forms.TextInput(attrs={"class": "form-control"}),
            "posto": forms.SelectMultiple(attrs={"class": "form-select select2"}),
            "qe_af_esp_cat_car": forms.TextInput(attrs={"class": "form-control"}),
            "oficiais": forms.NumberInput(attrs={"class": "form-control"}),
            "sargentos": forms.NumberInput(attrs={"class": "form-control"}),
            "pracas": forms.NumberInput(attrs={"class": "form-control"}),
            "civis": forms.NumberInput(attrs={"class": "form-control"}),
            "notas": forms.SelectMultiple(attrs={"class": "form-select select2"}),
            "acumulacao": forms.SelectMultiple(attrs={"class": "form-select select2"}),
            "posicao_primaria": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "desativado": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "descricao_completa": forms.TextInput(attrs={"class": "form-control"}),
            "descricao_abreviada": forms.TextInput(attrs={"class": "form-control"}),
            "competencia": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        qop = kwargs.pop("qop", None)
        referencia = kwargs.pop("referencia", None)

        super().__init__(*args, **kwargs)

        if qop:
            self.fields["notas"].queryset = QOPNotas.objects.filter(qop=qop)
            self.fields["acumulacao"].queryset = (
                QOPCargoPostoPessoal.objects
                .filter(qop=qop)
                .exclude(pk=self.instance.pk if self.instance and self.instance.pk else None)
                .order_by("numero_ordem")
            )

        if referencia:
            self.referencia = referencia


class QOPAtribuicaoForm(forms.ModelForm):
    pessoa_vinculada = forms.ModelChoiceField(
        required=False,
        queryset=PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            ) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"),
        widget=forms.Select(
            attrs={
                "class": "form-select select2",
                "autocomplete": "off",
            }
        ),
        label="Pessoa vinculada",
    )

    data_inicio_funcoes = forms.DateField(
        required=False,
        input_formats=settings.DATE_INPUT_FORMATS,
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "class": "form-control",
                "autocomplete": "off",
                "data-gesrud-data-portugues": "",
            }
        ),
        label="Data de início de funções"
    )

    class Meta:
        model = QOPCargoPostoPessoal
        fields = [
            "pessoa_vinculada",
            "data_inicio_funcoes",
            "os_data_inicio_funcoes",
            "tipo_funcao_organica",
        ]

        widgets = {
            "os_data_inicio_funcoes": forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),
            "tipo_funcao_organica": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["pessoa_vinculada"].required = False
        self.fields["data_inicio_funcoes"].required = False
        self.fields["os_data_inicio_funcoes"].required = False
        self.fields["tipo_funcao_organica"].required = False


class QOPCompetenciaForm(forms.ModelForm):
    class Meta:
        model = QOPCargoPostoPessoal
        fields = [
            "competencia",
        ]

        widgets = {
            "competencia": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "autocomplete": "off",
                }
            ),
        }

        labels = {
            "competencia": "Competência",
        }


from django import forms
from django.forms import BaseModelFormSet
from modulos.qop.models import QOPResumoThreshold


class QOPResumoThresholdForm(forms.ModelForm):
    class Meta:
        model = QOPResumoThreshold
        fields = ["valor_minimo", "valor_maximo", "cor", "ativo"]

        widgets = {
            "valor_minimo": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
                "max": "100",
            }),
            "valor_maximo": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
                "max": "100",
            }),
            "cor": forms.RadioSelect(),
            "ativo": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["valor_minimo"].required = False
        self.fields["valor_maximo"].required = False
        self.fields["cor"].required = False
        self.fields["ativo"].required = False

        if not self.instance.pk:
            self.fields["ativo"].initial = False

    def clean(self):
        cleaned_data = super().clean()

        ativo = cleaned_data.get("ativo")
        valor_minimo = cleaned_data.get("valor_minimo")
        valor_maximo = cleaned_data.get("valor_maximo")
        cor = cleaned_data.get("cor")

        if not ativo:
            cleaned_data["valor_minimo"] = None
            cleaned_data["valor_maximo"] = None
            cleaned_data["cor"] = ""
            return cleaned_data

        if valor_minimo is None:
            self.add_error("valor_minimo", "Este campo é obrigatório.")

        if valor_maximo is None:
            self.add_error("valor_maximo", "Este campo é obrigatório.")

        if not cor:
            self.add_error("cor", "Escolhe uma cor.")

        if valor_minimo is not None and valor_maximo is not None:
            if valor_minimo > valor_maximo:
                raise forms.ValidationError("O mínimo não pode ser superior ao máximo.")

        return cleaned_data


class BaseQOPResumoThresholdFormSet(BaseModelFormSet):
    def clean(self):
        super().clean()

        intervalos = []

        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue

            if form.cleaned_data.get("DELETE"):
                continue

            if not form.cleaned_data.get("ativo"):
                continue

            valor_minimo = form.cleaned_data.get("valor_minimo")
            valor_maximo = form.cleaned_data.get("valor_maximo")

            if valor_minimo is None or valor_maximo is None:
                continue

            intervalos.append((valor_minimo, valor_maximo))

        intervalos = sorted(intervalos, key=lambda x: x[0])

        for i in range(len(intervalos) - 1):
            atual_min, atual_max = intervalos[i]
            seguinte_min, seguinte_max = intervalos[i + 1]

            if seguinte_min <= atual_max:
                raise forms.ValidationError(
                    f"Os thresholds não se podem sobrepor: "
                    f"{atual_min}% - {atual_max}% cruza com {seguinte_min}% - {seguinte_max}%."
                )
