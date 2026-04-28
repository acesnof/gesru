from django.contrib.auth.models import User
from modulos.administracao.models import *
from auditlog.registry import auditlog
from django.db import models
import datetime
from django.core.exceptions import ValidationError


class HorarioRefeicoes(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Horário da Refeição'
        verbose_name_plural = 'Horário da Refeições'

    inicio_primeira = models.TimeField(blank=False, null=True, verbose_name='Hora de início da primeira refeição')
    fim_primeira = models.TimeField(blank=False, null=True, verbose_name='Hora do fim da primeira refeição')
    inicio_segunda = models.TimeField(blank=False, null=True, verbose_name='Hora de início da segunda refeição')
    fim_segunda = models.TimeField(blank=False, null=True, verbose_name='Hora do fim da segunda refeição')
    inicio_terceira = models.TimeField(blank=False, null=True, verbose_name='Hora de início da terceira refeição')
    fim_terceira = models.TimeField(blank=False, null=True, verbose_name='Hora do fim da terceira refeição')

    def __str__(self):
        return '{}/{} - {}/{} - {}/{}'.format(self.inicio_primeira, self.fim_primeira, self.inicio_segunda,
                                              self.fim_segunda, self.inicio_terceira, self.fim_terceira)


# Controlo Semanal

class AlimentacaoSemanas(models.Model):
    class Meta:
        ordering = ['data_inicio']
        verbose_name = 'Controlo Semanal'
        verbose_name_plural = 'Controlo Semanal'

    data_inicio = models.DateField(blank=False, null=True, verbose_name='Data de início da semana')
    primeira_refeicao_data_inicio = models.CharField(max_length=40, null=True, blank=True,
                                                     verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio = models.CharField(max_length=40, null=True, blank=True,
                                                          verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio = models.CharField(max_length=40, null=True, blank=True,
                                                         verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio = models.CharField(max_length=40, null=True, blank=True,
                                                           verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio = models.CharField(max_length=40, null=True, blank=True,
                                                          verbose_name="Terceira Refeição / SOPA")

    data_inicio_mais_um = models.DateField(blank=False, null=True, verbose_name='2º Dia')
    primeira_refeicao_data_inicio_mais_um = models.CharField(max_length=40, null=True, blank=True,
                                                             verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio_mais_um = models.CharField(max_length=40, null=True, blank=True,
                                                                  verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio_mais_um = models.CharField(max_length=40, null=True, blank=True,
                                                                 verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio_mais_um = models.CharField(max_length=40, null=True, blank=True,
                                                                   verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio_mais_um = models.CharField(max_length=40, null=True, blank=True,
                                                                  verbose_name="Terceira Refeição / SOPA")

    data_inicio_mais_dois = models.DateField(blank=False, null=True, verbose_name='3º Dia')
    primeira_refeicao_data_inicio_mais_dois = models.CharField(max_length=40, null=True, blank=True,
                                                               verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio_mais_dois = models.CharField(max_length=40, null=True, blank=True,
                                                                    verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio_mais_dois = models.CharField(max_length=40, null=True, blank=True,
                                                                   verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio_mais_dois = models.CharField(max_length=40, null=True, blank=True,
                                                                     verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio_mais_dois = models.CharField(max_length=40, null=True, blank=True,
                                                                    verbose_name="Terceira Refeição / SOPA")

    data_inicio_mais_tres = models.DateField(blank=False, null=True, verbose_name='4º Dia')
    primeira_refeicao_data_inicio_mais_tres = models.CharField(max_length=40, null=True, blank=True,
                                                               verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio_mais_tres = models.CharField(max_length=40, null=True, blank=True,
                                                                    verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio_mais_tres = models.CharField(max_length=40, null=True, blank=True,
                                                                   verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio_mais_tres = models.CharField(max_length=40, null=True, blank=True,
                                                                     verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio_mais_tres = models.CharField(max_length=40, null=True, blank=True,
                                                                    verbose_name="Terceira Refeição / SOPA")

    data_inicio_mais_quatro = models.DateField(blank=False, null=True, verbose_name='5º Dia')
    primeira_refeicao_data_inicio_mais_quatro = models.CharField(max_length=40, null=True, blank=True,
                                                                 verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio_mais_quatro = models.CharField(max_length=40, null=True, blank=True,
                                                                      verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio_mais_quatro = models.CharField(max_length=40, null=True, blank=True,
                                                                     verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio_mais_quatro = models.CharField(max_length=40, null=True, blank=True,
                                                                       verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio_mais_quatro = models.CharField(max_length=40, null=True, blank=True,
                                                                      verbose_name="Terceira Refeição / SOPA")

    data_inicio_mais_cinco = models.DateField(blank=False, null=True, verbose_name='6º Dia')
    primeira_refeicao_data_inicio_mais_cinco = models.CharField(max_length=40, null=True, blank=True,
                                                                verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_inicio_mais_cinco = models.CharField(max_length=40, null=True, blank=True,
                                                                     verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_inicio_mais_cinco = models.CharField(max_length=40, null=True, blank=True,
                                                                    verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_inicio_mais_cinco = models.CharField(max_length=40, null=True, blank=True,
                                                                      verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_inicio_mais_cinco = models.CharField(max_length=40, null=True, blank=True,
                                                                     verbose_name="Terceira Refeição / SOPA")

    data_fim = models.DateField(blank=False, null=True, verbose_name='Data de fim da semana')
    primeira_refeicao_data_fim = models.CharField(max_length=40, null=True, blank=True,
                                                  verbose_name="Primeira Refeição")
    segunda_refeicao_prato_data_fim = models.CharField(max_length=40, null=True, blank=True,
                                                       verbose_name="Segunda Refeição / PRATO")
    segunda_refeicao_sopa_data_fim = models.CharField(max_length=40, null=True, blank=True,
                                                      verbose_name="Segunda Refeição / SOPA")
    terceira_refeicao_prato_data_fim = models.CharField(max_length=40, null=True, blank=True,
                                                        verbose_name="Terceira Refeição / PRATO")
    terceira_refeicao_sopa_data_fim = models.CharField(max_length=40, null=True, blank=True,
                                                       verbose_name="Terceira Refeição / SOPA")

    ativa = models.BooleanField(default=True, verbose_name='Ativa')
    validacao = models.CharField(max_length=20, default="validacao", null=True, blank=False)

    def __str__(self):
        return '{}/{} - {}'.format(self.data_inicio, self.data_fim, self.ativa)

    def clean(self):
        data_inicio = self.data_inicio
        data_fim = self.data_fim

        if data_inicio >= data_fim:
            raise ValidationError("Data de início não pode ser maior/igual á Data de fim!")
        # else:
        #     if AlimentacaoSemanas.objects.filter(validacao=self.validacao).filter(
        #             Q(data_inicio__gte=self.data_inicio, data_fim__lte=self.data_fim)
        #             | Q(data_fim__gte=self.data_inicio, data_fim__lte=self.data_fim)).exists():
        #         raise ValidationError("Já existe uma semana criada que contém esta(s) data(s) !")


auditlog.register(AlimentacaoSemanas)


# Marcação de Refeições - Individual

class AlimentacaoMarcacoesSemanais(models.Model):
    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'semana'], name='unique_item2')]
        ordering = ['user']
        verbose_name = 'Marcação de Refeição Semanal - Individual'
        verbose_name_plural = 'Marcação de Refeições Semanais - Individuais'

    user = models.ForeignKey(User, related_name='alimentacao_marcacoes_semanais', on_delete=models.CASCADE)
    semana = models.ForeignKey(AlimentacaoSemanas, on_delete=models.CASCADE)

    data_inicio_primeira_refeicao = models.BooleanField(default=True,
                                                        verbose_name='1ª Refeição')
    data_inicio_segunda_refeicao = models.BooleanField(default=True,
                                                       verbose_name='2ª Refeição')
    data_inicio_terceira_refeicao = models.BooleanField(default=True,
                                                        verbose_name='3ª Refeição')

    data_inicio_mais_um_primeira_refeicao = models.BooleanField(default=True,
                                                                verbose_name='1ª Refeição')
    data_inicio_mais_um_segunda_refeicao = models.BooleanField(default=True,
                                                               verbose_name='2ª Refeição')
    data_inicio_mais_um_terceira_refeicao = models.BooleanField(default=True,
                                                                verbose_name='3ª Refeição')

    data_inicio_mais_dois_primeira_refeicao = models.BooleanField(default=True,
                                                                  verbose_name='1ª Refeição')
    data_inicio_mais_dois_segunda_refeicao = models.BooleanField(default=True,
                                                                 verbose_name='2ª Refeição')
    data_inicio_mais_dois_terceira_refeicao = models.BooleanField(default=True,
                                                                  verbose_name='3ª Refeição')

    data_inicio_mais_tres_primeira_refeicao = models.BooleanField(default=True,
                                                                  verbose_name='1ª Refeição')
    data_inicio_mais_tres_segunda_refeicao = models.BooleanField(default=True,
                                                                 verbose_name='2ª Refeição')
    data_inicio_mais_tres_terceira_refeicao = models.BooleanField(default=True,
                                                                  verbose_name='3ª Refeição')

    data_inicio_mais_quatro_primeira_refeicao = models.BooleanField(default=True,
                                                                    verbose_name='1ª Refeição')
    data_inicio_mais_quatro_segunda_refeicao = models.BooleanField(default=True,
                                                                   verbose_name='2ª Refeição')
    data_inicio_mais_quatro_terceira_refeicao = models.BooleanField(default=True,
                                                                    verbose_name='3ª Refeição')

    data_inicio_mais_cinco_primeira_refeicao = models.BooleanField(default=True,
                                                                   verbose_name='1ª Refeição')
    data_inicio_mais_cinco_segunda_refeicao = models.BooleanField(default=True,
                                                                  verbose_name='2ª Refeição')
    data_inicio_mais_cinco_terceira_refeicao = models.BooleanField(default=True,
                                                                   verbose_name='3ª Refeição')

    data_fim_primeira_refeicao = models.BooleanField(default=True,
                                                     verbose_name='1ª Refeição')
    data_fim_segunda_refeicao = models.BooleanField(default=True,
                                                    verbose_name='2ª Refeição')
    data_fim_terceira_refeicao = models.BooleanField(default=True,
                                                     verbose_name='3ª Refeição')

    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} / {}'.format(self.user, self.semana)

    def validate_unique(self, exclude=None):
        try:
            super(AlimentacaoMarcacoesSemanais, self).validate_unique()
        except ValidationError as e:
            raise ValidationError("Já efetuou marcação nesta data!")


auditlog.register(AlimentacaoMarcacoesSemanais)


# Marcação de Refeições - Coletivo

class AlimentacaoMarcacoesSemanaisColetivas(models.Model):
    class Meta:
        ordering = ['semana']
        verbose_name = 'Marcação de Refeição Semanal - Coletivo'
        verbose_name_plural = 'Marcação de Refeições Semanais - Coletivas'

    user = models.ForeignKey(User, related_name='alimentacao_marcacoes_semanais_coletivas', on_delete=models.CASCADE)
    semana = models.ForeignKey(AlimentacaoSemanas, on_delete=models.CASCADE)

    data_inicio_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                verbose_name='1ª Refeição')
    data_inicio_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                               verbose_name='2ª Refeição')
    data_inicio_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                verbose_name='3ª Refeição')
    data_inicio_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    data_inicio_mais_um_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                        verbose_name='1ª Refeição')
    data_inicio_mais_um_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                       verbose_name='2ª Refeição')
    data_inicio_mais_um_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                        verbose_name='3ª Refeição')
    data_inicio_mais_um_observacoes = models.CharField(max_length=255, null=True, blank=True,
                                                       verbose_name='Observações')

    data_inicio_mais_dois_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                          verbose_name='1ª Refeição')
    data_inicio_mais_dois_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                         verbose_name='2ª Refeição')
    data_inicio_mais_dois_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                          verbose_name='3ª Refeição')
    data_inicio_mais_dois_observacoes = models.CharField(max_length=255, null=True, blank=True,
                                                         verbose_name='Observações')

    data_inicio_mais_tres_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                          verbose_name='1ª Refeição')
    data_inicio_mais_tres_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                         verbose_name='2ª Refeição')
    data_inicio_mais_tres_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                          verbose_name='3ª Refeição')
    data_inicio_mais_tres_observacoes = models.CharField(max_length=255, null=True, blank=True,
                                                         verbose_name='Observações')

    data_inicio_mais_quatro_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                            verbose_name='1ª Refeição')
    data_inicio_mais_quatro_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                           verbose_name='2ª Refeição')
    data_inicio_mais_quatro_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                            verbose_name='3ª Refeição')
    data_inicio_mais_quatro_observacoes = models.CharField(max_length=255, null=True, blank=True,
                                                           verbose_name='Observações')

    data_inicio_mais_cinco_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                           verbose_name='1ª Refeição')
    data_inicio_mais_cinco_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                          verbose_name='2ª Refeição')
    data_inicio_mais_cinco_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                                           verbose_name='3ª Refeição')
    data_inicio_mais_cinco_observacoes = models.CharField(max_length=255, null=True, blank=True,
                                                          verbose_name='Observações')

    data_fim_primeira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                             verbose_name='1ª Refeição')
    data_fim_segunda_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                            verbose_name='2ª Refeição')
    data_fim_terceira_refeicao = models.PositiveIntegerField(blank=True, null=True, default=0,
                                                             verbose_name='3ª Refeição')
    data_fim_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} / {}'.format(self.user, self.semana)


auditlog.register(AlimentacaoMarcacoesSemanaisColetivas)
