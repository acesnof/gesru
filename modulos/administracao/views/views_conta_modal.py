from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group, User
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.db.models.deletion import ProtectedError, RestrictedError
from django.http import Http404, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods

from modulos.administracao.decorators import admin_adicionar_utilizadores
from modulos.administracao.forms_lista_global import PermissoesListaGlobalForm, PasswordListaGlobalForm, ApagarContaListaGlobalForm
from modulos.administracao.models import OrganizacaoGruposSeguranca
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaIdentificacao


def _secoes_grupos(form):
    selecionados = {str(valor) for valor in (form['role'].value() or [])}
    usados = set()
    secoes = []
    organizacoes = OrganizacaoGruposSeguranca.objects.prefetch_related(
        Prefetch('grupos_seguranca', queryset=Group.objects.order_by('name')),
    ).order_by('ordem', 'pk')
    for organizacao in organizacoes:
        grupos = []
        for grupo in organizacao.grupos_seguranca.all():
            if grupo.pk not in usados:
                grupos.append({'id': grupo.pk, 'nome': grupo.name, 'selecionado': str(grupo.pk) in selecionados})
                usados.add(grupo.pk)
        if grupos:
            secoes.append({'titulo': organizacao.grupo_geral, 'grupos': grupos})
    return secoes


@login_required(login_url='/login/')
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def admin_pessoa_conta_modal(request, pk, tipo):
    if tipo not in ('permissoes', 'password', 'apagar'):
        raise Http404('Tipo de edição inválido.')
    pode_grupos = request.user.groups.filter(name='ADMIN Administradores').exists()
    with transaction.atomic():
        pessoas = PessoaVinculada.objects.order_by('pk')
        if request.method == 'POST':
            pessoas = pessoas.select_for_update()
        pessoa = get_object_or_404(pessoas, pk=pk)
        if pessoa.conta_administrativa and not pode_grupos:
            raise Http404('Conta indisponível.')
        users = User.objects.order_by('pk')
        if request.method == 'POST':
            users = users.select_for_update()
        user = get_object_or_404(users, pk=pessoa.user_id)
        dados = request.POST if request.method == 'POST' else None
        if tipo == 'permissoes':
            form = PermissoesListaGlobalForm(dados, instance=user, prefix='pv-conta', pode_grupos=pode_grupos)
        elif tipo == 'password':
            form = PasswordListaGlobalForm(dados, instance=user, prefix='pv-conta')
        else:
            form = ApagarContaListaGlobalForm(dados, prefix='pv-conta')
        if request.method == 'POST' and form.is_valid():
            if tipo == 'apagar':
                propria_conta = user.pk == request.user.pk
                pessoa_id = pessoa.pk
                try:
                    with transaction.atomic():
                        user.delete()
                except (ProtectedError, RestrictedError):
                    form.add_error(None, 'Não é possível apagar esta conta porque existem registos associados que impedem a eliminação.')
                else:
                    return JsonResponse({'sucesso': True, 'apagada_id': pessoa_id,
                                         'mensagem': 'Conta apagada com sucesso.',
                                         'redirect': '/login/' if propria_conta else None})
        if request.method == 'POST' and tipo != 'apagar' and form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
            except IntegrityError:
                if tipo != 'permissoes':
                    raise
                form.add_error('username', 'Este NIM já está a ser utilizado.')
            else:
                if tipo == 'password' and user.pk == request.user.pk:
                    update_session_auth_hash(request, user)
                identificacao = PessoaVinculadaIdentificacao.objects.filter(user_id=user.pk).select_related('situacao_atual').first()
                situacao = identificacao.situacao_atual if identificacao else None
                return JsonResponse({
                    'sucesso': True,
                    'mensagem': 'Permissões e NIM guardados com sucesso.' if tipo == 'permissoes' else 'Password alterada com sucesso.',
                    'situacao_id': situacao.pk if situacao else None,
                    'situacao': str(situacao) if situacao else 'Sem situação',
                })
        context = {
            'form': form, 'pessoa': pessoa, 'tipo': tipo, 'action': request.path,
            'titulo': {'permissoes': 'Permissões', 'password': 'Alterar password', 'apagar': 'Apagar conta'}[tipo],
            'pode_grupos': pode_grupos, 'csrf_token': get_token(request),
        }
        if tipo == 'permissoes' and pode_grupos:
            context['secoes_grupos'] = _secoes_grupos(form)
        html = render_to_string('administracao/pessoas_vinculadas/_conta_modal_form.html', context)
        return JsonResponse({'sucesso': False, 'html': html}, status=422 if request.method == 'POST' else 200)
