from django.db.models import Max
from django.db.models import Prefetch
from modulos.gestao.services.documentos_curso import RelatorioFinalForm
from functools import wraps
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.db.models.deletion import ProtectedError
from modulos.gestao.filters import *
from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from modulos.gestao.forms import *
from modulos.permissoes import (
    admin_em_secform,
    admin_em_secform_adicionar_utlizadores,
    admin_em_secform_formacao,
    admin_em_secform_sargento_formacao,
)
from django.db.models import Sum
from django.db.models import Count
from modulos.administracao.forms import *
from django.utils import timezone
from django.db.models import Q
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from datetime import datetime, timedelta
from modulos.gestao.services.relatorio_semanal import preparar_contagens, preparar_ferias
from django.db import transaction, IntegrityError
from django.core.exceptions import ValidationError
from modulos.anos import anos_aplicacao


DIAS_PREVISAO = 60
MESES_CURTOS = ("JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEC")
MESES_EXTENSO = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")
DIAS_SEMANA = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")


def _data_curta(valor):
    """30NOV26 (forma militar usada na secção)."""
    return f"{valor.day:02d}{MESES_CURTOS[valor.month - 1]}{str(valor.year)[-2:]}" if valor else ""


def _celulas_periodo(dias, inicio, fim, hoje):
    """Uma célula por dia: dentro do período, início/fim da barra, dia útil e hoje."""
    celulas = []
    for dia in dias:
        dentro = bool(inicio and fim and inicio <= dia["data"] <= fim)
        celulas.append({
            "dentro": dentro,
            "inicio": dentro and (dia["data"] == inicio or dia["indice"] == 0),
            "fim": dentro and (dia["data"] == fim or dia["indice"] == len(dias) - 1),
            "util": dia["util"],
            "hoje": dia["data"] == hoje,
        })
    return celulas


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform, login_url="/acesso_negado/")
def em_secform(request):
    """Painel da Secção de Formação: previsão (calendário), acessos, formação em curso e pessoal da secção."""
    from modulos.gestao.v_views.views_em_sois import _map_situacao_diaria_atual

    hoje = timezone.localdate()
    data_recebida = (request.GET.get("data") or "").strip()
    inicio = hoje
    if data_recebida:
        try:
            inicio = datetime.strptime(data_recebida, "%d/%m/%Y").date()
        except ValueError:
            messages.warning(request, "A data indicada não é válida. Foi usada a data de hoje.")
    fim = inicio + timedelta(days=DIAS_PREVISAO - 1)

    # ---------- dias do calendário ----------
    feriados = set(FeriadosGlobal.objects.filter(data__range=(inicio, fim)).values_list("data", flat=True))
    dias, meses = [], []
    for indice in range(DIAS_PREVISAO):
        dia = inicio + timedelta(days=indice)
        dias.append({
            "indice": indice,
            "data": dia,
            "numero": f"{dia.day:02d}",
            "semana": DIAS_SEMANA[dia.weekday()],
            "util": dia.isoweekday() < 6 and dia not in feriados,
            "feriado": dia in feriados,
            "hoje": dia == hoje,
            "inicio_mes": indice == 0 or dia.day == 1,
        })
        if not meses or meses[-1]["mes"] != (dia.year, dia.month):
            meses.append({"mes": (dia.year, dia.month), "nome": f"{MESES_EXTENSO[dia.month - 1]} {dia.year}", "dias": 0})
        meses[-1]["dias"] += 1

    # ---------- férias escolares ----------
    ferias = []
    for f in FeriasEscolares.objects.filter(data_inicio__lte=fim, data_fim__gte=inicio).order_by("data_inicio"):
        periodo = _data_curta(f.data_inicio) if f.data_inicio == f.data_fim else f"{_data_curta(f.data_inicio)} a {_data_curta(f.data_fim)}"
        ferias.append({
            "nome": f.designacao or "Férias escolares",
            "detalhe": periodo,
            "titulo": f"{f.designacao or 'Férias escolares'}: {periodo}",
            "celulas": _celulas_periodo(dias, f.data_inicio, f.data_fim, hoje),
        })

    # ---------- formações (atividades do calendário e tabelas) ----------
    formacoes_base = (
        FormacaoEmCurso.objects
        .filter(pfa__estado="Confirmado")
        .select_related(
            "pfa", "pfa__oferta_formativa",
            "diretor_curso__formador__user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "diretor_curso__formador__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "diretor_curso__formador__user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        )
    )
    formacoes_a_decorrer = formacoes_base.filter(pfa__data_inicio__lte=hoje, pfa__data_fim__gte=hoje).order_by("pfa__data_inicio", "codigo_curso")
    formacoes_futuras = formacoes_base.filter(pfa__data_inicio__gt=hoje).order_by("pfa__data_inicio", "codigo_curso")

    atividades = []
    for formacao in formacoes_base.filter(pfa__data_inicio__lte=fim, pfa__data_fim__gte=inicio).order_by("pfa__data_inicio", "codigo_curso"):
        pfa = formacao.pfa
        oferta = pfa.oferta_formativa
        edicao = f"{pfa.so_numero}ª edição" if pfa.numero else ""
        codigo = f"{formacao.codigo_curso}/{formacao.ano}" if formacao.codigo_curso else ""
        linha1 = " ".join(x for x in (f"{formacao.tipo} - {codigo}" if codigo else formacao.tipo or "", edicao) if x)
        linha2 = (oferta.designacao if oferta and oferta.designacao else "") or (oferta.designacao_abreviada if oferta else "")
        periodo = f"{_data_curta(pfa.data_inicio)} a {_data_curta(pfa.data_fim)}"
        atividades.append({
            "linha1": linha1,
            "linha2": linha2,
            "periodo": periodo,
            "titulo": f"{linha1} — {linha2} ({periodo})",
            "celulas": _celulas_periodo(dias, pfa.data_inicio, pfa.data_fim, hoje),
        })

    # ---------- pessoal da secção ----------
    pessoal = list(
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm",
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        )
        .select_related(
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao__situacao_atual",
        )
        .prefetch_related("user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia")
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        .distinct()
    )
    # Formadores internos fora de Ativo/Adido passam a inativos
    FormadoresInternos.sincronizar_estado()

    situacoes = _map_situacao_diaria_atual(user_ids=[p.user_id for p in pessoal])
    for pessoa in pessoal:
        pessoa.situacao_diaria_atual = situacoes.get(pessoa.user_id)

    context = {
        "hoje": hoje,
        "sf_data_convertida": inicio,
        "sf_data_fim": fim,
        "sf_periodo": f"{_data_curta(inicio)} a {_data_curta(fim)}",
        "sf_anterior": (inicio - timedelta(days=30)).strftime("%d/%m/%Y"),
        "sf_seguinte": (inicio + timedelta(days=30)).strftime("%d/%m/%Y"),
        "calendario_dias": dias,
        "calendario_meses": meses,
        "ferias_calendario": ferias,
        "atividades_calendario": atividades,
        "formacoes_a_decorrer": formacoes_a_decorrer,
        "formacoes_futuras": formacoes_futuras,
        "pessoal_secform": pessoal,
    }
    return render(request, "gestao/em/secform/index.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform, login_url='/acesso_negado/')
def em_secform_relatorio_semanal(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        gsf_data_convertida = datetime.strptime(data, "%d/%m/%Y")
        sf_data_convertida = gsf_data_convertida.date()
    else:
        sf_data_convertida = timezone.now().date()

    # Segunda a sexta da semana selecionada e da semana seguinte.
    data_seg = sf_data_convertida - timedelta(days=sf_data_convertida.weekday())
    dias_semana = [data_seg + timedelta(days=dia) for dia in range(5)]
    dias_semana_seguinte = [dia + timedelta(days=7) for dia in dias_semana]
    data_sex = dias_semana[-1]
    data_seg_ps, data_sex_ps = dias_semana_seguinte[0], dias_semana_seguinte[-1]

    def formacoes_na_semana(dias):
        # Preserva o limite exclusivo do fim e os cinco dias úteis originais.
        periodo = Q()
        for dia in dias:
            periodo |= Q(pfa__data_inicio__lte=dia, pfa__data_fim__gt=dia)
        return FormacaoEmCurso.objects.filter(
            periodo, pfa__estado="Confirmado"
        ).select_related('pfa__oferta_formativa').order_by('pfa__data_inicio')

    formacoes_a_decorrer = list(formacoes_na_semana(dias_semana))
    formacoes_previstas = list(formacoes_na_semana(dias_semana_seguinte))

    hoje = timezone.now().date()

    ferias_escolares = list(FeriasEscolares.objects.all())
    resumo = preparar_contagens(formacoes_a_decorrer, formacoes_previstas, hoje)
    ferias_semana, semana_completa = preparar_ferias(ferias_escolares, data_seg, data_sex)
    ferias_semana_ps, semana_completa_ps = preparar_ferias(ferias_escolares, data_seg_ps, data_sex_ps)

    context = {
        "resumo": resumo,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "ferias_semana": ferias_semana,
        "ferias_semana_ps": ferias_semana_ps,
        "semana_completa": semana_completa,
        "semana_completa_ps": semana_completa_ps,
        "formacoes_a_decorrer": formacoes_a_decorrer,
        "formacoes_previstas": formacoes_previstas,
        "sf_data_convertida": sf_data_convertida,

        "data_seg": data_seg,
        "data_sex": data_sex,
        "data_seg_ps": data_seg_ps,
        "data_sex_ps": data_sex_ps,
    }

    return render(request, 'gestao/em/secform/documentos/relatorio_semanal.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform, login_url='/acesso_negado/')
def em_secform_anuarios(request):
    from modulos.gestao.services.anuario_secform import anos_disponiveis, dados_anuario, exportar_word

    anos = anos_disponiveis()
    ano = request.GET.get('ano', '')
    ano = int(ano) if ano.isdigit() and int(ano) in anos else timezone.localdate().year
    anuario = dados_anuario(ano)

    if request.GET.get('export') == 'docx':
        return exportar_word(anuario)

    context = {
        'anuario': anuario,
        'anos': anos,
        'ano': ano,
        'url_word': f'?ano={ano}&export=docx',
    }
    return render(request, 'gestao/em/secform/documentos/anuario.html', context)


# FORMAÇÃO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao(request):
    context = {}
    return render(request, 'gestao/em/secform/formacao/index.html', context)


# FORMAÇÃO - OFERTA FORMATIVA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa(request):
    oferta_formativa_ativa = 1
    ofertas_formativas = OfertaFormativa.objects.filter(Q(ativa=True)).prefetch_related('enquadramentos')
    modulos = Modulos.objects.all()

    context = {
        "oferta_formativa_ativa": oferta_formativa_ativa,
        "ofertas_formativas": ofertas_formativas,
        "modulos": modulos,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_global(request):
    oferta_formativa_global = 1
    ofertas_formativas = OfertaFormativa.objects.prefetch_related('enquadramentos')
    modulos = Modulos.objects.all()

    context = {
        "oferta_formativa_global": oferta_formativa_global,
        "ofertas_formativas": ofertas_formativas,
        "modulos": modulos,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_adicionar(request):
    form = OfertaFormativaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Oferta Formativa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))

    context = {
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_enquadramentos(request):
    """Modal de gestão dos enquadramentos (Anuário): adicionar, editar e apagar."""
    def novo_form():
        return OfertaFormativaEnquadramentoForm(initial={'ordem': OfertaFormativaEnquadramento.objects.count() + 1})

    editar, form = None, novo_form()
    if request.method == 'POST':
        acao = request.POST.get('acao')
        alvo = OfertaFormativaEnquadramento.objects.filter(pk=request.POST.get('pk') or 0).first()
        if acao == 'apagar' and alvo:
            alvo.delete()  # é retirado das ofertas que o usam
        elif acao == 'editar' and alvo:
            editar, form = alvo, OfertaFormativaEnquadramentoForm(instance=alvo)
        elif acao == 'gravar':
            form = OfertaFormativaEnquadramentoForm(request.POST, instance=alvo)
            if form.is_valid():
                form.save()
                form = novo_form()
            else:
                editar = alvo
    # Com annotate o Django não aplica o Meta.ordering: ordenar explicitamente.
    enquadramentos = OfertaFormativaEnquadramento.objects.annotate(
        total_ofertas=Count('ofertas_formativas')).order_by('ordem', 'id')
    html = render_to_string('gestao/em/secform/formacao/oferta_formativa/modals/_enquadramentos.html', {
        'enquadramentos': enquadramentos, 'form': form, 'editar': editar,
    }, request=request)
    return JsonResponse({'success': True, 'html': html,
                         'opcoes': [{'id': e.pk, 'nome': e.nome} for e in enquadramentos]})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_detalhe(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    modulos = Modulos.objects.filter(oferta_formativa=oferta).order_by('area_curricular_formacao', 'codigo')

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/detalhe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_editar(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    form = OfertaFormativaForm(request.POST or None, request.FILES or None, instance=oferta)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Oferta Formativa editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))

    context = {
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_apagar(request, pk=None):
    oferta_formativa = get_object_or_404(OfertaFormativa, id=pk).delete()
    context = {
        'oferta_formativa': oferta_formativa,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_modulos(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    form = OfertaFormativaModulosForm(request.POST or None, request.FILES or None, initial={'oferta_formativa': pk})
    modulos = Modulos.objects.filter(Q(oferta_formativa=pk)).order_by('area_curricular_formacao', 'codigo')

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Módulo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa_modulos", kwargs={'pk': pk}))

    context = {
        "oferta": oferta,
        "form": form,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/modulos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_modulos_apagar(request, pk=None, pkk=None):
    modulo_apagar = get_object_or_404(Modulos, oferta_formativa_id=pk, id=pkk).delete()
    context = {
        'modulo_apagar': modulo_apagar,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa_modulos", kwargs={'pk': pk}))


# FORMAÇÃO - PFA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa(request):
    pfa = PFA.objects.all().order_by('-ano')
    return render(request, 'gestao/em/secform/formacao/pfa/index.html', {"pfa": pfa})


def _pfa_modal_form(request, form, titulo, action_url):
    """Modal do PFA (modelo de modais): GET devolve o formulário; POST com erros devolve-o com os erros."""
    html = render_to_string('gestao/em/secform/formacao/pfa/modals/_form.html',
                            {'form': form, 'titulo': titulo, 'action_url': action_url}, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_adicionar(request):
    form = PFAForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _pfa_modal_form(request, form, 'Adicionar PFA', reverse('em_secform_formacao_pfa_adicionar'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_imprimir(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk)
    pfa_cursos = PFACursos.objects.all().order_by('oferta_formativa', 'numero')

    context = {
        "pfa": pfa,
        "pfa_cursos": pfa_cursos,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_editar(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk)
    form = PFAForm(request.POST or None, instance=pfa)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _pfa_modal_form(request, form, f'Editar PFA {pfa.ano}', reverse('em_secform_formacao_pfa_editar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_apagar(request, pk=None):
    """GET: confirmação (ou aviso, se tiver formações em curso); POST: apaga."""
    pfa = get_object_or_404(PFA, id=pk)
    com_formacoes = FormacaoEmCurso.objects.filter(pfa__pfa=pfa).count()
    if request.method == 'POST':
        if com_formacoes:
            return JsonResponse({'success': False, 'message': 'O PFA tem formações em curso associadas.'}, status=400)
        pfa.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/secform/formacao/pfa/modals/_apagar.html', {
        'pfa': pfa, 'com_formacoes': com_formacoes,
        'action_url': reverse('em_secform_formacao_pfa_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk)
    form = PFACursosForm(request.POST or None, request.FILES or None, initial={'pfa': pk})
    pfa_cursos = PFACursos.objects.filter(Q(pfa=pk)).order_by('oferta_formativa', 'numero')
    formacao_em_curso = FormacaoEmCurso.objects.all()
    hoje = timezone.now().date()

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))

    context = {
        "pfa": pfa,
        "form": form,
        "pfa_cursos": pfa_cursos,
        "formacao_em_curso": formacao_em_curso,
        "hoje": hoje,
        # cursos com formações em curso associadas (não se podem apagar)
        "cursos_com_formacao": set(FormacaoEmCurso.objects.filter(pfa__pfa=pk).values_list("pfa_id", flat=True)),
    }

    return render(request, 'gestao/em/secform/formacao/pfa/cursos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos_editar(request, pk=None, pkk=None):
    editar = 1
    pfa = get_object_or_404(PFA, id=pk)
    pfa_cursos = PFACursos.objects.filter(Q(pfa=pk)).order_by('oferta_formativa', 'numero')
    pfa_curso = get_object_or_404(PFACursos, id=pkk)
    form = PFACursosForm(request.POST or None, request.FILES or None, instance=pfa_curso)
    hoje = timezone.now().date()

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))

    context = {
        "pfa": pfa,
        "form": form,
        "pfa_cursos": pfa_cursos,
        "editar": editar,
        "hoje": hoje,
        # cursos com formações em curso associadas (não se podem apagar)
        "cursos_com_formacao": set(FormacaoEmCurso.objects.filter(pfa__pfa=pk).values_list("pfa_id", flat=True)),
    }

    return render(request, 'gestao/em/secform/formacao/pfa/cursos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos_apagar(request, pk=None, pkk=None):
    pfa_cursos_apagar = get_object_or_404(PFACursos, pfa_id=pk, id=pkk).delete()
    context = {
        'pfa_cursos_apagar': pfa_cursos_apagar,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))


# FORMAÇÃO - FORMACAO_EM_CURSO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso(request):
    hoje = timezone.now().date()

    formacoes_em_curso = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__lte=hoje) &
        Q(pfa__data_fim__gt=hoje)
    ).order_by('codigo_curso')

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_futuros(request):
    formacao_em_curso_futuros = 1
    hoje = timezone.now().date()

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    formacoes_em_curso = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__gt=hoje)
    ).order_by('pfa__data_inicio')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "formacao_em_curso_futuros": formacao_em_curso_futuros,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_global(request):
    formacao_em_curso_global = 1
    ano_atual = timezone.now().year

    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano
        formacoes_em_curso = FormacaoEmCurso.objects.filter(pfa__pfa__ano=ano).order_by('codigo_curso')
    else:
        ano = int(ano_atual)
        formacoes_em_curso = FormacaoEmCurso.objects.filter(pfa__pfa__ano=ano).order_by('codigo_curso')

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "formacao_em_curso_global": formacao_em_curso_global,
        "ano": ano,
        "anos_lista": anos_aplicacao(),
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_pfa_adicionar(request):
    ultimo = FormacaoEmCurso.objects.order_by('-numero_ordem_mci1_ano', '-numero_ordem_mci1').first()
    proximo = (ultimo.numero_ordem_mci1 or 0) + 1 if ultimo else 1
    form = FormacaoEmCursoPFAForm(request.POST or None, initial={'numero_ordem_mci1': proximo})
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _fec_modal_form(request, form, 'Adicionar Curso/Formação', reverse('em_secform_formacao_formacao_em_curso_pfa_adicionar'))


def _fec_modal_form(request, form, titulo, action_url):
    html = render_to_string('gestao/em/secform/formacao/formacao_em_curso/modals/_form.html', {
        'form': form, 'titulo': titulo, 'action_url': action_url,
        'periodos': [(form[f'p{n}_modo'], form[f'p{n}_data_inicio'], form[f'p{n}_data_fim'], form[f'p{n}_observacoes']) for n in range(1, 11)],
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_editar(request, pk=None):
    formacao = get_object_or_404(FormacaoEmCurso, id=pk)
    form = FormacaoEmCursoPFAForm(request.POST or None, instance=formacao)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _fec_modal_form(request, form, f'Editar formação {formacao.codigo_curso}/{formacao.ano}',
                           reverse('em_secform_formacao_formacao_em_curso_editar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores(request, pk=None):
    """Modal dos formadores: lista + adicionar."""
    formacao = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__oferta_formativa'), id=pk)
    form = FormacaoEmCursoFormadoresForm(request.POST or None, initial={'formacao_em_curso': pk})
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        instance.formacao_em_curso = formacao
        instance.save()
        form.save_m2m()
        return JsonResponse({'success': True, 'seguinte': reverse('em_secform_formacao_formacao_em_curso_formadores', kwargs={'pk': pk})})
    return _fec_modal_formadores(request, formacao, form, reverse('em_secform_formacao_formacao_em_curso_formadores', kwargs={'pk': pk}))


def _fec_modal_formadores(request, formacao, form, action_url, editar=False, apagar=None):
    formadores = (FormacaoEmCursoFormadores.objects.filter(formacao_em_curso=formacao)
                  .select_related('formador_interno__formador', 'formador_externo').prefetch_related('modulos')
                  .order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'))
    oferta_id = formacao.pfa.oferta_formativa_id if formacao.pfa_id else None
    selecionados = set(int(x) for x in (form['modulos'].value() or []) if str(x).isdigit()) if form is not None else set()
    html = render_to_string('gestao/em/secform/formacao/formacao_em_curso/modals/_formadores.html', {
        'formacao': formacao, 'formadores': formadores, 'form': form, 'editar': editar, 'apagar': apagar,
        'action_url': action_url, 'modulos': Modulos.objects.filter(oferta_formativa_id=oferta_id).order_by('codigo') if oferta_id else [],
        'modulos_selecionados': selecionados,
        'url_lista': reverse('em_secform_formacao_formacao_em_curso_formadores', kwargs={'pk': formacao.pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores_editar(request, pk=None, pkk=None):
    formacao = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__oferta_formativa'), id=pk)
    formador = get_object_or_404(FormacaoEmCursoFormadores, formacao_em_curso_id=pk, id=pkk)
    form = FormacaoEmCursoFormadoresForm(request.POST or None, instance=formador)
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        instance.formacao_em_curso = formacao
        instance.save()
        form.save_m2m()
        return JsonResponse({'success': True, 'seguinte': reverse('em_secform_formacao_formacao_em_curso_formadores', kwargs={'pk': pk})})
    return _fec_modal_formadores(request, formacao, form, reverse('em_secform_formacao_formacao_em_curso_formadores_editar', kwargs={'pk': pk, 'pkk': pkk}), editar=True)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores_apagar(request, pk=None, pkk=None):
    formacao = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__oferta_formativa'), id=pk)
    formador = get_object_or_404(FormacaoEmCursoFormadores, formacao_em_curso_id=pk, id=pkk)
    if request.method == 'POST':
        formador.delete()
        return JsonResponse({'success': True, 'seguinte': reverse('em_secform_formacao_formacao_em_curso_formadores', kwargs={'pk': pk})})
    return _fec_modal_formadores(request, formacao, None, reverse('em_secform_formacao_formacao_em_curso_formadores_apagar', kwargs={'pk': pk, 'pkk': pkk}), apagar=formador)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_imprimir(request, pk=None):
    formacao = get_object_or_404(FormacaoEmCurso, id=pk)
    id_oferta_formativa = FormacaoEmCurso.objects.filter(id=pk).values_list('pfa__oferta_formativa_id', flat=True).first()
    formadores = FormacaoEmCursoFormadores.objects.filter(formacao_em_curso_id=pk)
    modulos = Modulos.objects.all()
    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        "formacao": formacao,
        "formadores": formadores,

        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_apagar(request, pk=None):
    """GET: confirmação (ou aviso, se ainda tiver formadores); POST: apaga."""
    formacao = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa__oferta_formativa'), id=pk)
    n_formadores = FormacaoEmCursoFormadores.objects.filter(formacao_em_curso=formacao).count()
    if request.method == 'POST':
        if n_formadores:
            return JsonResponse({'success': False, 'message': 'A formação ainda tem formadores associados.'}, status=400)
        formacao.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/secform/formacao/formacao_em_curso/modals/_apagar.html', {
        'formacao': formacao, 'n_formadores': n_formadores,
        'action_url': reverse('em_secform_formacao_formacao_em_curso_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_relatorios_finais_lista(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()
    hoje = timezone.now().date
    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    formacoes_em_curso = FormacaoEmCurso.objects.filter(Q(numero_ordem_mci1_ano=ano_escolhido))

    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "ano_escolhido": ano_escolhido,
        "hoje": hoje,
        "anos": anos,
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_relatorios_finais.html', context)


# MAPAS CI 1 - LISTA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_mapas_ci_1_lista(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()
    hoje = timezone.now().date
    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    formacoes_em_curso = FormacaoEmCurso.objects.filter(Q(numero_ordem_mci1_ano=ano_escolhido))

    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "ano_escolhido": ano_escolhido,
        "hoje": hoje,
        "anos": anos,
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_mapas_ci_1.html', context)


# MAPAS CI 1 - LISTA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_mapas_ci_1_lista_global(request):
    lista_global = 1
    formacoes_em_curso = FormacaoEmCurso.objects.all()
    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
        "lista_global": lista_global,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_mapas_ci_1.html', context)


# HORAS POR FORMADOR

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_horas_de_formacao(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

    ano_atual = timezone.now().year
    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano

    else:
        ano = int(ano_atual)

    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()
    modulos = FormacaoEmCursoFormadores.objects.filter(Q(ano=ano))

    context = {
        "anos": anos,
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos,
        "modulos": modulos,
        "ano": ano,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/horas_de_formacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_horas_de_formacao_formadores_com_horas(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

    com_horas = 1
    ano_atual = timezone.now().year
    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano

    else:
        ano = int(ano_atual)

    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()
    modulos = FormacaoEmCursoFormadores.objects.filter(Q(ano=ano))

    context = {
        "anos": anos,
        "com_horas": com_horas,
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos,
        "modulos": modulos,
        "ano": ano,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/horas_de_formacao.html', context)


# FORMAÇÃO - ESTÁGIOS E INOPINADOS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_estagios_e_inopinados(request):
    context = {}
    return render(request, 'gestao/em/secform/formacao/estagios_e_inopinados/index.html', context)


# FORMANDOS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_covertida_so_data = data_convertida.date()
    else:
        data_convertida = timezone.now()
        data_covertida_so_data = timezone.now().date()

    if get_formacao != '' and get_formacao is not None:
        filtro = 1
        formacao_id = int(get_formacao)
        nota_mais_alta = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).aggregate(Max('classificacao')).get('classificacao__max', 0.00)

        formandos = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=formacao_id) &
            (Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
             Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
             Q(user__formando_formacao_em_curso__aumento_abate=""))
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(formacao_em_curso_id=formacao_id) &
            (Q(aumento_abate="Aumento") | Q(aumento_abate__isnull=True) | Q(aumento_abate=""))
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formacao_filtrada = FormacaoEmCurso.objects.get(Q(id=formacao_id))

    else:
        filtro = 0
        formacao_id = 0
        nota_mais_alta = 21

        formandos = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
             Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
             Q(user__formando_formacao_em_curso__aumento_abate=""))
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="Aumento") | Q(aumento_abate__isnull=True) | Q(aumento_abate=""))
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formacao_filtrada = FormacaoEmCurso.objects.filter(Q(id=0))

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_nao_vinculadas': pessoas_nao_vinculadas,
        'data_covertida_so_data': data_covertida_so_data,
        'formandos': formandos,
        'formandos_nao_vinculados': formandos_nao_vinculados,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
        'formacao_id': formacao_id,
        'filtro': filtro,
        'get_formacao': get_formacao,
        'nota_mais_alta': nota_mais_alta,
        'formacao_filtrada': formacao_filtrada,
    }

    return render(request, 'gestao/em/secform/formandos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas(request):
    query = request.GET.get('nim', '').strip()
    pessoa = None

    if query:
        pessoa = PessoaVinculada.objects.filter(user__username__iexact=query).first()

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    context = {
        'query': query,
        'pessoa': pessoa,
        'pessoas_nao_vinculadas': pessoas_nao_vinculadas,
    }
    return render(request, 'gestao/em/secform/formandos/lista_pessoas.html', context)


def _documento_por_curso(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.GET.get('por_curso') == '1':
            curso_id = request.GET.get('formacao', '')
            if not curso_id.isdecimal():
                from django.http import Http404
                raise Http404('Curso inválido.')
            curso = get_object_or_404(FormacaoEmCurso.objects.select_related('pfa'), pk=curso_id)
            inicio = curso.pfa.data_inicio if curso.pfa else curso.p1_data_inicio
            query = request.GET.copy()
            # Preserve all legacy calculations, anchored to the selected course's first day.
            query['data'] = datetime.combine(inicio or timezone.localdate(), datetime.min.time()).strftime('%d/%m/%Y %H:%M')
            request.GET = query
        return view(request, *args, **kwargs)
    return wrapped


def _filtro_formandos_documento(request, formandos):
    # A nova consulta inclui cursos de PFAs arquivados. Limitar sempre ao curso pedido,
    # mesmo que o filtro geral apenas apresente PFAs ativos nas suas escolhas.
    curso = get_object_or_404(FormacaoEmCurso, pk=request.GET.get('formacao'))
    formandos = formandos.filter(user__formando_formacao_em_curso__formacao_em_curso=curso).distinct()
    filtro = FormacaoEmCursoFilter(request.GET, queryset=formandos)
    filtro.filters['formacao'].queryset = FormacaoEmCurso.objects.filter(pk=curso.pk)
    return filtro


_MAPA_CI1_ARMAS = {
    'nr_formandos_inf': 'INF',
    'nr_formandos_art': 'ART',
    'nr_formandos_cav': 'CAV',
    'nr_formandos_eng': 'ENG',
    'nr_formandos_tm': 'TM',
    'nr_formandos_admmil': 'ADM MIL',
    'nr_formandos_ssaude': 'S.SAÚDE',
    'nr_formandos_smat': 'S.MAT',
    'nr_formandos_sge': 'SGE',
}


def _quantitativos_mapa_ci1(get_formacao, data_convertida, excluir_aumentos=False):
    """Quantitativos do bloco 11 do Mapa CI 1.

    - Armas/Serviços (1.ª coluna): só Exército com forma de prestação de serviço QP.
    - RC: restantes militares do Exército que não são QP.
    - MAR + FA: soma do pessoal da Marinha e da Força Aérea.
    """
    base = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=get_formacao) &
        Q(user_nao_vinculado__isnull=True) &
        Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
        Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()))
    if excluir_aumentos:
        base = base.filter(Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))

    exercito = base.filter(user__formando_perfil__ramo_fonte="Exército")
    exercito_qp = exercito.filter(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP")

    valores = {
        chave: exercito_qp.filter(user__formando_perfil__arma_servico=arma).count()
        for chave, arma in _MAPA_CI1_ARMAS.items()
    }
    valores['nr_formandos_rc'] = exercito.exclude(
        user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP").count()
    valores['nr_formandos_mar_fa'] = base.filter(
        user__formando_perfil__ramo_fonte__in=["Marinha", "Força Aérea"]).count()

    # OF/SAR/PR por ramo. Se a identificação não tiver a categoria preenchida
    # (ex.: Al Tm), usa a categoria associada ao posto.
    ramos = {'exercito': "Exército", 'mar': "Marinha", 'fa': "Força Aérea"}
    categorias = {'oficiais': "Oficial", 'sargentos': "Sargento", 'pracas': "Praça"}
    for sufixo, ramo in ramos.items():
        do_ramo = base.filter(user__formando_perfil__ramo_fonte=ramo)
        for prefixo, categoria in categorias.items():
            valores[f'nr_formandos_{prefixo}_{sufixo}'] = do_ramo.filter(
                Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=categoria) |
                (Q(user__pessoa_vinculada_identificacao__categoria_militar__isnull=True) &
                 Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__categoriasmilitares__extenso=categoria))
            ).distinct().count()
    return valores


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_relacao(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    from modulos.pessoas.vinculadas.models import FormandosControloRequisicoes
    requisicoes = {r.inscricao.user_id: r for r in FormandosControloRequisicoes.objects.filter(
        inscricao__formacao_em_curso_id=get_formacao).select_related('inscricao')}
    for pessoa in formandos_filter.qs:
        pessoa.requisicao_curso = requisicoes.get(pessoa.user_id)
    perfis_formandos = FormandosPerfil.objects.all()

    context = {
        'formandos': formandos,
        'perfis_formandos': perfis_formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
    }

    return render(request, 'gestao/em/secform/formandos/relacao_formandos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_pauta_classificacao_final(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    context = {
        'formandos': formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
    }

    return render(request, 'gestao/em/secform/formandos/pauta_classificacao_final.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_relacao_refeicoes(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
        formacao_id = int(get_formacao)
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()
        formacao_id = 0

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data.split()[0], "%d/%m/%Y")
        data_convertida_m5 = data_convertida + timedelta(days=4)
        data_false = 1
    else:
        data_convertida = timezone.now()
        data_convertida_m5 = data_convertida + timedelta(days=4)
        data_false = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao_id)
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'formandos': formandos,
        'formacao': formacao,
        'formacao_id': formacao_id,
        'data_convertida': data_convertida,
        'feriados_anuais': feriados_anuais,
        'data_convertida_m5': data_convertida_m5,
        'data_false': data_false,
    }

    return render(request, 'gestao/em/secform/formandos/relacao_refeicoes.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_comunicacao_servico_aproveitamento(request):
    aproveitamento = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'aproveitamento': aproveitamento,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_comunicacao_servico_nota_classificativa(request):
    nota_classificativa = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'nota_classificativa': nota_classificativa,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_comunicacao_servico_tpo_cfs(request):
    tpo_cfs = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (Q(user__formando_perfil__cfs=True) | Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_vinculados_tpo = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        Q(user__formando_perfil__tpo=True))[:1]

    formandos_vinculados_cfs = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        Q(user__formando_perfil__cfs=True))[:1]

    perfil_tpo = FormandosPerfil.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao) &
        Q(tpo=True)
    )[:1]

    perfil_cfs = FormandosPerfil.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao) &
        Q(cfs=True)
    )[:1]

    context = {
        'tpo_cfs': tpo_cfs,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
        'formandos_vinculados_tpo': formandos_vinculados_tpo,
        'formandos_vinculados_cfs': formandos_vinculados_cfs,
        'perfil_tpo': perfil_tpo,
        'perfil_cfs': perfil_cfs,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_comunicacao_servico_nota_classificativa_ib(request):
    nota_classificativa = 1
    ibasica = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_vinculados_fim_ib_check = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(data_fim_ib__isnull=False)
    )

    if formandos_vinculados_fim_ib_check:
        formandos_vinculados_fim_ib = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=formacao) &
            Q(data_fim_ib__isnull=False)
        )[0]
        ib_check = 1
    else:
        formandos_vinculados_fim_ib = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=formacao) &
            Q(data_fim_ib__isnull=False)
        )
        ib_check = 0

    context = {
        'nota_classificativa': nota_classificativa,
        'ibasica': ibasica,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
        'formandos_vinculados_fim_ib': formandos_vinculados_fim_ib,
        'ib_check': ib_check,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_comunicacao_servico_nota_classificativa_final(request):
    nota_classificativa = 1
    final = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'nota_classificativa': nota_classificativa,
        'final': final,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_formacao_mapa_ci1_inicial(request):
    inicial = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # PAGINAÇÃO

        formandos_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_pag_2 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_pag_3 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_pag_4 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_pag_5 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_pag_6 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_pag_1 = 20 - formandos_pag_1.count() - formandos_nao_vinculados_pag_1.count()
        loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
        linhas_extra_pag_2 = 20 - formandos_pag_2.count()
        loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
        linhas_extra_pag_3 = 20 - formandos_pag_3.count()
        loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
        linhas_extra_pag_4 = 20 - formandos_pag_4.count()
        loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
        linhas_extra_pag_5 = 20 - formandos_pag_5.count()
        loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
        linhas_extra_pag_6 = 20 - formandos_pag_6.count()
        loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)

        if nr_total_formandos > 20:
            pag_2 = 1
        else:
            pag_2 = 0

        if nr_total_formandos > 40:
            pag_3 = 1
        else:
            pag_3 = 0

        if nr_total_formandos > 60:
            pag_4 = 1
        else:
            pag_4 = 0

        if nr_total_formandos > 80:
            pag_5 = 1
        else:
            pag_5 = 0

        if nr_total_formandos > 100:
            pag_6 = 1
        else:
            pag_6 = 0

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

    else:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # PAGINAÇÃO

        formandos_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_pag_2 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[20:40]

        formandos_pag_3 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[40:60]

        formandos_pag_4 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[60:80]

        formandos_pag_5 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[80:100]

        formandos_pag_6 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[100:120]

        nr_formandos_oficiais_exercito = ""
        nr_formandos_sargentos_exercito = ""
        nr_formandos_pracas_exercito = ""
        nr_formandos_oficiais_fa = ""
        nr_formandos_sargentos_fa = ""
        nr_formandos_pracas_fa = ""
        nr_formandos_oficiais_mar = ""
        nr_formandos_sargentos_mar = ""
        nr_formandos_pracas_mar = ""
        nr_formandos_gnr = ""
        nr_formandos_gf = ""
        nr_formandos_psp = ""

        nr_formandos_inf = ""
        nr_formandos_art = ""
        nr_formandos_cav = ""
        nr_formandos_eng = ""
        nr_formandos_tm = ""
        nr_formandos_admmil = ""
        nr_formandos_ssaude = ""
        nr_formandos_smat = ""
        nr_formandos_sge = ""
        nr_formandos_bfanf = ""
        nr_formandos_pq = ""
        nr_formandos_pessec = ""

        nr_formandos_rc = ""
        nr_formandos_civis = ""
        nr_total_formandos = ""

        professores_oficiais = ""
        instrutores = ""
        monitores = ""

        qp = ""
        qpce = ""
        rc = ""

        fonte_exercito = ""
        fonte_forca_aerea = ""
        fonte_marinha = ""
        fonte_gnr = ""
        fonte_gf = ""
        fonte_psp = ""

        pag_2 = 0
        pag_3 = 0
        pag_4 = 0
        pag_5 = 0
        pag_6 = 0

        loop_linhas_extra_pag_1 = 0
        loop_linhas_extra_pag_2 = 0
        loop_linhas_extra_pag_3 = 0
        loop_linhas_extra_pag_4 = 0
        loop_linhas_extra_pag_5 = 0
        loop_linhas_extra_pag_6 = 0

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()

    context = {
        'inicial': inicial,
        'formandos': formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
        'perfis': perfis,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,

        'nr_total_formandos': nr_total_formandos,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_pag_1': formandos_pag_1,
        'formandos_nao_vinculados_pag_1': formandos_nao_vinculados_pag_1,
        'formandos_pag_2': formandos_pag_2,
        'formandos_pag_3': formandos_pag_3,
        'formandos_pag_4': formandos_pag_4,
        'formandos_pag_5': formandos_pag_5,
        'formandos_pag_6': formandos_pag_6,

        'pag_2': pag_2,
        'pag_3': pag_3,
        'pag_4': pag_4,
        'pag_5': pag_5,
        'pag_6': pag_6,

        'loop_linhas_extra_pag_1': loop_linhas_extra_pag_1,
        'loop_linhas_extra_pag_2': loop_linhas_extra_pag_2,
        'loop_linhas_extra_pag_3': loop_linhas_extra_pag_3,
        'loop_linhas_extra_pag_4': loop_linhas_extra_pag_4,
        'loop_linhas_extra_pag_5': loop_linhas_extra_pag_5,
        'loop_linhas_extra_pag_6': loop_linhas_extra_pag_6,

    }

    if get_formacao != '' and get_formacao is not None:
        context.update(_quantitativos_mapa_ci1(get_formacao, data_convertida, excluir_aumentos=True))

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_formacao_mapa_ci1_final(request):
    final = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    context = {
        'final': final,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    if get_formacao != '' and get_formacao is not None:
        context.update(_quantitativos_mapa_ci1(get_formacao, data_convertida, excluir_aumentos=False))

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_formacao_mapa_ci1_conjunto(request):
    final = 1
    conjunto = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True)))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True)))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    context = {
        'final': final,
        'conjunto': conjunto,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    if get_formacao != '' and get_formacao is not None:
        context.update(_quantitativos_mapa_ci1(get_formacao, data_convertida, excluir_aumentos=False))

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_guias_marcha(request, pk=None):
    """
    Mostra todas as guias de marcha (FormandosFormacaoEmCurso)
    com dados preenchidos e que ainda não foram fechadas.
    """
    hoje = timezone.now().date()
    ano_corrente = hoje.year
    ano_anterior = ano_corrente - 1

    # 🔹 Cursos disponíveis no filtro
    cursos_qs = (
        FormacaoEmCurso.objects
        .filter(pfa__pfa__ano__in=[ano_anterior, ano_corrente])
        .select_related('pfa', 'pfa__oferta_formativa', 'pfa__pfa')
        .order_by('-pfa__pfa__ano', '-pfa__data_inicio')
        .distinct()
    )

    cursos_opcoes = []
    for c in cursos_qs:
        pfa = c.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        cursos_opcoes.append({"id": c.id, "label": label, "ano": getattr(pfa.pfa, "ano", None)})

    curso_id = request.GET.get("curso")
    linhas_tabela = []
    curso_label = None

    # 🔹 Se há filtro por curso
    if curso_id:
        curso_sel = cursos_qs.filter(id=curso_id).first()
        if curso_sel:
            formandos_qs = FormandosFormacaoEmCurso.objects.filter(
                formacao_em_curso=curso_sel,
                user__isnull=False,
                secr_cmd_fecho=False
            )
            pfa = curso_sel.pfa
            oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
                pfa.oferta_formativa, "designacao", "")
            curso_label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        else:
            formandos_qs = []
    else:
        # 🔹 Por defeito: cursos deste ano e ano anterior, sem fecho
        formandos_qs = (
            FormandosFormacaoEmCurso.objects
            .filter(
                formacao_em_curso__pfa__pfa__ano__in=[ano_anterior, ano_corrente],
                user__isnull=False,
                secr_cmd_fecho=False
            )
        )

    # 🔹 Construir linhas
    for f in formandos_qs.select_related(
            'formacao_em_curso__pfa__oferta_formativa',
            'user__pessoa_vinculada'):
        perfil = FormandosPerfil.objects.filter(user=f.user).select_related('ueo').first()
        if not perfil:
            continue

        # Só lista se houver dados de guia
        if not (f.nr_guia_marcha or f.data_apresentacao or f.data_fecho or f.guia_marcha_observacoes):
            continue

        pfa = f.formacao_em_curso.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        curso_nome = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"

        identificacao = (
            f.user.pessoa_vinculada.nim_posto_forma_arma_nome
            if getattr(f.user, "pessoa_vinculada", None)
            else "—"
        )

        # calcula se está atrasada: fecho < hoje e ainda não fechada
        fecho_dt = f.data_fecho
        atrasada = False
        if fecho_dt:
            try:
                fecho_date = fecho_dt.date()
            except Exception:
                fecho_date = None
            atrasada = (fecho_date is not None) and (fecho_date < hoje) and (not f.secr_cmd_fecho)

        linhas_tabela.append({
            "curso": curso_nome,
            "identificacao": identificacao,
            "ueo": getattr(perfil.ueo, "nome", None),
            "nr_guia": f.nr_guia_marcha or "—",
            "data_apres": f.data_apresentacao,
            "data_fecho": f.data_fecho,
            "obs": f.guia_marcha_observacoes or "—",
            "fechado": f.secr_cmd_fecho,
            "numero_os": f.secr_cmd_fecho_os or "",
            "data_publicacao_os": f.secr_cmd_fecho_os_data or "",
            "id": f.id,
            "atrasada": atrasada,
        })

    context = {
        "cursos_opcoes": cursos_opcoes,
        "curso_selecionado_id": curso_id or "",
        "curso_selecionado_label": curso_label,
        "linhas": linhas_tabela,
        "data_hoje": hoje,
    }

    return render(request, 'gestao/em/secform/formandos/guias_marcha.html', context)


# FORMANDOS - FORMANDO


@transaction.atomic
def _guardar_inscricao_perfil(form, user_id):
    User.objects.select_for_update().get(pk=user_id)
    instance = form.save(commit=False)
    instance.user_id = user_id
    if not instance.formacao_em_curso_id:
        raise ValidationError('Escolha a formação em curso.')
    if FormandosFormacaoEmCurso.objects.filter(user_id=user_id, formacao_em_curso_id=instance.formacao_em_curso_id).exclude(pk=instance.pk).exists():
        raise ValidationError('Este militar já está inscrito neste curso.')
    instance.save()
    return instance


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, initial={'user': pk})
    form.fields['user'].disabled = True
    form.instance.user_id = formando.user_id
    perfil_get = FormandosPerfil.objects.filter(user_id=pk)

    if form.is_valid():
        try:
            _guardar_inscricao_perfil(form, formando.user_id)
        except (ValidationError, IntegrityError) as exc:
            erro = ' '.join(exc.messages) if isinstance(exc, ValidationError) else 'Este militar já está inscrito neste curso.'
            form.add_error('formacao_em_curso', erro)
            messages.error(request, erro)
        else:
            messages.success(request, 'Adicionado com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))
    elif request.method == 'POST' and form.errors:
        messages.error(request, 'Não foi possível adicionar a formação. ' + ' '.join(form.errors.get('formacao_em_curso', [])))

    perfil = FormandosPerfil.objects.filter(user_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'perfil': perfil,
        'perfil_get': perfil_get,
        'formacoes': formacoes,
        'form': form,
        'check_perfil': check_perfil,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_formacao_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar = 1
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, user=pk, id=pkk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, instance=formacao)
    form.fields['user'].disabled = True

    if form.is_valid():
        try:
            _guardar_inscricao_perfil(form, formando.user_id)
        except (ValidationError, IntegrityError) as exc:
            erro = ' '.join(exc.messages) if isinstance(exc, ValidationError) else 'Este militar já está inscrito neste curso.'
            form.add_error('formacao_em_curso', erro)
            messages.error(request, erro)
        else:
            messages.success(request, 'Formação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))
    elif request.method == 'POST' and form.errors:
        messages.error(request, 'Não foi possível editar a formação. ' + ' '.join(form.errors.get('formacao_em_curso', [])))

    perfil = FormandosPerfil.objects.filter(user_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formacao': formacao,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
        'editar': editar,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_adicionar(request, pk=None):
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'form': form,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    perfil = get_object_or_404(FormandosPerfil, user_id=pk, id=pkk)
    perfil_get = FormandosPerfil.objects.get(user_id=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, instance=perfil)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'formacoes': formacoes,
        'form': form,
        'feriados_anuais': feriados_anuais,
        'perfil_get': perfil_get,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_formacao_apagar(request, pk=None, pkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    try:
        formacao = get_object_or_404(FormandosFormacaoEmCurso, id=pkk, user_id=pk).delete()
    except ProtectedError:
        messages.warning(request, 'A requisição de material e o histórico desta formação devem ser preservados.')
        return HttpResponseRedirect(reverse('em_secform_formacao_formandos_perfil_individual', kwargs={'pk': pk}) + f'?inscricao={pkk}#pi-formacao')

    context = {
        'formando': formando,
        'formacao': formacao,
    }

    return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_requisicao(request, pk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    perfil = get_object_or_404(FormandosPerfil, user=pk)
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('-id')[0]

    context = {
        'formando': formando,
        'perfil': perfil,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_requisicao(request, pk=None):
    formando_nao_vinculado = 1
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    perfil = get_object_or_404(FormandosPerfil, user_nao_vinculado=pk)
    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('-id')[0]

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'perfil': perfil,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado(request, pk=None, pkk=None, pkkk=None):
    return _preview_certificado(request, pk, pkk, pkkk)


# Postos de instrução: no certificado não levam a forma de prestação (RC/EV/RCE) nem a Arma/Serviço (QP)
POSTOS_SEM_FORMA_ARMA = {
    'al tm', 'aluno tm', 'inst', 'instruendo', 'sold inst', 'soldado instruendo', 'sold cad', 'soldado cadete',
}


def _posto_sem_forma_arma(formando):
    identificacao = getattr(formando.user, 'pessoa_vinculada_identificacao', None)
    posto = getattr(identificacao, 'posto_categoria_civil', None)
    if not posto:
        return False
    nomes = {' '.join((valor or '').split()).lower() for valor in (posto.abreviatura, posto.extenso)}
    return bool(nomes & POSTOS_SEM_FORMA_ARMA)


def _preview_certificado(request, pk, pkk, pkkk, melhor_classificado=False):
    from modulos.gestao.services.certificados import estado_certificado, dados_curso_certificado
    formando = get_object_or_404(PessoaVinculada.objects.select_related(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico', 'genero'), user=pk)
    diploma = get_object_or_404(FormandosFormacaoEmCurso.objects.select_related(
        'formacao_em_curso__pfa__oferta_formativa', 'formacao_em_curso__oferta_formativa'), user=pk, formacao_em_curso=pkk)
    curso, plano, oferta, inicio, fim = dados_curso_certificado(diploma)
    if not oferta or oferta.pk != pkkk:
        from django.http import Http404
        raise Http404('A oferta formativa não corresponde ao curso da inscrição.')
    if melhor_classificado:
        from modulos.gestao.services.certificados import certificado_melhor_classificado
        from django.core.exceptions import PermissionDenied
        if not certificado_melhor_classificado(diploma):
            raise PermissionDenied('Este certificado só está disponível para a melhor nota classificativa do curso.')
    erros = []
    estado = estado_certificado(diploma)
    if estado['erro']:
        erros.append(estado['erro'])
    if not formando.nome:
        erros.append('Preencha o nome completo do formando.')
    entidade = EntidadeAssinaCertificados.objects.filter(pk=1).first()
    assinatura_nome = assinatura_posto = ''
    if entidade:
        if entidade.assina_cmdt:
            assinatura_nome, assinatura_posto = entidade.cmdt_nome, entidade.cmdt_posto
        elif entidade.assina_2cmdt:
            assinatura_nome, assinatura_posto = entidade.scmdt_nome, entidade.scmdt_posto
        elif entidade.assina_outro:
            assinatura_nome, assinatura_posto = entidade.outro_nome, entidade.outro_posto
    if not assinatura_nome or not assinatura_posto:
        erros.append('Configure o nome e o posto da entidade que assina os certificados.')
    modulos = list(Modulos.objects.filter(oferta_formativa=oferta).order_by('area_curricular_formacao', 'codigo', 'pk'))
    campos_horas = ('tempo_formacao_diurno_teoria', 'tempo_formacao_diurno_pratica',
                    'tempo_formacao_noturno_teoria', 'tempo_formacao_noturno_pratica', 'tempo_formacao_nao_presencial')
    totais = [sum(getattr(m, campo) or 0 for m in modulos) for campo in campos_horas]
    return render(request, 'gestao/em/secform/formandos/formando/certificado_preview.html', {
        'posto_sem_forma_arma': _posto_sem_forma_arma(formando),
        'formando': formando, 'perfil_formando': FormandosPerfil.objects.filter(user=pk).select_related('ueo').first(),
        'diploma_certificado': diploma, 'oferta': oferta, 'plano': plano, 'curso': curso,
        'data_inicio': inicio, 'data_fim': fim, 'modulos': modulos, 'totais': totais, 'total': sum(totais),
        'entidade_que_assina': entidade, 'assinatura_nome': assinatura_nome, 'assinatura_posto': assinatura_posto,
        'erros_certificado': erros,
        'melhor_classificado': melhor_classificado, 'formando_em_curso': diploma,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral(request, pk=None, pkk=None, pkkk=None):
    return _preview_certificado(request, pk, pkk, pkkk, melhor_classificado=True)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_complementar(request, pk=None, pkk=None, pkkk=None):
    complementar = 1
    formando = get_object_or_404(PessoaVinculada, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    formando_em_curso = diploma_certificado  # a inscrição deste curso (o formando pode ter várias)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'complementar': complementar,
        'formando': formando,
        'formando_em_curso': formando_em_curso,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado_ib_ic.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_basica(request, pk=None, pkk=None, pkkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    formando_em_curso = diploma_certificado  # a inscrição deste curso (o formando pode ter várias)
    nome_cmdt = get_object_or_404(NomeEntidadeGuiasMarcha, id=1)
    posto_cmdt = "Cor Tm (Engº)"

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'diploma_certificado': diploma_certificado,
        'nome_cmdt': nome_cmdt,
        'posto_cmdt': posto_cmdt,
        'formando_em_curso': formando_em_curso,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado_ib_ic.html', context)


# FORMANDOS - FORMANDO NÃO VINCULADO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil(request, pk=None):
    formando_nao_vinculado = 1
    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, initial={'user_nao_vinculado': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_nao_vinculado_id=pk)
    check_perfil = perfil.count()

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_formacao_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formando_nao_vinculado = 1
    editar = 1

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, id=pkk)

    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, instance=formacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_nao_vinculado_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacao': formacao,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
        'editar': editar,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formando_nao_vinculado = 1

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, initial={'user_nao_vinculado': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'form': form,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_editar(request, pk=None, pkk=None):
    formando_nao_vinculado = 1
    feriados_anuais = FeriadosGlobal.objects.all()

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)

    perfil = get_object_or_404(FormandosPerfil, user_nao_vinculado=pk, id=pkk)

    form = FormandosPerfilForm(request.POST or None, request.FILES or None, instance=perfil)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacoes': formacoes,
        'form': form,
        'feriados_anuais': feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_formacao_apagar(request, pk=None, pkk=None):
    formando_nao_vinculado = 1
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    try:
        formacao = get_object_or_404(FormandosFormacaoEmCurso, id=pkk, user_nao_vinculado_id=pk).delete()
    except ProtectedError:
        messages.warning(request, 'A requisição de material e o histórico desta formação devem ser preservados.')
        return HttpResponseRedirect(reverse('em_secform_formacao_formandos_perfil_individual_externo', kwargs={'pk': pk}) + f'?inscricao={pkk}#pi-formacao')

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacao': formacao,
    }

    return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_diploma_certificado(request, pk=None, pkk=None, pkkk=None):
    formando_nao_vinculado = 1

    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, formacao_em_curso=pkk)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_diploma_certificado_melhor_classificado(request, pk=None, pkk=None, pkkk=None):
    formando_nao_vinculado = 1

    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, formacao_em_curso=pkk)
    nome_cmdt = get_object_or_404(NomeEntidadeGuiasMarcha, id=1)
    posto_cmdt = "Cor Tm (Engº)"

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'diploma_certificado': diploma_certificado,
        'nome_cmdt': nome_cmdt,
        'posto_cmdt': posto_cmdt,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado.html', context)


# FORMADORES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores(request):
    context = {}
    return render(request, 'gestao/em/secform/formadores/index.html', context)


# FORMADORES - BOLSA DE FORMADORES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores(request):
    FormadoresInternos.sincronizar_estado()
    formadores_internos = (FormadoresInternos.objects.all()
                           .select_related('formador__user__pessoa_vinculada_foto', 'formador__user__pessoa_vinculada_identificacao__posto_categoria_civil',
                                           'formador__user__pessoa_vinculada_identificacao__forma_prestacao_servico', 'formador__user__pessoa_vinculada_identificacao__situacao_atual', 'formador__user__pessoa_vinculada_carreira_qualificacao__arma_servico')
                           .prefetch_related('gabinete', 'formador__user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia')
                           .order_by('-ativo', 'formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'))
    formadores_externos = FormadoresExternos.objects.all().order_by('-ativo', 'nome')
    estado = request.GET.get('estado', 'ativos')
    if estado not in ('ativos', 'inativos', 'todos'):
        estado = 'ativos'
    if estado != 'todos':
        formadores_internos = formadores_internos.filter(ativo=(estado == 'ativos'))
        formadores_externos = formadores_externos.filter(ativo=(estado == 'ativos'))
    context = {
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos,
        "estado": estado,
    }
    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/index.html', context)


def _bolsa_modal_form(request, form, titulo, action_url, tipo):
    html = render_to_string('gestao/em/secform/formadores/bolsa_formadores/modals/_form.html', {
        'form': form, 'titulo': titulo, 'action_url': action_url, 'tipo': tipo,
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


def _bolsa_modal_apagar(request, formador, nome, action_url, n_atribuicoes):
    html = render_to_string('gestao/em/secform/formadores/bolsa_formadores/modals/_apagar.html', {
        'formador': formador, 'nome': nome, 'action_url': action_url, 'n_atribuicoes': n_atribuicoes,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_adicionar(request):
    form = FormadoresInternosForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _bolsa_modal_form(request, form, 'Adicionar formador interno', reverse('em_secform_formadores_bolsa_formadores_internos_adicionar'), 'interno')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_editar(request, pk=None):
    formador = get_object_or_404(FormadoresInternos, id=pk)
    form = FormadoresInternosForm(request.POST or None, request.FILES or None, instance=formador)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _bolsa_modal_form(request, form, 'Editar formador interno', reverse('em_secform_formadores_bolsa_formadores_internos_editar', kwargs={'pk': pk}), 'interno')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_apagar(request, pk=None):
    formador = get_object_or_404(FormadoresInternos, id=pk)
    if request.method == 'POST':
        formador.delete()
        return JsonResponse({'success': True})
    n = FormacaoEmCursoFormadores.objects.filter(formador_interno=formador).count() + FormacaoEmCurso.objects.filter(diretor_curso=formador).count()
    return _bolsa_modal_apagar(request, formador, str(formador.formador), reverse('em_secform_formadores_bolsa_formadores_internos_apagar', kwargs={'pk': pk}), n)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_adicionar(request):
    form = FormadoresExternosForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _bolsa_modal_form(request, form, 'Adicionar formador externo', reverse('em_secform_formadores_bolsa_formadores_externos_adicionar'), 'externo')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_editar(request, pk=None):
    formador = get_object_or_404(FormadoresExternos, id=pk)
    form = FormadoresExternosForm(request.POST or None, request.FILES or None, instance=formador)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _bolsa_modal_form(request, form, 'Editar formador externo', reverse('em_secform_formadores_bolsa_formadores_externos_editar', kwargs={'pk': pk}), 'externo')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_apagar(request, pk=None):
    formador = get_object_or_404(FormadoresExternos, id=pk)
    if request.method == 'POST':
        formador.delete()
        return JsonResponse({'success': True})
    n = FormacaoEmCursoFormadores.objects.filter(formador_externo=formador).count()
    return _bolsa_modal_apagar(request, formador, formador.nome or '', reverse('em_secform_formadores_bolsa_formadores_externos_apagar', kwargs={'pk': pk}), n)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes(request):
    gabinetes = (SecFormGabinete.objects.all()
                 .annotate(n_formadores=Count('formadores_internos', distinct=True), n_ofertas=Count('oferta_formativa_gabinete', distinct=True)))
    context = {
        'gabinetes': gabinetes,
    }
    return render(request, 'gestao/em/secform/formadores/gabinetes/index.html', context)


def _gabinete_modal(request, form, titulo, action_url, subtitulo=''):
    html = render_to_string('gestao/em/secform/formadores/gabinetes/modals/_form.html', {
        'form': form, 'titulo': titulo, 'subtitulo': subtitulo, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes_adicionar(request):
    form = SecFormGabineteForm(request.POST or None, initial={'ordem': (SecFormGabinete.objects.aggregate(m=Max('ordem'))['m'] or 0) + 1})
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _gabinete_modal(request, form, 'Adicionar gabinete', reverse('em_secform_formadores_gabinetes_adicionar'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes_editar(request, pk=None):
    gabinete = get_object_or_404(SecFormGabinete, id=pk)
    form = SecFormGabineteForm(request.POST or None, instance=gabinete)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _gabinete_modal(request, form, 'Editar gabinete', reverse('em_secform_formadores_gabinetes_editar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes_formadores(request, pk=None):
    """Modal com os formadores internos do gabinete: Adicionar e Retirar (com confirmação); o modal mantém-se aberto."""
    gabinete = get_object_or_404(SecFormGabinete, id=pk)
    action_url = reverse('em_secform_formadores_gabinetes_formadores', kwargs={'pk': pk})
    mensagem = ''
    if request.method == 'GET' and request.GET.get('confirmar'):
        alvo = get_object_or_404(gabinete.formadores_internos, pk=request.GET.get('confirmar'))
        nome = str(alvo.formador.nim_posto_forma_arma_nome_completo if alvo.formador_id else alvo)
        html = render_to_string('gestao/em/secform/formadores/gabinetes/modals/_retirar.html', {
            'gabinete': gabinete, 'nome': nome, 'id': alvo.pk, 'action_url': action_url,
        }, request=request)
        return JsonResponse({'success': False, 'html': html})
    if request.method == 'POST':
        acao = request.POST.get('acao')
        if acao == 'adicionar':
            ids = request.POST.getlist('formadores')
            for formador in FormadoresInternos.objects.filter(pk__in=ids):
                formador.gabinete.add(gabinete)
            mensagem = f'{len(ids)} formador(es) adicionado(s).' if ids else ''
        elif acao == 'retirar':
            for formador in FormadoresInternos.objects.filter(pk=request.POST.get('id')):
                formador.gabinete.remove(gabinete)
            mensagem = 'Formador retirado do gabinete.'

    formadores = gabinete.formadores_internos.select_related('formador__user__pessoa_vinculada_identificacao__posto_categoria_civil', 'formador__user__pessoa_vinculada_foto'
                                                            ).order_by('-ativo', 'formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    # para adicionar: formadores ativos da Bolsa que ainda não estão no gabinete
    formadores_livres = (FormadoresInternos.objects.filter(ativo=True).exclude(pk__in=formadores.values('pk'))
                         .select_related('formador__user__pessoa_vinculada_identificacao__posto_categoria_civil')
                         .order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'))
    html = render_to_string('gestao/em/secform/formadores/gabinetes/modals/_lista.html', {
        'gabinete': gabinete, 'formadores': formadores, 'formadores_livres': formadores_livres,
        'mensagem': mensagem, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes_apagar(request, pk=None):
    gabinete = get_object_or_404(SecFormGabinete, id=pk)
    n_ofertas = gabinete.oferta_formativa_gabinete.count()
    if request.method == 'POST' and not n_ofertas:
        gabinete.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/secform/formadores/gabinetes/modals/_apagar.html', {
        'gabinete': gabinete, 'n_ofertas': n_ofertas, 'n_formadores': gabinete.formadores_internos.count(),
        'action_url': reverse('em_secform_formadores_gabinetes_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# CERTIFICAÇÕES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes(request):
    estado = request.GET.get('estado', 'ativos')
    if estado not in ('ativos', 'inativos', 'todos'):
        estado = 'ativos'
    formadores_internos = (FormadoresInternos.objects.all()
                           .select_related('formador__user__pessoa_vinculada_foto')
                           .prefetch_related('gabinete', 'formador__user__pessoa_vinculada_certificacoes__certificacao')
                           .order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'))
    if estado == 'ativos':
        formadores_internos = formadores_internos.filter(ativo=True)
    elif estado == 'inativos':
        formadores_internos = formadores_internos.filter(ativo=False)
    context = {
        "formadores_internos": formadores_internos,
        "estado": estado,
    }
    return render(request, 'gestao/em/secform/formadores/certificacoes/index.html', context)


def _certificacao_modal_form(request, form, user, titulo, action_url):
    html = render_to_string('gestao/em/secform/formadores/certificacoes/modals/_form.html', {
        'form': form, 'pessoa': getattr(user, 'pessoa_vinculada', None), 'user_formador': user,
        'titulo': titulo, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_adicionar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        instance.user = user
        instance.save()
        return JsonResponse({'success': True})
    return _certificacao_modal_form(request, form, user, 'Adicionar certificação',
                                    reverse('em_secform_formadores_certificacoes_adicionar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    certificacao = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk, user=user)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, instance=certificacao, initial={'user': pk})
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        instance.user = user
        instance.save()
        return JsonResponse({'success': True})
    return _certificacao_modal_form(request, form, user, 'Editar certificação',
                                    reverse('em_secform_formadores_certificacoes_editar', kwargs={'pk': pk, 'pkk': pkk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_apagar(request, pk=None, pkk=None):
    get_object_or_404(PessoaVinculadaCarreiraCertificacoes, user=pk, id=pkk).delete()
    return HttpResponseRedirect(reverse("em_secform_formadores_certificacoes"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_gestao_certificacoes(request):
    lista_certificacoes = Certificacoes.objects.all()
    form = CertificacoesForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_gestao_certificacoes"))

    context = {
        "lista_certificacoes": lista_certificacoes,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/gestao/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_gestao_certificacoes_editar(request, pk=None):
    lista_certificacoes = Certificacoes.objects.all()
    certificacao = get_object_or_404(Certificacoes, id=pk)
    form = CertificacoesForm(request.POST or None, request.FILES or None, instance=certificacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_gestao_certificacoes"))

    context = {
        "lista_certificacoes": lista_certificacoes,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/gestao/editar.html', context)


# INSTALAÇÕES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_instalacoes(request):
    context = {}
    return render(request, 'gestao/em/secform/instalacoes/index.html', context)


# INSTALAÇÕES - SALAS DE AULAS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_instalacoes_salas_aulas(request):
    context = {}
    return render(request, 'gestao/em/secform/instalacoes/salas_aulas/index.html', context)


def _resposta_ueos_modal(request, form, ueo=None, status=200, message=''):
    form.fields['nome'].required = True
    action = reverse('em_secform_ueo_origem_editar', kwargs={'pk': ueo.pk}) if ueo else reverse('em_secform_ueo_origem')
    html = render_to_string('gestao/em/secform/formandos/curso_formacao/_admin_ueos.html',
        {'form': form, 'ueo': ueo, 'ueos': FormandosUEOOrigem.objects.all(), 'action': action}, request=request)
    return JsonResponse({'ok': status == 200, 'html': html, 'message': message}, status=status)


def _entidades_modal(request):
    entidade = EntidadeAssinaCertificados.objects.filter(pk=1).first() or EntidadeAssinaCertificados(pk=1)
    form = FormandosEntidadeAssinaCertificadosForm(request.POST if request.method == 'POST' else None, instance=entidade)
    message, status = '', 200
    if request.method == 'POST':
        if form.is_valid():
            entidade = form.save()
            form = FormandosEntidadeAssinaCertificadosForm(instance=entidade)
            message = 'Entidades guardadas com sucesso.'
        else:
            status = 400
    for name in ('assina_cmdt', 'assina_2cmdt', 'assina_outro'):
        form.fields[name].widget.attrs['class'] = 'cf-native-checkbox'
    html = render_to_string('gestao/em/secform/formandos/curso_formacao/_admin_entidades.html',
                           {'form': form}, request=request)
    return JsonResponse({'ok': status == 200, 'html': html, 'message': message}, status=status)


# Entidade que assina os cetificados

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_entidade_assina_certificados_editar(request):
    if request.GET.get('formato') == 'modal':
        return _entidades_modal(request)
    entidade = get_object_or_404(EntidadeAssinaCertificados, id=1)
    form = FormandosEntidadeAssinaCertificadosForm(request.POST or None, request.FILES or None, instance=entidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos"))

    context = {
        "entidade": entidade,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/entidade_assina_certificados.html', context)


# UEO Origem

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem(request):
    if request.GET.get('formato') == 'modal':
        form = FormandosUEOOrigemForm(request.POST if request.method == 'POST' else None)
        form.fields['nome'].required = True
        if request.method == 'POST' and form.is_valid():
            form.save()
            return _resposta_ueos_modal(request, FormandosUEOOrigemForm(), message='UEO adicionada com sucesso.')
        return _resposta_ueos_modal(request, form, status=400 if request.method == 'POST' else 200)
    ueos = FormandosUEOOrigem.objects.all()
    adicionar = 1
    form = FormandosUEOOrigemForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'UEO adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ueo_origem"))

    context = {
        "adicionar": adicionar,
        "ueos": ueos,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/ueo_origem.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem_editar(request, pk=None):
    if request.GET.get('formato') == 'modal':
        ueo = get_object_or_404(FormandosUEOOrigem, pk=pk)
        form = FormandosUEOOrigemForm(request.POST if request.method == 'POST' else None, instance=ueo)
        form.fields['nome'].required = True
        if request.method == 'POST' and form.is_valid():
            form.save()
            return _resposta_ueos_modal(request, FormandosUEOOrigemForm(), message='UEO atualizada com sucesso.')
        return _resposta_ueos_modal(request, form, ueo=ueo, status=400 if request.method == 'POST' else 200)
    ueos = FormandosUEOOrigem.objects.all()
    ueo = get_object_or_404(FormandosUEOOrigem, id=pk)
    editar = 1
    form = FormandosUEOOrigemForm(request.POST or None, request.FILES or None, instance=ueo)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'UEO editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ueo_origem"))

    context = {
        "editar": editar,
        "ueo": ueo,
        "ueos": ueos,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/ueo_origem.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem_apagar(request, pk=None):
    if request.GET.get('formato') == 'modal':
        if request.method != 'POST':
            return JsonResponse({'ok': False, 'message': 'Utilize a ação Apagar para remover a UEO.'}, status=405)
        ueo = get_object_or_404(FormandosUEOOrigem, pk=pk)
        try:
            ueo.delete()
        except ProtectedError:
            return JsonResponse({'ok': False, 'message': 'Esta UEO está em uso e não pode ser apagada.'}, status=409)
        return _resposta_ueos_modal(request, FormandosUEOOrigemForm(), message='UEO apagada com sucesso.')
    ueo = get_object_or_404(FormandosUEOOrigem, id=pk).delete()
    context = {
        'ueo': ueo,
    }
    return HttpResponseRedirect(reverse("em_secform_ueo_origem"))


# Férias Escolares

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    ferias_escolares = FeriasEscolares.objects.all().order_by('data_inicio')
    adicionar = 1
    form = FeriasEscolaresForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Férias Escolares adicionadas com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))

    context = {
        "feriados_anuais": feriados_anuais,
        "adicionar": adicionar,
        "ferias_escolares": ferias_escolares,
        "form": form,
    }

    return render(request, 'gestao/em/secform/ferias_escolares.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    ferias_escolares = FeriasEscolares.objects.all()
    ferias = get_object_or_404(FeriasEscolares, id=pk)
    editar = 1
    form = FeriasEscolaresForm(request.POST or None, request.FILES or None, instance=ferias)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Férias Escolares editadas com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))

    context = {
        "feriados_anuais": feriados_anuais,
        "editar": editar,
        "ferias_escolares": ferias_escolares,
        "ferias": ferias,
        "form": form,
    }

    return render(request, 'gestao/em/secform/ferias_escolares.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares_apagar(request, pk=None):
    ferias = get_object_or_404(FeriasEscolares, id=pk).delete()
    context = {
        'ferias': ferias,
    }
    return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))


# Cartões de Acesso/Parqueamento


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_cartoes_acesso_parqueamento(request):
    hoje = timezone.now().date()

    formandos_vinculados = FormandosPerfil.objects.all().order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
    formandos_nao_vinculados = FormandosPerfil.objects.all().order_by('user_nao_vinculado__posto_categoria_civil__ordem')

    formacao = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso__pfa__data_inicio__lte=hoje) &
        Q(formacao_em_curso__pfa__data_fim__gte=hoje)
    )

    context = {
        "formacao": formacao,
        "formandos_vinculados": formandos_vinculados,
        "formandos_nao_vinculados": formandos_nao_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/cartoes_acesso_parqueamento.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_adicionar(request):
    context = {}

    last_id = User.objects.latest('id')
    last_id_m1 = last_id.id + 1

    if request.method == 'POST':
        form = UserForm(request.POST)
        context['titulo'] = 'Adicionar Conta'
        context['form'] = form

        if form.is_valid():
            form.save()
            messages.success(request, 'Utilizador adicionado com sucesso!')

            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar", kwargs={'pk': last_id_m1}))
        else:
            return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/adicionar.html', context)

    else:
        form = UserForm()
        context['form'] = form
        return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaSFForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_geral_editar.html',
                          context)
    else:
        form = PessoaVinculadaSFForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_geral_editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_pessoas_nao_vinculadas_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaNaoVinculadaForm(request.POST, instance=pessoa_nao_vinculada)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secform_formandos_lista_pessoas"))
        else:
            context = {
                'user': user,
                'pessoa_nao_vinculada': pessoa_nao_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/nao_vinculada_editar.html', context)
    else:
        form = PessoaNaoVinculadaForm(instance=pessoa_nao_vinculada)
        context = {
            'user': user,
            'pessoa_nao_vinculada': pessoa_nao_vinculada,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/nao_vinculada_editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar(request, pk=None):
    numero_ordem_mais_alto = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo")).aggregate(Max('numero_ordem'))
    lista_numeros_ordem = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo") & Q(numero_ordem__isnull=False)).order_by('numero_ordem')

    feriados_anuais = FeriadosGlobal.objects.all()
    lista_antiguidades = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_identificacao = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaIdentificacaoSFForm(request.POST, instance=pessoa_vinculada_identificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos de identificação editados com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
                'form': form,
                "feriados_anuais": feriados_anuais,
                'numero_ordem_mais_alto': numero_ordem_mais_alto,
                'lista_numeros_ordem': lista_numeros_ordem,
            }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_identificacao_editar.html',
                      context)
    else:
        form = PessoaVinculadaIdentificacaoSFForm(instance=pessoa_vinculada_identificacao)
        context = {
            'lista_antiguidades': lista_antiguidades,
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
            'form': form,
            "feriados_anuais": feriados_anuais,
            'numero_ordem_mais_alto': numero_ordem_mais_alto,
            'lista_numeros_ordem': lista_numeros_ordem,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_identificacao_editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralSFForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas"))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_colocacao_editar.html',
                      context)
    else:
        form = PessoaVinculadaColocacaoGeralSFForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_colocacao_editar.html',
                      context)


def numero_por_extenso(n):
    # Define os números básicos por extenso
    unidades = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove"]
    especiais = ["dez", "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
    dezenas = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
    centenas = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]

    # Verifica o intervalo e retorna os números básicos
    if 0 <= n < 10:
        return unidades[n]
    elif 10 <= n < 20:
        return especiais[n - 10]
    elif 20 <= n < 100:
        unidade = n % 10
        dezena = n // 10
        if unidade == 0:
            return dezenas[dezena]
        else:
            return f"{dezenas[dezena]} e {unidades[unidade]}"
    elif 100 <= n < 1000:
        unidade = n % 10
        dezena = (n // 10) % 10
        centena = n // 100
        if n == 100:
            return "cem"
        elif dezena == 0 and unidade == 0:
            return centenas[centena]
        else:
            resto = numero_por_extenso(n % 100)  # Chama recursivamente para dezenas e unidades
            return f"{centenas[centena]} e {resto}"
    elif n == 1000:
        return "mil"
    else:
        return "Número fora do intervalo"


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
@_documento_por_curso
def em_secform_formandos_formacao_relatorio_final(request):
    final = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
        formacao_em_curso = get_object_or_404(FormacaoEmCurso, pk=get_formacao)
        formacao_form = RelatorioFinalForm(request.POST if request.method == 'POST' else None, instance=formacao_em_curso)

        if request.method == "POST" and formacao_form.is_valid():
            formacao_form.save()
            # Inclui ambos os parâmetros (formacao e data) na URL de redirecionamento
            return redirect(f"{request.path_info}?formacao={get_formacao}&por_curso=1" if request.GET.get('por_curso') == '1' else f"{request.path_info}?formacao={get_formacao}&data={data}")
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()
        formacao_em_curso = None
        formacao_form = None

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = _filtro_formandos_documento(request, formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais
        total_ministrar_instrucao = oficiais + instrutores + monitores + professores

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        total_ministrar_instrucao = 0
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    nr_formandos_soma_texto = numero_por_extenso(nr_formandos_soma)
    nr_total_formandos_com_aproveitamento_texto = numero_por_extenso(nr_total_formandos_com_aproveitamento)
    total_horas_texto = numero_por_extenso(total_horas)
    total_ministrar_instrucao_texto = numero_por_extenso(total_ministrar_instrucao)

    context = {
        'nr_formandos_soma_texto': nr_formandos_soma_texto,
        'nr_total_formandos_com_aproveitamento_texto': nr_total_formandos_com_aproveitamento_texto,
        'total_horas_texto': total_horas_texto,
        'total_ministrar_instrucao': total_ministrar_instrucao,
        'total_ministrar_instrucao_texto': total_ministrar_instrucao_texto,
        'formacao_form': formacao_form,

        'final': final,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    if request.GET.get('export') == 'docx':
        from modulos.gestao.services.relatorio_final_word import exportar_relatorio_final
        return exportar_relatorio_final(request, context)
    return render(request, 'gestao/em/secform/formandos/relatorio_final.html', context)
