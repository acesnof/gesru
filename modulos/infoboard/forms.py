from django import forms
from .models import *
from gesru import settings

from django import forms
from django.core.exceptions import ValidationError
from .models import Noticias, Fotos


class SeletorImagem(forms.ClearableFileInput):
    template_name = "infoboard/administracao/_seletor_imagem.html"

    def __init__(self):
        super().__init__(attrs={"class": "form-control", "accept": ".jpg,.jpeg,.png,.webp"})


def _validar_imagem(file):
    if not file:
        return
    # validação leve (o PIL faz validação real no model)
    name = (file.name or "").lower()
    if not (name.endswith(".jpg") or name.endswith(".jpeg") or name.endswith(".png") or name.endswith(".webp")):
        raise ValidationError("Formato inválido. Use JPG, PNG ou WEBP.")


class NoticiasForm(forms.ModelForm):
    noticia_titulo = forms.CharField(
        label="Título",
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control", "maxlength": "70"})
    )
    noticia_texto = forms.CharField(
        label="Texto",
        required=True,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "placeholder": "Texto... (máximo 1000 caracteres)",
            "maxlength": "1000",
            "rows": 10,
        })
    )

    class Meta:
        model = Noticias
        fields = ["atividade", "noticia_titulo", "noticia_texto", "foto1", "foto2", "foto3"]
        widgets = {
            "atividade": forms.Select(attrs={"class": "form-select"}),
            "foto1": SeletorImagem(),
            "foto2": SeletorImagem(),
            "foto3": SeletorImagem(),
        }

    def clean_foto1(self):
        f = self.cleaned_data.get("foto1")
        _validar_imagem(f)
        return f

    def clean_foto2(self):
        f = self.cleaned_data.get("foto2")
        _validar_imagem(f)
        return f

    def clean_foto3(self):
        f = self.cleaned_data.get("foto3")
        _validar_imagem(f)
        return f


class FotosForm(forms.ModelForm):
    class Meta:
        model = Fotos
        fields = ["foto"]
        widgets = {"foto": SeletorImagem()}


from django import forms
from .models import ControloVisualizacaoFotos


class ControloVisualizacaoFotosForm(forms.ModelForm):
    controlo = forms.BooleanField(
        required=False,
        label="Fotos em exibição no InfoBoard?",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input"
            }
        )
    )

    class Meta:
        model = ControloVisualizacaoFotos
        fields = ["controlo"]


class SeletorEscalas(forms.ClearableFileInput):
    template_name = "infoboard/administracao/servicos/_seletor_escalas.html"


class ServicosForm(forms.ModelForm):
    escalas_servico = forms.FileField(
        label="Ficheiro de escalas",
        required=True,
        widget=SeletorEscalas(
            attrs={"class": "form-control", "accept": ".xlsx"},
        ),
    )

    class Meta:
        model = Servicos
        fields = ['escalas_servico']


class EmentaForm(forms.ModelForm):
    pequeno_almoco = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    sopa_almoco = forms.CharField(required=False, label='Sopa', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    prato_almoco = forms.CharField(required=False, label='Prato', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    vegetariano_almoco = forms.CharField(required=False, label='Vegetariano', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    sobremesa_almoco = forms.CharField(required=False, label='Sobremesa', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    sopa_jantar = forms.CharField(required=False, label='Sopa', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    prato_jantar = forms.CharField(required=False, label='Prato', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    vegetariano_jantar = forms.CharField(required=False, label='Vegetariano', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))
    sobremesa_jantar = forms.CharField(required=False, label='Sobremesa', widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'maxlength': '50',
            'autocomplete': 'off'
        }
    ))

    data = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                           widget=forms.DateInput(format='%d/%m/%Y', attrs={
                               'autocomplete': 'off', 'class': 'form-control',
                               'data-gesrud-data-portugues': '',
                           }),
                           label=False)

    class Meta:
        model = Ementa
        fields = [
            'pequeno_almoco',
            'sopa_almoco',
            'prato_almoco',
            'vegetariano_almoco',
            'sobremesa_almoco',
            'sopa_jantar',
            'prato_jantar',
            'vegetariano_jantar',
            'sobremesa_jantar',
            'data',
        ]
