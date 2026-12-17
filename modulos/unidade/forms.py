from django import forms
from .models import *
from gesru import settings
from modulos.unidade.utils import *


from django import forms
from .models import (
    GestaoAlojamentoEdificios,
    GestaoAlojamentoPiso,
    GestaoAlojamentoDependencia,
    GestaoAlojamentoRecursos,
)


class EdificioForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoEdificios
        fields = ["nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class PlantaPisoFileInput(forms.ClearableFileInput):
    template_name = 'unidade/gestao_alojamento/administracao/ajax/_planta_piso_widget.html'


class PisoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPiso
        fields = ["edificio", "nome", "planta", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.Select(attrs={"class": "form-control"}),
            "planta": PlantaPisoFileInput(attrs={"class": "form-control aloj-planta-ficheiro"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class DependenciaForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoDependencia
        fields = ["edificio_piso", "nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio_piso": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class RecursoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoRecursos
        fields = ["edificio_piso_dependencia", "nome", "inoperacional", "data_inoperacional"]
        widgets = {
            "edificio_piso_dependencia": forms.Select(attrs={"class": "form-control"}),
            "nome": forms.Select(attrs={"class": "form-control"}),
            "inoperacional": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "data_inoperacional": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class AtribuicaoForm(forms.ModelForm):
    pessoa_identificacao = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    genero = forms.ChoiceField(
        choices=GestaoAlojamentoAtribuicao.GENERO,
        required=True,
        widget=forms.Select(attrs={"class": "form-control select2-genero"})
    )

    class Meta:
        model = GestaoAlojamentoAtribuicao
        fields = [
            "pessoa_identificacao",
            "genero",
            "data_inicio",
            "data_fim",
            "permanente",
            "responsavel_dependencia",
            "observacoes"
        ]
        widgets = {
            "data_inicio": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "data_fim": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "permanente": forms.CheckboxInput(attrs={"class": "i-checks"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control"}),
        }

    def clean_observacoes(self):
        return self.cleaned_data.get("observacoes") or ""

    def clean(self):
        cleaned = super().clean()

        permanente = cleaned.get("permanente")
        inicio = cleaned.get("data_inicio")
        fim = cleaned.get("data_fim")
        genero = (cleaned.get("genero") or "").strip()

        if genero not in ("M", "F"):
            self.add_error("genero", "Tem de indicar o género (M ou F).")

        if not permanente:
            if not fim:
                self.add_error("data_fim", "A data de fim é obrigatória se não for permanente.")
            elif inicio and fim and inicio > fim:
                self.add_error("data_fim", "A data de fim não pode ser anterior ao início.")
        else:
            cleaned["data_fim"] = None

        return cleaned


class PrivilegioForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPrivilegio
        fields = ['nome', 'edificios']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'edificios': forms.SelectMultiple(attrs={'class': 'form-control select2'})
        }


class PrivilegioPessoasForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoPrivilegioPessoas
        fields = ['privilegio', 'pessoas']
        widgets = {
            'privilegio': forms.Select(attrs={'class': 'form-control'}),
            'pessoas': forms.SelectMultiple(attrs={'class': 'form-control select2', 'multiple': 'multiple'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Aplica filtro das pessoas elegíveis
        self.fields['pessoas'].queryset = pessoas_elegiveis_privilegios()

        # Nome apresentado no dropdown
        self.fields['pessoas'].label_from_instance = lambda obj: (
            obj.user.pessoa_vinculada.nim_posto_forma_arma_primeiro_e_ultimo_nome
        )


class DependenciaOrdemTrabalhoForm(forms.ModelForm):
    class Meta:
        model = GestaoAlojamentoDependenciaOrdemTrabalho
        fields = [
            "data_abertura",
            "descricao",
            "nr_ordem_trabalho",
            "nr_gesdoc",
            "data_gesdoc",
            "fechado",
            "data_fecho",
            "observacoes",
        ]
        widgets = {
            "data_abertura": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control", "data-gesrud-calendario-ancorado": ""}),
            "descricao": forms.TextInput(attrs={"class": "form-control"}),
            "nr_ordem_trabalho": forms.TextInput(attrs={"class": "form-control"}),
            "nr_gesdoc": forms.TextInput(attrs={"class": "form-control"}),
            "data_gesdoc": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control", "data-gesrud-calendario-ancorado": ""}),
            "fechado": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "data_fecho": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control", "data-gesrud-calendario-ancorado": ""}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()

        fechado = cleaned.get("fechado")
        data_fecho = cleaned.get("data_fecho")

        if fechado and not data_fecho:
            self.add_error("data_fecho", "Informe a data de fecho.")

        if not fechado:
            cleaned["data_fecho"] = None

        return cleaned


class MaterialInformaticoForm(forms.ModelForm):
    class Meta:
        model = MaterialInformatico
        fields = [
            "tipo", "estado", "situacao_atual", "quantidade",
            "marca", "modelo", "sn", "ram", "processador",
            "disco_1", "disco_2",
            "carga", "data_aumento",
            "nr_proposta_abate", "data_proposta_abate",
            "observacoes",
        ]
        widgets = {
            "data_aumento": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control"}),
            "data_proposta_abate": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
            "nr_proposta_abate": forms.TextInput(attrs={"class": "form-control"}),
            "marca": forms.TextInput(attrs={"class": "form-control"}),
            "modelo": forms.TextInput(attrs={"class": "form-control"}),
            "sn": forms.TextInput(attrs={"class": "form-control"}),
            "ram": forms.TextInput(attrs={"class": "form-control"}),
            "processador": forms.TextInput(attrs={"class": "form-control"}),
            "disco_1": forms.TextInput(attrs={"class": "form-control"}),
            "disco_2": forms.TextInput(attrs={"class": "form-control"}),
            "quantidade": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "estado": forms.Select(attrs={"class": "form-select"}),
            "situacao_atual": forms.Select(attrs={"class": "form-select"}),
            "carga": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class DistribuicaoMaterialInformaticoForm(forms.ModelForm):
    class Meta:
        model = DistribuicaoMaterialInformatico
        fields = [
            "pessoa_atribuicao",
            "local_atribuicao",
            "data_atribuicao",
            "observacoes",
            "em_falta",
        ]
        widgets = {
            "pessoa_atribuicao": forms.Select(attrs={"class": "form-control select2"}),
            "local_atribuicao": forms.Select(attrs={"class": "form-control select2"}),
            "data_atribuicao": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-control"}),
            "observacoes": forms.TextInput(attrs={"class": "form-control"}),
            "em_falta": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ OBRIGATÓRIO mesmo (server-side)
        self.fields["pessoa_atribuicao"].required = True
        self.fields["data_atribuicao"].required = True

        # (opcional) ajuda visual no HTML
        self.fields["pessoa_atribuicao"].widget.attrs.update({"required": "required"})
        self.fields["data_atribuicao"].widget.attrs.update({"required": "required"})

        # labels mais claros
        self.fields["pessoa_atribuicao"].label = "Pessoa - Atribuição"
        self.fields["data_atribuicao"].label = "Data da Atribuição"

        # queryset ordenado como já tinhas
        self.fields["pessoa_atribuicao"].queryset = (
            PessoaVinculada.objects.filter(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                conta_administrativa=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_colocacao__subunidade",
            )
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        # placeholders (Select2 usa placeholder se tiver option vazio)
        # Se quiseres permitir allowClear, mantém o option vazio mas a validação do form vai bloquear.
        self.fields["pessoa_atribuicao"].empty_label = "Seleciona..."
        self.fields["local_atribuicao"].empty_label = "Seleciona..."

    # ✅ validação explícita (mais robusta que só required)
    def clean_pessoa_atribuicao(self):
        pessoa = self.cleaned_data.get("pessoa_atribuicao")
        if not pessoa:
            raise ValidationError("Tens de selecionar a pessoa.")
        return pessoa

    def clean_data_atribuicao(self):
        data = self.cleaned_data.get("data_atribuicao")
        if not data:
            raise ValidationError("Tens de indicar a data da atribuição.")
        return data


from django import forms
from django.db.models.functions import Lower


class LocaisAtribuicaoForm(forms.ModelForm):
    class Meta:
        model = LocaisAtribuicao
        fields = ["local"]
        widgets = {
            "local": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ex: Armazém, Sala TIC, Posto Rádio"
            })
        }

    def clean_local(self):
        local = self.cleaned_data.get("local", "").strip()

        if not local:
            raise forms.ValidationError("O local é obrigatório.")

        qs = LocaisAtribuicao.objects.annotate(
            local_lower=Lower("local")
        ).filter(local_lower=local.lower())

        # em edição, ignora o próprio registo
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise forms.ValidationError(
                "Este local já existe."
            )

        return local


import re
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from modulos.pessoas.vinculadas.models import PessoaVinculada

_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


class GuiaEntregaForm(forms.ModelForm):
    numero_guia = forms.CharField(
        required=True,
        label="N.º Guia",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: 01/2026"})
    )

    class Meta:
        model = GuiaEntrega
        fields = ["pessoa", "arquivado"]
        widgets = {
            "pessoa": forms.Select(attrs={"class": "form-control select2"}),
            "arquivado": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ filtro pedido
        self.fields["pessoa"].queryset = PessoaVinculada.objects.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

        # ✅ bloquear alteração da pessoa (UI)
        self.fields["pessoa"].disabled = True

        # pré-preencher numero_guia a partir de ano/numero_seq
        if self.instance and getattr(self.instance, "ano", None) and getattr(self.instance, "numero_seq", None) is not None:
            self.fields["numero_guia"].initial = f"{int(self.instance.numero_seq):02d}/{int(self.instance.ano)}"

    def clean_pessoa(self):
        """
        ✅ Segurança server-side: mesmo que manipulem o HTML,
        a pessoa NÃO muda.
        """
        return self.instance.pessoa

    def clean_numero_guia(self):
        val = (self.cleaned_data.get("numero_guia") or "").strip()
        m = _NUM_RE.match(val)
        if not m:
            raise ValidationError("Número inválido. Exemplo: 01/2026")
        numero_seq = int(m.group(1))
        ano = int(m.group(2))
        if numero_seq <= 0:
            raise ValidationError("O número tem de ser >= 1.")
        return f"{numero_seq}/{ano}"

    def parsed_numero(self):
        val = self.cleaned_data["numero_guia"]
        m = _NUM_RE.match(val)
        return int(m.group(1)), int(m.group(2))


# =========================================================
# Parque Informático — Manutenção
# =========================================================

from django.utils import timezone
import copy
from .models import IntervencaoMaterialInformatico, PlanoManutencaoMaterialInformatico

def _pessoas_ativas_parque():
    return (
        PessoaVinculada.objects.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )


GRUPO_TECNICOS_PARQUE = "CCS Secção de Comunicações e Sistemas de Informação"


def _pessoa_curta(p):
    """'SCh Tm FILIPE FONSECA / CCS'"""
    subunidade = getattr(getattr(getattr(p.user, "pessoa_vinculada_colocacao", None), "subunidade", None), "abreviatura_interna", "")
    return p.posto_forma_arma_primeiro_e_ultimo_nome + (f" / {subunidade}" if subunidade else "")


class _MaterialEscolha(forms.ModelMultipleChoiceField):
    def label_from_instance(self, m):
        marca_modelo = " / ".join(x for x in [m.marca, m.modelo] if x and x != "None")
        partes = [m.tipo or "", marca_modelo, f"S/N: {m.sn}" if m.sn and m.sn != "None" else ""]
        return " — ".join(p for p in partes if p)


def tecnicos_scsi_em_funcoes(data=None):
    """Técnicos da SCSI (Gestão Técnicos) em funções na data: pessoal ativo, com subunidade."""
    from .models import TecnicoSCSI
    return _pessoas_ativas_parque().filter(TecnicoSCSI.filtro_em_funcoes(data, "periodos_tecnico_scsi__")).distinct()


def _campo_tecnico(campo, atual_id=None):
    """Técnicos: os da lista de técnicos da SCSI em funções (Tickets > Gestão Técnicos)."""
    ids = list(tecnicos_scsi_em_funcoes().values_list("pk", flat=True))
    if atual_id:  # manter o técnico já escolhido, mesmo que tenha terminado funções
        ids.append(atual_id)
    campo.queryset = PessoaVinculada.objects.filter(pk__in=ids).select_related(
        "user", "user__pessoa_vinculada_identificacao", "user__pessoa_vinculada_colocacao__subunidade",
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    campo.label_from_instance = _pessoa_curta
    campo.empty_label = "Escolher…"
    campo.widget.attrs.update({"class": "form-control select2", "data-placeholder": "Escolher…"})


def _campo_materiais():
    return _MaterialEscolha(
        queryset=MaterialInformatico.objects.order_by("tipo", "marca", "modelo", "sn"),
        label="Material",
        widget=forms.SelectMultiple(attrs={"class": "form-control select2", "data-placeholder": "Escolher material…"}),
        error_messages={"required": "Escolha pelo menos um material."},
    )


_DATA = {"type": "date", "class": "form-control"}


class _AtualizarMaterialMixin(forms.Form):
    """Campos opcionais para atualizar o estado/situação do material depois da intervenção."""
    MANTER = [("", "Manter")]
    novo_estado = forms.ChoiceField(label="Estado do material", required=False, choices=MANTER + list(MaterialInformatico.ESTADO_PI),
                                    widget=forms.Select(attrs={"class": "form-select"}))
    nova_situacao = forms.ChoiceField(label="Situação do material", required=False, choices=MANTER + list(MaterialInformatico.SITUACAO_ATUAL_PI),
                                      widget=forms.Select(attrs={"class": "form-select"}))

    def atualizar_material(self, materiais):
        alteracoes = {campo: self.cleaned_data[chave] for campo, chave in (("estado", "novo_estado"), ("situacao_atual", "nova_situacao")) if self.cleaned_data.get(chave)}
        if not alteracoes:
            return
        for material in materiais:  # save() para ficar no auditlog
            for campo, valor in alteracoes.items():
                setattr(material, campo, valor)
            material.save(update_fields=list(alteracoes))


class PlanoManutencaoForm(forms.ModelForm):
    """Criar (para um ou vários materiais: um plano por material) ou editar um plano de manutenção."""

    class Meta:
        model = PlanoManutencaoMaterialInformatico
        fields = ["designacao", "tipo", "periodicidade_meses", "data_primeira", "tecnico", "observacoes", "ativo"]
        widgets = {
            "designacao": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: Limpeza interna, substituição da pasta térmica…"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "periodicidade_meses": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 120, "placeholder": "Ex.: 12"}),
            "data_primeira": forms.DateInput(format="%Y-%m-%d", attrs=_DATA),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _campo_tecnico(self.fields["tecnico"], self.instance.tecnico_id)
        self.fields["periodicidade_meses"].widget.attrs["max"] = 120
        if not self.instance.pk:
            self.fields["materiais"] = _campo_materiais()
            self.order_fields(["materiais"])
            del self.fields["ativo"]

    def clean_periodicidade_meses(self):
        p = self.cleaned_data.get("periodicidade_meses")
        if p is not None and not 1 <= p <= 120:
            raise ValidationError("Indique entre 1 e 120 meses (ou deixe vazio para uma manutenção única).")
        return p


class ExecucaoPlanoForm(_AtualizarMaterialMixin):
    """Registar a execução de um ou vários planos (cria uma intervenção por plano)."""
    data = forms.DateField(label="Data em que foi feita", widget=forms.DateInput(format="%Y-%m-%d", attrs=_DATA))
    descricao = forms.CharField(label="Trabalho realizado", required=False,
                                widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Opcional: o que foi feito, peças, observações…"}))
    tecnico = forms.ModelChoiceField(label="Técnico", required=False, queryset=PessoaVinculada.objects.none())
    entidade_externa = forms.CharField(label="Entidade externa", required=False, max_length=255,
                                       widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Empresa / fornecedor (se aplicável)"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _campo_tecnico(self.fields["tecnico"])
        self.order_fields(["data", "tecnico", "entidade_externa", "descricao", "novo_estado", "nova_situacao"])

    def clean_data(self):
        data = self.cleaned_data["data"]
        if data > timezone.localdate():
            raise ValidationError("A data não pode ser futura: registe a execução depois de feita.")
        return data


class IntervencaoForm(forms.ModelForm):
    """Intervenção inopinada (criar para um ou vários materiais) ou editar qualquer intervenção."""

    class Meta:
        model = IntervencaoMaterialInformatico
        fields = ["tipo", "titulo", "data", "descricao", "tecnico", "entidade_externa"]
        widgets = {
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "titulo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: Não liga, substituição da fonte, ecrã partido…"}),
            "data": forms.DateInput(format="%Y-%m-%d", attrs=_DATA),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Problema, diagnóstico, o que foi feito…"}),
            "entidade_externa": forms.TextInput(attrs={"class": "form-control", "placeholder": "Empresa / fornecedor (se aplicável)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _campo_tecnico(self.fields["tecnico"], self.instance.tecnico_id)
        if not self.instance.pk:
            self.fields["materiais"] = _campo_materiais()
            self.fields["tipo"].initial = "CORRETIVA"
            self.fields["data"].initial = timezone.localdate()
            for nome, campo in _AtualizarMaterialMixin.base_fields.items():
                self.fields[nome] = copy.deepcopy(campo)
            self.order_fields(["materiais"])
        elif self.instance.plano_id:  # execução de um plano: o tipo e o assunto vêm do plano
            self.fields["tipo"].disabled = True
            self.fields["titulo"].disabled = True

    def clean_data(self):
        data = self.cleaned_data["data"]
        if data > timezone.localdate():
            raise ValidationError("A data não pode ser futura.")
        return data

    atualizar_material = _AtualizarMaterialMixin.atualizar_material


# =========================================================
# Gestão de Eventos e Tarefas
# =========================================================

class PGMUnAtribuicaoPessoasForm(forms.ModelForm):
    pessoas = forms.ModelMultipleChoiceField(
        queryset=PessoaVinculada.objects.none(),
        required=False,
        label='Utilizadores',
        widget=forms.SelectMultiple(attrs={
            'class': 'form-select select2',
            'multiple': 'multiple'
        })
    )

    class Meta:
        model = PGMUnAtribuicoesPessoas
        fields = ['pessoas']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['pessoas'].queryset = (
            PessoaVinculada.objects
            .filter(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                conta_administrativa=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__subunidade",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            )
            .distinct()
            .order_by(
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
            )
        )

        def label_pessoa(obj):
            valor = getattr(obj, 'identificacao_ordem_servico', None)

            if callable(valor):
                return valor()

            if valor:
                return valor

            return str(obj)

        self.fields['pessoas'].label_from_instance = label_pessoa


class PlanoGeralManutencaoUnidadeForm(forms.ModelForm):
    gravidade = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('gravidade').choices,
        label='Gravidade'
    )

    urgencia = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('urgencia').choices,
        label='Urgência'
    )

    tendencia = forms.ChoiceField(
        choices=MatrizGUT._meta.get_field('tendencia').choices,
        label='Tendência'
    )

    remover_imagem = forms.BooleanField(
        required=False,
        label='Remover imagem atual',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-remover-imagem'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidade
        fields = [
            'equipamento',
            'designacao',
            'imagem',
            'periodicidade',
            'nivel_comprometimento',
            'atribuicao',
            'inativo',
            'data_inativo',
        ]

        widgets = {
            'equipamento': forms.Select(attrs={
                'class': 'form-select'
            }),
            'designacao': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'imagem': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'periodicidade': forms.Select(attrs={
                'class': 'form-select'
            }),
            'nivel_comprometimento': forms.Select(attrs={
                'class': 'form-select'
            }),
            'atribuicao': forms.Select(attrs={
                'class': 'form-select'
            }),
            'inativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input pgmun-check-inativo'
            }),
            'data_inativo': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control',
                'type': 'date',
                'data-gesrud-calendario-ancorado': '',
                'autocomplete': 'off',
            }),
        }

        labels = {
            'inativo': 'Inativo',
            'data_inativo': 'Data de inativação',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name in ['gravidade', 'urgencia', 'tendencia']:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-select'
            })

        if self.instance and self.instance.criticidade:
            self.fields['gravidade'].initial = self.instance.criticidade.gravidade
            self.fields['urgencia'].initial = self.instance.criticidade.urgencia
            self.fields['tendencia'].initial = self.instance.criticidade.tendencia

    def clean(self):
        cleaned_data = super().clean()

        inativo = cleaned_data.get('inativo')
        data_inativo = cleaned_data.get('data_inativo')
        remover_imagem = cleaned_data.get('remover_imagem')

        nova_imagem_upload = self.files.get('imagem')

        if inativo and not data_inativo:
            self.add_error(
                'data_inativo',
                'Se marcar o plano como inativo, tem de indicar a data de inativação.'
            )

        if not inativo:
            cleaned_data['data_inativo'] = None

        if remover_imagem and nova_imagem_upload:
            self.add_error(
                'remover_imagem',
                'Não pode remover a imagem atual e escolher uma nova imagem ao mesmo tempo.'
            )

        return cleaned_data

    def save(self, commit=True):
        plano = super().save(commit=False)

        gravidade = int(self.cleaned_data['gravidade'])
        urgencia = int(self.cleaned_data['urgencia'])
        tendencia = int(self.cleaned_data['tendencia'])

        matriz_gut = MatrizGUT.objects.filter(
            gravidade=gravidade,
            urgencia=urgencia,
            tendencia=tendencia,
        ).first()

        if not matriz_gut:
            matriz_gut = MatrizGUT(
                gravidade=gravidade,
                urgencia=urgencia,
                tendencia=tendencia,
            )
            matriz_gut.save()

        plano.criticidade = matriz_gut

        if not plano.inativo:
            plano.data_inativo = None

        if self.cleaned_data.get('remover_imagem'):
            if plano.pk:
                plano_antigo = PlanoGeralManutencaoUnidade.objects.filter(
                    pk=plano.pk
                ).first()

                if plano_antigo and plano_antigo.imagem:
                    plano_antigo.imagem.delete(save=False)

            plano.imagem = None

        if commit:
            plano.save()

        return plano


class PGMUnComponenteNomeForm(forms.ModelForm):
    class Meta:
        fields = ['nome']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            })
        }


class PGMUnEquipamentoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnEquipamentos


class PGMUnPeriodicidadeForm(forms.ModelForm):
    class Meta:
        model = PGMUnPeriodicidades
        fields = ['nome', 'repeticoes_por_ano']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'repeticoes_por_ano': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '1'
            }),
        }

        labels = {
            'nome': 'Nome',
            'repeticoes_por_ano': 'Total de repetições anuais',
        }


class PGMUnAtribuicaoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnAtribuicoes


class PGMUnEstadoForm(PGMUnComponenteNomeForm):
    class Meta(PGMUnComponenteNomeForm.Meta):
        model = PGMUnEstados


class PGMUnNivelComprometimentoForm(forms.ModelForm):
    class Meta:
        model = PGMUnNiveisComprometimento
        fields = ['nome', 'observacoes']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }


class PlanoGeralManutencaoUnidadePlaneamentoForm(forms.ModelForm):
    aplicar_efetivo_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    aplicar_recursos_observacoes_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    aplicar_cancelamento_identicos = forms.BooleanField(
        required=False,
        label='Aplicar aos outros planos idênticos deste ano.',
        widget=forms.CheckboxInput(attrs={
            'class': 'pgmun-check-aplicar-identicos'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidadePlaneamento
        fields = [
            'ano',
            'plano',
            'ordem_repeticao',
            'efetivo_oficiais',
            'efetivo_sargentos',
            'efetivo_pracas',
            'efetivo_civis',
            'cursos_especificos',
            'material_necessario',
            'data_inicio',
            'data_fim',
            'execucao_entidade_externa',
            'nome_entidade_externa',
            'cancelado',
            'motivo_cancelamento',
            'observacoes',
        ]

        widgets = {
            'ano': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '2026'
            }),
            'plano': forms.Select(attrs={
                'class': 'form-control pgmun-form-control select2'
            }),
            'ordem_repeticao': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '1'
            }),
            'efetivo_oficiais': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_sargentos': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_pracas': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_civis': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'cursos_especificos': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'material_necessario': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'data_inicio': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date'
            }),
            'execucao_entidade_externa': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-entidade-externa'
            }),
            'nome_entidade_externa': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'cancelado': forms.CheckboxInput(attrs={
                'class': 'i-checks pgmun-check-cancelado'
            }),
            'motivo_cancelamento': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'ordem_repeticao': 'Repetição',
            'execucao_entidade_externa': 'Execução por entidade externa',
            'nome_entidade_externa': 'Nome da entidade externa',
            'cancelado': 'Cancelado',
            'motivo_cancelamento': 'Motivo do cancelamento',
        }

    def __init__(self, *args, **kwargs):
        ano = kwargs.pop('ano', None)
        user = kwargs.pop('user', None)

        super().__init__(*args, **kwargs)

        self.user = user

        planos = (
            PlanoGeralManutencaoUnidade.objects
            .filter(inativo=False)
            .select_related(
                'equipamento',
                'periodicidade',
                'atribuicao',
            )
            .order_by(
                'designacao',
                'atribuicao__nome',
                'periodicidade__nome'
            )
        )

        if user and not self._user_is_admin_pgmun(user):
            planos = (
                planos
                .filter(
                    atribuicao__pgmun_pessoas_atribuicao__pessoas__user=user
                )
                .distinct()
            )

        self.fields['plano'].queryset = planos

        self.fields['plano'].label_from_instance = lambda obj: (
            '{} | {} | {} | {}'.format(
                obj.designacao,
                obj.atribuicao.nome if obj.atribuicao else '',
                obj.periodicidade.nome if obj.periodicidade else '',
                obj.equipamento.nome if obj.equipamento else '',
            )
        )

        if ano and not self.instance.pk:
            self.fields['ano'].initial = ano

    def _user_is_admin_pgmun(self, user):
        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.groups.filter(
            name__in=[
                'UNIDADE - Plano Geral Manutenção - Administração',
                'ADMIN Administradores',
            ]
        ).exists()

    def clean(self):
        cleaned_data = super().clean()

        ano = cleaned_data.get('ano')
        plano = cleaned_data.get('plano')
        ordem_repeticao = cleaned_data.get('ordem_repeticao')
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        execucao_entidade_externa = cleaned_data.get('execucao_entidade_externa')
        cancelado = cleaned_data.get('cancelado')

        if ano and ano < 2026:
            self.add_error('ano', 'O ano não pode ser inferior a 2026.')

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error('data_fim', 'A data de fim não pode ser anterior à data de início.')

        if plano and plano.inativo:
            self.add_error('plano', 'Não pode selecionar um plano inativo.')

        if plano and self.user and not self._user_is_admin_pgmun(self.user):
            pode_usar_plano = (
                PlanoGeralManutencaoUnidade.objects
                .filter(
                    pk=plano.pk,
                    atribuicao__pgmun_pessoas_atribuicao__pessoas__user=self.user
                )
                .exists()
            )

            if not pode_usar_plano:
                self.add_error(
                    'plano',
                    'Não tem permissão para usar este plano no planeamento.'
                )

        if not execucao_entidade_externa:
            cleaned_data['nome_entidade_externa'] = None

        if not cancelado:
            cleaned_data['motivo_cancelamento'] = None

        qs = PlanoGeralManutencaoUnidadePlaneamento.objects.all()

        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if ano and plano and ordem_repeticao:
            if qs.filter(
                    ano=ano,
                    plano=plano,
                    ordem_repeticao=ordem_repeticao
            ).exists():
                self.add_error(
                    'ordem_repeticao',
                    'Já existe esta repetição para este plano neste ano.'
                )

        return cleaned_data


class PlanoGeralManutencaoUnidadeExecucaoForm(forms.ModelForm):
    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucao
        fields = [
            'efetivo_oficiais',
            'efetivo_sargentos',
            'efetivo_pracas',
            'efetivo_civis',
            'cursos_especificos',
            'material_necessario',
            'data_inicio',
            'data_fim',
            'iniciado',
            'percentagem_concluida',
            'executado',
            'observacoes',
        ]

        widgets = {
            'efetivo_oficiais': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_sargentos': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_pracas': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'efetivo_civis': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control',
                'min': '0'
            }),
            'cursos_especificos': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'material_necessario': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
            'data_inicio': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date',
                'data-gesrud-calendario-ancorado': ''
            }),
            'data_fim': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date',
                'data-gesrud-calendario-ancorado': ''
            }),
            'iniciado': forms.CheckboxInput(attrs={
                'class': 'form-check-input pgmun-check-iniciado'
            }),
            'percentagem_concluida': forms.NumberInput(attrs={
                'class': 'form-control pgmun-form-control pgmun-percentagem-input',
                'min': '0',
                'max': '100',
                'step': '10'
            }),
            'executado': forms.CheckboxInput(attrs={
                'class': 'form-check-input pgmun-check-executado'
            }),
            'observacoes': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'percentagem_concluida': 'Percentagem Concluída',
        }

    def clean(self):
        cleaned_data = super().clean()

        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        iniciado = cleaned_data.get('iniciado')
        executado = cleaned_data.get('executado')
        percentagem_concluida = cleaned_data.get('percentagem_concluida')

        if iniciado and not data_inicio:
            self.add_error(
                'data_inicio',
                'Para iniciar a execução tem de indicar a data de início.'
            )

        if data_inicio and data_fim and data_fim < data_inicio:
            self.add_error(
                'data_fim',
                'A data de fim não pode ser anterior à data de início.'
            )

        if executado and not data_fim:
            self.add_error(
                'data_fim',
                'Para marcar a execução como executada tem de indicar a data de fim.'
            )

        if percentagem_concluida is not None:
            if percentagem_concluida < 0 or percentagem_concluida > 100:
                self.add_error(
                    'percentagem_concluida',
                    'A percentagem concluída tem de estar entre 0 e 100.'
                )

        if executado:
            cleaned_data['iniciado'] = True

            if percentagem_concluida is None:
                cleaned_data['percentagem_concluida'] = 100

        return cleaned_data


