import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.db.models import F
from modulos.pessoas.vinculadas.models import FormacaoEmCurso, FormandosFormacaoEmCurso, PessoaVinculadaIdentificacao
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods
from modulos.permissoes import admin_em_secform_formacao
from modulos.gestao.services.documentos_curso import titulo_curso as _titulo_curso
from modulos.gestao.services.importacao_formandos import (
    User, Generos, PostosCategoriasCivis, FormasPrestacaoServico, SituacoesAtuais,
    UnidadesEstabelecimentosOrgaos, FormandoImportacaoForm, ler_fonte,
    extrair_candidatos, dados_existentes, guardar_formando, identificacao_ativa,
)


def _registo(user, request, candidato=None):
    dados = dados_existentes(user)
    identificacao = getattr(user, 'pessoa_vinculada_identificacao', None)
    ativo = identificacao_ativa(identificacao)
    if not ativo:
        dados['situacao_atual'] = SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first()
    if candidato and not ativo:
        if candidato.get('posto_categoria_civil'):
            dados['posto_categoria_civil'] = candidato['posto_categoria_civil']
            dados['situacao_geral'] = candidato['situacao_geral']
        dados['forma_prestacao_servico'] = candidato.get('forma_prestacao_servico', '')
        if request.POST.get('data_comum'):
            dados['data_colocacao_subunidade'] = request.POST['data_comum']
    form = _formulario(request, initial=dados, existente=True)
    if ativo:
        for field in form.fields.values():
            field.disabled = True
            field.widget.attrs['disabled'] = True
    return render_to_string('gestao/em/secform/formandos/gestao/_existente.html',
                            {'form': form, 'registo': {'id': user.pk, 'dados': dados, 'ativo': ativo}}, request=request)


def _formulario(request, **kwargs):
    form = FormandoImportacaoForm(**kwargs)
    if not hasattr(request, '_formandos_choices'):
        request._formandos_choices = {name: list(form.fields[name].choices) for name in (
            'genero', 'situacao_geral', 'forma_prestacao_servico')}
    for name, choices in request._formandos_choices.items():
        form.fields[name].choices = choices
    if not hasattr(request, '_formandos_postos'):
        request._formandos_postos = {}
    ramo = form.fields['posto_categoria_civil'].ramo
    if ramo not in request._formandos_postos:
        request._formandos_postos[ramo] = list(form.fields['posto_categoria_civil'].choices)
    form.fields['posto_categoria_civil'].choices = request._formandos_postos[ramo]
    return form


def _cursos_disponiveis():
    return FormacaoEmCurso.objects.filter(pfa__pfa__ativo=True).select_related(
        'pfa__pfa', 'pfa__oferta_formativa').order_by(F('pfa__data_inicio').desc(nulls_last=True), '-pk')


