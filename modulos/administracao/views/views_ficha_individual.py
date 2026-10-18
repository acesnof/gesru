from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils.text import slugify
from django.views.decorators.http import require_GET

from modulos.administracao.decorators import admin_adicionar_utilizadores, admin
from django.http import Http404
from modulos.administracao.ficha_individual import contexto_ficha, documento_word
from modulos.pessoas.vinculadas.models import PessoaVinculada


@login_required(login_url='/login/')
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
@require_GET
def admin_pessoa_ficha_individual(request, pk):
    pessoa = get_object_or_404(PessoaVinculada.objects.select_related('user'), pk=pk)
    if pessoa.conta_administrativa and not admin(request.user):
        raise Http404('Conta indisponível.')
    return resposta_ficha_individual(request, pessoa)


def resposta_ficha_individual(request, pessoa):
    contexto = contexto_ficha(pessoa, request.user)
    if request.GET.get('formato') == 'word':
        response = HttpResponse(documento_word(contexto), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        filename = f'Ficha_Individual_{slugify(pessoa.user.username)}_{contexto["emitido_em"]:%Y%m%d}.docx'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    else:
        response = render(request, 'administracao/pessoas_vinculadas/ficha_individual.html', contexto)
    response['Cache-Control'] = 'private, no-store'
    return response
