from django.contrib.auth.models import Group
from auditlog.registry import auditlog
from django.contrib.auth.models import User
from django.db.models import Q
from datetime import date
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now


class IntegerRangeField(models.IntegerField):
    def __init__(self, verbose_name=None, name=None, min_value=None, max_value=None, **kwargs):
        self.min_value, self.max_value = min_value, max_value
        models.IntegerField.__init__(self, verbose_name, name, **kwargs)

    def formfield(self, **kwargs):
        defaults = {'min_value': self.min_value, 'max_value': self.max_value}
        defaults.update(kwargs)
        return super(IntegerRangeField, self).formfield(**defaults)


class Alertas(models.Model):
    TIPO = (
        ("U", "Único"),
        ("RS", "Repetitivo"),
        ("RM", "Repetitivo"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'Geral - Alerta'
        verbose_name_plural = 'Geral - Alertas'

    tipo = models.CharField(max_length=255, choices=TIPO, null=True, verbose_name='Tipo')
    descricao = models.CharField(max_length=255, null=True, verbose_name='Descrição')
    dia_de_inicio = IntegerRangeField(null=True, blank=True, min_value=1, max_value=31, verbose_name='Dia de início')
    dia_de_fim = IntegerRangeField(null=True, blank=True, min_value=1, max_value=31, verbose_name='Dia de fim')
    data_hora_inicio = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de fim')
    cor = models.CharField(max_length=255, null=True, blank=False, verbose_name='Cor')
    hora_inicio = models.TimeField(null=True, blank=True, verbose_name='Hora de início')
    hora_fim = models.TimeField(null=True, blank=True, verbose_name='Hora de fim')
    seg = models.BooleanField(default=False, verbose_name='Segunda')
    ter = models.BooleanField(default=False, verbose_name='Terça')
    qua = models.BooleanField(default=False, verbose_name='Quarta')
    qui = models.BooleanField(default=False, verbose_name='Quinta')
    sex = models.BooleanField(default=False, verbose_name='Sexta')
    sab = models.BooleanField(default=False, verbose_name='Sabado')
    dom = models.BooleanField(default=False, verbose_name='Domingo')

    def __str__(self):
        return '[{}] {} a {} - {}'.format(self.tipo, self.data_hora_inicio, self.data_hora_fim, self.descricao)

    def dia_inicio(self):
        d = self.data_hora_inicio
        if self.dia_de_inicio:
            return self.dia_de_inicio
        else:
            return 0

    def dia_fim(self):
        if self.dia_de_fim:
            return self.dia_de_fim + 1
        else:
            return 0

    def data_hora_inicio_ano(self):
        if self.data_hora_inicio:
            return int(self.data_hora_inicio.year)
        else:
            return 0

    def data_hora_inicio_mes(self):
        if self.data_hora_inicio:
            return int(self.data_hora_inicio.month)
        else:
            return 0

    def data_hora_inicio_dia(self):
        if self.data_hora_inicio:
            return int(self.data_hora_inicio.day)
        else:
            return 0

    def data_hora_inicio_hora(self):
        if self.data_hora_inicio:
            return int(self.data_hora_inicio.hour)
        else:
            return 0

    def data_hora_inicio_minuto(self):
        if self.data_hora_inicio:
            return int(self.data_hora_inicio.minute)
        else:
            return 0

    def data_hora_fim_ano(self):
        if self.data_hora_fim:
            return int(self.data_hora_fim.year)
        else:
            return 0

    def data_hora_fim_mes(self):
        if self.data_hora_fim:
            return int(self.data_hora_fim.month)
        else:
            return 0

    def data_hora_fim_dia(self):
        if self.data_hora_fim:
            return int(self.data_hora_fim.day)
        else:
            return 0

    def data_hora_fim_hora(self):
        if self.data_hora_fim:
            return int(self.data_hora_fim.hour)
        else:
            return 0

    def data_hora_fim_minuto(self):
        if self.data_hora_fim:
            return int(self.data_hora_fim.minute)
        else:
            return 0


# Campos Gerais

class Generos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Geral - Género'
        verbose_name_plural = 'Geral - Géneros'

    extenso = models.CharField(max_length=255, null=True, verbose_name='Género')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(Generos)


class Paises(models.Model):
    class Meta:
        ordering = ['nome_pais']
        verbose_name = 'Geral - País'
        verbose_name_plural = 'Geral - Países'

    nome_pais = models.CharField(max_length=100, null=True, verbose_name='País')
    abreviatura = models.CharField(max_length=100, null=True, verbose_name='Abreviatura')
    nacionalidade = models.CharField(max_length=100, null=True, verbose_name='Nacionalidade')
    bandeira = models.ImageField(upload_to='img_bandeiras_icones/', blank=True, null=True,
                                 verbose_name='Icone')

    def __str__(self):
        return '{}'.format(self.nome_pais)


auditlog.register(Paises)


class PostosConsulares(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Geral - Posto Consular'
        verbose_name_plural = 'Geral - Postos Consulares'

    pais = models.ForeignKey(Paises, null=True, verbose_name='País', on_delete=models.CASCADE)
    posto_consular = models.CharField(max_length=100, null=True, verbose_name='Posto Consular')

    def __str__(self):
        return self.posto_consular


auditlog.register(PostosConsulares)


class Distritos(models.Model):
    class Meta:
        ordering = ['nome_distrito']
        verbose_name = 'Geral - Distrito'
        verbose_name_plural = 'Geral - Distritos'

    nome_distrito = models.CharField(max_length=100, null=True, verbose_name='Distrito')
    pais = models.ForeignKey(Paises, verbose_name='País', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.nome_distrito)


auditlog.register(Distritos)


class Concelhos(models.Model):
    class Meta:
        ordering = ['nome_concelho']
        verbose_name = 'Geral - Concelho'
        verbose_name_plural = 'Geral - Concelhos'

    nome_concelho = models.CharField(max_length=100, null=True, verbose_name='Concelho')
    distrito = models.ForeignKey(Distritos, null=True, verbose_name='Distrito', on_delete=models.CASCADE)
    pais = models.ForeignKey(Paises, null=True, verbose_name='País', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.nome_concelho)


auditlog.register(Concelhos)


class Freguesias(models.Model):
    class Meta:
        ordering = ['nome_freguesia']
        verbose_name = 'Geral - Freguesia'
        verbose_name_plural = 'Geral - Freguesias'

    nome_freguesia = models.CharField(max_length=100, null=True, verbose_name='Freguesia')
    concelho = models.ForeignKey(Concelhos, null=True, verbose_name='Concelho', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.nome_freguesia)


auditlog.register(Freguesias)


class CodigoPostal(models.Model):
    class Meta:
        ordering = ['cod_postal']
        verbose_name = 'Geral - Código Postal'
        verbose_name_plural = 'Geral - Códigos Postais'

    cod_distrito = models.ForeignKey(Distritos, null=True, blank=True, verbose_name='Distrito',
                                     on_delete=models.CASCADE)
    cod_concelho = models.ForeignKey(Concelhos, null=True, verbose_name='Concelho', on_delete=models.SET_NULL)
    cod_freguesia = models.ForeignKey(Freguesias, null=True, verbose_name='Freguesia', on_delete=models.SET_NULL)
    cod_postal = models.DecimalField(max_digits=4, decimal_places=0, null=True, verbose_name='Código Postal')
    ext_cod_postal = models.DecimalField(max_digits=3, decimal_places=0, null=True,
                                         verbose_name='Extensão do Código Postal')

    def __str__(self):
        return '{}-{}'.format(self.cod_postal, self.ext_cod_postal)


auditlog.register(CodigoPostal)


class FeriadosGlobal(models.Model):
    TIPOS = (
        ("Nacional", "Nacional"),
        ("Municipal", "Municipal"),
        ("Outros", "Outros"),
    )

    class Meta:
        ordering = ['data']
        verbose_name = 'Geral - Feriado Global'
        verbose_name_plural = 'Geral - Feriados Globais'

    data = models.DateField(null=True, verbose_name='Data')
    descricao = models.CharField(max_length=100, null=True, verbose_name='Descrição')
    tipo = models.CharField(max_length=100, choices=TIPOS, default="Nacional", null=True, verbose_name='Tipo')

    def __str__(self):
        return '{} - {} - {}'.format(self.data, self.tipo, self.descricao)

    def data_ano(self):
        if self.data:
            return int(self.data.year)
        else:
            return 0

    def data_mes(self):
        if self.data:
            return int(self.data.month)
        else:
            return 0

    def data_dia(self):
        if self.data:
            return int(self.data.day)
        else:
            return 0


class TiposEstadosCivis(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Geral - Tipo de Estado Civil'
        verbose_name_plural = 'Geral - Tipos de Estado Civil'

    estado_civil = models.CharField(max_length=100, null=True, verbose_name='Estado Civil')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.estado_civil)


auditlog.register(TiposEstadosCivis)


class PronomesTratamento(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Geral - Pronome de Tratamento'
        verbose_name_plural = 'Geral - Pronomes de Tratamento'

    extenso = models.CharField(max_length=100, null=True, verbose_name='Pronome de Tratamento')
    abreviatura = models.CharField(max_length=100, null=True, verbose_name='Abreviatura')
    aplicavel = models.CharField(max_length=100, null=True, verbose_name='Aplicavél')
    descricao = models.CharField(max_length=1000, null=True, verbose_name='Descrição')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(PronomesTratamento)


# Campos Militares


class GMP(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Guarnição Militar de Prefêrencia'
        verbose_name_plural = 'Militar - Guarnições Militares de Prefêrencia'

    guarnicao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Guarnição')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    delimitacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Delimitação Geográfica')

    def __str__(self):
        return '{}'.format(self.guarnicao)


class AGPS(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Área Geográfica de Prestação de Serviço'
        verbose_name_plural = 'Militar - Áreas Geográficas de Prestação de Serviço'

    area = models.CharField(max_length=255, null=True, blank=True, verbose_name='Área')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    delimitacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Delimitação Geográfica')

    def __str__(self):
        return '{}'.format(self.area)


class SituacoesGerais(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Situação Geral'
        verbose_name_plural = 'Militar - Situações Gerais'

    situacao_geral = models.CharField(max_length=255, null=True, blank=True, verbose_name='Situação Geral')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.situacao_geral)


auditlog.register(SituacoesGerais)


class PostosCategoriasCivis(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Posto/Categoria Civil'
        verbose_name_plural = 'Militar - Postos/Categorias Civis'

    situacao_geral = models.ForeignKey(SituacoesGerais, null=True, blank=True, related_name='situacao_geral_3', verbose_name='Situação Geral', on_delete=models.SET_NULL)
    extenso = models.CharField(max_length=255, null=True, verbose_name='Posto(s)/Categoria(s) Civil(is)')
    abreviatura = models.CharField(max_length=255, null=True, verbose_name='Abreviatura')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')
    icone = models.ImageField(upload_to='img_postos_categorias_civis_icones/', blank=True, null=True,
                              verbose_name='Icone')

    def __str__(self):
        return '{} '.format(self.abreviatura)


auditlog.register(PostosCategoriasCivis)


class PostosCategoriasCivisFiltros(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Posto/Categoria Civil - Visível no Filtro'
        verbose_name_plural = 'Militar - Postos/Categorias Civis - Visíveis nos Filtros'

    postos_categorias_civis = models.ManyToManyField(
        PostosCategoriasCivis,
        blank=True,
        verbose_name='Posto(s)/Categoria(s) Civil(is)'
    )

    def __str__(self):
        return 'Postos/Categorias Civis visíveis nos filtros'


auditlog.register(PostosCategoriasCivisFiltros)


class CategoriasMilitares(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Categoria Militar'
        verbose_name_plural = 'Militar - Categorias Militares'

    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True, verbose_name='Posto(s)/Categoria(s) Civil(is)')
    extenso = models.CharField(max_length=255, null=True, verbose_name='Categoria Militar')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(CategoriasMilitares)


class SubCategoriasMilitares(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - SubCategoria Militar'
        verbose_name_plural = 'Militar - SubCategorias Militares'

    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    extenso = models.CharField(max_length=255, null=True, verbose_name='SubCategoria')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(SubCategoriasMilitares)


class ExtensoesPosto(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Extensão Posto'
        verbose_name_plural = 'Militar - Extensões Posto'

    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto/Categoria Civil')
    extenso = models.CharField(max_length=255, null=True, verbose_name='Extensão Posto')
    abreviatura = models.CharField(max_length=255, null=True, verbose_name='Abreviatura')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(ExtensoesPosto)


class FormasPrestacaoServico(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Forma de Prestacão de Serviço'
        verbose_name_plural = 'Militar - Formas de Prestacão de Serviço'

    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    extenso = models.CharField(max_length=255, null=True, verbose_name='Forma de Prestacão de Serviço')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(FormasPrestacaoServico)


class SituacoesAtuais(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Situação Atual'
        verbose_name_plural = 'Militar - Situações Atuais'

    situacoes_gerais = models.ManyToManyField(SituacoesGerais, blank=True, related_name='situacao_geral_2',
                                              verbose_name='Situação Geral')
    formas_prestacao_servico = models.ManyToManyField(FormasPrestacaoServico, blank=True,
                                                      related_name='forma_prestacao_servico_1',
                                                      verbose_name='Forma de Prestação de Serviço')
    situacao_atual = models.CharField(max_length=255, null=True, blank=True, verbose_name='Situação Atual')
    ordem = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.situacao_atual)


auditlog.register(SituacoesAtuais)


class ArtigosPassaportes(models.Model):
    SITUACOES_GERAIS = (
        ("Militares", "Militares"),
        ("Civis", "Civis"),
        ("Militares/Civis", "Militares/Civis"),
    )
    OBSERVACOES = (
        ("Artigo referidos a toque de ordem do dia útil anterior",
         "Artigo referidos a toque de ordem do dia útil anterior"),
        ("Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)",
         "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)"),
        ("Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)",
         "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)"),
    )
    ORDENACAO_NO_SITE = (
        ("Anulado", "Anulado"),
        ("Licença - Para férias", "Licença - Para férias"),
        ("Licença - Por mérito", "Licença - Por mérito"),
        ("Licença - De junta médica", "Licença - De junta médica"),
        ("Licença - Por falecimento de familiar", "Licença - Por falecimento de familiar"),
        ("Licença - Por casamento", "Licença - Por casamento"),
        ("Licença - Registada", "Licença - Registada"),
        ("Licença - Proteção na parentalidade", "Licença - Proteção na parentalidade"),
        ("Licença - Por motivo de transferência", "Licença - Por motivo de transferência"),
        ("Licença - Para estudos", "Licença - Para estudos"),
        ("Licença - Especial", "Licença - Especial"),
        ("Licença - Ilimitada", "Licença - Ilimitada"),
        ("Licença - Outras", "Licença - Outras"),
        ("Dispensa", "Dispensa"),
        ("Convalescença - Domicílio", "Convalescença - Domicílio"),
        ("CIT", "CIT"),
    )

    class Meta:
        ordering = ['-aplicavel_a', 'tipo']
        verbose_name = 'Militar - Artigo'
        verbose_name_plural = 'Militar - Artigos'

    aplicavel_a = models.CharField(max_length=255, choices=SITUACOES_GERAIS, null=True, blank=True, verbose_name='Aplicavél a:')
    codigo_artigo = models.CharField(max_length=10, null=True, blank=True, verbose_name='Código Artigo')
    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo (se aplicavél)')
    observacoes = models.CharField(max_length=255, choices=OBSERVACOES, null=True, blank=True, verbose_name='Observações')
    artigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Artigo')
    ordenacao_site = models.CharField(max_length=255, choices=ORDENACAO_NO_SITE, null=True, blank=True, verbose_name='Ordenação no site:')
    anulado = models.BooleanField(default=False, verbose_name='Anulado?')

    def __str__(self):
        return '[{}] {}: {}'.format(self.aplicavel_a, self.tipo, self.artigo)

    def alinea(self):
        primeira_palavra = self.artigo.split(' ', 1)[0]
        return primeira_palavra


class ArtigosFaltasCivis(models.Model):
    AMBITO = (
        ("No Ambito do RCTFP", "No Ambito do RCTFP"),
        ("No Ambito da Parentalidade", "No Ambito da Parentalidade"),
        ("Regime de protecção social convergente", "Regime de protecção social convergente"),
    )

    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Artigo Faltas Civil'
        verbose_name_plural = 'Militar - Artigo Faltas Civis'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordenação')
    ambito = models.CharField(max_length=255, choices=AMBITO, null=True, blank=True, verbose_name='Ambito:')
    situacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Situação:')
    codigo_artigo = models.CharField(max_length=10, null=True, blank=True, verbose_name='Código Artigo')
    artigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Artigo')
    suspensao_remuneracao = models.CharField(max_length=255, null=True, blank=True,
                                             verbose_name='Suspensão do direito à remuneração')
    desconto_antiguidade = models.CharField(max_length=255, null=True, blank=True,
                                            verbose_name='Desconto na Antiguidade')

    def __str__(self):
        return '{}'.format(self.situacao)


class SituacoesDiarias(models.Model):
    class Meta:
        ordering = ['situacao']
        verbose_name = 'Militar - Situação Diária'
        verbose_name_plural = 'Militar - Situações Diárias'

    codigo_situacao = models.CharField(max_length=10, null=True, blank=False, verbose_name='Código de Situação')
    situacao = models.CharField(max_length=255, null=True, blank=False, verbose_name='Situação')
    abreviatura = models.CharField(max_length=255, null=True, blank=False, verbose_name='Abreviatura (Pautas)')
    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo (se aplicavél)')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    presente = models.BooleanField(default=False, verbose_name='Presente?')
    disponibilidade = models.BooleanField(default=False, verbose_name='Disponível?')
    dispensa_servico = models.BooleanField(default=True, verbose_name='Dispensa de Serviço?')
    verificacao = models.BooleanField(default=False)

    def __str__(self):
        if self.situacao and self.tipo and self.observacoes:
            return '{} - {} - {}'.format(self.situacao, self.tipo, self.observacoes)
        if self.situacao and self.tipo and not self.observacoes:
            return '{} - {}'.format(self.situacao, self.tipo)
        if self.situacao and not self.tipo and self.observacoes:
            return '{} - {}'.format(self.situacao, self.observacoes)
        if self.situacao and not self.tipo and not self.observacoes:
            return '{}'.format(self.situacao)


auditlog.register(SituacoesDiarias)


class IntrevaloParaMarcarFerias(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Intervalo de tempo para marcar férias'
        verbose_name_plural = 'Militar - Intervalos de tempo para marcar férias'

    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de fim')
    aprovado = models.BooleanField(default=False, verbose_name='Planeamento Aprovado')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return 'Intervalo: De {}/{}/{} a {}/{}/{}'.format(self.data_hora_inicio.day, self.data_hora_inicio.month,
                                                          self.data_hora_inicio.year, self.data_hora_fim.day,
                                                          self.data_hora_fim.month, self.data_hora_fim.year)

    def clean(self):
        data_hora_inicio = self.data_hora_inicio
        data_hora_fim = self.data_hora_fim

        if data_hora_inicio >= data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser maior que a Data/Hora de fim!")
        elif data_hora_inicio == data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser igual á Data/Hora de fim!")
        elif data_hora_inicio.year != data_hora_fim.year:
            raise ValidationError("Data/Hora de início e de fim tem de ter o mesmo ano!")
        else:
            if IntrevaloParaMarcarFerias.objects.exclude(id=self.id).filter(

                    Q(data_hora_inicio__year=self.data_hora_inicio.year) |
                    Q(data_hora_fim__year=self.data_hora_fim.year)

            ).exists():
                raise ValidationError("Já existe um intervalo marcado para este ano!")


auditlog.register(IntrevaloParaMarcarFerias)


class ControloMarcacaoFerias(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Controlo de Marcação de Férias'
        verbose_name_plural = 'Militar - Controlo de Marcação de Férias'

    estado = models.BooleanField(default=False, verbose_name='Desativado')

    def __str__(self):
        return '{}'.format(self.estado)


auditlog.register(ControloMarcacaoFerias)


class UnidadesEstabelecimentosOrgaos(models.Model):
    class Meta:
        ordering = ['extenso']
        verbose_name = 'Militar - Unidade/Estabelecimento/Orgão'
        verbose_name_plural = 'Militar - Unidades/Estabelecimentos/Orgãos'

    codigo_referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código de Referência')
    extenso = models.CharField(max_length=100, null=True, blank=True, verbose_name='Unidade/Estabelecimento/Orgão')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    distrito = models.ForeignKey(Distritos, null=True, blank=True, verbose_name='Distrito', on_delete=models.SET_NULL)
    concelho = models.ForeignKey(Concelhos, null=True, blank=True, verbose_name='Concelho', on_delete=models.SET_NULL)
    morada = models.CharField(max_length=200, null=True, blank=True, verbose_name='Morada')
    codigo_postal = models.CharField(max_length=4, null=True, blank=True, verbose_name='Código Postal')
    codigo_postal_extensao = models.CharField(max_length=3, null=True, blank=True,
                                              verbose_name='Extensão do Código Postal')
    localidade = models.CharField(max_length=200, null=True, blank=True, verbose_name='Localidade')
    telefone_militar = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telefone Militar')
    telefone_civil = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telefone Civil')
    telemovel = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telemóvel')
    gmp_associada = models.ForeignKey(GMP, null=True, blank=True, verbose_name='GMP Associada',
                                      on_delete=models.SET_NULL)
    agps_associada = models.ForeignKey(AGPS, null=True, blank=True, verbose_name='AGPS Associada',
                                       on_delete=models.SET_NULL)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(UnidadesEstabelecimentosOrgaos)


class SubunidadesSuperiores(models.Model):
    class Meta:
        ordering = ['codigo_referencia']
        verbose_name = 'Militar - Subunidade/Orgão Superior'
        verbose_name_plural = 'Militar - Subunidades/Orgãos Seperiores'

    unidade_estabelecimento_orgao = models.ForeignKey(UnidadesEstabelecimentosOrgaos, null=True, blank=True,
                                                      verbose_name='Unidade/Estabelecimento/Orgão',
                                                      on_delete=models.CASCADE)
    codigo_referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código de Referência')
    extenso = models.CharField(max_length=255, null=True, blank=True,
                               verbose_name='Subunidade /Orgão')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(SubunidadesSuperiores)


class SubunidadesInferiores(models.Model):
    class Meta:
        ordering = ['codigo_referencia']
        verbose_name = 'Militar - Subunidade/Orgão Inferior'
        verbose_name_plural = 'Militar - Subunidades/Orgãos Inferiores'

    subunidade_orgao_superior = models.ForeignKey(SubunidadesSuperiores, null=True, blank=True,
                                                  verbose_name='Subunidade /Orgão Superior', on_delete=models.CASCADE)
    codigo_referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código de Referência')
    extenso = models.CharField(max_length=255, null=True, blank=True,
                               verbose_name='Subunidade /Orgão Inferior')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(SubunidadesInferiores)


class Subunidades(models.Model):
    class Meta:
        ordering = ['codigo_referencia']
        verbose_name = 'Militar - Subunidade'
        verbose_name_plural = 'Militar - Subunidades'

    unidade_estabelecimento_orgao = models.ForeignKey(UnidadesEstabelecimentosOrgaos, null=True, blank=True,
                                                      verbose_name='Unidade/Estabelecimento/Orgão',
                                                      on_delete=models.CASCADE)
    subunidade_orgao_superior = models.ForeignKey(SubunidadesSuperiores, null=True, blank=True,
                                                  verbose_name='Subunidade /Orgão Superior', on_delete=models.CASCADE)
    subunidade_orgao_inferior = models.ForeignKey(SubunidadesInferiores, null=True, blank=True,
                                                  verbose_name='Subunidade /Orgão Inferior',
                                                  on_delete=models.CASCADE)
    codigo_referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código de Referência')
    extenso = models.CharField(max_length=255, null=True, blank=True,
                               verbose_name='Subunidade')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    abreviatura_interna = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura Interna')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(SubunidadesInferiores)


class ArmasServicos(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Arma/Serviço'
        verbose_name_plural = 'Militar - Armas/Serviços'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Arma/Serviço ou Área Funcional')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    formas_prestacao_servico = models.ManyToManyField(FormasPrestacaoServico,
                                                      verbose_name='Forma(s) de Prestacão de Serviço')

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(ArmasServicos)


class AreasFuncionais(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Área Funcional'
        verbose_name_plural = 'Militar - Áreas Funcionais'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Área Funcional')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    formas_prestacao_servico = models.ManyToManyField(FormasPrestacaoServico, verbose_name='Forma(s) de Prestacão de Serviço')

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(AreasFuncionais)


class QualificacoesOficiaisQP(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Oficiais - QP'
        verbose_name_plural = 'Militar - Qualificações - Oficiais - QP'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    arma_servico = models.ForeignKey(ArmasServicos, null=True, verbose_name='Arma/Serviço', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesOficiaisQP)


class QualificacoesSargentosQP(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Sargentos - QP'
        verbose_name_plural = 'Militar - Qualificações - Sargentos - QP'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True, verbose_name='Posto(s)/Categoria(s) Civil(is)')
    arma_servico = models.ForeignKey(ArmasServicos, null=True, verbose_name='Arma/Serviço', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesSargentosQP)


class QualificacoesPracasQP(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Praças - QP'
        verbose_name_plural = 'Militar - Qualificações - Praças - QP'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True, verbose_name='Posto(s)/Categoria(s) Civil(is)')
    arma_servico = models.ForeignKey(ArmasServicos, null=True, verbose_name='Arma/Serviço', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesPracasQP)


class QualificacoesOficiaisRCRV(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Oficiais - RC/RV'
        verbose_name_plural = 'Militar - Qualificações - Oficiais - RC/RV'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    area_funcional = models.ForeignKey(AreasFuncionais, null=True, verbose_name='Área Funcional',
                                       on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesOficiaisRCRV)


class QualificacoesSargentosRCRV(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Sargentos - RC/RV'
        verbose_name_plural = 'Militar - Qualificações - Sargentos - RC/RV'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    area_funcional = models.ForeignKey(AreasFuncionais, null=True, verbose_name='Área Funcional',
                                       on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesSargentosRCRV)


class QualificacoesPracasRCRV(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Qualificação - Praças - RC/RV'
        verbose_name_plural = 'Militar - Qualificações - Praças - RC/RV'

    extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Qualificação')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    postos_categorias_civis = models.ManyToManyField(PostosCategoriasCivis, blank=True,
                                                     verbose_name='Posto(s)/Categoria(s) Civil(is)')
    area_funcional = models.ForeignKey(AreasFuncionais, null=True, verbose_name='Área Funcional',
                                       on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.extenso)


auditlog.register(QualificacoesPracasRCRV)


# Dependências para Impedimentos/Funções/Cargos

class DependenciasInternas(models.Model):
    TIPO = (
        ("Secção", "Secção"),
        ("Subunidade", "Subunidade"),
        ("Outros", "Outros"),
    )

    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Dependência Interna'
        verbose_name_plural = 'Militar - Dependências Internas'

    tipo = models.CharField(max_length=255, choices=TIPO, null=True, blank=True, verbose_name='Tipo')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(DependenciasInternas)


class ImpedimentoFuncaoCargo(models.Model):
    TIPO = (
        ("Impedimento", "Impedimento"),
        ("Função", "Função"),
        ("Cargo", "Cargo"),
    )

    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Impedimento/Função/Cargo'
        verbose_name_plural = 'Militar - Impedimentos/Funções/Cargos'

    dependencia = models.ForeignKey(DependenciasInternas, null=True, blank=True, verbose_name='Dependência', related_name='impedimento_funcao_cargo', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=255, choices=TIPO, null=True, blank=True, verbose_name='Tipo')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    chefe_servico = models.ForeignKey(User, null=True, blank=True, related_name='funcao_nao_organica_impedimento', verbose_name='Chefe de Serviço', on_delete=models.CASCADE)
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordenação')

    def __str__(self):
        return '{} - {}'.format(self.dependencia, self.nome)


auditlog.register(ImpedimentoFuncaoCargo)


# Cursos


class Cursos(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Militar - Curso'
        verbose_name_plural = 'Militar - Cursos'

    AMBITO = (
        ('Militar', 'Militar'),
        ('Civil', 'Civil'),
    )

    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código do Curso')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome do Curso')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    abreviatura_interna = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura Interna')
    ambito = models.CharField(max_length=255, choices=AMBITO, default="1", verbose_name='Ambito')

    def __str__(self):
        return '{}'.format(self.nome)


# Certificacoes


class Certificacoes(models.Model):
    class Meta:
        ordering = ['entidade_certificadora', 'designacao']
        verbose_name = 'Secção de Formação - Formadores - Certificação'
        verbose_name_plural = 'Secção de Formação - Formadores - Certificações'

    designacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação')
    entidade_certificadora = models.CharField(max_length=255, null=True, blank=True, verbose_name='Entidade Certificadora')
    referencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Referência')
    estado = models.BooleanField(default=True, null=True, verbose_name='Estado')

    def __str__(self):
        return '{} - {}'.format(self.entidade_certificadora, self.designacao)


auditlog.register(Certificacoes)


# FILTROS - PREVISÕES - THRESHOLDS


class GestaoEfetivosPlaneamentoFeriasThresholds(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Férias - Threshold Graduados/Praças'
        verbose_name_plural = 'Militar - Férias - Threshold Graduados/Praças'

    minimo_graduados = models.PositiveIntegerField(null=True, blank=True, verbose_name='Percentagem mínima:')
    minimo_pracas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Percentagem mínima:')

    def __str__(self):
        return 'Graduados: {} Praças: {}'.format(self.minimo_graduados, self.minimo_pracas, )


auditlog.register(GestaoEfetivosPlaneamentoFeriasThresholds)


class EscalasServicoUnidade(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Escala de Serviço da Unidade'
        verbose_name_plural = 'Militar - Escalas de Serviço da Unidade'

    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código')
    escala = models.CharField(max_length=255, null=True, blank=True, verbose_name='Escala')
    estado = models.BooleanField(default=False, verbose_name='Ativa')

    def __str__(self):
        return '{}'.format(self.escala)


class EscalasServicoExterno(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Escala de Serviço Externo'
        verbose_name_plural = 'Militar - Escalas de Serviço Externo'

    ordem = models.IntegerField(null=True, blank=True, verbose_name='Ordenação')
    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código')
    escala = models.CharField(max_length=255, null=True, blank=True, verbose_name='Escala')
    estado = models.BooleanField(default=False, verbose_name='Ativa')

    def __str__(self):
        return '{}'.format(self.escala)


class EscalaServicoExternoFuncoes(models.Model):
    FUNCAO = (
        ('Lira - Cmdt de Pelotão', 'Lira - Cmdt de Pelotão'),
        ('Lira - Cmdt de Secção', 'Lira - Cmdt de Secção'),
        ('Lira - Praças', 'Lira - Praças'),
        ('Faunos - Chefe Patrulha', 'Faunos - Chefe Patrulha'),
        ('Faunos - Condutor', 'Faunos - Condutor'),
        ('Trace CoViD-19 - Operador', 'Trace CoViD-19 - Operador'),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Escala de Serviço Externo - Função'
        verbose_name_plural = 'Militar - Escala de Serviço Externo - Funções'

    escala = models.ForeignKey(EscalasServicoExterno,
                               null=True,
                               blank=True,
                               verbose_name='Escala',
                               related_name='escala_servico_externo_funcoes',
                               on_delete=models.SET_NULL)
    funcao = models.CharField(choices=FUNCAO, max_length=255, null=True, blank=True, verbose_name='Função')
    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código')
    estado = models.BooleanField(default=False, verbose_name='Ativa')

    def __str__(self):
        return '{} - {}'.format(self.escala.codigo, self.funcao)


# Indicações das Subunidades para marcar férias

class IndicacoesParaMarcarFerias(models.Model):
    TIPO_INDICACAO = (
        ('Não Permitido', 'Não Permitido'),
        ('Informação', 'Informação'),
        ('Outros', 'Outros'),)

    class Meta:
        ordering = ['data_inicio']
        verbose_name = 'Militar - Indicação da subunidade para marcar férias'
        verbose_name_plural = 'Militar - Indicações da subunidade para marcar férias'

    subunidade = models.ForeignKey(Subunidades, null=True, blank=True, verbose_name='Subunidade',
                                   on_delete=models.SET_NULL)
    autorizacao = models.CharField(choices=TIPO_INDICACAO, default="Não Permitido", max_length=255, null=True,
                                   blank=True, verbose_name='Tipo de Indicação')
    data_inicio = models.DateField(null=True, blank=False, verbose_name='Início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Fim')
    indicacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Indicação')

    def __str__(self):
        return '{} - De {} a {} - {}'.format(self.subunidade, self.data_inicio, self.data_fim, self.indicacao)


auditlog.register(IndicacoesParaMarcarFerias)


class ControloSemanasSubunidades(models.Model):
    class Meta:
        ordering = ['subunidade']
        verbose_name = 'Controlo das Semanas - Subunidades'
        verbose_name_plural = 'Controlo das Semanas - Subunidades'

    subunidade = models.ForeignKey(Subunidades, related_name='controlo_semanas_subunidades', on_delete=models.CASCADE)
    semana_1 = models.BooleanField(default=False, verbose_name='Semana 1')
    semana_2 = models.BooleanField(default=False, verbose_name='Semana 2')
    semana_3 = models.BooleanField(default=False, verbose_name='Semana 3')
    semana_4 = models.BooleanField(default=False, verbose_name='Semana 4')
    semana_5 = models.BooleanField(default=False, verbose_name='Semana 5')
    semana_6 = models.BooleanField(default=False, verbose_name='Semana 6')
    semana_7 = models.BooleanField(default=False, verbose_name='Semana 7')
    semana_8 = models.BooleanField(default=False, verbose_name='Semana 8')
    semana_9 = models.BooleanField(default=False, verbose_name='Semana 9')
    semana_10 = models.BooleanField(default=False, verbose_name='Semana 10')
    semana_11 = models.BooleanField(default=False, verbose_name='Semana 11')
    semana_12 = models.BooleanField(default=False, verbose_name='Semana 12')
    semana_13 = models.BooleanField(default=False, verbose_name='Semana 13')
    semana_14 = models.BooleanField(default=False, verbose_name='Semana 14')
    semana_15 = models.BooleanField(default=False, verbose_name='Semana 15')
    semana_16 = models.BooleanField(default=False, verbose_name='Semana 16')
    semana_17 = models.BooleanField(default=False, verbose_name='Semana 17')
    semana_18 = models.BooleanField(default=False, verbose_name='Semana 18')
    semana_19 = models.BooleanField(default=False, verbose_name='Semana 19')
    semana_20 = models.BooleanField(default=False, verbose_name='Semana 20')
    semana_21 = models.BooleanField(default=False, verbose_name='Semana 21')
    semana_22 = models.BooleanField(default=False, verbose_name='Semana 22')
    semana_23 = models.BooleanField(default=False, verbose_name='Semana 23')
    semana_24 = models.BooleanField(default=False, verbose_name='Semana 24')
    semana_25 = models.BooleanField(default=False, verbose_name='Semana 25')
    semana_26 = models.BooleanField(default=False, verbose_name='Semana 26')
    semana_27 = models.BooleanField(default=False, verbose_name='Semana 27')
    semana_28 = models.BooleanField(default=False, verbose_name='Semana 28')
    semana_29 = models.BooleanField(default=False, verbose_name='Semana 29')
    semana_30 = models.BooleanField(default=False, verbose_name='Semana 30')
    semana_31 = models.BooleanField(default=False, verbose_name='Semana 31')
    semana_32 = models.BooleanField(default=False, verbose_name='Semana 32')
    semana_33 = models.BooleanField(default=False, verbose_name='Semana 33')
    semana_34 = models.BooleanField(default=False, verbose_name='Semana 34')
    semana_35 = models.BooleanField(default=False, verbose_name='Semana 35')
    semana_36 = models.BooleanField(default=False, verbose_name='Semana 36')
    semana_37 = models.BooleanField(default=False, verbose_name='Semana 37')
    semana_38 = models.BooleanField(default=False, verbose_name='Semana 38')
    semana_39 = models.BooleanField(default=False, verbose_name='Semana 39')
    semana_40 = models.BooleanField(default=False, verbose_name='Semana 40')
    semana_43 = models.BooleanField(default=False, verbose_name='Semana 43')
    semana_41 = models.BooleanField(default=False, verbose_name='Semana 41')
    semana_42 = models.BooleanField(default=False, verbose_name='Semana 42')
    semana_44 = models.BooleanField(default=False, verbose_name='Semana 44')
    semana_45 = models.BooleanField(default=False, verbose_name='Semana 45')
    semana_46 = models.BooleanField(default=False, verbose_name='Semana 46')
    semana_47 = models.BooleanField(default=False, verbose_name='Semana 47')
    semana_48 = models.BooleanField(default=False, verbose_name='Semana 48')
    semana_49 = models.BooleanField(default=False, verbose_name='Semana 49')
    semana_50 = models.BooleanField(default=False, verbose_name='Semana 50')
    semana_51 = models.BooleanField(default=False, verbose_name='Semana 51')
    semana_52 = models.BooleanField(default=False, verbose_name='Semana 52')
    semana_53 = models.BooleanField(default=False, verbose_name='Semana 53')

    def __str__(self):
        return '{}'.format(self.subunidade)


auditlog.register(ControloSemanasSubunidades)


class NomeEntidadeGuiasMarcha(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - Guia de Marcha - Nome da Entidade que Assina'
        verbose_name_plural = 'Militar - Guias de Marcha - Nomes das Entidades que Assinam'

    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(NomeEntidadeGuiasMarcha)


class ValorKmVAP(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Guia de Marcha - VAP - Valor'
        verbose_name_plural = 'Militar - Guias de Marcha- VAP - Valores'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')
    motivo = models.CharField(max_length=255, null=True, blank=False, verbose_name='Motivo')
    motivo_codigo = models.CharField(max_length=255, null=True, blank=False, verbose_name='Código')
    percentagem = models.DecimalField(max_digits=3, decimal_places=0, null=True, blank=True, verbose_name='Percentagem (%)')
    valor = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name='Valor pago por Km')

    def __str__(self):
        return '[{}] {} - {}% - ({}€ por Km)'.format(self.motivo_codigo, self.motivo, self.percentagem, self.valor)


auditlog.register(ValorKmVAP)


class DestinoGuiasMarchaDistancias(models.Model):
    class Meta:
        ordering = ['destino']
        verbose_name = 'Militar - Guia de Marcha - Destino - Distância'
        verbose_name_plural = 'Militar - Guias de Marcha - Destinos - Distâncias'

    destino = models.CharField(max_length=255, null=True, blank=False, verbose_name='destino')
    distancia = models.PositiveIntegerField(null=True, blank=True, verbose_name='distancia (km)')

    def __str__(self):
        return '{} ({} Km)'.format(self.destino, self.distancia)


auditlog.register(DestinoGuiasMarchaDistancias)


class DestinoGuiasMarcha(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Militar - Guia de Marcha - Destino'
        verbose_name_plural = 'Militar - Guias de Marcha - Destinos'

    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Destino')
    morada = models.CharField(max_length=255, null=True, blank=True, verbose_name='Morada')
    codigo_postal = models.CharField(max_length=7, null=True, blank=True, verbose_name='Código Postal (formato 7 digitos; ex: 4250120)')
    localidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Localidade')
    distancia_vap = models.ForeignKey(DestinoGuiasMarchaDistancias, null=True, verbose_name='Distância (VAP)', on_delete=models.SET_NULL)

    def __str__(self):
        return '{}'.format(self.nome)

    def morada_completa(self):
        if self.codigo_postal and self.morada and self.localidade:
            return '{}, {}-{} - {}'.format(self.morada, self.codigo_postal[:4], self.codigo_postal[-3:], self.localidade)


auditlog.register(DestinoGuiasMarcha)


# Secção de Formação

class FormandosUEOOrigem(models.Model):
    PREPOSICAO = (
        ('do', 'do'),
        ('da', 'da')
    )

    class Meta:
        ordering = ['nome']
        verbose_name = 'Militar - Secção de Formação - UEO de Origem'
        verbose_name_plural = 'Militar - Secção de Formação - UEO de Origem'

    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    preposicao_contraida = models.CharField(max_length=255, choices=PREPOSICAO, null=True, blank=True, verbose_name='Preposição')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(FormandosUEOOrigem)


class EntidadeAssinaCertificados(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Entidade que assina Certificado'
        verbose_name_plural = 'Secção de Formação - Entidades que assinam Certificados'

    entidade_que_assina = models.CharField(max_length=255, null=True, blank=False, verbose_name='Entidade que assina')
    cmdt_nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    cmdt_posto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Posto')
    scmdt_nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    scmdt_posto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Posto')
    outro_nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    outro_posto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Posto')
    assina_cmdt = models.BooleanField(default=False, verbose_name='Cmdt')
    assina_2cmdt = models.BooleanField(default=False, verbose_name='2ºCmdt')
    assina_outro = models.BooleanField(default=False, verbose_name='Outro')

    def __str__(self):
        return '{}'.format(self.entidade_que_assina)


auditlog.register(EntidadeAssinaCertificados)


class CondecoracoesMedalha(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Medalha'
        verbose_name_plural = 'Militar - Medalhas'

    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='ordem')
    imagem = models.FileField(upload_to='img_medalhas/', blank=True, null=True, verbose_name='Imagem')
    passadeira = models.FileField(upload_to='img_medalhas/', blank=True, null=True, verbose_name='Passadeira')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(CondecoracoesMedalha)


class CondecoracoesMedalhaClasses(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Medalha - Classe'
        verbose_name_plural = 'Militar - Medalhas - Classes'

    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(CondecoracoesMedalhaClasses)


class GrausCredenciacoes(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Grau Credenciação'
        verbose_name_plural = 'Militar - Grau Credenciações'

    grau = models.CharField(max_length=255, null=True, blank=False, verbose_name='Grau')
    grau_abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Grau - Abreviatura')
    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo')
    tipo_abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo - Abreviatura')
    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')

    def __str__(self):
        return '{} - {}'.format(self.tipo, self.grau)


auditlog.register(GrausCredenciacoes)


class SOISDadosCredenciacao(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Militar - SOIS - Dados Credenciacão'
        verbose_name_plural = 'Militar - SOIS -Dados Credenciações'

    nome_cmdt = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome CmdtDir/Chefe')
    posto_cmdt = models.CharField(max_length=255, null=True, blank=False, verbose_name='Posto Cmdt/Dir/Chefe')
    nome_of_seg = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome Oficial de Segurança')
    posto_of_seg = models.CharField(max_length=255, null=True, blank=False, verbose_name='Posto Oficial de Segurança')

    def __str__(self):
        return '{} {} - {} {}'.format(self.posto_cmdt, self.nome_cmdt, self.posto_of_seg, self.nome_of_seg)


auditlog.register(SOISDadosCredenciacao)


class EntidadesLouvores(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Louvores - Entidade'
        verbose_name_plural = 'Louvores - Entidades'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')
    entidade = models.CharField(max_length=255, null=True, blank=False, verbose_name='Entidade')
    abreviatura = models.CharField(max_length=255, null=True, blank=False, verbose_name='Abreviatura')

    def __str__(self):
        return '{}'.format(self.entidade)


auditlog.register(EntidadesLouvores)


class TiposCondecoracoes(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Condecorações - Tipo'
        verbose_name_plural = 'Condecorações - Tipos'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')
    conddecoracao = models.CharField(max_length=255, null=True, blank=False, verbose_name='Condecoração')
    abreviatura = models.CharField(max_length=255, null=True, blank=False, verbose_name='Abreviatura')
    passadeira = models.FileField(upload_to='img_medalhas_passadeiras/', blank=True, null=True, verbose_name='Passadeira (se aplicável)')

    def __str__(self):
        return '{}'.format(self.conddecoracao)


auditlog.register(TiposCondecoracoes)


# TESTES

class Event(models.Model):
    name = models.CharField(max_length=50, null=True, blank=True, verbose_name='Name')
    start_date = models.DateTimeField(null=True, blank=False, verbose_name='Start')
    end_date = models.DateTimeField(null=True, blank=False, verbose_name='End')

    def __str__(self):
        return '{}'.format(self.name)


class OrganizacaoGruposSeguranca(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Organização do Grupo de Segurança'
        verbose_name_plural = 'Organização dos Grupos de Segurança'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')
    grupo_geral = models.CharField(max_length=255, null=True, blank=False, verbose_name='Grupo Geral')
    grupos_seguranca = models.ManyToManyField(Group, blank=True, verbose_name="Grupos Segurança")

    def __str__(self):
        return '{} - {}'.format(self.ordem, self.grupo_geral)


auditlog.register(OrganizacaoGruposSeguranca)


class TiposServico(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Escala de Serviço - Tipo de Serviço (Novo)'
        verbose_name_plural = 'Militar - Escalas de Serviço - Tipos de Serviço (Novo)'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem (Precedência)')
    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(TiposServico)

from django.core.exceptions import ValidationError


class EscalasServico(models.Model):
    POSICAO_INFOBOARD = (
        ("1", "Posição 1"),
        ("2", "Posição 2"),
        ("3", "Posição 3"),
        ("4", "Posição 4"),
        ("5", "Posição 5"),
        ("6", "Posição 6"),
        ("7", "Posição 7"),
        ("8", "Posição 8"),
    )

    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Escalas de Serviço (Novo)'
        verbose_name_plural = 'Militar - Escalas de Serviço (Novo)'

    ordem = models.PositiveIntegerField(null=True, blank=False, verbose_name='Ordem (Precedência)')
    tipo_servico = models.ForeignKey("TiposServico", null=True, blank=False, verbose_name='Tipo de Serviço', on_delete=models.SET_NULL)
    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    abreviatura = models.CharField(max_length=255, null=True, blank=False, verbose_name='Abreviatura')
    total_efetivo = models.PositiveIntegerField(null=True, blank=False, verbose_name='Total do Efetivo')
    ativa = models.BooleanField(default=False, verbose_name='Ativa')
    espelho_os = models.BooleanField(default=False, verbose_name='Espelho da O.S.')
    infoboard = models.BooleanField(default=False, verbose_name='Vizualização Infoboard')
    infoboard_posicao = models.CharField(max_length=255, choices=POSICAO_INFOBOARD, null=True, blank=True, verbose_name='Posição no Infoboard')
    escala_a = models.BooleanField(default=False, verbose_name='Escala A')
    escala_b = models.BooleanField(default=False, verbose_name='Escala B')
    escala_outra = models.BooleanField(default=False, verbose_name='Outro')
    seg = models.BooleanField(default=False, verbose_name='Segunda-Feira')
    ter = models.BooleanField(default=False, verbose_name='Terça-Feira')
    qua = models.BooleanField(default=False, verbose_name='Quarta-Feira')
    qui = models.BooleanField(default=False, verbose_name='Quinta-Feira')
    sex = models.BooleanField(default=False, verbose_name='Sexta-Feira')
    sab = models.BooleanField(default=False, verbose_name='Sabado')
    dom = models.BooleanField(default=False, verbose_name='Domingo')

    def clean(self):
        """ Impede que a mesma posição do Infoboard seja usada por mais de uma escala ativa. """
        if self.infoboard and self.infoboard_posicao:
            conflito = EscalasServico.objects.filter(
                infoboard=True,
                infoboard_posicao=self.infoboard_posicao,
                ativa=True
            ).exclude(id=self.id)

            if conflito.exists():
                raise ValidationError(f"A posição {self.infoboard_posicao} já está em uso no Infoboard.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(EscalasServico)


class EscalasServicoLivrosEscala(models.Model):
    class Meta:
        ordering = ['escala_servico__ordem']
        verbose_name = 'Militar - Escalas de Serviço - Livro de Escala (Novo)'
        verbose_name_plural = 'Militar - Escalas de Serviço - Livros de Escala (Novo)'

    escala_servico = models.OneToOneField(EscalasServico, null=True, blank=False, verbose_name='Escala de Serviço', on_delete=models.SET_NULL)
    descricao = models.CharField(max_length=255, null=True, blank=False, verbose_name='Descrição')
    data = models.DateField(null=True, blank=True, verbose_name='Data de Criação')

    def __str__(self):
        if self.escala_servico is None:
            return '{} (Criada em: {}) Info: Escala Original Apagada'.format(self.descricao, self.data)
        return '{}'.format(self.escala_servico.nome)

    # ✅ Criar automaticamente um Livro de Escala ao criar uma nova Escala de Serviço
    @receiver(post_save, sender=EscalasServico)
    def criar_ou_atualizar_livro_de_escala(sender, instance, created, **kwargs):
        if created:
            # Criar novo Livro de Escala
            data_criacao = now().date()
            descricao = f"{instance.nome}"
            EscalasServicoLivrosEscala.objects.create(
                escala_servico=instance,
                descricao=descricao,
                data=data_criacao
            )
        else:
            # Atualizar apenas a descrição caso a escala já exista
            try:
                livro = EscalasServicoLivrosEscala.objects.get(escala_servico=instance)
                livro.descricao = instance.nome  # Atualiza a descrição com o novo nome da escala
                livro.save()
            except EscalasServicoLivrosEscala.DoesNotExist:
                pass  # Se não existir, não faz nada


auditlog.register(EscalasServicoLivrosEscala)


class EscalasServicoRegistoEscala(models.Model):
    class Meta:
        ordering = ['-dia']
        verbose_name = 'Registo de Escala de Serviço'
        verbose_name_plural = 'Registos de Escalas de Serviço'
        constraints = [
            models.UniqueConstraint(fields=['dia'], name='unique_registo_por_dia')
        ]

    dia = models.DateField(default=date.today, unique=True, verbose_name='Dia do Serviço')
    saiu_os = models.BooleanField(default=False, verbose_name='Pronto para O.S.')
    efetivado = models.BooleanField(default=False, verbose_name='Publicado em O.S.')
    numero_os = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º da O.S.')
    tipo_escala = models.CharField(
        max_length=1,
        choices=[("A", "A"), ("B", "B")],
        default="A",
        verbose_name='Tipo de Escala'
    )
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return f"{self.dia.strftime('%d/%m/%Y')} - Escala {self.tipo_escala}"

    def definir_tipo_escala(self):
        if not self.dia:
            return "A"
        if self.dia.weekday() in (5, 6):
            return "B"
        if FeriadosGlobal.objects.filter(data=self.dia).exists():
            return "B"
        return "A"


class EscalasServicoRegistoEscalaItem(models.Model):
    class Meta:
        ordering = ['escala_servico__ordem', 'indice']
        verbose_name = 'Item do Registo de Escala de Serviço'
        verbose_name_plural = 'Itens dos Registos de Escala de Serviço'
        unique_together = ('registo', 'escala_servico', 'indice')

    registo = models.ForeignKey(
        'EscalasServicoRegistoEscala',
        related_name='itens',
        on_delete=models.CASCADE,
        verbose_name='Registo de Escala'
    )

    escala_servico = models.ForeignKey(
        'EscalasServico',
        on_delete=models.CASCADE,
        verbose_name='Escala de Serviço'
    )

    indice = models.PositiveIntegerField(default=1, verbose_name='N.º do Efetivo')
    efetivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Efetivo')
    pt_pd = models.CharField(
        max_length=2,
        null=True,
        blank=True,
        choices=[('', '---'), ('PT', 'PT'), ('PD', 'PD')],
        verbose_name='P.T. / P.D.'
    )
    efetivo_pt_pd = models.CharField(max_length=255, null=True, blank=True, verbose_name='Efetivo P.T. / P.D.')
    reserva = models.CharField(max_length=255, null=True, blank=True, verbose_name='Reserva')
    efetivo_inopinado = models.CharField(max_length=255, null=True, blank=True, verbose_name='Efetivo Inopinado')

    efetivo_inopinado_conta_para_dois = models.BooleanField(
        default=False,
        verbose_name="Efetivo inopinado conta para dois"
    )

    data_hora_entrada_efetivo = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Data/hora entrada efetivo"
    )

    data_hora_entrada_efetivo_inopinado = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Data/hora entrada efetivo inopinado"
    )

    def __str__(self):
        return f"{self.escala_servico.nome} (Efetivo {self.indice}) - {self.registo.dia.strftime('%d/%m/%Y')}"


class EfetivoInopinadoControlo(models.Model):
    class Meta:
        verbose_name = "Controlo de Efetivo Inopinado"
        verbose_name_plural = "Controlos de Efetivo Inopinado"
        ordering = ['-data_os', '-id']

    item = models.OneToOneField(
        'EscalasServicoRegistoEscalaItem',
        related_name='controlo_inopinado',
        on_delete=models.CASCADE
    )

    lancado_em_os = models.BooleanField(default=False, verbose_name='Lançado em O.S.')
    data_os = models.DateField(null=True, blank=True, verbose_name='Data O.S.')
    numero_os = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º O.S.')

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.item.efetivo_inopinado or '—'} ({'Lançado' if self.lancado_em_os else 'Pendente'})"


class TiposAlteracaoIndividual(models.Model):
    class Meta:
        ordering = ["ordem"]
        verbose_name = "Alteração Individual - Tipo"
        verbose_name_plural = "Alterações Individuais - Tipos"

    nome = models.TextField(null=True, blank=False, verbose_name="Nome")
    ordem = models.PositiveIntegerField(null=True, blank=False, verbose_name="Ordem")

    def __str__(self):
        return '{}'.format(self.nome)


class SeccaoGrupo(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Militar - Secção/Grupo da Unidade'
        verbose_name_plural = 'Militar - Secções/Grupos da Unidade'

    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    abreviatura = models.CharField(max_length=255, null=True, blank=False, verbose_name='Abreviatura')
    ordem = models.PositiveIntegerField(null=True, blank=False, verbose_name="Ordem")

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(SeccaoGrupo)