@transaction.atomic
def _associar_curso(request):
    acao = request.POST['acao']
    raw_ids = request.POST.getlist('user_ids')
    if not raw_ids or len(raw_ids) > 500 or any(not value.isdecimal() for value in raw_ids):
        raise ValidationError('Selecione uma lista válida de formandos já registados.')
    ids = sorted({int(value) for value in raw_ids})
    users = list(User.objects.select_for_update().filter(pk__in=ids).order_by('pk'))
    if len(users) != len(ids):
        raise ValidationError('Todos os formandos têm de estar registados antes de associar o curso.')
    curso_id = request.POST.get('formacao_em_curso', '')
    if not curso_id.isdecimal():
        raise ValidationError('Escolha uma formação válida.')
    # Remover continua possível mesmo quando o PFA entretanto ficou inativo.
    cursos = FormacaoEmCurso.objects.all() if acao in ('curso_apagar', 'curso_retirar') else _cursos_disponiveis()
    curso = cursos.filter(pk=curso_id).first()
    if not curso:
        raise ValidationError('Escolha uma formação de um PFA ativo.')
    inscricoes = FormandosFormacaoEmCurso.objects.filter(user_id__in=ids, formacao_em_curso=curso)
    if acao in ('curso_apagar', 'curso_retirar'):
        inscricoes.delete()
        return JsonResponse({'ok': True})
    diploma = request.POST.get('diploma_certificado')
    if acao != 'curso_prever' and diploma not in dict(FormandosFormacaoEmCurso.DIPLOMA_CERTIFICADO):
        raise ValidationError('Escolha o diploma/certificado.')
    excluidos = request.POST.getlist('excluded_ids')
    if any(not value.isdecimal() or int(value) not in ids for value in excluidos):
        raise ValidationError('Lista de formandos retirados inválida.')
    ids = [pk for pk in ids if pk not in {int(value) for value in excluidos}]
    users = [user for user in users if user.pk in ids]
    anterior = request.POST.get('curso_anterior', '')
    if anterior and not anterior.isdecimal():
        raise ValidationError('Curso anterior inválido.')
    editar_mesmo_curso = acao == 'curso_guardar' and anterior and int(anterior) == curso.pk
    duplicados = list(FormandosFormacaoEmCurso.objects.filter(user_id__in=ids, formacao_em_curso=curso)
                      .order_by('user__username').values('user_id', 'user__username', 'user__pessoa_vinculada__nome'))
    if acao == 'curso_prever':
        inscritos_ids = {item['user_id'] for item in duplicados}
        participantes = []
        for user in User.objects.filter(pk__in=ids).select_related(
                'pessoa_vinculada', 'pessoa_vinculada_identificacao__posto_categoria_civil').order_by('username'):
            pessoa = getattr(user, 'pessoa_vinculada', None)
            identificacao = getattr(user, 'pessoa_vinculada_identificacao', None)
            posto = getattr(identificacao, 'posto_categoria_civil', None)
            participantes.append({'id': user.pk, 'nim': user.username,
                                  'nome': getattr(pessoa, 'nome', '') or '',
                                  'posto': posto.designacao_para_ramo(identificacao.ramo) if posto else '',
                                  'inscrito': user.pk in inscritos_ids})
        return JsonResponse({'ok': True, 'participantes': participantes,
                             'duplicados': sorted(inscritos_ids)})
    if duplicados and not editar_mesmo_curso:
        confirmados = set(request.POST.getlist('duplicados_confirmados'))
        if any(str(item['user_id']) not in confirmados for item in duplicados):
            nomes = [f"{item['user__username']} - {item['user__pessoa_vinculada__nome'] or ''}".rstrip(' -')
                     for item in duplicados]
            restantes = len(ids) - len(duplicados)
            mensagem = 'Já estão inscritos neste curso:\n' + '\n'.join(nomes)
            mensagem += f'\n\nSerão associados os restantes {restantes} formando(s). As inscrições existentes serão mantidas.'
            return JsonResponse({'ok': True, 'confirmacao_necessaria': True, 'message': mensagem,
                                 'duplicados': [item['user_id'] for item in duplicados]})
        duplicados_ids = {item['user_id'] for item in duplicados}
        ids = [pk for pk in ids if pk not in duplicados_ids]
        users = [user for user in users if user.pk in ids]
    if anterior and int(anterior) != curso.pk:
        FormandosFormacaoEmCurso.objects.filter(user_id__in=ids, formacao_em_curso_id=anterior).delete()
    for user in users:
        existentes = FormandosFormacaoEmCurso.objects.filter(user=user, formacao_em_curso=curso)
        if existentes.exists():
            existentes.update(diploma_certificado=diploma)
        else:
            FormandosFormacaoEmCurso.objects.create(user=user, formacao_em_curso=curso, diploma_certificado=diploma)
    adido = SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first()
    if not adido:
        raise ValidationError('Configure a situação Adido antes de associar formandos.')
    for identificacao in PessoaVinculadaIdentificacao.objects.select_for_update().filter(
            user_id__in=[int(value) for value in raw_ids]).exclude(
        user_id__in=[int(value) for value in excluidos]).order_by('pk'):
        if not identificacao_ativa(identificacao):
            identificacao.situacao_atual = adido
            identificacao.save(update_fields=['situacao_atual'])
    return JsonResponse({'ok': True, 'curso': {'id': curso.pk, 'titulo': _titulo_curso(curso), 'diploma': diploma}})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secform_formandos_adicionar(request):
    if request.method == 'GET':
        postos = list(PostosCategoriasCivis.objects.all())
        formas = list(FormasPrestacaoServico.objects.prefetch_related('postos_categorias_civis'))
        return render(request, 'gestao/em/secform/formandos/gestao/index.html', {
            'cursos_associacao': [{'id': c.pk, 'titulo': _titulo_curso(c)} for c in _cursos_disponiveis()],
            'cursos_verificacao': [{'id': c.pk, 'titulo': _titulo_curso(c)} for c in
                                   FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa')
                      .order_by(F('pfa__data_inicio').desc(nulls_last=True), '-pk')],
            'diplomas_associacao': FormandosFormacaoEmCurso.DIPLOMA_CERTIFICADO,
            'form_manual': _formulario(request, initial={
                'situacao_atual': SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first(),
                'unidade_estabelecimento_orgao': UnidadesEstabelecimentosOrgaos.objects.filter(extenso__iexact='Regimento de Transmissões').first(),
            }),
            'config_importacao': {
                'postos': [{'id': p.pk, 'situacao': p.situacao_geral_id,
                            'designacoes': {ramo: ((p.equiv_marinha_abreviatura or '').strip() if ramo == 'Marinha'
                                                   else p.designacao_para_ramo(ramo))
                                            for ramo, _ in PessoaVinculadaIdentificacao.RAMO_CHOICES}}
                           for p in postos],
                'formas': [{'id': f.pk, 'postos': [p.pk for p in f.postos_categorias_civis.all()]} for f in formas],
            },
        })
    acao = request.POST.get('acao')
    try:
        if acao == 'curso_carregar':
            curso_id = request.POST.get('formacao_em_curso', '')
            if not curso_id.isdecimal():
                raise ValidationError('Escolha um curso válido.')
            curso = get_object_or_404(FormacaoEmCurso.objects.select_related(
                'pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa'), pk=curso_id)
            inscricoes = list(FormandosFormacaoEmCurso.objects.filter(formacao_em_curso=curso)
                              .select_related('user__pessoa_vinculada',
                                              'user__pessoa_vinculada_identificacao__situacao_atual',
                                              'user__pessoa_vinculada_colocacao').order_by('user__username'))
            diplomas = {inscricao.diploma_certificado for inscricao in inscricoes}
            diploma = next(iter(diplomas)) if len(diplomas) == 1 else 'Frequência'
            return JsonResponse({'ok': True, 'registos': ''.join(_registo(i.user, request) for i in inscricoes),
                                 'total': len(inscricoes), 'curso': {'id': curso.pk,
                                                                     'titulo': _titulo_curso(curso), 'diploma': diploma or 'Frequência'}})
        if acao == 'verificar_nim':
            nim = request.POST.get('nim', '').strip().upper()
            if not nim or len(nim) > User._meta.get_field('username').max_length:
                raise ValidationError('Indique um NIM válido, até 150 caracteres.')
            user = User.objects.filter(username=nim).first()
            if user:
                curso_id = request.POST.get('formacao_em_curso', '')
                inscrito = bool(curso_id.isdecimal() and FormandosFormacaoEmCurso.objects.filter(
                    user=user, formacao_em_curso_id=curso_id).exists())
                return JsonResponse({'ok': True, 'existente': True, 'id': user.pk,
                                     'inscrito': inscrito, 'html': _registo(user, request)})
            dados = {name: '' for name in FormandoImportacaoForm.base_fields}
            dados.update(nim=nim,
                         situacao_atual=SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first(),
                         unidade_estabelecimento_orgao=UnidadesEstabelecimentosOrgaos.objects.filter(
                             extenso__iexact='Regimento de Transmissões').first())
            return JsonResponse({'ok': True, 'existente': False, 'html': render_to_string(
                'gestao/em/secform/formandos/gestao/_linha.html',
                {'form': _formulario(request, initial=dados), 'manual': True}, request=request)})
        if acao in ('curso_guardar', 'curso_apagar', 'curso_retirar', 'curso_adicionar', 'curso_prever'):
            return _associar_curso(request)
        if acao == 'analisar':
            candidatos, avisos = extrair_candidatos(
                ler_fonte(request.FILES.get('ficheiro'), request.POST.get('texto', '')),
                list(PostosCategoriasCivis.objects.all()), list(FormasPrestacaoServico.objects.prefetch_related('postos_categorias_civis')))
            users = {u.username: u for u in User.objects.filter(username__in=[c['nim'] for c in candidatos]).select_related(
                'pessoa_vinculada__genero', 'pessoa_vinculada_identificacao__posto_categoria_civil',
                'pessoa_vinculada_identificacao__forma_prestacao_servico',
                'pessoa_vinculada_identificacao__situacao_atual', 'pessoa_vinculada_colocacao__subunidade')}
            adido = SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first()
            rtm = UnidadesEstabelecimentosOrgaos.objects.filter(extenso__iexact='Regimento de Transmissões').first()
            masculino = Generos.objects.filter(extenso__iexact='Masculino').first()
            if not adido or not rtm:
                avisos.append('Configure a situação Adido e a U/E/O Regimento de Transmissões antes de inserir novos formandos.')
            registos = []
            for candidato in candidatos:
                user = users.get(candidato['nim'])
                if user:
                    registos.append(_registo(user, request, candidato))
                else:
                    candidato.update(genero=masculino.pk if masculino else '',
                                     situacao_atual=adido.pk if adido else '',
                                     unidade_estabelecimento_orgao=rtm.pk if rtm else '',
                                     data_colocacao_subunidade=request.POST.get('data_comum', ''))
                    form = _formulario(request, initial=candidato)
                    registos.append(render_to_string('gestao/em/secform/formandos/gestao/_novo.html',
                                                     {'form': form, 'candidato': candidato}, request=request))
            return JsonResponse({'ok': True, 'registos': ''.join(registos),
                                 'total': len(candidatos), 'avisos': avisos})
        if acao == 'editar':
            user = get_object_or_404(User, pk=request.POST.get('user_id'))
            if identificacao_ativa(getattr(user, 'pessoa_vinculada_identificacao', None)):
                raise PermissionDenied('Os militares Ativos são apenas de consulta nesta página.')
            form = _formulario(request, initial=dados_existentes(user), existente=True)
            return JsonResponse({'ok': True, 'html': render_to_string(
                'gestao/em/secform/formandos/gestao/_campos.html', {'form': form}, request=request)})
        if acao == 'guardar':
            user_id = request.POST.get('user_id')
            if user_id:
                user = get_object_or_404(User, pk=user_id)
                if identificacao_ativa(getattr(user, 'pessoa_vinculada_identificacao', None)):
                    raise PermissionDenied('Os militares Ativos são apenas de consulta nesta página.')
                if user.username != request.POST.get('nim'):
                    raise ValidationError('Não é permitido alterar o NIM de um utilizador existente.')
            dados = request.POST.copy()
            adido = SituacoesAtuais.objects.filter(situacao_atual__iexact='Adido').first()
            if not adido:
                raise ValidationError('Configure a situação Adido antes de guardar formandos.')
            dados['situacao_atual'] = str(adido.pk)
            form = FormandoImportacaoForm(dados, existente=bool(user_id))
            if not form.is_valid():
                return JsonResponse({'ok': False, 'errors': form.errors}, status=400)
            user = guardar_formando(form, user_id=user_id)
            return JsonResponse({'ok': True, 'html': _registo(user, request), 'id': user.pk})
        raise ValidationError('Operação inválida.')
    except PermissionDenied as exc:
        return JsonResponse({'ok': False, 'message': str(exc)}, status=403)
    except ValidationError as exc:
        return JsonResponse({'ok': False, 'message': ' '.join(exc.messages)}, status=400)
    except ProtectedError:
        return JsonResponse({'ok': False, 'message': 'Esta inscrição tem uma requisição de material. Consulte o perfil individual e registe o Abate, se necessário, para preservar o histórico.'}, status=409)
    except IntegrityError:
        if acao in ('curso_guardar', 'curso_adicionar'):
            return JsonResponse({'ok': False, 'message': 'Um dos militares já está inscrito neste curso. Não é possível duplicar a inscrição.'}, status=409)
        return JsonResponse({'ok': False, 'message': 'O NIM já foi registado por outro pedido. Volte a analisar a lista.'}, status=409)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secform_formandos_curso_formacao(request):
    from modulos.gestao.services.curso_formacao import InscricaoCursoForm, inscricoes_curso, guardar_inscricoes
    from modulos.gestao.services.certificados import estados_certificados
    if request.method == 'POST':
        try:
            payload = json.loads(request.body)
            if not isinstance(payload, dict) or not str(payload.get('curso', '')).isdecimal():
                raise ValidationError('Escolha um curso válido.')
            curso = get_object_or_404(FormacaoEmCurso, pk=payload['curso'])
            ids, erros = guardar_inscricoes(curso.pk, payload.get('linhas'))
            if erros:
                return JsonResponse({'ok': False, 'errors': erros, 'message': 'Corrija os campos assinalados. Nenhuma alteração foi guardada.'}, status=400)
            certificados = estados_certificados(inscricoes_curso(curso.pk))
            return JsonResponse({'ok': True, 'ids': ids, 'certificados': certificados, 'message': f'{len(ids)} inscrição(ões) guardada(s).'})
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({'ok': False, 'message': 'Pedido inválido.'}, status=400)
        except ValidationError as exc:
            return JsonResponse({'ok': False, 'message': ' '.join(exc.messages)}, status=400)
        except IntegrityError:
            return JsonResponse({'ok': False, 'message': 'Não foi possível guardar as inscrições. Atualize a lista e tente novamente.'}, status=409)
    curso_id = request.GET.get('curso', '')
    if request.GET.get('formato') == 'json':
        if not curso_id.isdecimal():
            return JsonResponse({'ok': False, 'message': 'Escolha um curso válido.'}, status=400)
        curso = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa'), pk=curso_id)
        registos = list(inscricoes_curso(curso.pk))
        certificados = estados_certificados(registos)
        linhas = [{'inscricao': r, 'form': InscricaoCursoForm(instance=r), 'certificado': certificados[str(r.pk)]} for r in registos]
        html = render_to_string('gestao/em/secform/formandos/curso_formacao/_linhas.html', {'linhas': linhas}, request=request)
        documentos = render_to_string('gestao/em/secform/formandos/curso_formacao/_documentos.html',
                                      {'curso': curso}, request=request)
        return JsonResponse({'ok': True, 'html': html, 'total': len(linhas), 'titulo': _titulo_curso(curso),
                             'documentos': documentos})
    # Só cursos de PFA ativo e não anulados (estado «Cancelado» no PFA), do início mais recente para o mais antigo.
    cursos = FormacaoEmCurso.objects.filter(pfa__pfa__ativo=True).exclude(pfa__estado='Cancelado').select_related(
        'pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa').order_by(F('pfa__data_inicio').desc(nulls_last=True), '-pk')
    return render(request, 'gestao/em/secform/formandos/curso_formacao/index.html', {
        'cursos': [{'id': c.pk, 'titulo': _titulo_curso(c)} for c in cursos], 'campos': InscricaoCursoForm(),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secform_formandos_perfis(request):
    from modulos.gestao.services.perfis_formandos import linhas_perfis, atualizar_perfil, atualizar_perfis
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            if isinstance(data, dict) and 'linhas' in data:
                if not str(data.get('curso', '')).isdecimal():
                    raise ValidationError('Escolha um curso válido.')
                ids, erros = atualizar_perfis(data['curso'], data['linhas'])
                if erros:
                    return JsonResponse({'ok': False, 'errors': erros, 'message': 'Corrija os campos assinalados. Nenhum perfil foi alterado.'}, status=400)
                return JsonResponse({'ok': True, 'ids': ids, 'message': f'{len(ids)} perfil(is) atualizado(s).'})
            if not isinstance(data, dict) or not str(data.get('curso', '')).isdecimal() or not str(data.get('inscricao', '')).isdecimal() or not isinstance(data.get('dados'), dict):
                raise ValidationError('Escolha um curso e um formando válidos.')
            perfil, erros = atualizar_perfil(data['curso'], data['inscricao'], data['dados'])
            if erros:
                return JsonResponse({'ok': False, 'errors': erros, 'message': 'Corrija os campos assinalados.'}, status=400)
            return JsonResponse({'ok': True, 'id': perfil.pk, 'message': 'Perfil do formando atualizado.'})
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({'ok': False, 'message': 'Pedido inválido.'}, status=400)
        except ValidationError as exc:
            return JsonResponse({'ok': False, 'message': ' '.join(exc.messages)}, status=400)
        except IntegrityError:
            return JsonResponse({'ok': False, 'message': 'Não foi possível atualizar o perfil. Atualize a lista e tente novamente.'}, status=409)
    if request.GET.get('formato') == 'json':
        curso_id = request.GET.get('curso', '')
        if not curso_id.isdecimal():
            return JsonResponse({'ok': False, 'message': 'Escolha um curso válido.'}, status=400)
        curso = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa'), pk=curso_id)
        linhas = linhas_perfis(curso.pk)
        html = render_to_string('gestao/em/secform/formandos/perfis/_linhas.html', {'linhas': linhas}, request=request)
        return JsonResponse({'ok': True, 'html': html, 'total': len(linhas), 'titulo': _titulo_curso(curso)})
    cursos = FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa').order_by(F('pfa__data_inicio').desc(nulls_last=True), '-pk')
    return render(request, 'gestao/em/secform/formandos/perfis/index.html', {
        'cursos': [{'id': c.pk, 'titulo': _titulo_curso(c)} for c in cursos],
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secform_formacao_formandos_listagem_geral(request):
    from datetime import date
    from django.utils import timezone
    from modulos.gestao.services.listagem_formandos import inscricoes_no_dia, linhas_listagem, procurar_perfil_nim
    if request.GET.get('acao') == 'observacoes':
        return _observacoes_formando(request)
    if request.GET.get('acao') in ('cartoes_gerir', 'cartoes_disponibilidade'):
        from django.template.loader import render_to_string
        from django.db import transaction
        from modulos.pessoas.vinculadas.models import FormandosGestaoCartoes
        from modulos.gestao.services.cartoes_formandos import GestaoCartoesForm, disponibilidade_cartoes
        gerir = request.GET['acao'] == 'cartoes_gerir'
        if not gerir and request.method != 'GET':
            return JsonResponse({'ok': False}, status=405)
        if gerir:
            with transaction.atomic():
                config = FormandosGestaoCartoes.objects.select_for_update().filter(pk=1).first()
                form = GestaoCartoesForm(request.POST if request.method == 'POST' else None,
                                        instance=config or FormandosGestaoCartoes(pk=1))
                if request.method == 'POST' and form.is_valid():
                    FormandosGestaoCartoes.objects.update_or_create(pk=1, defaults=form.cleaned_data)
                    return JsonResponse({'ok': True})
                context = {'form': form, 'gerir': True}
        else:
            context = disponibilidade_cartoes(request.GET.get('pagina', 1))
            context['compacto'] = request.GET.get('compacto') == '1'
        html = render_to_string('gestao/em/secform/formandos/listagem_geral/_cartoes.html', context, request=request)
        return JsonResponse({'ok': request.method == 'GET', 'html': html})
    if request.GET.get('acao') == 'requisicao':
        from django.http import Http404
        from django.db import transaction, IntegrityError
        from django.template.loader import render_to_string
        from modulos.pessoas.vinculadas.models import FormandosControloRequisicoes
        from modulos.gestao.services.perfil_individual_formando import RequisicaoForm
        inscricao_id = request.GET.get('inscricao', '')
        if not inscricao_id.isdecimal():
            raise Http404
        with transaction.atomic():
            inscricao = get_object_or_404(FormandosFormacaoEmCurso.objects.select_for_update(),
                pk=inscricao_id, formacao_em_curso__pfa__pfa__ativo=True)
            requisicao = FormandosControloRequisicoes.objects.filter(inscricao=inscricao).first()
            form = RequisicaoForm(request.POST if request.method == 'POST' else None,
                instance=requisicao or FormandosControloRequisicoes(inscricao=inscricao))
            if request.method == 'POST' and form.is_valid():
                try:
                    with transaction.atomic():
                        form.save()
                    return JsonResponse({'ok': True})
                except IntegrityError:
                    form.add_error(None, 'O cartão já foi atribuído a outra requisição. Confirme os dados.')
            html = render_to_string('gestao/em/secform/formandos/listagem_geral/_requisicao_modal.html',
                                    {'requisicao_form': form}, request=request)
            return JsonResponse({'ok': request.method == 'GET', 'html': html})
    if request.method != 'GET':
        return JsonResponse({'ok': False, 'message': 'Operação inválida.'}, status=400)
    if request.GET.get('acao') == 'procurar_nim':
        resultado = procurar_perfil_nim(request.GET.get('nim', ''))
        return JsonResponse(resultado, status=200 if resultado['ok'] else 400)
    data_pesquisa = request.GET.get('data') or timezone.localdate().isoformat()
    curso_id = request.GET.get('curso', '')
    erro = ''
    dia = timezone.localdate()
    pendentes = request.GET.get('pendentes') == '1'
    if not curso_id and not pendentes:
        try:
            dia = date.fromisoformat(data_pesquisa)
        except ValueError:
            erro = 'Indique uma data válida.'
    cursos = list(FormacaoEmCurso.objects.filter(pfa__pfa__ativo=True).select_related(
        'pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa').order_by(
            F('pfa__data_inicio').desc(nulls_last=True), '-pk'))
    todas = inscricoes_no_dia(dia, filtrar_data=False).filter(formacao_em_curso__pfa__pfa__ativo=True)
    inscricoes = inscricoes_no_dia(dia, filtrar_data=not bool(curso_id) and not pendentes).filter(formacao_em_curso__pfa__pfa__ativo=True)
    if curso_id:
        if not curso_id.isdecimal() or int(curso_id) not in {curso.pk for curso in cursos}:
            erro = 'Escolha um curso de um PFA ativo.'
        else:
            inscricoes = inscricoes.filter(formacao_em_curso_id=curso_id)
            todas = todas.filter(formacao_em_curso_id=curso_id)
    from modulos.gestao.services.requisicoes_formandos import resumo_requisicao
    atrasadas = [i.pk for i in todas if resumo_requisicao(i)['tipo'] == 'danger']
    if pendentes:
        inscricoes = inscricoes.filter(pk__in=atrasadas)
    if erro:
        inscricoes = inscricoes.none()
    context = {'linhas': linhas_listagem(inscricoes), 'data_pesquisa': data_pesquisa,
               'pendentes': pendentes, 'total_pendentes': len(atrasadas),
               'curso_id': curso_id, 'erro': erro,
               'titulo_lista': 'Requisições por regularizar' if pendentes else ('Formandos do curso selecionado' if curso_id else 'Formandos em formação na data selecionada'),
               'cursos': [{'id': str(c.pk), 'titulo': _titulo_curso(c)} for c in cursos]}
    return render(request, 'gestao/em/secform/formandos/listagem_geral/index.html', context)


def _observacoes_formando(request):
    from django.http import Http404
    from modulos.pessoas.vinculadas.models import FormandosPerfil

    inscricao_id = request.GET.get('inscricao', '')
    if not inscricao_id.isascii() or not inscricao_id.isdecimal():
        raise Http404
    inscricao = get_object_or_404(
        FormandosFormacaoEmCurso.objects.select_related('user', 'user_nao_vinculado'),
        pk=inscricao_id, formacao_em_curso__pfa__pfa__ativo=True,
    )
    formando = inscricao.user or inscricao.user_nao_vinculado
    if formando is None:
        raise Http404
    titular = {'user_id': formando.pk} if inscricao.user_id else {'user_nao_vinculado_id': formando.pk}
    perfis = FormandosPerfil.objects.filter(**titular).order_by('pk')
    if request.method == 'GET':
        perfil = perfis.first()
        return JsonResponse({'observacoes': perfil.observacoes_listagem if perfil else ''})

    observacoes = request.POST.get('observacoes', '').strip()
    with transaction.atomic():
        type(formando).objects.select_for_update().get(pk=formando.pk)
        perfil = perfis.select_for_update().first()
        if perfil:
            perfil.observacoes_listagem = observacoes
            perfil.save(update_fields=['observacoes_listagem'])
        elif observacoes:
            perfis.create(**titular, observacoes_listagem=observacoes)
    return JsonResponse({'tem_observacoes': bool(observacoes)})



@login_required(login_url='/login/')
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secform_formacao_formandos_perfil_individual(request, pk, externo=False):
    from datetime import date
    from django.contrib import messages
    from django.http import Http404
    from django.shortcuts import redirect
    from django.utils import timezone
    from modulos.pessoas.vinculadas.models import PessoaNaoVinculada, FormandosPerfil, FormandosControloRequisicoes
    from modulos.gestao.services.perfil_individual_formando import (
        FormacaoIndividualForm, PerfilFormandoIndividualForm, RequisicaoForm, guardar_perfil, guardar_formacao)
    from modulos.gestao.services.requisicoes_formandos import estado_formacao, resumo_requisicao
    model = PessoaNaoVinculada if externo else User
    owner = get_object_or_404(model, pk=pk)
    filtro = {'user_nao_vinculado_id': pk} if externo else {'user_id': pk}
    inscricoes = list(FormandosFormacaoEmCurso.objects.filter(**filtro).select_related(
        'formacao_em_curso__pfa__oferta_formativa', 'formacao_em_curso__pfa__pfa',
        'formacao_em_curso__oferta_formativa', 'controlo_requisicoes').order_by('pk'))
    hoje = timezone.localdate()
    linhas = []
    for inscricao in inscricoes:
        curso = inscricao.formacao_em_curso
        oferta = ((curso.pfa.oferta_formativa if curso.pfa else None) or curso.oferta_formativa) if curso else None
        linhas.append({'inscricao': inscricao, 'estado': estado_formacao(inscricao, hoje),
                       'material': resumo_requisicao(inscricao, hoje),
                       'titulo': getattr(oferta, 'designacao', '') or 'Formação',
                       'codigo': curso.codigo_curso if curso else ''})
    prioritarias = sorted((l for l in linhas if l['estado']['prioridade'] < 2),
        key=lambda l: (l['estado']['prioridade'], l['estado']['inicio'] or date.max, l['inscricao'].pk))
    historico = sorted(linhas, key=lambda l: (l['estado']['inicio'] or date.min, l['inscricao'].pk), reverse=True)
    destaque = prioritarias[0] if prioritarias else None
    raw = request.POST.get('inscricao_id') if request.method == 'POST' and request.POST.get('acao') == 'formacao' else request.GET.get('inscricao')
    if request.method == 'POST' and request.POST.get('acao') == 'formacao' and not raw:
        raise Http404('Indique a inscrição a atualizar.')
    selecionada = (destaque or (historico[0] if historico else None))
    if raw:
        if not raw.isdecimal():
            raise Http404('Inscrição inválida.')
        selecionada = next((l for l in linhas if l['inscricao'].pk == int(raw)), None)
        if selecionada is None:
            raise Http404('Inscrição não encontrada para este formando.')
    perfis = list(FormandosPerfil.objects.filter(**filtro).order_by('pk'))
    perfil = perfis[0] if perfis else FormandosPerfil(**filtro)
    ramo = getattr(getattr(owner, 'pessoa_vinculada_identificacao', None), 'ramo', '') if not externo else ''
    perfil_form = PerfilFormandoIndividualForm(instance=perfil, ramo_inicial=ramo)
    perfil_form.auto_id = 'pi-perfil-%s'
    curso_form = FormacaoIndividualForm(instance=selecionada['inscricao']) if selecionada else None
    requisicao = getattr(selecionada['inscricao'], 'controlo_requisicoes', None) if selecionada else None
    requisicao_form = RequisicaoForm(instance=requisicao or FormandosControloRequisicoes()) if selecionada else None
    erro = ''
    if request.method == 'POST':
        try:
            acao = request.POST.get('acao')
            if acao == 'perfil':
                perfil_form, ok = guardar_perfil(owner, request.POST)
            elif acao == 'formacao' and selecionada:
                curso_form, requisicao_form, ok = guardar_formacao(selecionada['inscricao'].pk, owner, request.POST)
            else:
                raise ValidationError('Operação inválida.')
            if ok:
                messages.success(request, 'Perfil atualizado.' if acao == 'perfil' else 'Formação e requisição guardadas.')
                destino = request.path + (f"?inscricao={selecionada['inscricao'].pk}" if selecionada else '')
                return redirect(destino + ('#pi-perfil' if acao == 'perfil' else '#pi-formacao'))
            erro = 'Corrija os campos assinalados. Nenhuma alteração foi guardada.'
        except ValidationError as exc:
            erro = ' '.join(exc.messages)
        except IntegrityError:
            erro = 'O cartão já se encontra em uso noutra inscrição. Reveja o número ou a devolução.'
    pessoa = None if externo else getattr(owner, 'pessoa_vinculada', None)
    identificacao = pessoa.nim_posto_forma_arma_nome_completo if pessoa else str(owner)
    if externo:
        identificacao = ' '.join(str(v) for v in (owner.nim, owner.posto_categoria_civil, owner.nome) if v)
    legado = any(getattr(perfil, field) for field in ('cartao_acesso', 'cartao_parqueamento')) and not any(
        linha['material']['cartoes'] for linha in linhas)
    return render(request, 'gestao/em/secform/formandos/perfil_individual/index.html', {
        'owner': owner, 'identificacao': identificacao, 'externo': externo, 'perfil_form': perfil_form,
        'perfil_duplicado': len(perfis) > 1, 'erro': erro, 'destaque': destaque, 'historico': historico,
        'selecionada': selecionada, 'curso_form': curso_form, 'requisicao_form': requisicao_form,
        'legado': legado, 'perfil_anterior': perfil, 'hoje': hoje,
        'campos_avaliacao': [curso_form[name] for name in ('aproveitamento', 'classificacao', 'classificacao_ib',
            'data_fim_ib', 'data_inicio_ic', 'diploma_certificado', 'numero_diploma_certificado',
            'aumento_abate', 'aumento_abate_motivo')] if curso_form else [],
        'campos_guia': [curso_form[name] for name in ('nr_guia_marcha', 'data_apresentacao', 'data_fecho',
                                                   'guia_marcha_observacoes')] if curso_form else [],
    }, status=400 if erro else 200)
