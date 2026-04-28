from django import forms
from .models import *
from django.db.models import Q
from gesru import settings


class QOPQuantitativosForm(forms.ModelForm):
    class Meta:
        model = QOPQuantitativos
        fields = [
            'qop_referencia',
            'qop_nome',
            'qop_data_aprovacao',
            'quantitativo_oficiais',
            'quantitativo_sargentos',
            'quantitativo_pracas',
            'quantitativo_civis',
        ]


class QOPForm(forms.ModelForm):
    class Meta:
        model = QOP
        fields = [
            'referencia',
            'nome',
            'data_aprovacao',
            'ativo',
        ]


class QOPNotasForm(forms.ModelForm):
    class Meta:
        model = QOPNotas
        fields = [
            'qop',
            'nota_label',
            'descricao',
        ]


class QOPReferenciaOrgaoForm(forms.ModelForm):
    class Meta:
        model = QOPReferenciaOrgao
        fields = [
            'qop',
            'referencia_superior',
            'referencia',
            'subunidade_orgao',
            'notas',
        ]


class QOPCargoPostoPessoalForm(forms.ModelForm):
    pessoa_vinculada = forms.ModelChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ), widget=forms.Select(attrs={'autocomplete': 'off', 'class': 'escolha_pessoa_qop'}))

    data_inicio_funcoes = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                          widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                          label='Data de início de funções')

    class Meta:
        model = QOPCargoPostoPessoal
        fields = [
            'qop',
            'referencia',
            'numero_ordem',
            'cargo',
            'posto',
            'qe_af_esp_cat_car',
            'oficiais',
            'sargentos',
            'pracas',
            'civis',
            'notas',
            'acumulacao',
            'pessoa_vinculada',
            'data_inicio_funcoes',
            'os_data_inicio_funcoes',
            'tipo_funcao_organica',
            'descricao_completa',
            'descricao_abreviada',
            'competencia',

        ]


class QOPCargoPostoPessoalAdminForm(forms.ModelForm):
    pessoa_vinculada = forms.ModelChoiceField(required=False, queryset=PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'), widget=forms.Select(attrs={'autocomplete': 'off'}))


    data_inicio_funcoes = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                          widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                          label='Data de início de funções')

    class Meta:
        model = QOPCargoPostoPessoal
        fields = [
            'qop',
            'referencia',
            'numero_ordem',
            'cargo',
            'posto',
            'qe_af_esp_cat_car',
            'oficiais',
            'sargentos',
            'pracas',
            'civis',
            'notas',
            'acumulacao',
            'pessoa_vinculada',
            'data_inicio_funcoes',
            'os_data_inicio_funcoes',
            'tipo_funcao_organica',
            'descricao_completa',
            'descricao_abreviada',
            'competencia',
        ]
