from modulos.qop.models import *
import django_filters
from django.forms import *


class CPPFilter(django_filters.FilterSet):
    qop = django_filters.ModelMultipleChoiceFilter(
        queryset=QOP.objects.all(),
        field_name='qop',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = QOPCargoPostoPessoal
        fields = ['qop']
