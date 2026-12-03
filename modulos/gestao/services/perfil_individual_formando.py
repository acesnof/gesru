from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso, FormandosControloRequisicoes, FormandosPerfil
from modulos.gestao.services.curso_formacao import InscricaoCursoForm, CAMPOS_CURSO, CAMPOS_GUIA
from modulos.gestao.services.perfis_formandos import PerfilFormandoTabelaForm


class PerfilFormandoIndividualForm(PerfilFormandoTabelaForm):
    class Meta(PerfilFormandoTabelaForm.Meta):
        fields = PerfilFormandoTabelaForm.Meta.fields + ('entrada_gesdoc',)

    field_order = PerfilFormandoTabelaForm.Meta.fields + ('tipo_formacao', 'entrada_gesdoc')


class FormacaoIndividualForm(InscricaoCursoForm):
    class Meta(InscricaoCursoForm.Meta):
        fields = CAMPOS_CURSO + CAMPOS_GUIA + ('classificacao_ib', 'data_fim_ib', 'data_inicio_ic')
        widgets = {**InscricaoCursoForm.Meta.widgets,
            'data_fim_ib': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'data_inicio_ic': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.auto_id = 'pi-curso-%s'
        self.fields['classificacao_ib'].required = False
        for name in ('data_apresentacao', 'data_fecho'):
            self.fields[name].widget = forms.DateTimeInput(format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local', 'class': 'form-control'})


class RequisicaoForm(forms.ModelForm):
    class Meta:
        model = FormandosControloRequisicoes
        exclude = ('inscricao', 'tipo_cartao')
        widgets = {name: forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})
                   for name in ('ca_data_entrega', 'ca_data_devolvido', 'cp_data_entrega', 'cp_data_devolvido')}

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('auto_id', 'pi-req-%s')
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'pi-check' if isinstance(field, forms.BooleanField) else 'form-control'

    def clean(self):
        data = super().clean()
        for flag, prefix in (('cartao_acesso', 'ca'), ('cartao_parqueamento', 'cp')):
            if not data.get(flag):
                data[prefix + '_data_entrega'] = None
                data[prefix + '_devolvido'] = False
                data[prefix + '_data_devolvido'] = None
            elif not data.get(prefix + '_devolvido'):
                data[prefix + '_data_devolvido'] = None
        if not data.get('cartao_acesso'):
            data['numero_cartao'] = None
        elif not data.get('ca_devolvido') and data.get('numero_cartao'):
            if FormandosControloRequisicoes.objects.filter(cartao_acesso=True, ca_devolvido=False,
                    numero_cartao=data['numero_cartao']).exclude(pk=self.instance.pk).exists():
                self.instance.numero_cartao = data['numero_cartao']
                self.add_error('numero_cartao', 'Este cartão de acesso já está em uso. Registe a devolução na inscrição anterior antes de o voltar a entregar.')
        if not data.get('cartao_parqueamento'):
            data['marca_modelo'] = data['matricula'] = ''
        else:
            for name in ('marca_modelo', 'matricula'):
                if not data.get(name):
                    self.add_error(name, 'Preencha os dados da viatura.')
                else:
                    data[name] = data[name].upper()
        return data


@transaction.atomic
def guardar_perfil(owner, data):
    type(owner).objects.select_for_update().get(pk=owner.pk)
    owner_fields = {'user_id': owner.pk} if owner._meta.model_name == 'user' else {'user_nao_vinculado_id': owner.pk}
    perfis = list(FormandosPerfil.objects.select_for_update().filter(**owner_fields).order_by('pk'))
    if len(perfis) > 1:
        raise ValidationError('Existem perfis repetidos. Resolva-os antes de guardar.')
    perfil = perfis[0] if perfis else FormandosPerfil(**owner_fields)
    form = PerfilFormandoIndividualForm(data, instance=perfil)
    form.auto_id = 'pi-perfil-%s'
    if form.is_valid():
        form.save()
        return form, True
    return form, False


@transaction.atomic
def guardar_formacao(inscricao_id, owner, data):
    filtro = {'user_id': owner.pk} if owner._meta.model_name == 'user' else {'user_nao_vinculado_id': owner.pk}
    inscricao = FormandosFormacaoEmCurso.objects.select_for_update().filter(pk=inscricao_id, **filtro).order_by('pk').first()
    if not inscricao:
        raise ValidationError('Esta inscrição não pertence ao formando.')
    requisicao = FormandosControloRequisicoes.objects.select_for_update().filter(inscricao=inscricao).first()
    if requisicao is None:
        requisicao = FormandosControloRequisicoes(inscricao=inscricao)
    curso_form = FormacaoIndividualForm(data, instance=inscricao)
    requisicao_form = RequisicaoForm(data, instance=requisicao)
    curso_valido, requisicao_valida = curso_form.is_valid(), requisicao_form.is_valid()
    if not curso_valido or not requisicao_valida:
        return curso_form, requisicao_form, False
    curso_form.instance.save(update_fields=FormacaoIndividualForm.Meta.fields)
    if requisicao.pk or requisicao_form.cleaned_data.get('cartao_acesso') or requisicao_form.cleaned_data.get('cartao_parqueamento'):
        requisicao_form.save()
    return curso_form, requisicao_form, True