class PlanoGeralManutencaoUnidadeExecucaoAtualizacaoForm(forms.ModelForm):
    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucaoAtualizacao
        fields = [
            'data',
            'atualizacao',
        ]

        widgets = {
            'data': forms.DateInput(format='%Y-%m-%d', attrs={
                'class': 'form-control pgmun-form-control',
                'type': 'date',
                'data-gesrud-calendario-ancorado': ''
            }),
            'atualizacao': forms.TextInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }


class PlanoGeralManutencaoUnidadeExecucaoRelatorioForm(forms.ModelForm):
    remover_relatorio = forms.BooleanField(
        required=False,
        label='Remover relatório atual',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input pgmun-check-remover-relatorio'
        })
    )

    class Meta:
        model = PlanoGeralManutencaoUnidadeExecucao
        fields = [
            'relatorio',
        ]

        widgets = {
            'relatorio': forms.FileInput(attrs={
                'class': 'form-control pgmun-form-control'
            }),
        }

        labels = {
            'relatorio': 'Relatório',
        }

    def clean(self):
        cleaned_data = super().clean()

        remover_relatorio = cleaned_data.get('remover_relatorio')
        novo_relatorio = self.files.get('relatorio')

        if remover_relatorio and novo_relatorio:
            self.add_error(
                'remover_relatorio',
                'Não pode remover o relatório atual e escolher um novo relatório ao mesmo tempo.'
            )

        return cleaned_data

    def save(self, commit=True):
        execucao = super().save(commit=False)

        if self.cleaned_data.get('remover_relatorio'):
            if execucao.pk:
                execucao_antiga = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
                    pk=execucao.pk
                ).first()

                if execucao_antiga and execucao_antiga.relatorio:
                    execucao_antiga.relatorio.delete(save=False)

            execucao.relatorio = None

        if commit:
            execucao.save()

        return execucao


