import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import F
from modulos.pessoas.vinculadas.models import FormacaoEmCurso, FormandosFormacaoEmCurso, PessoaVinculadaIdentificacao
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods
from modulos.gestao.decorators import admin_em_secform_formacao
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


def _titulo_curso(curso):
    pfa = curso.pfa
    if not pfa:
        return f'{curso.codigo_curso or ""} · {getattr(curso.oferta_formativa, "designacao", "") or "Formação"}'
    oferta = pfa.oferta_formativa
    inicio = pfa.data_inicio.strftime('%d/%m/%Y') if pfa.data_inicio else 'Sem data'
    return f'{inicio} · {curso.codigo_curso or pfa.numero or ""} · {getattr(oferta, "designacao", "") or "Curso"} · PFA {pfa.pfa.ano}'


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
            nim = request.POST.get('nim', '').strip()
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
    cursos = FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa').order_by(F('pfa__data_inicio').desc(nulls_last=True), '-pk')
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
@require_http_methods(['GET'])
def em_secform_formacao_formandos_listagem_geral(request):
    from datetime import date
    from django.utils import timezone
    from modulos.gestao.services.listagem_formandos import inscricoes_no_dia, linhas_listagem
    data_pesquisa = request.GET.get('data') or timezone.localdate().isoformat()
    curso_id = request.GET.get('curso', '')
    erro = ''
    try:
        dia = date.fromisoformat(data_pesquisa)
    except ValueError:
        dia = timezone.localdate()
        erro = 'Indique uma data válida.'
    inscricoes = inscricoes_no_dia(dia)
    cursos = list(FormacaoEmCurso.objects.filter(pk__in=inscricoes.values('formacao_em_curso_id')).select_related(
        'pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa'))
    if curso_id:
        if not curso_id.isdecimal():
            erro = 'Escolha um curso válido.'
        else:
            inscricoes = inscricoes.filter(formacao_em_curso_id=curso_id)
            selecionado = FormacaoEmCurso.objects.select_related('pfa__pfa', 'pfa__oferta_formativa', 'oferta_formativa').filter(pk=curso_id).first()
            if not selecionado:
                erro = 'Escolha um curso válido.'
            elif selecionado.pk not in {curso.pk for curso in cursos}:
                cursos.append(selecionado)
    def ordem_curso(curso):
        oferta = (curso.pfa.oferta_formativa if curso.pfa else None) or curso.oferta_formativa
        return ((getattr(oferta, 'designacao', '') or '').casefold(), curso.codigo_curso or '', curso.pk)
    cursos.sort(key=ordem_curso)
    if erro:
        inscricoes = inscricoes.none()
    context = {'linhas': linhas_listagem(inscricoes), 'data_pesquisa': data_pesquisa,
               'curso_id': curso_id, 'erro': erro,
               'cursos': [{'id': str(c.pk), 'titulo': _titulo_curso(c)} for c in cursos]}
    return render(request, 'gestao/em/secform/formandos/listagem_geral/index.html', context)

