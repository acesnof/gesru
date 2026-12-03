"""Perfis globais dos formandos, selecionados pelas inscrições num curso."""
from collections import defaultdict
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from modulos.pessoas.vinculadas.models import FormandosPerfil, FormandosFormacaoEmCurso, PessoaNaoVinculada
from modulos.gestao.services.curso_formacao import inscricoes_curso

CAMPOS_PERFIL = ('ueo', 'ramo_fonte', 'arma_servico', 'proveniencia_aumentos', 'nr_cfs')


class PerfilFormandoTabelaForm(forms.ModelForm):
    tipo_formacao = forms.ChoiceField(choices=(('', 'Nenhum'), ('TPO', 'TPO'), ('CFS', 'CFS')),
                                      required=False, label='TPO / CFS')

    class Meta:
        model = FormandosPerfil
        fields = CAMPOS_PERFIL

    def __init__(self, *args, ramo_inicial='', **kwargs):
        kwargs.setdefault('auto_id', False)
        super().__init__(*args, **kwargs)
        self.initial['tipo_formacao'] = 'TPO' if self.instance.tpo else 'CFS' if self.instance.cfs else ''
        if not self.instance.ramo_fonte and ramo_inicial in dict(FormandosPerfil.RAMO):
            self.initial['ramo_fonte'] = ramo_inicial
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control form-control-sm', 'aria-label': field.label})

    def save(self, commit=True):
        instance = super().save(commit=False)
        tipo = self.cleaned_data['tipo_formacao']
        instance.tpo, instance.cfs = tipo == 'TPO', tipo == 'CFS'
        if commit:
            if instance.pk:
                instance.save(update_fields=tuple(self._meta.fields) + ('tpo', 'cfs'))
            else:
                instance.save()
        return instance


def linhas_perfis(curso_id):
    inscricoes = list(inscricoes_curso(curso_id))
    users = [r.user_id for r in inscricoes if r.user_id]
    externos = [r.user_nao_vinculado_id for r in inscricoes if r.user_nao_vinculado_id and not r.user_id]
    perfis = defaultdict(list)
    for perfil in FormandosPerfil.objects.filter(Q(user_id__in=users) | Q(user_nao_vinculado_id__in=externos)).order_by('pk'):
        key = ('user', perfil.user_id) if perfil.user_id else ('externo', perfil.user_nao_vinculado_id)
        perfis[key].append(perfil)
    # Reutilizar as escolhas de UEO em todas as linhas sem repetir consultas.
    choices = list(PerfilFormandoTabelaForm().fields['ueo'].choices)
    linhas = []
    for inscricao in inscricoes:
        key = ('user', inscricao.user_id) if inscricao.user_id else ('externo', inscricao.user_nao_vinculado_id)
        existentes = perfis[key]
        perfil = existentes[0] if existentes else FormandosPerfil(user_id=inscricao.user_id,
                                                                user_nao_vinculado_id=inscricao.user_nao_vinculado_id)
        ident = getattr(inscricao.user, 'pessoa_vinculada_identificacao', None) if inscricao.user_id else None
        form = PerfilFormandoTabelaForm(instance=perfil, ramo_inicial=getattr(ident, 'ramo', ''))
        form.fields['ueo'].choices = choices
        erro = 'Existem vários perfis desta pessoa. Resolva os perfis repetidos antes de atualizar.' if len(existentes) > 1 else ''
        if erro:
            for field in form.fields.values():
                field.disabled = True
        linhas.append({'inscricao': inscricao, 'form': form, 'erro': erro})
    return linhas


@transaction.atomic
def atualizar_perfil(curso_id, inscricao_id, dados):
    inscricao = FormandosFormacaoEmCurso.objects.select_for_update().filter(
        pk=inscricao_id, formacao_em_curso_id=curso_id).order_by('pk').first()
    if not inscricao:
        raise ValidationError('Este formando já não pertence ao curso selecionado. Atualize a lista.')
    if inscricao.user_id:
        User.objects.select_for_update().get(pk=inscricao.user_id)
        perfis = FormandosPerfil.objects.filter(user_id=inscricao.user_id)
        owner = {'user_id': inscricao.user_id}
    elif inscricao.user_nao_vinculado_id:
        PessoaNaoVinculada.objects.select_for_update().get(pk=inscricao.user_nao_vinculado_id)
        perfis = FormandosPerfil.objects.filter(user_nao_vinculado_id=inscricao.user_nao_vinculado_id)
        owner = {'user_nao_vinculado_id': inscricao.user_nao_vinculado_id}
    else:
        raise ValidationError('A inscrição não tem uma pessoa associada.')
    existentes = list(perfis.select_for_update().order_by('pk'))
    if len(existentes) > 1:
        raise ValidationError('Existem vários perfis desta pessoa. Resolva os perfis repetidos antes de atualizar.')
    form = PerfilFormandoTabelaForm(dados, instance=existentes[0] if existentes else FormandosPerfil(**owner))
    if not form.is_valid():
        return None, {name: [str(v) for v in values] for name, values in form.errors.items()}
    return form.save(), {}


@transaction.atomic
def atualizar_perfis(curso_id, linhas):
    if not isinstance(linhas, list) or not linhas or len(linhas) > 2000:
        raise ValidationError('Envie entre 1 e 2000 perfis.')
    if any(not isinstance(linha, dict) or not str(linha.get('inscricao', '')).isdecimal() or not isinstance(linha.get('dados'), dict) for linha in linhas):
        raise ValidationError('Lista de perfis inválida.')
    ids = [int(linha['inscricao']) for linha in linhas]
    if len(ids) != len(set(ids)):
        raise ValidationError('A lista contém inscrições repetidas.')
    erros = {}
    for linha in sorted(linhas, key=lambda item: int(item['inscricao'])):
        key = str(linha['inscricao'])
        try:
            perfil, campos = atualizar_perfil(curso_id, linha['inscricao'], linha['dados'])
            if campos:
                erros[key] = campos
        except ValidationError as exc:
            erros[key] = {'__all__': exc.messages}
    if erros:
        transaction.set_rollback(True)
        return [], erros
    return ids, {}