from django import forms
from django.core.exceptions import ValidationError

from modulos.unidade.models import PASSARExpediente
from modulos.administracao.models import EscalasServico, SeccaoGrupo


class PASSARExpedienteForm(forms.ModelForm):
    acoes = forms.ModelMultipleChoiceField(
        queryset=EscalasServico.objects.none(),
        required=True,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input flex-shrink-0'}),
        label='Ação / Escala de Serviço'
    )

    class Meta:
        model = PASSARExpediente
        fields = [
            'seccao_grupo',
            'assunto',
            'acoes',
            'descricao',
            'data_hora_inicio',
            'data_hora_fim',
        ]

        widgets = {
            'seccao_grupo': forms.Select(attrs={
                'class': 'form-select passar-input'
            }),
            'assunto': forms.TextInput(attrs={
                'class': 'form-control passar-input',
                'placeholder': 'Assunto da PASSAR'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control passar-input',
                'rows': 3,
                'placeholder': 'Descrição / informação complementar'
            }),
            'data_hora_inicio': forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={
                'class': 'form-control passar-input js-passar-datetime',
                'placeholder': 'dd/mm/aaaa hh:mm',
                'autocomplete': 'off'
            }),
            'data_hora_fim': forms.DateTimeInput(format='%d/%m/%Y %H:%M', attrs={
                'class': 'form-control passar-input js-passar-datetime',
                'placeholder': 'dd/mm/aaaa hh:mm',
                'autocomplete': 'off'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['seccao_grupo'].queryset = SeccaoGrupo.objects.all().order_by('ordem', 'nome')

        self.fields['acoes'].queryset = (
            EscalasServico.objects
            .filter(
                ativa=True,
                espelho_os=True,
                tipo_servico__nome='Serviço Interno'
            )
            .order_by('ordem', 'nome')
        )

        self.fields['data_hora_inicio'].input_formats = [
            '%d/%m/%Y %H:%M',
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
        ]

        self.fields['data_hora_fim'].input_formats = [
            '%d/%m/%Y %H:%M',
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
        ]

    def clean(self):
        cleaned_data = super().clean()
        data_hora_inicio = cleaned_data.get('data_hora_inicio')
        data_hora_fim = cleaned_data.get('data_hora_fim')

        if data_hora_inicio and data_hora_fim and data_hora_fim < data_hora_inicio:
            raise ValidationError('A data/hora de fim não pode ser anterior à data/hora de início.')

        return cleaned_data


# Gestão de Viaturas


def viaturas_pessoas_ativas(incluir=()):
    """Pessoas vinculadas ativas e com subunidade (mais as já escolhidas, para não as perder ao editar)."""
    filtro = Q(
        conta_administrativa=False,
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
    )
    incluir = [pk for pk in incluir if pk]
    if incluir:
        filtro |= Q(pk__in=incluir)
    return (
        PessoaVinculada.objects.filter(filtro)
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        )
        .distinct()
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    )


def _label_pessoa_viaturas(pessoa):
    return pessoa.identificacao_ordem_servico()


class ViaturaImagemInput(forms.ClearableFileInput):
    """Campo de imagem com pré-visualização da imagem atual e opção de a remover."""
    template_name = 'unidade/gestao_viaturas/modals/_campo_imagem.html'


class ViaturaCategoriaForm(forms.ModelForm):
    class Meta:
        model = ViaturaCategoria
        fields = ['nome', 'ordem']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Tácticas'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }


class ViaturaSubcategoriaForm(forms.ModelForm):
    class Meta:
        model = ViaturaSubcategoria
        fields = ['categoria', 'nome', 'ordem']
        widgets = {
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Tácticas Médias'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

    def validate_unique(self):
        # a restrição única (categoria, nome) aparece como erro do campo «Subcategoria»
        try:
            self.instance.validate_unique(exclude=self._get_validation_exclusions())
            self.instance.validate_constraints(exclude=self._get_validation_exclusions())
        except ValidationError:
            self.add_error('nome', 'Já existe esta subcategoria nesta categoria.')


class ViaturaParqueAutoForm(forms.ModelForm):
    class Meta:
        model = ViaturaParqueAuto
        fields = ['nome', 'abreviatura', 'chefe', 'pessoal', 'planta']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Parque Auto da CCS'}),
            'abreviatura': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: PA CCS'}),
            'chefe': forms.Select(attrs={'class': 'form-select js-pesquisa'}),
            'pessoal': forms.SelectMultiple(attrs={'class': 'form-select js-pesquisa'}),
            'planta': ViaturaImagemInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        atuais = []
        if self.instance.pk:
            atuais = [self.instance.chefe_id, *self.instance.pessoal.values_list('pk', flat=True)]
        pessoas = viaturas_pessoas_ativas(atuais)
        for nome in ('chefe', 'pessoal'):
            self.fields[nome].queryset = pessoas
            self.fields[nome].label_from_instance = _label_pessoa_viaturas
        self.fields['chefe'].empty_label = ''
        self.fields['pessoal'].help_text = 'Pessoas ativas e com subunidade que trabalham neste parque.'

    def clean(self):
        dados = super().clean()
        chefe, pessoal = dados.get('chefe'), dados.get('pessoal')
        if chefe and pessoal is not None:
            # o chefe já está no parque: não o repetir no pessoal
            dados['pessoal'] = pessoal.exclude(pk=chefe.pk)
        return dados


class ViaturaSubcategoriaChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.nome


class ViaturaForm(forms.ModelForm):
    subcategoria = ViaturaSubcategoriaChoiceField(
        queryset=ViaturaSubcategoria.objects.select_related('categoria'),
        label='Categoria / Subcategoria',
        widget=forms.Select(attrs={'class': 'form-select js-pesquisa'}),
    )

    class Meta:
        model = Viatura
        fields = ['subcategoria', 'atribuicao', 'nna', 'matricula', 'nomenclatura', 'marca', 'modelo',
                  'combustivel', 'lugares', 'parque', 'foto', 'observacoes']
        widgets = {
            'atribuicao': forms.Select(attrs={'class': 'form-select'}),
            'nna': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: 2320MD0223834'}),
            'matricula': forms.TextInput(attrs={'class': 'form-control text-uppercase', 'autocomplete': 'off', 'placeholder': 'Ex.: MX-17-48'}),
            'nomenclatura': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'marca': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Toyota'}),
            'modelo': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Land Cruiser HZJ78L'}),
            'combustivel': forms.Select(attrs={'class': 'form-select'}),
            'lugares': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 99}),
            'parque': forms.Select(attrs={'class': 'form-select'}),
            'foto': ViaturaImagemInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # subcategorias agrupadas pela categoria (optgroup)
        grupos = {}
        for sub in self.fields['subcategoria'].queryset:
            grupos.setdefault(sub.categoria.nome, []).append((sub.pk, sub.nome))
        self.fields['subcategoria'].choices = [('', '')] + list(grupos.items())
        self.fields['atribuicao'].choices = [('', '—')] + list(Viatura.ATRIBUICOES)
        self.fields['combustivel'].choices = [('', '—')] + list(Viatura.COMBUSTIVEIS)
        self.fields['parque'].empty_label = 'Sem parque atribuído'

    def clean_matricula(self):
        matricula = (self.cleaned_data.get('matricula') or '').strip().upper()
        if Viatura.objects.filter(matricula__iexact=matricula).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Já existe uma viatura com esta matrícula.')
        return matricula


# Gastos Mensais (contagens)


import calendar as _calendar_gastos
from datetime import date
import re as _re_gastos
from decimal import Decimal as _DecimalGastos

from django.core.exceptions import ValidationError

from modulos.unidade.models import GastosContador, GastosContagem, GastosGasDeposito, GastosGasMovimento, GastosLimitesImpressao, GastosMensaisImpressao

_GASTOS_HORA = _re_gastos.compile(r'^([01]\d|2[0-3]):[0-5]\d$')


class _GastosVerificarMixin(forms.Form):
    """Caixa «Marcar como verificado» nos formulários de edição da Secção Logística."""
    verificar = forms.BooleanField(required=False, label='Marcar como verificado (SecLog)',
                                   widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))


