from collections import OrderedDict
from dataclasses import dataclass
from datetime import date, datetime

from django import forms
from django.db import models
from django.forms import modelform_factory

from modulos.administracao.models import (
    AreasFuncionais,
    ArmasServicos,
    Certificacoes,
    Cursos,
    DependenciasInternas,
    FeriadosGlobal,
    ImpedimentoFuncaoCargo,
    QualificacoesOficiaisQP,
    QualificacoesOficiaisRCRV,
    QualificacoesPracasQP,
    QualificacoesPracasRCRV,
    QualificacoesSargentosQP,
    QualificacoesSargentosRCRV,
)


@dataclass(frozen=True)
class CatalogoConfig:
    slug: str
    grupo: str
    titulo: str
    descricao: str
    icone: str
    cor: str
    model: type
    colunas: tuple
    campos_formulario: tuple
    campos_pesquisa: tuple


def _catalogo(
    slug,
    grupo,
    titulo,
    descricao,
    icone,
    cor,
    model,
    colunas,
    campos_formulario,
    campos_pesquisa,
):
    return CatalogoConfig(
        slug=slug,
        grupo=grupo,
        titulo=titulo,
        descricao=descricao,
        icone=icone,
        cor=cor,
        model=model,
        colunas=tuple(colunas),
        campos_formulario=tuple(campos_formulario),
        campos_pesquisa=tuple(campos_pesquisa),
    )


