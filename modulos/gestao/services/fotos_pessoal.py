"""Editor e armazenamento das fotografias partilhadas do pessoal."""
import logging
from io import BytesIO
from os import chmod, replace
from pathlib import Path
from shutil import copyfileobj
from stat import S_IMODE
from tempfile import NamedTemporaryFile

from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from PIL import Image, UnidentifiedImageError

from modulos.gestao.forms import FotosPessoalMultimediaForm
from modulos.gestao.services.fundo_fotos_pessoal import remover_fundo
from modulos.gestao.templates_secretarias import render_secretaria
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaFoto


logger = logging.getLogger(__name__)


def resposta_remover_fundo(request):
    foto = request.FILES.get('foto')
    if not foto or foto.size > 12 * 1024 * 1024:
        return JsonResponse({'erro': 'Escolhe uma imagem válida até 12 MB.'}, status=400)
    try:
        resultado = remover_fundo(foto)
    except (UnidentifiedImageError, Image.DecompressionBombError, ValueError):
        return JsonResponse({'erro': 'Não foi possível ler a imagem. Experimenta outra fotografia.'}, status=400)
    except Exception:
        logger.exception('Falha ao remover localmente o fundo de uma fotografia.')
        return JsonResponse({'erro': 'Não foi possível remover o fundo. Podes continuar a editar a fotografia original.'}, status=503)
    return HttpResponse(resultado, content_type='image/png', headers={'Cache-Control': 'no-store'})


def _preparar_substituicao(foto_anterior, upload):
    caminho = Path(foto_anterior.path)
    formato = Image.registered_extensions().get(caminho.suffix.lower())
    if formato is None:
        raise ValueError('O formato do ficheiro anterior não é compatível com a substituição.')
    if upload.image.format == formato:
        upload.seek(0)
        return caminho, upload

    conteudo = BytesIO()
    with Image.open(upload) as imagem:
        if formato == 'JPEG':
            imagem.convert('RGB').save(conteudo, formato, quality=95)
        else:
            imagem.save(conteudo, formato)
    conteudo.seek(0)
    return caminho, conteudo


def _substituir_foto(caminho, conteudo):
    # O caminho visível só é substituído depois de escrita a imagem completa.
    with NamedTemporaryFile(dir=caminho.parent, delete=False) as temporario:
        temp = Path(temporario.name)
    try:
        with temp.open('wb') as destino:
            copyfileobj(conteudo, destino)
        if caminho.exists():
            chmod(temp, S_IMODE(caminho.stat().st_mode))
        replace(temp, caminho)
    finally:
        temp.unlink(missing_ok=True)


@transaction.atomic
def guardar_fotos_pessoal(request, pessoa):
    foto_obj, _ = PessoaVinculadaFoto.objects.select_for_update().get_or_create(user_id=pessoa.user_id)

    form = FotosPessoalMultimediaForm(request.POST, request.FILES, instance=foto_obj)
    anteriores = {campo: getattr(foto_obj, campo) for campo in form.fields}

    if form.is_valid():
        alterados = list(form.changed_data)
        substituicoes = {}
        for campo in alterados:
            anterior = anteriores[campo]
            upload = request.FILES.get(campo)
            if not anterior or not upload:
                continue
            outro_campo = 'foto_lateral' if campo == 'foto' else 'foto'
            partilhado = PessoaVinculadaFoto.objects.filter(
                Q(foto=anterior.name) | Q(foto_lateral=anterior.name),
            ).exclude(pk=foto_obj.pk).exists() or anteriores[outro_campo].name == anterior.name
            if partilhado:
                form.add_error(campo, 'O ficheiro anterior está associado a outra fotografia e não pode ser substituído pelo mesmo nome.')
                continue
            try:
                substituicoes[campo] = _preparar_substituicao(anterior, upload)
            except (OSError, ValueError, KeyError) as erro:
                form.add_error(campo, f'Não foi possível preparar a imagem no formato anterior: {erro}' if isinstance(erro, ValueError)
                               else 'Não foi possível preparar a imagem no formato anterior.')

        if not form.errors:
            for campo, (caminho, conteudo) in substituicoes.items():
                try:
                    _substituir_foto(caminho, conteudo)
                except OSError:
                    form.add_error(campo, 'Não foi possível substituir o ficheiro anterior.')
                else:
                    setattr(foto_obj, campo, anteriores[campo])
                    alterados.remove(campo)

        if not form.errors:
            if alterados:
                form.save(commit=False).save(update_fields=alterados)
    return form


def contexto_editor_fotos(pessoa):
    foto = getattr(pessoa.user, 'pessoa_vinculada_foto', None) or PessoaVinculadaFoto(user=pessoa.user)
    return {
        'pessoa': pessoa,
        'foto_obj': foto,
        'form': FotosPessoalMultimediaForm(instance=foto),
        'foto_url': foto.url_frontal,
        'foto_lateral_url': foto.url_lateral,
    }


def editar_fotos_perfil(request, pk, *, area):
    pessoa = get_object_or_404(PessoaVinculada, user_id=pk)
    if request.method == 'POST':
        if request.POST.get('acao') == 'remover_fundo':
            return resposta_remover_fundo(request)
        form = guardar_fotos_pessoal(request, pessoa)
        if not form.errors:
            return redirect(f'{area}_pessoas_vinculadas_detalhe', pk=pk)
        if request.headers.get('X-Perfil-Modal') == '1':
            return JsonResponse({'erros': dict(form.errors)}, status=400)

    contexto = contexto_editor_fotos(pessoa)
    if request.method == 'POST':
        contexto['form'] = form
    return render_secretaria(request, 'gestao/comum/pessoas/edicao/dados_biograficos_foto_editar.html',
                             contexto, area=area)
