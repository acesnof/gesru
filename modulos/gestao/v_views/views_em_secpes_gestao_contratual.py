from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from modulos.qop.models import QOPCargoPostoPessoal
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render
from datetime import date, timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_lista(request):
    hoje = timezone.now().date()

    inicio_rv_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(regime_inicial="RV")
        &
        Q(data_incorporacao__gt=hoje - relativedelta(years=1))
    )

    inicio_rc_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(regime_inicial="RC")
        &
        Q(data_fim_instrucao_complementar__gt=hoje - relativedelta(years=1))
    )

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC"))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'hoje': hoje,
        'inicio_rv_direito_alimentacao': inicio_rv_direito_alimentacao,
        'inicio_rc_direito_alimentacao': inicio_rc_direito_alimentacao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_ultimo_contrato(request):
    return render(
        request,
        'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/ultimo_contrato.html',
        _get_ultimo_contrato_context(),
    )


def _get_ultimo_contrato_context():
    hoje = timezone.now().date()

    pessoas = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=['RV', 'RC', 'RCE'],
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        .distinct()
    )

    user_ids = [p.user_id for p in pessoas]

    gestoes = {
        g.user_id: g
        for g in (
            GestaoContratualMilitar.objects
            .filter(user_id__in=user_ids)
            .prefetch_related('contratos', 'contratos__intervalos')
        )
    }

    linhas = []

    for pessoa in pessoas:
        gestao = gestoes.get(pessoa.user_id)

        contrato_atual = None
        ultimo_contrato = None
        contrato_referencia = None
        data_fim_contrato = None
        data_disponibilidade = None

        if gestao:
            contratos = list(
                gestao.contratos.all().order_by('ordem_visualizacao', 'id')
            )

            if contratos:
                ultimo_contrato = contratos[-1]

                for contrato in contratos:
                    if contrato.data_inicio and contrato.fim_visual:
                        if contrato.data_inicio <= hoje <= contrato.fim_visual:
                            contrato_atual = contrato
                            break

                if gestao.nao_vai_renovar:
                    contrato_referencia = contrato_atual or ultimo_contrato

                    if contrato_referencia:
                        if contrato_referencia.data_interrupcao:
                            data_fim_contrato = contrato_referencia.data_interrupcao
                            data_disponibilidade = contrato_referencia.data_interrupcao + timedelta(days=1)
                        elif contrato_referencia.fim_visual:
                            data_fim_contrato = contrato_referencia.fim_visual
                            data_disponibilidade = contrato_referencia.fim_visual + timedelta(days=1)

                else:
                    if contrato_atual and contrato_atual.fim_visual:
                        data_fim_contrato = contrato_atual.fim_visual
                    elif ultimo_contrato and ultimo_contrato.fim_visual:
                        data_fim_contrato = ultimo_contrato.fim_visual

                    if ultimo_contrato and ultimo_contrato.fim_visual:
                        data_disponibilidade = ultimo_contrato.fim_visual + timedelta(days=1)

        if data_disponibilidade and data_disponibilidade <= hoje:
            continue

        linhas.append({
            'pessoa': pessoa,
            'gestao': gestao,
            'contrato_atual': contrato_atual,
            'ultimo_contrato': ultimo_contrato,
            'data_fim_contrato': data_fim_contrato,
            'data_disponibilidade': data_disponibilidade,
            'nao_vai_renovar': gestao.nao_vai_renovar if gestao else False,
        })

    linhas = sorted(
        linhas,
        key=lambda x: (
            x['data_disponibilidade'] is None,
            x['data_disponibilidade'] or date.max
        )
    )

    return {
        'hoje': hoje,
        'linhas': linhas,
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_imprimir(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC"))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'hoje': hoje,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_individual_editar(request, pk=None):
    hoje = timezone.now().date()
    user = get_object_or_404(User, id=pk)
    gestao_contratual = get_object_or_404(PessoaVinculadaGestaoContratual, id=pk)
    form = PessoaVinculadaGestaoContratualForm(request.POST or None, request.FILES or None, instance=gestao_contratual)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação Contratual editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_gestao_contratual_individual_editar", kwargs={'pk': pk}))

    context = {
        "hoje": hoje,
        "user": user,
        "gestao_contratual": gestao_contratual,
        "form": form,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_individual_modelo_16(request, pk=None):
    user = get_object_or_404(User, id=pk)
    funcao_organica = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada_id=pk)
    check_funcao = funcao_organica.count() > 0
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "user": user,
        "funcao_organica": funcao_organica,
        "pessoa_vinculada": pessoa_vinculada,
        "check_funcao": check_funcao,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/modelo_16.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_individual_requerimento(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/requerimento.html', context)


### GESTÃO CONTRATUAL (NOVO) ###


def _queryset_pessoas_gestao_contratual_index():
    return (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=['RV', 'RC', 'RCE'],
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        .distinct()
    )


def _queryset_pessoas_gestao_contratual_individual():
    return (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        .distinct()
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual(request, pk=None):
    em_secpes_pessoal = 1

    pessoas = list(_queryset_pessoas_gestao_contratual_index())
    user_ids = [p.user_id for p in pessoas]

    gestoes_qs = (
        GestaoContratualMilitar.objects
        .filter(user_id__in=user_ids)
        .prefetch_related('contratos', 'contratos__intervalos')
    )

    # Recalcula para garantir que o index já mostra as datas corrigidas
    # depois das alterações na lógica dos 14/18 anos.
    for gestao in gestoes_qs:
        if gestao.data_incorporacao and gestao.regime_inicial:
            gestao.regenerar_contratos()

    # Volta a carregar depois do recalcular, para evitar contratos em cache.
    gestoes = {
        g.user_id: g
        for g in (
            GestaoContratualMilitar.objects
            .filter(user_id__in=user_ids)
            .prefetch_related('contratos', 'contratos__intervalos')
        )
    }

    linhas = []
    for pessoa in pessoas:
        gestao = gestoes.get(pessoa.user_id)
        linhas.append({
            'pessoa': pessoa,
            'gestao': gestao,
        })

    context = {
        'em_secpes_pessoal': em_secpes_pessoal,
        'linhas': linhas,
    }

    return render(
        request,
        'gestao/comum/gestao_efetivos/gestao_contratual/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_gestao_contratual_individual(request, pk=None):
    em_secpes_pessoal = 1
    pk = pk or request.GET.get('pk')

    pessoa = get_object_or_404(
        _queryset_pessoas_gestao_contratual_individual(),
        pk=pk
    )

    gestao, _created = GestaoContratualMilitar.objects.get_or_create(
        user=pessoa.user
    )

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'guardar_base':
            form = GestaoContratualMilitarForm(request.POST, instance=gestao)
            if form.is_valid():
                gestao = form.save()
                gestao.regenerar_contratos()

                if (
                        gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao._precisa_interrupcao_para_entrar_em_rce()
                        and not gestao._tem_interrupcao_valida_para_rce()
                ):
                    messages.warning(
                        request,
                        'A base foi guardada, mas o RCE só será gerado depois de indicar uma data de interrupção válida num contrato RV/RC anterior à data de início do RCE.'
                    )
                else:
                    messages.success(request, 'Situação contratual base guardada com sucesso.')

                return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

            messages.error(request, 'Existem erros no formulário base.')

        elif action == 'atualizar_contrato':
            contrato = get_object_or_404(
                ContratoMilitar.objects.select_related('gestao_contratual'),
                pk=request.POST.get('contrato_id'),
                gestao_contratual=gestao
            )

            form_contrato = ContratoMilitarForm(request.POST, instance=contrato)
            if form_contrato.is_valid():
                contrato_atualizado = form_contrato.save(commit=False)

                if (
                        contrato_atualizado.regime in ['RV', 'RC']
                        and contrato_atualizado.data_interrupcao
                        and gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao.data_inicio_rce <= contrato_atualizado.data_interrupcao
                ):
                    messages.error(
                        request,
                        'A Data de início do RCE tem de ser posterior à Data de interrupção do contrato RV/RC.'
                    )
                    return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

                contrato_atualizado.save()
                gestao.regenerar_contratos()

                if (
                        gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao._precisa_interrupcao_para_entrar_em_rce()
                        and not gestao._tem_interrupcao_valida_para_rce()
                ):
                    messages.warning(
                        request,
                        f'O contrato {contrato.designacao_curta} foi atualizado, mas o RCE ainda não foi gerado porque falta uma interrupção válida num RV/RC antes da data de início do RCE.'
                    )
                else:
                    messages.success(request, f'Contrato {contrato.designacao_curta} atualizado com sucesso.')

                return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

            messages.error(request, f'Existem erros no contrato {contrato.designacao_curta}.')
            for campo, erros in form_contrato.errors.items():
                for erro in erros:
                    messages.error(request, f'{campo}: {erro}')


        elif action == 'adicionar_intervalo':

            contrato = get_object_or_404(

                ContratoMilitar.objects.select_related('gestao_contratual').prefetch_related('intervalos'),

                pk=request.POST.get('contrato_id'),

                gestao_contratual=gestao

            )

            form_intervalo = ContratoMilitarIntervaloForm(request.POST, contrato=contrato)

            if form_intervalo.is_valid():
                intervalo = form_intervalo.save(commit=False)

                intervalo.contrato = contrato

                intervalo.save()

                gestao.regenerar_contratos()

                messages.success(request, f'Intervalo adicionado ao {contrato.designacao_curta}.')

                return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

            for erro in form_intervalo.non_field_errors():
                messages.error(request, erro)

            for campo, erros in form_intervalo.errors.items():

                if campo == '__all__':
                    continue

                for erro in erros:
                    messages.error(request, f'{campo}: {erro}')

            return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

        elif action == 'apagar_intervalo':
            intervalo = get_object_or_404(
                ContratoMilitarIntervalo.objects.select_related('contrato', 'contrato__gestao_contratual'),
                pk=request.POST.get('intervalo_id'),
                contrato__gestao_contratual=gestao
            )
            intervalo.delete()
            gestao.regenerar_contratos()
            messages.success(request, 'Intervalo removido com sucesso.')
            return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

        elif action == 'recalcular':
            gestao.regenerar_contratos()

            if (
                    gestao.transita_para_rce
                    and gestao.data_inicio_rce
                    and gestao.regime_inicial in ['RV', 'RC']
                    and gestao._precisa_interrupcao_para_entrar_em_rce()
                    and not gestao._tem_interrupcao_valida_para_rce()
            ):
                messages.warning(
                    request,
                    'Prognóstico recalculado. O RCE ainda não foi gerado porque falta uma interrupção válida num RV/RC antes da data de início do RCE.'
                )
            else:
                messages.success(request, 'Prognóstico contratual recalculado com sucesso.')

            return redirect(f'/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={pessoa.pk}')

    form = GestaoContratualMilitarForm(instance=gestao)
    intervalo_form = ContratoMilitarIntervaloForm()

    contratos = (
        gestao.contratos
        .select_related('gestao_contratual')
        .prefetch_related('intervalos')
        .order_by('ordem_visualizacao', 'id')
    )

    forms_contratos = {}
    for contrato in contratos:
        if request.method == 'POST' and request.POST.get('action') == 'atualizar_contrato' and request.POST.get('contrato_id') == str(contrato.id):
            forms_contratos[contrato.id] = form_contrato
        else:
            forms_contratos[contrato.id] = ContratoMilitarForm(instance=contrato)

    context = {
        'em_secpes_pessoal': em_secpes_pessoal,
        'pessoa': pessoa,
        'gestao': gestao,
        'form': form,
        'contratos': contratos,
        'forms_contratos': forms_contratos,
        'intervalo_form': intervalo_form,
        'tempo_restante_global': gestao.tempo_restante_global,
        'fim_ultimo_contrato': gestao.fim_ultimo_contrato,
    }
    return render(request, 'gestao/comum/gestao_efetivos/gestao_contratual/individual.html', context)


from io import BytesIO
from datetime import date

from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def _mes_extenso_pt(numero_mes):
    meses = {
        1: "janeiro",
        2: "fevereiro",
        3: "março",
        4: "abril",
        5: "maio",
        6: "junho",
        7: "julho",
        8: "agosto",
        9: "setembro",
        10: "outubro",
        11: "novembro",
        12: "dezembro",
    }
    return meses.get(numero_mes, "")


def _texto_title_pt(valor):
    if not valor:
        return ""

    palavras_minusculas = {
        "de",
        "da",
        "do",
        "das",
        "dos",
        "e",
    }

    palavras = str(valor).strip().lower().split()

    resultado = []

    for palavra in palavras:

        if palavra in palavras_minusculas:
            resultado.append(palavra)

        elif palavra.startswith("d'") and len(palavra) > 2:
            resultado.append(
                "d'" + palavra[2:].capitalize()
            )

        else:
            resultado.append(
                palavra.capitalize()
            )

    return " ".join(resultado)


def _add_run(paragraph, texto, tamanho=12, bold=False):
    run = paragraph.add_run(texto)
    run.font.name = "Times New Roman"
    run.font.size = Pt(tamanho)
    run.bold = bold
    return run


@login_required(login_url="/login/")
def gestao_contratual_declaracao_renovacao(request, pk):
    pessoa = get_object_or_404(PessoaVinculada, pk=pk)

    identificacao = pessoa.user.pessoa_vinculada_identificacao
    colocacao = pessoa.user.pessoa_vinculada_colocacao

    nim = pessoa.user.username
    posto = identificacao.posto_abreviatura if identificacao.posto_categoria_civil else ""
    fps = identificacao.forma_prestacao_servico.abreviatura if identificacao.forma_prestacao_servico else ""

    posto_fps = f"{posto} {fps}".strip()

    nome_upper = (pessoa.nome or "").upper()
    nome_assinatura = _texto_title_pt(pessoa.nome)

    agpsp = ""
    if colocacao and colocacao.agps and colocacao.agps.area:
        agpsp = _texto_title_pt(colocacao.agps.area)

    hoje = date.today()
    data_extenso = f"{hoje.day} de {_mes_extenso_pt(hoje.month)} de {hoje.year}"

    doc = Document()

    section = doc.sections[0]
    section.top_margin = Cm(3.3)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    titulo = doc.add_paragraph()
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    titulo.paragraph_format.space_after = Pt(82)
    _add_run(
        titulo,
        "EXMO SENHOR CHEFE DO ESTADO-MAIOR DO EXÉRCITO",
        tamanho=14,
        bold=False
    )

    texto = (
        f"{nim}, {posto_fps}, {nome_upper}, colocado no Regimento de Transmissões, "
        f"com a AGPSP {agpsp}, desejando continuar na efetividade de serviço, "
        f"requer a prorrogação de contrato nos termos do n.º 2 do Art.º 28 da LSM, "
        f"continuando a prestar serviço no Regimento de Transmissões."
    )

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(55)
    _add_run(p, texto, tamanho=12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(80)
    _add_run(p, "Pede deferimento", tamanho=12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(90)
    _add_run(p, f"Quartel no Porto, {data_extenso}", tamanho=12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(95)
    _add_run(p, "O requerente", tamanho=12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    _add_run(p, nome_assinatura, tamanho=12)
    p.add_run("\n")
    _add_run(p, posto_fps, tamanho=12)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    filename = f"Declaracao_Renovacao_{nim}.docx"

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    return response
