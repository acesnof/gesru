from modulos.pessoas.vinculadas.models import *
from modulos.alimentacao.models import *
import django_filters
from django.forms import *
from gesru import settings


class UserFilter(django_filters.FilterSet):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', ]


class PessoaVinculadaFilter(django_filters.FilterSet):
    class Meta:
        model = PessoaVinculada
        fields = ['user', 'nome', ]


# Companhia de Comando e Serviços

class PessoasVinculadasFilter(django_filters.FilterSet):
    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    postos_categorias_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    situacoes_gerais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesGerais.objects.filter(
        ordem__in=[1, 2]),
        field_name='user__pessoa_vinculada_identificacao__situacao_geral_id',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = PessoaVinculada
        fields = ['postos_categorias_civis', 'subunidade', 'situacoes_gerais']
