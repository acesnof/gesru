"""Guias de Marcha (novo sistema) — Requisições de Transporte (formulários) e Relações de Guias de Marcha.

As requisições usam o mesmo documento da versão antiga: os formulários herdam os widgets dos antigos, mas o modelo,
os motivos, os utentes e quem assina são os do novo sistema."""
from django.db.models import Max

from modulos.gestao.forms import GuiasMarchaRequisicaoTransporteForm, GuiasMarchaRequisicaoTransporteImprimirForm
from modulos.gestao.guias_de_marcha import identificacao_pessoa, pessoas_guia_de_marcha
from modulos.gestao.guias_de_marcha_opcoes import POSTO_DE_QUEM_ASSINA
from modulos.pessoas.vinculadas.models import (
    GuiaDeMarcha, GuiaDeMarchaAssinante, GuiaDeMarchaRelacao, GuiaDeMarchaRequisicaoMotivo, GuiaDeMarchaRequisicaoTransporte,
    GuiasMarchaRequisicaoTransporte,
)


def _opcoes(valores, atual=None, vazio=True):
    lista = [('', '')] if vazio else []
    vistos = set()
    for v in valores:
        if v and v not in vistos:
            vistos.add(v)
            lista.append((v, v))
    if atual and atual not in vistos:
        lista.append((atual, atual))  # o valor gravado não se perde
    return lista


class _OpcoesNovoSistema:
    """Utentes, motivos e quem assina vêm do novo sistema."""

    def _aplicar_opcoes(self):
        inst = self.instance
        utentes = [identificacao_pessoa(p) for p in pessoas_guia_de_marcha()]
        for n in (1, 2, 3):
            nome = 'utente_{}'.format(n)
            if nome in self.fields:
                self.fields[nome].choices = _opcoes(utentes, getattr(inst, nome, None))
        if 'motivo' in self.fields:
            self.fields['motivo'].choices = _opcoes(
                GuiaDeMarchaRequisicaoMotivo.objects.values_list('motivo', flat=True), inst.motivo)
        assinantes = GuiaDeMarchaAssinante.objects.order_by('-ativo', 'nome')
        if 'nome_quem_assina' in self.fields:
            self.fields['nome_quem_assina'].choices = _opcoes([a.nome for a in assinantes], inst.nome_quem_assina, vazio=False)
        if 'posto_quem_assina' in self.fields:
            self.fields['posto_quem_assina'].choices = _opcoes(
                [a.posto for a in assinantes] + [p for p, _ in POSTO_DE_QUEM_ASSINA], inst.posto_quem_assina, vazio=False)
        for nome, campo in self.fields.items():
            if hasattr(campo, 'choices'):
                campo.widget.choices = campo.choices


class GuiaDeMarchaRequisicaoTransporteForm(_OpcoesNovoSistema, GuiasMarchaRequisicaoTransporteForm):
    class Meta(GuiasMarchaRequisicaoTransporteForm.Meta):
        model = GuiaDeMarchaRequisicaoTransporte

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_opcoes()
        if not self.instance.pk:
            em_uso = GuiaDeMarchaAssinante.em_uso()
            if em_uso:  # por defeito, quem assina as Guias de Marcha
                self.initial.setdefault('nome_quem_assina', em_uso.nome)
                self.initial.setdefault('posto_quem_assina', em_uso.posto)
                self.initial.setdefault('delegacao', em_uso.delegacao)
                self.initial.setdefault('funcao_quem_assina', em_uso.funcao.replace('(j) ', ''))


class GuiaDeMarchaRequisicaoTransporteImprimirForm(_OpcoesNovoSistema, GuiasMarchaRequisicaoTransporteImprimirForm):
    class Meta(GuiasMarchaRequisicaoTransporteImprimirForm.Meta):
        model = GuiaDeMarchaRequisicaoTransporte

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_opcoes()


def proximo_numero_requisicao():
    """Número seguinte do impresso 611xxx. A primeira requisição nova continua a sequência das antigas."""
    ultimo = GuiaDeMarchaRequisicaoTransporte.objects.aggregate(m=Max('requisicao_nr_1'))['m']
    if ultimo is None:
        ultimo = GuiasMarchaRequisicaoTransporte.objects.aggregate(m=Max('requisicao_nr_1'))['m'] or 0
    return ultimo + 1


# ------------------------------------------------------------------ Relações
def guias_elegiveis(destino):
    """Guias que vão para o destino da relação (como nas antigas: Distribuição marcada, ou via VP para a Financeira-VP)."""
    if destino == GuiaDeMarchaRelacao.DESTINO_SECPES:
        return GuiaDeMarcha.objects.filter(distribuicao_seccao_pessoal=True)
    if destino == GuiaDeMarchaRelacao.DESTINO_FIN:
        return GuiaDeMarcha.objects.filter(distribuicao_financeira=True)
    return GuiaDeMarcha.objects.filter(via='VP')


def guias_relacionadas(destino, excluir_relacao=None):
    relacoes = GuiaDeMarchaRelacao.objects.filter(destino=destino)
    if excluir_relacao is not None:
        relacoes = relacoes.exclude(pk=excluir_relacao.pk)
    return GuiaDeMarcha.objects.filter(relacoes__in=relacoes).values_list('pk', flat=True)


VIAS_COM_REQUISICAO = ('Via Férrea', 'Rodoviária', 'Aérea')


def guia_tem_requisicao(guia):
    return guia.via in VIAS_COM_REQUISICAO


def valores_iniciais_da_guia(guia):
    """Requisição pré-preenchida a partir da Guia de Marcha (utentes, despacho, data e trajeto)."""
    from django.utils import timezone
    pessoas = [guia.titular] + [p.pessoa for p in guia.pessoas_adicionais().select_related('pessoa')]
    iniciais = {
        'data': timezone.localdate(),
        'despacho_que_autoriza': guia.em_virtude_de or '',
    }
    for n, pessoa in enumerate(pessoas[:3], start=1):
        iniciais['utente_{}'.format(n)] = identificacao_pessoa(pessoa)
    origem = guia.em or 'Porto'
    destino = getattr(getattr(guia.destino, 'distancia_vap', None), 'destino', None) or guia.destino.localidade or str(guia.destino)
    bilhetes = str(len(pessoas))
    if guia.via == 'Via Férrea':  # ida e volta
        iniciais.update({'via_ferea_c1': bilhetes, 'via_ferea_c2': '2', 'via_ferea_c3': origem, 'via_ferea_c4': destino,
                         'via_ferea_c5': bilhetes, 'via_ferea_c6': '2', 'via_ferea_c7': destino, 'via_ferea_c8': origem})
    elif guia.via == 'Rodoviária':  # carreira regular (ida)
        iniciais.update({'via_rodoviaria_c1': bilhetes, 'via_rodoviaria_c2': '2', 'via_rodoviaria_c3': origem,
                         'via_rodoviaria_c4': destino})
    return iniciais