class GastosImpressaoForm(forms.ModelForm):
    mes = forms.CharField(label='Mês', widget=forms.TextInput(attrs={'type': 'month', 'class': 'form-control'}))

    class Meta:
        model = GastosMensaisImpressao
        fields = ['pb', 'cores']
        widgets = {
            'pb': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': 'N.º de impressões a preto/branco'}),
            'cores': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': 'N.º de impressões a cores'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pb'].required = True
        self.fields['cores'].required = True
        if self.instance.pk and self.instance.data and not self.is_bound:
            self.initial['mes'] = self.instance.data.strftime('%Y-%m')
        self.order_fields(['mes', 'pb', 'cores'])

    def clean_mes(self):
        valor = (self.cleaned_data.get('mes') or '').strip()
        if not _re_gastos.match(r'^\d{4}-(0[1-9]|1[0-2])$', valor):
            raise ValidationError('Indique o mês (ano e mês).')
        ano, mes = map(int, valor.split('-'))
        data = date(ano, mes, _calendar_gastos.monthrange(ano, mes)[1])  # guardado no último dia do mês
        if GastosMensaisImpressao.objects.filter(data__year=ano, data__month=mes).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Já existe um registo de impressões para este mês.')
        return data

    def save(self, commit=True):
        self.instance.data = self.cleaned_data['mes']
        return super().save(commit)


