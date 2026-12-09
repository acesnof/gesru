from django.db import models
from auditlog.registry import auditlog
from modulos.administracao.models import PostosCategoriasCivis, Subunidades
from modulos.pessoas.vinculadas.models import PessoaVinculada
from smart_selects.db_fields import ChainedForeignKey, ChainedManyToManyField


# Quadro Orgânico Pessoal - Quantitativos

class QOPQuantitativos(models.Model):
    class Meta:
        ordering = ['qop_referencia']
        verbose_name = 'Quantitativo'
        verbose_name_plural = 'Quantitativos'

    qop_referencia = models.CharField(max_length=255, unique=True, null=True, blank=True, verbose_name='Referência')
    qop_nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    qop_data_aprovacao = models.DateField(null=True, blank=True, verbose_name='Data de Aprovação')
    quantitativo_oficiais = models.IntegerField(null=True, blank=True, verbose_name='Total Oficiais')
    quantitativo_sargentos = models.IntegerField(null=True, blank=True, verbose_name='Total Sargentos')
    quantitativo_pracas = models.IntegerField(null=True, blank=True, verbose_name='Total Praças')
    quantitativo_civis = models.IntegerField(null=True, blank=True, verbose_name='Total Civis')

    def __str__(self):
        return '{}'.format(self.quantitativo_pracas)


auditlog.register(QOPQuantitativos)


# Quadro Orgânico Pessoal

class QOP(models.Model):
    class Meta:
        ordering = ['referencia']
        verbose_name = 'Quadro Orgânico Pessoal'
        verbose_name_plural = 'Quadros Orgânicos Pessoal'

    referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Referência')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    data_aprovacao = models.DateField(null=True, blank=True, verbose_name='Data de Aprovação')
    ativo = models.BooleanField(default=True, verbose_name='Ativo?')

    def __str__(self):
        return '[{}] {}'.format(self.referencia, self.nome)


auditlog.register(QOP)


# Quadro Orgânico Pessoal - Notas


class QOPNotas(models.Model):
    class Meta:
        ordering = ['qop', 'nota_label']
        # ordering = ['nota_label']
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'

    qop = models.ForeignKey(QOP, null=True, blank=True, related_name="qop_notas", verbose_name='QOP',
                            on_delete=models.CASCADE)
    nota_label = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nota')
    descricao = models.CharField(max_length=1000, null=True, blank=True, verbose_name='Descrição')

    # def __str__(self):
    #     return '{} - {} {}'.format(self.qop, self.nota_label, self.descricao)

    def __str__(self):
        return '{} {}'.format(self.nota_label, self.descricao)

    def nota_ident(self):
        return '{} '.format(self.nota_label)

    def nota_ext(self):
        return '{} {}'.format(self.nota_label, self.descricao)


auditlog.register(QOPNotas)


# Referências/Orgãos

class QOPReferenciaOrgao(models.Model):
    class Meta:
        ordering = ['qop', 'referencia']
        # ordering = ['referencia']
        verbose_name = 'Refª - Subunidade/Orgão'
        verbose_name_plural = 'Refª - Subunidades/Orgãos'

    qop = models.ForeignKey(QOP, null=True, blank=True, related_name="qop_referencia_orgao", verbose_name='QOP', on_delete=models.CASCADE)
    referencia_superior = ChainedForeignKey("self",
                                            chained_field="qop",
                                            chained_model_field="qop",
                                            null=True,
                                            blank=True,
                                            show_all=False,
                                            auto_choose=True,
                                            sort=True,
                                            verbose_name='Subunidade/Orgão Superior',
                                            related_name="qop_referencia_orgao_referencia_superior",
                                            on_delete=models.SET_NULL)
    referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Referência')
    subunidade_orgao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Subunidade /Orgão')
    notas = ChainedManyToManyField(QOPNotas,
                                   chained_field="qop",
                                   chained_model_field="qop",
                                   blank=True,
                                   verbose_name='Notas',
                                   related_name="notas1")

    def __str__(self):
        if self.referencia_superior:
            return '[{}] {} {}'.format(self.referencia, self.subunidade_orgao, self.referencia_superior)
        else:
            return '[{}] {}'.format(self.referencia, self.subunidade_orgao)

    @property
    def nota(self):
        return "\n".join([nota.nota_ident() for nota in self.notas.all()])

    @property
    def nota_ext(self):
        return "\n".join([nota.nota_ext() for nota in self.notas.all()])


auditlog.register(QOPReferenciaOrgao)


# Cargo/Posto/Pessoal


