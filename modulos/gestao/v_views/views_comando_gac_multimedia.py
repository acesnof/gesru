"""Gabinete de Apoio ao Comandante — Multimédia (fotografias do pessoal). Antes estava na SOIS."""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from modulos.gestao.services.fotos_pessoal import contexto_editor_fotos, guardar_fotos_pessoal, resposta_remover_fundo
from modulos.permissoes import admin_comando_gac
from modulos.pessoas.vinculadas.models import PessoaVinculada


@login_required(login_url="/login/")
@user_passes_test(admin_comando_gac, login_url='/acesso_negado/')
@require_POST
def comando_gac_multimedia_fotos_remover_fundo(request):
    return resposta_remover_fundo(request)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_gac, login_url='/acesso_negado/')
def comando_gac_multimedia_pessoas_fotos(request):
    pessoas = (
        PessoaVinculada.objects.filter(
            Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            ),
            conta_administrativa=False,
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_foto',
        )
        .distinct()
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    pessoas_lista = []
    for pessoa in pessoas:
        foto_obj = getattr(pessoa.user, 'pessoa_vinculada_foto', None)

        pessoas_lista.append({
            'id': pessoa.id,
            'pessoa': pessoa,
            'foto_url': foto_obj.url_frontal if foto_obj else None,
            'foto_lateral_url': foto_obj.url_lateral if foto_obj else None,
            'subunidade_abreviatura_interna': (
                pessoa.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna
                if getattr(pessoa.user, 'pessoa_vinculada_colocacao', None)
                   and pessoa.user.pessoa_vinculada_colocacao.subunidade
                else ''
            )
        })

    context = {
        'pessoas': pessoas_lista,
    }
    return render(request, 'gestao/comando/gabinete_apoio_comandante/multimedia/pessoas_fotos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_gac, login_url='/acesso_negado/')
def comando_gac_multimedia_pessoas_fotos_modal(request, pessoa_id):
    pessoa = get_object_or_404(
        PessoaVinculada.objects.select_related(
            'user',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        ),
        pk=pessoa_id
    )

    html = render_to_string(
        'gestao/comando/gabinete_apoio_comandante/multimedia/modal_editar_fotos.html',
        contexto_editor_fotos(pessoa), request=request,
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_comando_gac, login_url='/acesso_negado/')
def comando_gac_multimedia_pessoas_fotos_guardar(request, pessoa_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'erro': 'Método inválido.'}, status=405)

    pessoa = get_object_or_404(PessoaVinculada, pk=pessoa_id)
    form = guardar_fotos_pessoal(request, pessoa)
    if form.errors:
        return JsonResponse({'success': False, 'erros': dict(form.errors)}, status=400)

    return JsonResponse({
        'success': True,
        'message': 'Fotos atualizadas com sucesso.',
        'foto_url': form.instance.url_frontal,
        'foto_lateral_url': form.instance.url_lateral,
    })