class GastosImpressaoSecLogForm(_GastosVerificarMixin, GastosImpressaoForm):
    pass


class GastosHorasField(forms.CharField):
    """Horas das contagens diárias: várias caixas <input type="time"> com o mesmo nome (ver _campo_horas.html)."""

    def to_python(self, value):
        return value

    def clean(self, value):
        horas = sorted({h.strip()[:5] for h in (value or []) if h and h.strip()})
        if not horas:
            raise ValidationError('Indique pelo menos uma hora de contagem.')
        invalidas = [h for h in horas if not _GASTOS_HORA.match(h)]
        if invalidas:
            raise ValidationError('Hora inválida: {}.'.format(', '.join(invalidas)))
        return horas


class GastosHorasWidget(forms.Widget):
    template_name = 'unidade/passar/gastos_mensais/modals/_campo_horas.html'

    def value_from_datadict(self, data, files, name):
        return data.getlist(name)

    def format_value(self, value):
        return list(value or [])

    def get_context(self, name, value, attrs):
        contexto = super().get_context(name, value, attrs)
        contexto['widget']['horas'] = list(value or []) or ['08:00']
        return contexto


class GastosContadorForm(forms.ModelForm):
    horas = GastosHorasField(label='Contagens por dia (horas)', widget=GastosHorasWidget,
                             help_text='Uma caixa por cada contagem diária. Ex.: 08:00 e 20:00 para duas contagens por dia.')

    class Meta:
        model = GastosContador
        fields = ['nome', 'numero', 'localizacao', 'ordem', 'horas', 'limite_normal', 'limite_reduzido', 'limite_noite_normal', 'limite_noite_reduzido', 'observacoes']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Contador geral'}),
            'numero': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'localizacao': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Junto à Porta de Armas'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'limite_normal': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': 'm³'}),
            'limite_reduzido': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': 'm³'}),
            'limite_noite_normal': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': 'm³'}),
            'limite_noite_reduzido': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': 'm³'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
        }

    CAMPOS_LIMITE = ('limite_normal', 'limite_reduzido', 'limite_noite_normal', 'limite_noite_reduzido')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.CAMPOS_LIMITE:
            if self.instance.tipo != GastosContador.AGUA:  # os limites/alertas só se aplicam à água
                del self.fields[campo]
            else:
                self.fields[campo].label += ' (m³)'

    def clean(self):
        dados = super().clean()
        for campo in self.CAMPOS_LIMITE:
            if dados.get(campo) is not None and dados[campo] < 0:
                self.add_error(campo, 'O limite não pode ser negativo.')
        return dados


