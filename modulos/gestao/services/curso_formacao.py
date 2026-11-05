"""Edição das inscrições de um curso, sem alterar os dados pessoais."""
from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso

CAMPOS_CURSO = ('aproveitamento', 'classificacao', 'diploma_certificado',
                'numero_diploma_certificado', 'aumento_abate', 'aumento_abate_motivo')
CAMPOS_GUIA = ('nr_guia_marcha', 'data_apresentacao', 'data_fecho', 'guia_marcha_observacoes')


class InscricaoCursoForm(forms.ModelForm):
    class Meta:
        model = FormandosFormacaoEmCurso
        fields = CAMPOS_CURSO + CAMPOS_GUIA
        widgets = {
            'classificacao': forms.NumberInput(attrs={'step': '0.01'}),
            'data_apresentacao': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'hidden'}),
            'data_fecho': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'hidden'}),
            'guia_marcha_observacoes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('auto_id', False)
        super().__init__(*args, **kwargs)
        self.fields['classificacao'].required = False
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control form-control-sm', 'aria-label': field.label})
            if name in ('data_apresentacao', 'data_fecho'):
                field.input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']

    def clean(self):
        data = super().clean()
        inicio, fim = data.get('data_apresentacao'), data.get('data_fecho')
        if inicio and fim and fim < inicio:
            self.add_error('data_fecho', 'A data de fecho não pode ser anterior à apresentação.')
        return data


def inscricoes_curso(curso_id):
    return FormandosFormacaoEmCurso.objects.filter(formacao_em_curso_id=curso_id).select_related(
        'user__pessoa_vinculada', 'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico', 'user_nao_vinculado',
        'formacao_em_curso__pfa__oferta_formativa', 'formacao_em_curso__oferta_formativa',
    ).order_by(
        F('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem').asc(nulls_last=True),
        F('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa').asc(nulls_last=True),
        'user__username', 'pk',
    )


@transaction.atomic
def guardar_inscricoes(curso_id, linhas):
    if not isinstance(linhas, list) or not linhas or len(linhas) > 2000:
        raise ValidationError('Envie entre 1 e 2000 inscrições.')
    if any(not isinstance(linha, dict) or not str(linha.get('id', '')).isdecimal() for linha in linhas):
        raise ValidationError('Lista de inscrições inválida.')
    ids = [int(linha['id']) for linha in linhas]
    if len(ids) != len(set(ids)):
        raise ValidationError('A lista contém inscrições repetidas.')
    registos = {r.pk: r for r in FormandosFormacaoEmCurso.objects.select_for_update().filter(
        formacao_em_curso_id=curso_id, pk__in=ids).order_by('pk')}
    if len(registos) != len(ids):
        raise ValidationError('Uma das inscrições já não pertence a este curso. Atualize a lista.')
    forms, erros = [], {}
    for linha, pk in zip(linhas, ids):
        form = InscricaoCursoForm(linha, instance=registos[pk])
        if form.is_valid():
            forms.append(form)
        else:
            erros[str(pk)] = {name: [str(message) for message in messages] for name, messages in form.errors.items()}
    if erros:
        return [], erros
    for form in forms:
        form.instance.save(update_fields=CAMPOS_CURSO + CAMPOS_GUIA)
    return ids, {}