class QOPCargoPostoPessoal(models.Model):
    TIPO_FUNCAO_ORGANICA = (
        ("Primária", "Primária"),
        ("Em Acumulação", "Em Acumulação"),
    )
    COMPETENCIAS = (
        ("CM", "CM"),
        ("DC", "DC"),
        ("EM", "EM"),
        ("EX", "EX"),
    )

    class Meta:
        # ordering = ['numero_ordem']
        ordering = ['qop', 'numero_ordem']
        verbose_name = 'Cargo/Posto/Pessoa'
        verbose_name_plural = 'Cargos/Postos/Pessoal'

    qop = models.ForeignKey(QOP, null=True, blank=True, related_name="qop_cargo_posto_pessoal", verbose_name="QOP",
                            on_delete=models.CASCADE)
    referencia = ChainedForeignKey(QOPReferenciaOrgao,
                                   chained_field="qop",
                                   chained_model_field="qop",
                                   null=True,
                                   blank=True,
                                   show_all=False,
                                   auto_choose=True,
                                   sort=True,
                                   verbose_name='Subunidade/Orgão',
                                   related_name="qop_cargo_posto_pessoal_referencia",
                                   on_delete=models.CASCADE)
    numero_ordem = models.IntegerField(null=True, blank=True, verbose_name='Nº de Ordem')
    cargo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Cargo')
    posto = models.ManyToManyField(PostosCategoriasCivis, blank=True, verbose_name='Posto')
    qe_af_esp_cat_car = models.CharField(max_length=255, null=True, blank=True, verbose_name='(QE /AF /Esp /Cat /Car)')
    oficiais = models.IntegerField(default="0", null=True, blank=True, verbose_name='Oficiais')
    sargentos = models.IntegerField(default="0", null=True, blank=True, verbose_name='Sargentos')
    pracas = models.IntegerField(default="0", null=True, blank=True, verbose_name='Praças')
    civis = models.IntegerField(default="0", null=True, blank=True, verbose_name='Civis')
    notas = ChainedManyToManyField(QOPNotas,
                                   chained_field="qop",
                                   chained_model_field="qop",
                                   blank=True,
                                   verbose_name='Notas',
                                   related_name="notas2")
    posicao_primaria = models.BooleanField(default=False, verbose_name='Posição primária (Em caso de acumulação, está a a posição primária)')
    acumulacao = ChainedManyToManyField("self",
                                        chained_field="qop",
                                        chained_model_field="qop",
                                        blank=True,
                                        verbose_name='Acumulação')
    desativado = models.BooleanField(default=False, verbose_name='Desativado. Cargos em Ordem de Batalha (OB) a activar quando em treino ou emprego operacional.')
    pessoa_vinculada = models.ForeignKey(PessoaVinculada, null=True, blank=True,
                                         related_name="qop_cargo_posto_pessoal_pessoa_vinculada",
                                         verbose_name="Pessoa Vinculada", on_delete=models.CASCADE)
    data_inicio_funcoes = models.DateField(null=True, blank=True, verbose_name='Data de início de funções')
    os_data_inicio_funcoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem de Serviço')
    tipo_funcao_organica = models.CharField(max_length=255, choices=TIPO_FUNCAO_ORGANICA, null=True, blank=True,
                                            verbose_name='Tipo')
    descricao_completa = models.CharField(max_length=255, null=True, blank=True, verbose_name='Descrição Completa')
    descricao_abreviada = models.CharField(max_length=255, null=True, blank=True, verbose_name='Descrição Abreviada')
    competencia = models.CharField(max_length=255, choices=COMPETENCIAS, null=True, blank=True, verbose_name='Competência')

    def __str__(self):
        return 'Nº Ordem: {} / SubUn/Orgão: {} / Função: {}'.format(self.numero_ordem, self.referencia, self.cargo)

    @property
    def nota(self):
        return "\n".join([nota.nota_ident() for nota in self.notas.all()])

    @property
    def nota_ext(self):
        return "\n".join([nota.nota_ext() for nota in self.notas.all()])

    @property
    def postos(self):
        return "\n".join([postos.abreviatura for postos in self.posto.all()])


auditlog.register(QOPCargoPostoPessoal)

from django.core.exceptions import ValidationError
from django.db import models


class QOPResumoThreshold(models.Model):
    CORES = (
        ("#fad3d8", "Vermelho"),
        ("#fccbab", "Laranja"),
        ("#fbf8bf", "Amarelo"),
        ("#dff9e8", "Verde claro"),
        ("#b4f1c8", "Verde"),
    )

    class Meta:
        ordering = ["valor_minimo"]
        verbose_name = "QOP - Threshold Resumo"
        verbose_name_plural = "QOP - Thresholds Resumo"

    valor_minimo = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Valor mínimo (%)")
    valor_maximo = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Valor máximo (%)")
    cor = models.CharField(max_length=7, choices=CORES, verbose_name="Cor")
    ativo = models.BooleanField(default=True, verbose_name="Ativo?")

    def clean(self):
        if self.valor_minimo is not None and self.valor_maximo is not None:
            if self.valor_minimo < 0 or self.valor_maximo > 100:
                raise ValidationError("Os valores têm de estar entre 0% e 100%.")

            if self.valor_minimo > self.valor_maximo:
                raise ValidationError("O valor mínimo não pode ser superior ao valor máximo.")

    def __str__(self):
        return f"{self.valor_minimo}% - {self.valor_maximo}%"


class SubunidadeCorrespondenciaQOP(models.Model):
    class Meta:
        ordering = ['subunidade__ordem']
        verbose_name = 'Subunidade Correspondência'
        verbose_name_plural = 'Subunidades Correspondência'

    subunidade = models.OneToOneField(Subunidades, verbose_name='Subunidade', on_delete=models.CASCADE)
    qop = models.ForeignKey(QOP, verbose_name='QOP', on_delete=models.CASCADE)

    def __str__(self):
        return '{} - {}'.format(self.subunidade.abreviatura_interna, self.qop)


auditlog.register(SubunidadeCorrespondenciaQOP)