class GastosLimitesImpressaoForm(forms.ModelForm):
    class Meta:
        model = GastosLimitesImpressao
        fields = ['limite_pb', 'limite_cores']
        widgets = {
            'limite_pb': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': 'impressões/mês'}),
            'limite_cores': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': 'impressões/mês'}),
        }


class GastosGasDepositoForm(forms.ModelForm):
    class Meta:
        model = GastosGasDeposito
        fields = ['nome', 'localizacao', 'capacidade', 'ordem', 'observacoes']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off', 'placeholder': 'Ex.: Depósito da Messe'}),
            'localizacao': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'capacidade': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
        }


class GastosContagemSecLogForm(_GastosVerificarMixin, forms.ModelForm):
    class Meta:
        model = GastosContagem
        fields = ['leitura', 'observacoes']
        widgets = {
            'leitura': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
        }

    def clean_leitura(self):
        leitura = self.cleaned_data['leitura']
        if leitura is not None and leitura < 0:
            raise ValidationError('A leitura não pode ser negativa.')
        return leitura


class GastosGasMovimentoSecLogForm(_GastosVerificarMixin, forms.ModelForm):
    class Meta:
        model = GastosGasMovimento
        fields = ['tipo', 'documento', 'valor', 'existencia', 'observacoes']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'documento': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'existencia': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'observacoes': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'off'}),
        }

    def clean(self):
        dados = super().clean()
        for campo in ('valor', 'existencia'):
            if dados.get(campo) is not None and dados[campo] < _DecimalGastos('0'):
                self.add_error(campo, 'O valor não pode ser negativo.')
        return dados