CATALOGOS = OrderedDict(
    (
        config.slug,
        config,
    )
    for config in [
        _catalogo(
            "feriados",
            "Geral",
            "Feriados",
            "Calendário global de feriados nacionais, municipais e outros.",
            "fa-calendar-star",
            "#1ab394",
            FeriadosGlobal,
            (("data", "Data"), ("descricao", "Descrição"), ("tipo", "Tipo")),
            ("data", "descricao", "tipo"),
            ("descricao", "tipo"),
        ),
        _catalogo(
            "armas-servicos",
            "Carreira militar",
            "Armas e serviços",
            "Armas, serviços e respetivas formas de prestação de serviço.",
            "fa-shield-alt",
            "#4A9782",
            ArmasServicos,
            (
                ("extenso", "Designação"),
                ("abreviatura", "Abreviatura"),
                ("ordem", "Ordem"),
                ("formas_prestacao_servico", "Formas de prestação"),
            ),
            ("extenso", "abreviatura", "ordem", "formas_prestacao_servico"),
            ("extenso", "abreviatura", "formas_prestacao_servico__abreviatura"),
        ),
        _catalogo(
            "areas-funcionais",
            "Carreira militar",
            "Áreas funcionais",
            "Áreas funcionais e formas de prestação associadas.",
            "fa-sitemap",
            "#6FA4AF",
            AreasFuncionais,
            (
                ("extenso", "Designação"),
                ("abreviatura", "Abreviatura"),
                ("ordem", "Ordem"),
                ("formas_prestacao_servico", "Formas de prestação"),
            ),
            ("extenso", "abreviatura", "ordem", "formas_prestacao_servico"),
            ("extenso", "abreviatura", "formas_prestacao_servico__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-oficiais-qp",
            "Qualificações QP",
            "Oficiais QP",
            "Qualificações de oficiais dos Quadros Permanentes.",
            "fa-user-tie",
            "#4c87b9",
            QualificacoesOficiaisQP,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("arma_servico", "Arma/Serviço"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "arma_servico", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "arma_servico__extenso", "arma_servico__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-sargentos-qp",
            "Qualificações QP",
            "Sargentos QP",
            "Qualificações de sargentos dos Quadros Permanentes.",
            "fa-user-shield",
            "#578fca",
            QualificacoesSargentosQP,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("arma_servico", "Arma/Serviço"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "arma_servico", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "arma_servico__extenso", "arma_servico__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-pracas-qp",
            "Qualificações QP",
            "Praças QP",
            "Qualificações de praças dos Quadros Permanentes.",
            "fa-user",
            "#68a0d4",
            QualificacoesPracasQP,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("arma_servico", "Arma/Serviço"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "arma_servico", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "arma_servico__extenso", "arma_servico__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-oficiais-rcrv",
            "Qualificações RC/RV",
            "Oficiais RC/RV",
            "Qualificações de oficiais em Regime de Contrato ou Voluntariado.",
            "fa-user-tie",
            "#9B9EC0",
            QualificacoesOficiaisRCRV,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("area_funcional", "Área funcional"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "area_funcional", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "area_funcional__extenso", "area_funcional__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-sargentos-rcrv",
            "Qualificações RC/RV",
            "Sargentos RC/RV",
            "Qualificações de sargentos em Regime de Contrato ou Voluntariado.",
            "fa-user-shield",
            "#aa9bc3",
            QualificacoesSargentosRCRV,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("area_funcional", "Área funcional"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "area_funcional", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "area_funcional__extenso", "area_funcional__abreviatura"),
        ),
        _catalogo(
            "qualificacoes-pracas-rcrv",
            "Qualificações RC/RV",
            "Praças RC/RV",
            "Qualificações de praças em Regime de Contrato ou Voluntariado.",
            "fa-user",
            "#b79fca",
            QualificacoesPracasRCRV,
            (
                ("extenso", "Qualificação"),
                ("abreviatura", "Abreviatura"),
                ("area_funcional", "Área funcional"),
                ("ordem", "Ordem"),
                ("postos_categorias_civis", "Postos"),
            ),
            ("extenso", "abreviatura", "area_funcional", "ordem", "postos_categorias_civis"),
            ("extenso", "abreviatura", "area_funcional__extenso", "area_funcional__abreviatura"),
        ),
        _catalogo(
            "dependencias-internas",
            "Organização",
            "Dependências internas",
            "Secções, subunidades e outras dependências internas.",
            "fa-building",
            "#E2B59A",
            DependenciasInternas,
            (
                ("tipo", "Tipo"),
                ("nome", "Nome"),
                ("ordem", "Ordem"),
                ("observacoes", "Observações"),
            ),
            ("tipo", "nome", "observacoes", "ordem"),
            ("tipo", "nome", "observacoes"),
        ),
        _catalogo(
            "impedimentos-funcoes-cargos",
            "Organização",
            "Impedimentos, funções e cargos",
            "Impedimentos, funções e cargos associados às dependências.",
            "fa-briefcase",
            "#D6A99D",
            ImpedimentoFuncaoCargo,
            (
                ("dependencia", "Dependência"),
                ("tipo", "Tipo"),
                ("nome", "Nome"),
                ("chefe_servico", "Chefe de serviço"),
                ("ordem", "Ordem"),
            ),
            ("dependencia", "tipo", "nome", "chefe_servico", "observacoes", "ordem"),
            (
                "dependencia__nome",
                "tipo",
                "nome",
                "chefe_servico__username",
                "chefe_servico__pessoa_vinculada__nome",
                "observacoes",
            ),
        ),
        _catalogo(
            "cursos",
            "Formação",
            "Cursos",
            "Cursos militares/civis e habilitações relativas a viaturas.",
            "fa-graduation-cap",
            "#D7AE5E",
            Cursos,
            (
                ("codigo", "Código"),
                ("nome", "Curso"),
                ("abreviatura", "Abreviatura"),
                ("abreviatura_interna", "Abrev. interna"),
                ("ambito", "Âmbito"),
                ("carta_curso_viaturas", "Viaturas"),
                ("ordenacao_carta_curso_viaturas", "Ordem viaturas"),
            ),
            (
                "codigo",
                "nome",
                "abreviatura",
                "abreviatura_interna",
                "ambito",
                "carta_curso_viaturas",
                "ordenacao_carta_curso_viaturas",
            ),
            ("codigo", "nome", "abreviatura", "abreviatura_interna", "ambito"),
        ),
        _catalogo(
            "certificacoes",
            "Formação",
            "Certificações",
            "Certificações de formadores e respetivas entidades.",
            "fa-certificate",
            "#F08787",
            Certificacoes,
            (
                ("entidade_certificadora", "Entidade"),
                ("designacao", "Designação"),
                ("referencia", "Referência"),
                ("estado", "Ativa"),
            ),
            ("designacao", "entidade_certificadora", "referencia", "estado"),
            ("designacao", "entidade_certificadora", "referencia"),
        ),
    ]
)


def obter_catalogo(slug):
    return CATALOGOS.get(slug)


def catalogos_para_template():
    icones_tabler = {
        "fa-calendar-star": "ti-calendar-star",
        "fa-shield-alt": "ti-shield",
        "fa-sitemap": "ti-sitemap",
        "fa-user-tie": "ti-user",
        "fa-user-shield": "ti-user-shield",
        "fa-user": "ti-user",
        "fa-building": "ti-building",
        "fa-briefcase": "ti-briefcase",
        "fa-graduation-cap": "ti-school",
        "fa-certificate": "ti-certificate",
    }
    return [
        {
            "slug": config.slug,
            "grupo": config.grupo,
            "titulo": config.titulo,
            "descricao": config.descricao,
            "icone": config.icone,
            "icone_tabler": icones_tabler.get(config.icone, "ti-settings"),
            "cor": config.cor,
            "total": config.model.objects.count(),
        }
        for config in CATALOGOS.values()
    ]


def _widgets_catalogo(config):
    widgets = {}
    for nome in config.campos_formulario:
        campo = config.model._meta.get_field(nome)
        atributos = {"class": "form-control"}
        if isinstance(campo, models.DateField):
            widgets[nome] = forms.DateInput(
                format="%Y-%m-%d",
                attrs={**atributos, "type": "date"},
            )
        elif isinstance(campo, models.ManyToManyField):
            widgets[nome] = forms.SelectMultiple(
                attrs={**atributos, "class": "form-control catalogo-multiselect"}
            )
        elif isinstance(campo, models.TextField):
            widgets[nome] = forms.Textarea(attrs={**atributos, "rows": 3})
        elif isinstance(campo, models.BooleanField):
            if not campo.null:
                widgets[nome] = forms.CheckboxInput(attrs={"class": "catalogo-checkbox"})
        elif isinstance(campo, (models.ForeignKey, models.OneToOneField)):
            continue
        elif campo.choices:
            widgets[nome] = forms.Select(attrs=atributos)
        elif isinstance(campo, models.IntegerField):
            widgets[nome] = forms.NumberInput(attrs=atributos)
        elif isinstance(campo, models.CharField):
            widgets[nome] = forms.TextInput(attrs=atributos)
    return widgets


def criar_formulario_catalogo(config, *args, **kwargs):
    form_class = modelform_factory(
        config.model,
        fields=config.campos_formulario,
        widgets=_widgets_catalogo(config),
    )
    form = form_class(*args, **kwargs)

    for nome, campo in form.fields.items():
        widget = campo.widget
        if isinstance(widget, (forms.CheckboxInput, forms.RadioSelect)):
            continue
        classes = widget.attrs.get("class", "").split()
        if "form-control" not in classes:
            classes.append("form-control")
        widget.attrs["class"] = " ".join(classes)
        if campo.required:
            widget.attrs["aria-required"] = "true"

    if "chefe_servico" in form.fields:
        form.fields["chefe_servico"].queryset = (
            form.fields["chefe_servico"].queryset
            .filter(is_active=True)
            .order_by("username")
        )

    return form


def preparar_queryset(config):
    queryset = config.model.objects.all()
    select_related = []
    prefetch_related = []

    for nome, _label in config.colunas:
        campo = config.model._meta.get_field(nome)
        if isinstance(campo, (models.ForeignKey, models.OneToOneField)):
            select_related.append(nome)
        elif isinstance(campo, models.ManyToManyField):
            prefetch_related.append(nome)

    if select_related:
        queryset = queryset.select_related(*select_related)
    if prefetch_related:
        queryset = queryset.prefetch_related(*prefetch_related)
    return queryset


def valor_catalogo(objeto, caminho):
    valor = objeto
    for parte in caminho.split("__"):
        if valor is None:
            break
        valor = getattr(valor, parte, None)

    if hasattr(valor, "all"):
        itens = list(valor.all())
        return ", ".join(str(item) for item in itens) if itens else "—"
    if valor is None or valor == "":
        return "—"
    if isinstance(valor, bool):
        return "Sim" if valor else "Não"
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return str(valor)
