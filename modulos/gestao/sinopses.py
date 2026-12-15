"""Sinopses (novo sistema) — formulário e funções de apoio.

Independente das sinopses antigas: um só modelo (Sinopse) para os três tipos — Guias de Marcha Internas (novas),
Guias de Marcha Externas e Manual. A numeração é anual e não repete os números das sinopses antigas do mesmo ano."""
from django import forms
from django.db import transaction
from django.utils import timezone

from modulos.administracao.models import DestinoGuiasMarcha
from modulos.pessoas.vinculadas.models import (
    GuiaDeMarcha, GuiasMarchaExternas, GuiasMarchaExternasSinopses, GuiasMarchaInternasSinopses, Sinopse, SinopseItem,
    SinopsesManuais,
)

FORMATO_DATA = '%d/%m/%Y'
VIA_A_DEVOLVER_PADRAO = 'sinopse via e-mail para: rt@exercito.pt'


def _texto(attrs=None):
    return forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', **(attrs or {})})


def descricao_guia_interna(guia):
    """«558/2026 - Ten Alexandre Jin», como nas sinopses antigas."""
    titular = guia.titular
    try:
        posto = titular.user.pessoa_vinculada_identificacao.posto_abreviatura or ''
    except Exception:
        posto = ''
    try:
        nome = (titular.nome_apelido_em_uso() or '').title()
    except Exception:
        nome = (titular.nome or '').title()
    return '{} - {} {}'.format(guia.numero_ano, posto, nome).replace('  ', ' ').strip()


def descricao_guia_externa(guia):
    return '{} - {}'.format(guia.numero or '', guia.identificacao or '').strip(' -')


def guias_candidatas(tipo, destino_id, todas=False):
    """Guias do destino escolhido (do ano atual, ou de todos os anos)."""
    ano = timezone.localdate().year
    if tipo == Sinopse.TIPO_INTERNAS:
        guias = (GuiaDeMarcha.objects.filter(destino_id=destino_id)
                 .select_related('titular__user__pessoa_vinculada_identificacao__posto_categoria_civil')
                 .prefetch_related('sinopses').order_by('-ano', '-numero'))
        if not todas:
            guias = guias.filter(ano=ano)
        return [{'id': g.pk, 'texto': descricao_guia_interna(g), 'data': g.data_hora_inicio.strftime('%d/%m/%Y') if g.data_hora_inicio else '',
                 'sinopses': [s.numero_ano for s in g.sinopses.all()]} for g in guias]
    guias = (GuiasMarchaExternas.objects.filter(origem_id=destino_id).prefetch_related('sinopses_novas')
             .order_by('-data_hora_apresentacao', '-numero'))
    if not todas:
        guias = guias.filter(data_hora_apresentacao__year=ano)
    return [{'id': g.pk, 'texto': descricao_guia_externa(g),
             'data': timezone.localtime(g.data_hora_apresentacao).strftime('%d/%m/%Y') if g.data_hora_apresentacao else '',
             'sinopses': [s.numero_ano for s in g.sinopses_novas.all()]} for g in guias]


def ultima_via_a_devolver():
    """A via usada na última sinopse (nova ou antiga), para vir já preenchida."""
    candidatas = []
    for modelo, campo in ((Sinopse, 'criado_em'), (GuiasMarchaInternasSinopses, 'pk'), (GuiasMarchaExternasSinopses, 'pk'),
                          (SinopsesManuais, 'pk')):
        s = modelo.objects.exclude(via_a_devolver__isnull=True).exclude(via_a_devolver='').order_by('-data', '-' + campo).first()
        if s:
            candidatas.append((s.data or timezone.localdate(), s.via_a_devolver))
    return max(candidatas)[1] if candidatas else VIA_A_DEVOLVER_PADRAO