# =========================================================
# Tickets Informática
# =========================================================
from .models import TicketInformatica


class _MaterialUnico(forms.ModelChoiceField):
    def label_from_instance(self, m):
        return _MaterialEscolha.label_from_instance(self, m)


class TicketInformaticaForm(forms.ModelForm):
    """Novo pedido de apoio informático (requerente). O equipamento escolhe-se entre o material distribuído à pessoa."""

    class Meta:
        model = TicketInformatica
        fields = ["categoria", "assunto", "descricao", "material", "local", "contacto", "prioridade"]
        widgets = {
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "assunto": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: O computador não liga, sem acesso à rede, impressora encravada…", "autofocus": True}),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Descreva o problema: o que acontece, desde quando, mensagens de erro, o que já tentou…"}),
            "local": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: Secretaria de Comando, gabinete 12"}),
            "contacto": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: 123 456 ou ext. 2345"}),
            "prioridade": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, pessoa=None, **kwargs):
        super().__init__(*args, **kwargs)
        materiais = MaterialInformatico.objects.filter(distribuicaomaterialinformatico__pessoa_atribuicao=pessoa).distinct().order_by("tipo", "marca") if pessoa else MaterialInformatico.objects.none()
        self.fields["material"] = _MaterialUnico(
            queryset=materiais, required=False, label="Equipamento afetado", empty_label="Nenhum / não sei",
            widget=forms.Select(attrs={"class": "form-select"}),
            help_text="Material informático que lhe está atribuído." if materiais.exists() else "Não tem material atribuído; indique o local.",
        )
        self.fields["contacto"].required = True
        self.fields["contacto"].error_messages["required"] = "Indique um contacto para a SCSI falar consigo."
        self.fields["prioridade"].choices = [c for c in TicketInformatica.PRIORIDADES if c[0] != "URGENTE"]
        self.fields["prioridade"].help_text = "A SCSI pode ajustar a prioridade."
        self.order_fields(self.Meta.fields)


