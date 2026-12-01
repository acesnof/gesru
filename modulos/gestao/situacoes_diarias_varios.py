from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from modulos.gestao.forms import (
    SituacaoDiariaCursoEstagioExternoForm,
    SituacaoDiariaCursoEstagioInternoForm,
    SituacaoDiariaDiligenciaCursoEstagioForm,
    SituacaoDiariaDiligenciaFNDForm,
    SituacaoDiariaDiligenciaOutrasForm,
    SituacaoDiariaGuiaDeMarchaForm,
)
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaSituacaoDiariaIndividual


TIPOS = (
    ("guia", "Guia de Marcha", (
        ("guia-marcha", "Guia de Marcha", SituacaoDiariaGuiaDeMarchaForm, ("pameex_tipo", "pameex_local")),
    )),
    ("diligencia", "Diligência", (
        ("diligencia-outras", "Outras", SituacaoDiariaDiligenciaOutrasForm, ()),
        ("diligencia-fnd", "FND", SituacaoDiariaDiligenciaFNDForm, ()),
        ("diligencia-curso", "Curso/Estágio", SituacaoDiariaDiligenciaCursoEstagioForm, ()),
    )),
    ("curso", "Curso/Estágio", (
        ("curso-interno", "Interno", SituacaoDiariaCursoEstagioInternoForm, ("secform", "formacao_em_curso")),
        ("curso-externo", "Externo", SituacaoDiariaCursoEstagioExternoForm, ()),
    )),
)


def _formulario(codigo, classe, campos_extra, mostrar_formacao, dados=None):
    form = classe(data=dados, prefix=codigo)
    campos = ("data_hora_inicio", "data_hora_fim", "observacoes", "artigo_faltas_civis", *campos_extra)
    if not mostrar_formacao:
        campos = tuple(campo for campo in campos if campo != "formacao_em_curso")
    form.fields = {campo: form.fields[campo] for campo in campos}
    for nome in ("data_hora_inicio", "data_hora_fim"):
        form.fields[nome].widget.input_type = "datetime-local"
        form.fields[nome].widget.format = "%Y-%m-%dT%H:%M"
        form.fields[nome].widget.attrs["step"] = 1800
    form.fields["observacoes"].max_length = 255
    form.fields["observacoes"].widget.attrs["maxlength"] = 255
    return form


def _erro(mensagem, status=422):
    return JsonResponse({"erro": mensagem}, status=status)


@never_cache
@require_http_methods(["GET", "POST"])
def atribuicao_varios(request, subunidades, situacoes_atuais, *, mostrar_formacao=False):
    pessoas = PessoaVinculada.objects.filter(
        conta_administrativa=False,
        user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades,
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=situacoes_atuais,
    )
    if request.method == "GET":
        grupos = [
            {
                "codigo": grupo, "nome": nome,
                "opcoes": [
                    {"codigo": codigo, "nome": rotulo,
                     "form": _formulario(codigo, classe, campos, mostrar_formacao)}
                    for codigo, rotulo, classe, campos in opcoes
                ],
            }
            for grupo, nome, opcoes in TIPOS
        ]
        return render(request, "gestao/comum/situacoes_diarias/_atribuicao_varios_form.html", {
            "grupos": grupos,
            "pessoas": pessoas.select_related(
                "user__pessoa_vinculada_foto",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__situacao_geral",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
                "user__pessoa_vinculada_colocacao__subunidade",
            ),
        })

    codigo = request.POST.get("tipo")
    opcao = next((opcao for _, _, opcoes in TIPOS for opcao in opcoes if opcao[0] == codigo), None)
    if opcao is None:
        return _erro("Escolha a situação a atribuir.")

    ids = request.POST.getlist("pessoas")
    if not ids or any(not pk.isascii() or not pk.isdecimal() or len(pk) > 19 for pk in ids):
        return _erro("Selecione pelo menos uma pessoa válida.")
    ids = {int(pk) for pk in ids}
    if max(ids) > 2**63 - 1:
        return _erro("A seleção contém uma pessoa inválida.")

    _, _, classe, campos = opcao
    form = _formulario(codigo, classe, campos, mostrar_formacao, dados=request.POST)
    if not form.is_valid():
        erros = [
            f"{form.fields[campo].label}: {erro}" if campo in form.fields else str(erro)
            for campo, lista in form.errors.items() for erro in lista
        ]
        return _erro(" ".join(erros))

    situacao = classe.base_fields["situacao_diaria"].queryset.first()
    if situacao is None:
        return _erro("Esta situação ainda não está configurada para atribuição.")

    dados = form.cleaned_data.copy()
    artigo_civil = dados.pop("artigo_faltas_civis")
    if not dados.get("secform"):
        dados.pop("formacao_em_curso", None)

    with transaction.atomic():
        selecionadas = list(
            pessoas.filter(user_id__in=ids).select_related(
                "user__pessoa_vinculada_identificacao__situacao_geral",
            ).order_by("pk").select_for_update(of=("self",))
        )
        if len(selecionadas) != len(ids):
            return _erro("A seleção inclui pessoal fora da sua área ou indisponível para atribuição.", status=403)

        conflitos = set(PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            user_id__in=ids,
            anulado=False,
            data_hora_inicio__lt=dados["data_hora_fim"],
            data_hora_fim__gt=dados["data_hora_inicio"],
        ).values_list("user_id", flat=True))
        if conflitos:
            nomes = ", ".join(pessoa.nome or pessoa.user.username for pessoa in selecionadas
                              if pessoa.user_id in conflitos)
            return _erro(f"Já existe uma situação sobreposta para {nomes}. Nenhuma situação foi atribuída.")

        for pessoa in selecionadas:
            geral = pessoa.user.pessoa_vinculada_identificacao.situacao_geral
            PessoaVinculadaSituacaoDiariaIndividual.objects.create(
                user_id=pessoa.user_id,
                situacao_diaria=situacao,
                autorizacao=True,
                artigo_faltas_civis=artigo_civil if geral and geral.situacao_geral == "Civil" else None,
                **dados,
            )

    total = len(selecionadas)
    pessoas_rotulo = "pessoa" if total == 1 else "pessoas"
    messages.success(request, f"Situação atribuída a {total} {pessoas_rotulo}.")
    return JsonResponse({"ok": True})