class SinopseForm(forms.ModelForm):
    numero = forms.IntegerField(min_value=1, required=False, label='Número', widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}))
    data = forms.DateField(input_formats=[FORMATO_DATA, '%Y-%m-%d'], label='Data',
                           widget=forms.DateInput(format=FORMATO_DATA, attrs={'class': 'form-control sin-data', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa'}))
    data_recebido = forms.DateField(required=False, input_formats=[FORMATO_DATA, '%Y-%m-%d'], label='Data de receção',
                                    widget=forms.DateInput(format=FORMATO_DATA, attrs={'class': 'form-control sin-data', 'autocomplete': 'off', 'placeholder': 'dd/mm/aaaa'}))

    class Meta:
        model = Sinopse
        fields = ['numero', 'data', 'nr_gesdoc', 'destino', 'destino_texto', 'morada', 'codigo_postal', 'localidade',
                  'via_a_devolver', 'observacoes', 'outras_indicacoes', 'recebido', 'data_recebido']
        widgets = {
            'nr_gesdoc': _texto(),
            'destino': forms.Select(attrs={'class': 'form-select', 'id': 'sin-destino'}),
            'destino_texto': _texto(),
            'morada': _texto(),
            'codigo_postal': _texto({'placeholder': '1234-567', 'maxlength': 8}),
            'localidade': _texto(),
            'via_a_devolver': _texto(),
            'observacoes': _texto(),
            'outras_indicacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recebido': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'sin-recebido'}),
        }

    def __init__(self, *args, tipo=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tipo = tipo or self.instance.tipo
        self.manual = self.tipo == Sinopse.TIPO_MANUAL
        self.fields['destino'].queryset = DestinoGuiasMarcha.objects.order_by('nome')
        self.fields['destino'].required = not self.manual
        self.fields['destino'].empty_label = ''
        self.fields['destino_texto'].required = self.manual
        if not self.instance.pk:
            self.fields['numero'].initial = Sinopse.proximo_numero()
            self.fields['data'].initial = timezone.localdate()
            self.fields['via_a_devolver'].initial = ultima_via_a_devolver()
        self.itens = self._itens_iniciais()
        self.guias_escolhidas = self._guias_iniciais()

    # ---------- linhas da sinopse manual
    def _itens_iniciais(self):
        if self.is_bound:
            d = self.data
            linhas = zip(d.getlist('item_quantidade'), d.getlist('item_descricao'), d.getlist('item_observacoes'))
            return [{'quantidade': q.strip(), 'descricao': t.strip(), 'observacoes': o.strip()} for q, t, o in linhas
                    if q.strip() or t.strip() or o.strip()]
        if self.instance.pk:
            return [{'quantidade': i.quantidade, 'descricao': i.descricao, 'observacoes': i.observacoes} for i in self.instance.itens.all()]
        return []

    def _guias_iniciais(self):
        if self.is_bound:
            return [int(i) for i in self.data.getlist('guias') if str(i).isdigit()]
        if self.instance.pk:
            campo = self.instance.guias_internas if self.tipo == Sinopse.TIPO_INTERNAS else self.instance.guias_externas
            return list(campo.values_list('pk', flat=True)) if not self.manual else []
        return []

    def clean_codigo_postal(self):
        cp = (self.cleaned_data.get('codigo_postal') or '').strip()
        if cp and not (len(cp) == 8 and cp[4] == '-' and (cp[:4] + cp[5:]).isdigit()):
            raise forms.ValidationError('Use o formato 1234-567.')
        return cp

    def clean(self):
        dados = super().clean()
        if self.manual:
            if not self.itens:
                self.add_error(None, 'Indique pelo menos uma linha (descrição).')
            elif any(not i['descricao'] for i in self.itens):
                self.add_error(None, 'Todas as linhas preenchidas precisam de descrição.')
            elif len(self.itens) > Sinopse.MAXIMO_ITENS:
                self.add_error(None, 'No máximo {} linhas.'.format(Sinopse.MAXIMO_ITENS))
        else:
            destino = dados.get('destino')
            if destino is not None:
                validas = {g['id'] for g in guias_candidatas(self.tipo, destino.pk, todas=True)}
                self.guias_escolhidas = [g for g in self.guias_escolhidas if g in validas]
            if not self.guias_escolhidas:
                self.add_error(None, 'Selecione pelo menos uma Guia de Marcha do destino.')
        if dados.get('recebido') and not dados.get('data_recebido'):
            dados['data_recebido'] = timezone.localdate()
        if not dados.get('recebido'):
            dados['data_recebido'] = None
        return dados

    @transaction.atomic
    def save(self, criado_por=None):
        sinopse = super().save(commit=False)
        nova = sinopse.pk is None
        if nova:
            sinopse.tipo = self.tipo
            sinopse.ano = sinopse.data.year
            sinopse.criado_por = criado_por
        self.numero_pedido = self.cleaned_data['numero']
        if self.manual:
            sinopse.destino = None
        else:
            sinopse.destino_texto = sinopse.morada = sinopse.codigo_postal = sinopse.localidade = ''
        sinopse.save()
        if self.manual:
            sinopse.itens.all().delete()
            SinopseItem.objects.bulk_create([SinopseItem(sinopse=sinopse, ordem=n, **i) for n, i in enumerate(self.itens)])
        elif self.tipo == Sinopse.TIPO_INTERNAS:
            sinopse.guias_internas.set(self.guias_escolhidas)
        else:
            sinopse.guias_externas.set(self.guias_escolhidas)
        return sinopse