# =========================================================
# Técnicos da SCSI
# =========================================================
from .models import TecnicoSCSI


class TecnicoSCSIForm(forms.ModelForm):
    """Período de funções de um técnico da SCSI. Ao acrescentar, só pessoal ativo e com subunidade."""

    class Meta:
        model = TecnicoSCSI
        fields = ["pessoa", "data_inicio", "data_fim", "observacoes"]
        widgets = {
            "data_inicio": forms.DateInput(format="%Y-%m-%d", attrs=_DATA),
            "data_fim": forms.DateInput(format="%Y-%m-%d", attrs=_DATA),
            "observacoes": forms.TextInput(attrs={"class": "form-control", "placeholder": "Opcional: área, especialidade, motivo do fim…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        campo = self.fields["pessoa"]
        if self.instance.pk:  # a pessoa não muda: termina-se o período e cria-se outro
            campo.disabled = True
            campo.queryset = PessoaVinculada.objects.filter(pk=self.instance.pessoa_id)
        else:
            campo.queryset = _pessoas_ativas_parque()
            campo.help_text = "Só pessoal na situação Ativo e com subunidade atribuída."
            self.fields["data_inicio"].initial = timezone.localdate()
        campo.label_from_instance = _pessoa_curta
        campo.empty_label = "Escolher…"
        campo.error_messages["invalid_choice"] = "Só pode escolher pessoal na situação Ativo e com subunidade atribuída."
        campo.widget.attrs.update({"class": "form-control select2", "data-placeholder": "Escolher…"})
        self.fields["data_fim"].help_text = "Deixe vazio enquanto estiver em funções."

    def clean(self):
        dados = super().clean()
        pessoa, inicio, fim = dados.get("pessoa"), dados.get("data_inicio"), dados.get("data_fim")
        if inicio and fim and fim < inicio:
            self.add_error("data_fim", "O fim de funções não pode ser anterior ao início.")
            return dados
        if pessoa and inicio:
            sobrepostos = TecnicoSCSI.objects.filter(pessoa=pessoa).exclude(pk=self.instance.pk).filter(
                Q(data_fim__isnull=True) | Q(data_fim__gte=inicio))
            if fim:
                sobrepostos = sobrepostos.filter(data_inicio__lte=fim)
            outro = sobrepostos.first()
            if outro:
                periodo = f"de {outro.data_inicio:%d/%m/%Y} a {outro.data_fim:%d/%m/%Y}" if outro.data_fim else f"desde {outro.data_inicio:%d/%m/%Y}, sem fim"
                raise ValidationError(f"Esta pessoa já é técnico nesse período ({periodo}). Altere esse registo em vez de criar outro.")
        return dados
