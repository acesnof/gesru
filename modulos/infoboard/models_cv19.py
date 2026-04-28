import os
from datetime import date
from datetime import timedelta
from auditlog.registry import auditlog
from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from modulos.administracao.models import *
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal
import datetime
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta, date, datetime
from dateutil.relativedelta import relativedelta
from django.db.models import Sum
from django.db import models

from django.contrib.auth.models import User
from PIL import Image


class CV19_SituacaoEfetivos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Situação de Efetivo'
        verbose_name_plural = 'CV19 - Situação de Efetivo'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    nr_oficiais_existencias = models.PositiveIntegerField(null=True, blank=False, verbose_name='Oficiais - Existências')
    nr_sargentos_existencias = models.PositiveIntegerField(null=True, blank=False,
                                                           verbose_name='Sargentos - Existências')
    nr_pracas_existencias = models.PositiveIntegerField(null=True, blank=False, verbose_name='Praças - Existências')
    nr_civis_existencias = models.PositiveIntegerField(null=True, blank=False, verbose_name='Civis - Existências')
    nr_oficiais_cv19 = models.PositiveIntegerField(null=True, blank=False,
                                                   verbose_name='Oficiais - Indisponíveis - COVID-19')
    nr_sargentos_cv19 = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Sargentos - Indisponíveis - COVID-19')
    nr_pracas_cv19 = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Praças - Indisponíveis - COVID-19')
    nr_civis_cv19 = models.PositiveIntegerField(null=True, blank=False, verbose_name='Civis - Indisponíveis - COVID-19')
    nr_oficiais_dl10a = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Oficiais - Indisponíveis - DL n.º10/2020')
    nr_sargentos_dl10a = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Sargentos - Indisponíveis - DL n.º10/2020')
    nr_pracas_dl10a = models.PositiveIntegerField(null=True, blank=False,
                                                  verbose_name='Praças - Indisponíveis - DL n.º10/2020')
    nr_civis_dl10a = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Civis - Indisponíveis - DL n.º10/2020')
    nr_oficiais_licenca = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Oficiais - Indisponíveis - Licença')
    nr_sargentos_licenca = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Sargentos - Indisponíveis - Licença')
    nr_pracas_licenca = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Praças - Indisponíveis - Licença')
    nr_civis_licenca = models.PositiveIntegerField(null=True, blank=False,
                                                   verbose_name='Civis - Indisponíveis - Licença')
    nr_oficiais_diligencia = models.PositiveIntegerField(null=True, blank=False,
                                                         verbose_name='Oficiais - Indisponíveis - Diligência')
    nr_sargentos_diligencia = models.PositiveIntegerField(null=True, blank=False,
                                                          verbose_name='Sargentos - Indisponíveis - Diligência')
    nr_pracas_diligencia = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Praças - Indisponíveis - Diligência')
    nr_civis_diligencia = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Civis - Indisponíveis - Diligência')
    nr_oficiais_disp_ueo = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Oficiais - Disponíveis - U/E/O')
    nr_sargentos_disp_ueo = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Sargentos - Disponíveis - U/E/O')
    nr_pracas_disp_ueo = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Praças - Disponíveis - U/E/O')
    nr_civis_disp_ueo = models.PositiveIntegerField(null=True, blank=False, verbose_name='Civis - Disponíveis - U/E/O')
    nr_oficiais_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Oficiais - Disponíveis - Domicílio')
    nr_sargentos_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                         verbose_name='Sargentos - Disponíveis - Domicílio')
    nr_pracas_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Praças - Disponíveis - Domicílio')
    nr_civis_domicilio = models.PositiveIntegerField(null=True, blank=True,
                                                     verbose_name='Civis - Disponíveis - Domicílio')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_SituacaoEfetivos.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")

    @property
    def oficiais_existencias_perc(self):
        return (self.nr_oficiais_existencias / 40) * 100

    @property
    def oficiais_total_indisponiveis(self):
        return self.nr_oficiais_cv19 + self.nr_oficiais_dl10a + self.nr_oficiais_licenca + self.nr_oficiais_diligencia

    @property
    def oficiais_ind_exist_perc(self):
        a = self.nr_oficiais_existencias
        b = self.nr_oficiais_cv19 + self.nr_oficiais_dl10a + self.nr_oficiais_licenca + self.nr_oficiais_diligencia
        if a > 0:
            return (b / a) * 100
        else:
            return 0

    @property
    def sargentos_existencias_perc(self):
        return (self.nr_sargentos_existencias / 138) * 100

    @property
    def sargentos_total_indisponiveis(self):
        return self.nr_sargentos_cv19 + self.nr_sargentos_dl10a + self.nr_sargentos_licenca + self.nr_sargentos_diligencia

    @property
    def sargentos_ind_exist_perc(self):
        a = self.nr_sargentos_existencias
        b = self.nr_sargentos_cv19 + self.nr_sargentos_dl10a + self.nr_sargentos_licenca + self.nr_sargentos_diligencia
        if a > 0:
            return (b / a) * 100
        else:
            return 0

    @property
    def pracas_existencias_perc(self):
        return (self.nr_pracas_existencias / 258) * 100

    @property
    def pracas_total_indisponiveis(self):
        return self.nr_pracas_cv19 + self.nr_pracas_dl10a + self.nr_pracas_licenca + self.nr_pracas_diligencia

    @property
    def pracas_ind_exist_perc(self):
        a = self.nr_pracas_existencias
        b = self.nr_pracas_cv19 + self.nr_pracas_dl10a + self.nr_pracas_licenca + self.nr_pracas_diligencia
        if a > 0:
            return (b / a) * 100
        else:
            return 0

    @property
    def civis_existencias_perc(self):
        return (self.nr_civis_existencias / 17) * 100

    @property
    def civis_total_indisponiveis(self):
        return self.nr_civis_cv19 + self.nr_civis_dl10a + self.nr_civis_licenca + self.nr_civis_diligencia

    @property
    def civis_ind_exist_perc(self):
        a = self.nr_civis_existencias
        b = self.nr_civis_cv19 + self.nr_civis_dl10a + self.nr_civis_licenca + self.nr_civis_diligencia
        if a > 0:
            return (b / a) * 100
        else:
            return 0

    @property
    def total_existencias(self):
        return self.nr_oficiais_existencias + self.nr_sargentos_existencias + self.nr_pracas_existencias + self.nr_civis_existencias

    @property
    def total_existencias_perc(self):
        return ((
                        self.nr_oficiais_existencias + self.nr_sargentos_existencias + self.nr_pracas_existencias + self.nr_civis_existencias) / 453) * 100

    @property
    def total_cv19(self):
        return self.nr_oficiais_cv19 + self.nr_sargentos_cv19 + self.nr_pracas_cv19 + self.nr_civis_cv19

    @property
    def totla_dl10a(self):
        return self.nr_oficiais_dl10a + self.nr_sargentos_dl10a + self.nr_pracas_dl10a + self.nr_civis_dl10a

    @property
    def total_licenca(self):
        return self.nr_oficiais_licenca + self.nr_sargentos_licenca + self.nr_pracas_licenca + self.nr_civis_licenca

    @property
    def total_diligencia(self):
        return self.nr_oficiais_diligencia + self.nr_sargentos_diligencia + self.nr_pracas_diligencia + self.nr_civis_diligencia

    @property
    def total_indisponiveis(self):
        return self.nr_oficiais_cv19 + self.nr_sargentos_cv19 + self.nr_pracas_cv19 + self.nr_civis_cv19 + self.nr_oficiais_dl10a + self.nr_sargentos_dl10a + self.nr_pracas_dl10a + self.nr_civis_dl10a + self.nr_oficiais_licenca + self.nr_sargentos_licenca + self.nr_pracas_licenca + self.nr_civis_licenca + self.nr_oficiais_diligencia + self.nr_sargentos_diligencia + self.nr_pracas_diligencia + self.nr_civis_diligencia

    @property
    def total_indisponiveis_perc(self):
        a = self.nr_oficiais_existencias + self.nr_sargentos_existencias + self.nr_pracas_existencias + self.nr_civis_existencias
        b = self.nr_oficiais_cv19 + self.nr_sargentos_cv19 + self.nr_pracas_cv19 + self.nr_civis_cv19 + self.nr_oficiais_dl10a + self.nr_sargentos_dl10a + self.nr_pracas_dl10a + self.nr_civis_dl10a + self.nr_oficiais_licenca + self.nr_sargentos_licenca + self.nr_pracas_licenca + self.nr_civis_licenca + self.nr_oficiais_diligencia + self.nr_sargentos_diligencia + self.nr_pracas_diligencia + self.nr_civis_diligencia
        if a > 0:
            return (b / a) * 100
        else:
            return 0

    @property
    def total_disponiveis_ueo(self):
        return self.nr_oficiais_disp_ueo + self.nr_sargentos_disp_ueo + self.nr_pracas_disp_ueo + self.nr_civis_disp_ueo

    @property
    def total_disponiveis_domicilio(self):
        return self.nr_oficiais_domicilio + self.nr_sargentos_domicilio + self.nr_pracas_domicilio + self.nr_civis_domicilio


auditlog.register(CV19_SituacaoEfetivos)


class CV19_Reforcos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Reforço'
        verbose_name_plural = 'CV19 - Reforços'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    nr_oficiais = models.PositiveIntegerField(null=True, blank=False, verbose_name='Oficiais')
    nr_sargentos = models.PositiveIntegerField(null=True, blank=False, verbose_name='Sargentos')
    nr_pracas = models.PositiveIntegerField(null=True, blank=False, verbose_name='Praças')
    nr_civis = models.PositiveIntegerField(null=True, blank=False, verbose_name='Civis')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_Reforcos.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_Reforcos)


class CV19_Cedencias(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Cedência'
        verbose_name_plural = 'CV19 - Cedências'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    nr_oficiais = models.PositiveIntegerField(null=True, blank=False, verbose_name='Oficiais')
    nr_sargentos = models.PositiveIntegerField(null=True, blank=False, verbose_name='Sargentos')
    nr_pracas = models.PositiveIntegerField(null=True, blank=False, verbose_name='Praças')
    nr_civis = models.PositiveIntegerField(null=True, blank=False, verbose_name='Civis')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_Cedencias.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_Cedencias)


class CV19_SituacaoCondutores(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Situação de Condutor'
        verbose_name_plural = 'CV19 - Situação de Condutores'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    nr_cat_b_ueo = models.PositiveIntegerField(null=True, blank=False,
                                               verbose_name='Condutores Cat B - Disponíveis na U/E/O')
    nr_cat_c_ueo = models.PositiveIntegerField(null=True, blank=False,
                                               verbose_name='Condutores Cat C - Disponíveis na U/E/O')
    nr_cat_c_e_ueo = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Condutores Cat C+E - Disponíveis na U/E/O')
    nr_cat_d_ueo = models.PositiveIntegerField(null=True, blank=False,
                                               verbose_name='Condutores Cat D - Disponíveis na U/E/O')
    nr_cat_adr_ueo = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Condutores ADR - Disponíveis na U/E/O')
    nr_cat_b_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Condutores Cat B - Disponíveis no Domicílio')
    nr_cat_c_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Condutores Cat C - Disponíveisno Domicílio')
    nr_cat_c_e_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Condutores Cat C+E - Disponíveisno Domicílio')
    nr_cat_d_domicilio = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Condutores Cat D - Disponíveisno Domicílio')
    nr_cat_adr_domicilio = models.PositiveIntegerField(null=True, blank=True,
                                                       verbose_name='Condutores ADR - Disponíveisno Domicílio')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_SituacaoCondutores.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_SituacaoCondutores)


class CV19_Existencias(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Existência'
        verbose_name_plural = 'CV19 - Existências'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')

    nr_disp_aloj = models.PositiveIntegerField(null=True, blank=False, verbose_name='Disponibilidade de Alojamento')
    nr_d_disp_aloj = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Disponível - Disponibilidade de Alojamento')
    carac_disp_aloj = models.CharField(max_length=255, null=True, blank=True,
                                       verbose_name='Disponibilidade de Alojamento - Características')

    nr_disp_camas_cmp = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Disponibilidade de Almofadas')
    nr_d_disp_camas_cmp = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponível - Disponibilidade de Almofadas')
    carac_disp_camas_cmp = models.CharField(max_length=255, null=True, blank=True,
                                            verbose_name='Disponibilidade de Almofadas - Características')

    nr_tendas_op = models.PositiveIntegerField(null=True, blank=False,
                                               verbose_name='Disponibilidade de Viaturas - TP23/TP27')
    nr_d_tendas_op = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Disponibilidade de Viaturas - TP23/TP27')
    carac_tendas_op = models.CharField(max_length=255, null=True, blank=True,
                                       verbose_name='Disponibilidade de Viaturas - TP23/TP27 - Características')

    nr_disp_saco_cama = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Disponibilidade de Sacos de Cama')
    nr_d_disp_saco_cama = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponível - Disponibilidade de Sacos de Cama')
    carac_disp_saco_cama = models.CharField(max_length=255, null=True, blank=True,
                                            verbose_name='Disponibilidade de Sacos de Cama - Características')

    nr_disp_cobertores = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Disponibilidade de Cobertores')
    nr_d_disp_cobertores = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Disponível - Disponibilidade de Cobertores')
    carac_disp_cobertores = models.CharField(max_length=255, null=True, blank=True,
                                             verbose_name='Disponibilidade de Cobertores - Características')

    nr_disp_viat_admin = models.PositiveIntegerField(null=True, blank=False,
                                                     verbose_name='Disponibilidade de Viaturas - TP7/TP8')
    nr_d_disp_viat_admin = models.PositiveIntegerField(null=True, blank=False,
                                                       verbose_name='Disponível - Disponibilidade de Viaturas - TP7/TP8')
    carac_disp_viat_admin = models.CharField(max_length=255, null=True, blank=True,
                                             verbose_name='Disponibilidade de Viaturas - TP7/TP8 - Características')

    nr_disp_viat_tp = models.PositiveIntegerField(null=True, blank=False,
                                                  verbose_name='Disponibilidade de Viaturas - Ambulância (TT e Citadina)')
    nr_d_disp_viat_tp = models.PositiveIntegerField(null=True, blank=False,
                                                    verbose_name='Disponível - Disponibilidade de Viaturas - Ambulância (TT e Citadina)')
    carac_disp_viat_tp = models.CharField(max_length=255, null=True, blank=True,
                                          verbose_name='Disponibilidade de Viaturas - Ambulância (TT e Citadina) - Características')

    nr_disp_viat_tc_lig = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Ligeira')
    nr_d_disp_viat_tc_lig = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Disponível - Disponibilidade de Viaturas - Tácticas Carga - Ligeira')
    carac_disp_viat_tc_lig = models.CharField(max_length=255, null=True, blank=True,
                                              verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Ligeira - Características')

    nr_disp_viat_tc_med = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Média')
    nr_d_disp_viat_tc_med = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Disponível - Disponibilidade de Viaturas - Tácticas Carga - Média')
    carac_disp_viat_tc_med = models.CharField(max_length=255, null=True, blank=True,
                                              verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Média - Características')

    nr_disp_viat_tc_pes = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Pesada')
    nr_d_disp_viat_tc_pes = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Disponível - Disponibilidade de Viaturas - Tácticas Carga - Pesada')
    carac_disp_viat_tc_pes = models.CharField(max_length=255, null=True, blank=True,
                                              verbose_name='Disponibilidade de Viaturas - Tácticas Carga - Pesada - Características')

    nr_disp_geradores = models.PositiveIntegerField(null=True, blank=False, verbose_name='Disponibilidade de Geradores')
    nr_d_disp_geradores = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponível - Disponibilidade de Geradores')
    carac_disp_geradores = models.CharField(max_length=255, null=True, blank=True,
                                            verbose_name='Disponibilidade de Geradores - Características')

    nr_disp_cozinha_cmp = models.PositiveIntegerField(null=True, blank=False,
                                                      verbose_name='Disponibilidade de TP50/TP55')
    nr_d_disp_cozinha_cmp = models.PositiveIntegerField(null=True, blank=False,
                                                        verbose_name='Disponível - Disponibilidade de TP50/TP55')
    carac_disp_cozinha_cmp = models.CharField(max_length=255, null=True, blank=True,
                                              verbose_name='Disponibilidade de TP50/TP55 - Características')

    nr_tendas_v_op = models.PositiveIntegerField(null=True, blank=False,
                                                 verbose_name='Disponibilidade de Tendas - TP23/TP27')
    nr_d_tendas_v_op = models.PositiveIntegerField(null=True, blank=False,
                                                   verbose_name='Disponível - Disponibilidade de Tendas')
    carac_tendas_v_op = models.CharField(max_length=255, null=True, blank=True,
                                         verbose_name='Disponibilidade de Tendas - Características')

    dos_cl1_def = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Cl1 - Def.')
    dos_cl1_disp = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Cl1 - Disp.')
    dos_w = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Gar1,5l')
    dos_emergencia_def = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Emergência - Def.')
    dos_emergencia_disp = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Emergência - Disp.')
    dos_cl3_gasoleo = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Cl3 - Gasóleo')
    dos_cl3_gas_def = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Cl3 - Gás - Def.')
    dos_cl3_gas_disp = models.PositiveIntegerField(null=True, blank=False, verbose_name='DOS - Cl3 - Gás - Disp.')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_Existencias.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_Existencias)


class CV19_RecursosEmpenhados(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Recurso Empenhado'
        verbose_name_plural = 'CV19 - Recursos Empenhados'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')

    entidade_apoiada = models.CharField(max_length=255, null=True, blank=True, verbose_name='Entidade Apoiada')
    efetivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Efetivo')
    local = models.CharField(max_length=255, null=True, blank=True, verbose_name='Local')
    ueo_apoiante = models.CharField(max_length=255, null=True, blank=True, verbose_name='U/E/O Apoiante')
    tipo_apoio = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo de Apoio')

    nr_racao_combate = models.PositiveIntegerField(null=True, blank=False, verbose_name='Raçao de Combate')
    nr_tendas = models.PositiveIntegerField(null=True, blank=False, verbose_name='Tendas')
    nr_burros_mato = models.PositiveIntegerField(null=True, blank=False, verbose_name='Burros do Mato')
    nr_camas = models.PositiveIntegerField(null=True, blank=False, verbose_name='Camas')
    nr_sacos_cama = models.PositiveIntegerField(null=True, blank=False, verbose_name='Sacos Cama')
    nr_mat_cl_8 = models.PositiveIntegerField(null=True, blank=False, verbose_name='Mat CL VIII')
    nr_viaturas = models.PositiveIntegerField(null=True, blank=False, verbose_name='Viaturas')

    def __str__(self):
        return '{}'.format(self.data_hora)


auditlog.register(CV19_RecursosEmpenhados)


# CASERNAS

class CV19_Camas(models.Model):
    CASERNAS = (
        ("M", "M"),
        ("F", "F"),
    )

    class Meta:
        ordering = ['caserna', 'nr_cama']
        verbose_name = 'CV19 - Cama'
        verbose_name_plural = 'CV19 - Camas'

    caserna = models.CharField(max_length=255, choices=CASERNAS, null=True, blank=True, verbose_name='Caserna')
    nr_cama = models.PositiveIntegerField(null=True, blank=False, verbose_name='N.º da Cama')
    designacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação')

    def __str__(self):
        return '{}{}'.format(self.caserna, self.nr_cama)


auditlog.register(CV19_Camas)


class CV19_ServicoCasernas(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Serviço/Reserva Casernas'
        verbose_name_plural = 'CV19 - Serviço/Reserva Casernas'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    nr_oficiais = models.PositiveIntegerField(null=True, blank=True, verbose_name='Oficiais')
    nr_sargentos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sargentos')
    nr_pracas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Praças')
    nr_civis = models.PositiveIntegerField(null=True, blank=True, verbose_name='Civis')
    nr_oficiais_reserva = models.PositiveIntegerField(null=True, blank=True, verbose_name='Oficiais')
    nr_sargentos_reserva = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sargentos')
    nr_pracas_reserva = models.PositiveIntegerField(null=True, blank=True, verbose_name='Praças')
    nr_civis_reserva = models.PositiveIntegerField(null=True, blank=True, verbose_name='Civis')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_ServicoCasernas.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_ServicoCasernas)


class CV19_MaterialClasseVIII(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Material Classe VIII'
        verbose_name_plural = 'CV19 - Materiais Classe VIII'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')

    nr_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sacos de res. hospitalares')
    nr_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de presept')
    nr_alcool_70 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Álcool etílico 70%')

    nr_con_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_con_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_con_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_con_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_con_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_con_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_con_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_con_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_con_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True,
                                                           verbose_name='Sacos de res. hospitalares')
    nr_con_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_con_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de presept')
    nr_con_alcool_70 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Álcool etílico 70%')

    nr_rec_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_rec_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_rec_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_rec_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_rec_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_rec_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_rec_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_rec_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_rec_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True,
                                                           verbose_name='Sacos de res. hospitalares')
    nr_rec_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_rec_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de presept')
    nr_rec_alcool_70 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Álcool etílico 70%')

    nr_me_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_me_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_me_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_me_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_me_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_me_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_me_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_me_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_me_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True,
                                                          verbose_name='Sacos de res. hospitalares')
    nr_me_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_me_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de Presept')

    nr_me_con_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_me_con_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_me_con_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_me_con_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_me_con_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_me_con_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_me_con_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_me_con_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_me_con_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True,
                                                              verbose_name='Sacos de res. hospitalares')
    nr_me_con_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_me_con_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de Presept')

    nr_me_rec_luvas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Luvas nitrilo')
    nr_me_rec_masc_cirug = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras cirúrgicas')
    nr_me_rec_masc_ffp2 = models.PositiveIntegerField(null=True, blank=True, verbose_name='Máscaras P2 ou P3')
    nr_me_rec_prot_botas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sobrebotas')
    nr_me_rec_batas_desc = models.PositiveIntegerField(null=True, blank=True, verbose_name='Batas')
    nr_me_rec_toucas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Toucas')
    nr_me_rec_oculos = models.PositiveIntegerField(null=True, blank=True, verbose_name='Óculos/Viseiras')
    nr_me_rec_desinf_500ml = models.PositiveIntegerField(null=True, blank=True, verbose_name='Desinfetante 500ml')
    nr_me_rec_sacos_res_hosp_t3 = models.PositiveIntegerField(null=True, blank=True,
                                                              verbose_name='Sacos de res. hospitalares')
    nr_me_rec_compressas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Compressas')
    nr_me_rec_pastilhas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Pastilhas de Presept')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def dos_nr_luvas(self):
        return (self.nr_luvas / 22440) * 30

    def dos_nr_masc_cirug(self):
        return (self.nr_masc_cirug / 2420) * 30

    def dos_nr_masc_ffp2(self):
        return (self.nr_masc_ffp2 / 4617) * 30

    def dos_nr_prot_botas(self):
        return (self.nr_prot_botas / 665) * 30

    def dos_nr_batas_desc(self):
        return (self.nr_batas_desc / 943) * 30

    def dos_nr_toucas(self):
        return (self.nr_toucas / 317) * 30

    def dos_nr_oculos(self):
        return (self.nr_oculos / 713) * 30

    def dos_nr_desinf_500ml(self):
        return (self.nr_desinf_500ml / 55) * 30

    def dos_nr_sacos_res_hosp_t3(self):
        return (self.nr_sacos_res_hosp_t3 / 233) * 30

    def dos_nr_compressas(self):
        return (self.nr_compressas / 700) * 30

    def dos_nr_pastilhas(self):
        return (self.nr_pastilhas / 504) * 30

    def dos_nr_alcool_70(self):
        return (self.nr_alcool_70 / 5) * 30

    def dos_nr_me_luvas(self):
        return (self.nr_me_luvas / 700) * 30

    def dos_nr_me_masc_cirug(self):
        return (self.nr_me_masc_cirug / 300) * 30

    def dos_nr_me_masc_ffp2(self):
        return (self.nr_me_masc_ffp2 / 83) * 30

    def dos_nr_me_prot_botas(self):
        return (self.nr_me_prot_botas / 5) * 30

    def dos_nr_me_batas_desc(self):
        return (self.nr_me_batas_desc / 5) * 30

    def dos_nr_me_toucas(self):
        return (self.nr_me_toucas / 1) * 30

    def dos_nr_me_oculos(self):
        return (self.nr_me_oculos / 1) * 30

    def dos_nr_me_desinf_500ml(self):
        return (self.nr_me_desinf_500ml / 25) * 30

    def dos_nr_me_sacos_res_hosp_t3(self):
        return (self.nr_me_sacos_res_hosp_t3 / 7) * 30

    def dos_nr_me_compressas(self):
        return (self.nr_me_compressas / 100) * 30

    def dos_nr_me_pastilhas(self):
        return (self.nr_me_pastilhas / 100) * 30

    def td_nr_luvas(self):
        return self.nr_luvas + self.nr_me_luvas

    def td_nr_masc_cirug(self):
        return self.nr_masc_cirug + self.nr_me_masc_cirug

    def td_nr_masc_ffp2(self):
        return self.nr_masc_ffp2 + self.nr_me_masc_ffp2

    def td_nr_prot_botas(self):
        return self.nr_prot_botas + self.nr_me_prot_botas

    def td_nr_batas_desc(self):
        return self.nr_batas_desc + self.nr_me_batas_desc

    def td_nr_toucas(self):
        return self.nr_toucas + self.nr_me_toucas

    def td_nr_oculos(self):
        return self.nr_oculos + self.nr_me_oculos

    def td_nr_desinf_500ml(self):
        return self.nr_desinf_500ml + self.nr_me_desinf_500ml

    def td_nr_sacos_res_hosp_t3(self):
        return self.nr_sacos_res_hosp_t3 + self.nr_me_sacos_res_hosp_t3

    def td_nr_compressas(self):
        return self.nr_compressas + self.nr_me_compressas

    def td_nr_pastilhas(self):
        return self.nr_pastilhas + self.nr_me_pastilhas

    def td_nr_alcool_70(self):
        return self.nr_alcool_70

    def clean(self):
        if CV19_MaterialClasseVIII.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_MaterialClasseVIII)


class CV19_Empenhamentos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Empenhamento'
        verbose_name_plural = 'CV19 - Empenhamentos'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data Início')
    data_hora_fim = models.DateTimeField(blank=True, null=True, verbose_name='Data Fim')
    empenhamento = models.CharField(max_length=255, null=True, blank=True, verbose_name='Empenhamento')
    empenhados = models.CharField(max_length=255, null=True, blank=True, verbose_name='Empenhados')
    destino = models.CharField(max_length=255, null=True, blank=True, verbose_name='Destino')

    def __str__(self):
        return '{}'.format(self.data_hora)


auditlog.register(CV19_Empenhamentos)


class CV19_POC(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - POC'
        verbose_name_plural = 'CV19 - POC'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')
    poc1_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC1')
    poc2_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC2')
    poc3_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC3')
    poc4_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC4')
    poc5_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC5')
    poc6_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC6')
    poc7_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC7')
    poc8_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC8')
    poc9_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC9')
    poc10_identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação POC10')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_POC.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_POC)


# CAM


# POSTOS
class CV19_Postos(models.Model):
    ORIGEM = (
        ("Exército", "Exército"),
        ("FAérea", "FAérea"),
        ("Marinha", "Marinha"),
        ("GNR", "GNR"),
        ("PSP", "PSP"),
        ("GP", "GP"),
        ("Civil-SNS", "Civil-SNS"),
    )

    class Meta:
        ordering = ['origem', 'ordem']
        verbose_name = 'CV19 - Ocupação - Posto'
        verbose_name_plural = 'CV19 - Ocupações - Postos'

    origem = models.CharField(max_length=255, choices=ORIGEM, null=True, blank=True, verbose_name='Origem')
    posto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Posto')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    ordem = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem')

    def __str__(self):
        return '{}'.format(self.posto)


auditlog.register(CV19_Postos)


# CASERNAS
class CV19_CamasOcupacoes(models.Model):
    ORIGEM = (
        ("Exército", "Exército"),
        ("FAérea", "FAérea"),
        ("Marinha", "Marinha"),
        ("GNR", "GNR"),
        ("PSP", "PSP"),
        ("GP", "GP"),
        ("Civil-SNS", "Civil-SNS"),
    )
    GENERO = (
        ("M", "M"),
        ("F", "F"),
    )

    class Meta:
        ordering = ['cama__designacao', 'data_hora_inicio']
        verbose_name = 'CV19 - Ocupação'
        verbose_name_plural = 'CV19 - Ocupações'

    cama = models.ForeignKey(CV19_Camas, blank=False, null=True, verbose_name='Cama', on_delete=models.CASCADE)
    data_hora_inicio = models.DateTimeField(blank=False, null=True, verbose_name='Data Início')
    data_hora_fim = models.DateTimeField(blank=False, null=True, verbose_name='Data Fim (colocar uma previsão)')
    origem = models.CharField(max_length=255, blank=True, null=True, verbose_name='Origem')
    posto = models.ForeignKey(CV19_Postos, blank=True, null=True, verbose_name='Posto', on_delete=models.CASCADE)
    nome = models.CharField(max_length=255, blank=False, null=True, verbose_name='Identificação')
    genero = models.CharField(max_length=255, choices=GENERO, null=True, blank=True, verbose_name='Género')
    idade = models.PositiveIntegerField(blank=True, null=True, verbose_name='Idade')

    def __str__(self):
        return '{} - {}/{} - {}'.format(self.cama, self.data_hora_inicio, self.data_hora_fim, self.nome)

    def terminou(self):
        a = self.data_hora_fim
        b = timezone.now()
        if a < b:
            return True
        else:
            return False

    @property
    def dias_internamento(self):
        agora = timezone.now().date()
        inicio_internamento = self.data_hora_inicio.date()
        fim_internamento = self.data_hora_fim.date()

        if fim_internamento < agora:
            dias_internamento = fim_internamento - inicio_internamento
        else:
            dias_internamento = agora - inicio_internamento

        return dias_internamento.days

    def clean(self):
        data_hora_inicio = self.data_hora_inicio
        data_hora_fim = self.data_hora_fim

        if data_hora_inicio > data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser maior que a Data/Hora de fim!")
        else:

            if CV19_CamasOcupacoes.objects.exclude(id=self.id).filter(cama_id=self.cama_id).filter(

                    Q(data_hora_inicio__gte=self.data_hora_inicio, data_hora_fim__lt=self.data_hora_fim) | Q(
                        data_hora_fim__gt=self.data_hora_inicio, data_hora_fim__lte=self.data_hora_fim) | Q(
                        data_hora_inicio__lt=self.data_hora_fim, data_hora_fim__gt=self.data_hora_fim) | Q(
                        data_hora_inicio__lt=self.data_hora_inicio, data_hora_fim__gt=self.data_hora_inicio)

            ).exists():
                raise ValidationError("Já existem uma ocupação marcada nessa(s) data(s)!")


auditlog.register(CV19_CamasOcupacoes)


class CV19_ServicoCAM(models.Model):
    CH_SVC = (
        ("Maj Curado | 912569254", "Maj Curado | 912569254"),
    )
    ENFERM = (
        ("Ten TS Flores | 967851040", "Ten TS Flores | 967851040"),
        ("Ten TS Maravilha | 969349497", "Ten TS Maravilha | 969349497"),
        ("Ten TS Lebreiro | 919333696", "Ten TS Lebreiro | 919333696"),
        ("2Ten TS Westermann | 962781256", "2Ten TS Westermann | 962781256"),
    )
    SOCORR = (
        ("1Cabo Luís Pereira | 912757818", "1Cb Luís Pereira | 912757818"),
        ("2Cabo Ferreira | 931140797", "2Cabo Ferreira | 931140797"),
        ("Sold Luís | 901196938", "Sold Luís | 901196938"),
        ("Sold Nuno Pereira | 931991468", "Sold Nuno Pereira | 931991468"),
        ("Sold Vieira | 919186927", "Sold Vieira | 919186927"),
        ("Sold Freitas | 913678867", "Sold Freitas | 913678867"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Serviço CAM'
        verbose_name_plural = 'CV19 - Serviço CAM'

    data_hora = models.DateTimeField(blank=False, null=True, verbose_name='Data')

    check_chefe_servico_a = models.BooleanField(null=True, blank=True)
    chefe_servico_a = models.CharField(max_length=255, choices=CH_SVC, null=True, blank=True,
                                       verbose_name='Chefe do CAM')

    check_enfermeiro_a = models.BooleanField(null=True, blank=True)
    enfermeiro_a = models.CharField(max_length=255, null=True, blank=True, verbose_name='Enfermeiro A')
    check_enfermeiro_b = models.BooleanField(null=True, blank=True)
    enfermeiro_b = models.CharField(max_length=255, null=True, blank=True, verbose_name='Enfermeiro B')
    check_enfermeiro_c = models.BooleanField(null=True, blank=True)
    enfermeiro_c = models.CharField(max_length=255, null=True, blank=True, verbose_name='Enfermeiro C')
    check_enfermeiro_d = models.BooleanField(null=True, blank=True)
    enfermeiro_d = models.CharField(max_length=255, null=True, blank=True, verbose_name='Enfermeiro D')

    check_socorrista_a = models.BooleanField(null=True, blank=True)
    socorrista_a = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista A')
    check_socorrista_b = models.BooleanField(null=True, blank=True)
    socorrista_b = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista B')
    check_socorrista_c = models.BooleanField(null=True, blank=True)
    socorrista_c = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista C')
    check_socorrista_d = models.BooleanField(null=True, blank=True)
    socorrista_d = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista D')
    check_socorrista_e = models.BooleanField(null=True, blank=True)
    socorrista_e = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista E')
    check_socorrista_f = models.BooleanField(null=True, blank=True)
    socorrista_f = models.CharField(max_length=255, null=True, blank=True, verbose_name='Socorrista F')

    def __str__(self):
        return '{}'.format(self.data_hora)

    def clean(self):
        if CV19_ServicoCAM.objects.exclude(id=self.id).filter(
                Q(data_hora__day=self.data_hora.day) & Q(data_hora__month=self.data_hora.month) & Q(
                    data_hora__year=self.data_hora.year)).exists():
            raise ValidationError("Já existem dados gravados nessa data!")


auditlog.register(CV19_POC)


class CV19_Fotos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'CV19 - Foto'
        verbose_name_plural = 'CV19 - Fotos'

    foto = models.ImageField(upload_to='cv19_fotos/', null=True, verbose_name='Foto')
    descricao = models.CharField(max_length=50, null=True, blank=True, verbose_name="Descrição")
    data = models.DateTimeField(auto_now_add=True, null=True, verbose_name='Data')

    def save(self):
        super().save()  # saving image first

        img = Image.open(self.foto.path)  # Open image using self

        if img.height > 1024 or img.width > 768:
            new_img = (1024, 768)
            img.thumbnail(new_img)
            img.save(self.foto.path)  # saving image at the same path


auditlog.register(CV19_Fotos)


class CV19_Relatos(models.Model):
    LOCAL_ISOLAMENTO_SOCIAL = (
        ("Unidade", "Unidade"),
        ("Domicílio ", "Domicílio "),
        ("Outro", "Outro"),
    )

    class Meta:
        ordering = ['-data_suspeita']
        verbose_name = 'CV19 - Relato'
        verbose_name_plural = 'CV19 - Relatos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_relato', on_delete=models.CASCADE)
    distrito = models.ForeignKey(Distritos, null=True, blank=False, verbose_name='Distrito', on_delete=models.SET_NULL)
    data_suspeita = models.DateField(null=True, blank=True, verbose_name='Data da suspeita')
    data_confirmacao = models.DateField(null=True, blank=True, verbose_name='Data da confirmação')
    data_inicio_isolamento_social = models.DateField(null=True, blank=True,
                                                     verbose_name='Data do início do isolamento social')
    local_isolamento_social = models.CharField(max_length=255, null=True, blank=True, choices=LOCAL_ISOLAMENTO_SOCIAL,
                                               verbose_name='Local do isolamento social')
    data_recuperacao = models.DateField(null=True, blank=True, verbose_name='Data da recuperação')
    local_recuperacao = models.CharField(max_length=255, null=True, blank=True,
                                         verbose_name='Local da recuperação')
    data_obito = models.DateField(null=True, blank=True, verbose_name='Data do óbito')
    medidas_tomadas_unidade_militar_civil = models.CharField(max_length=500, null=True, blank=True,
                                                             verbose_name='Medidas tomadas pela unidade, pelo militar/civil')
    observacoes = models.CharField(max_length=5000, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} {} - {}'.format(self.user.pessoa_vinculada_identificacao.posto_categoria_civil.abreviatura,
                                   self.user.pessoa_vinculada.nome, self.data_suspeita)

    def dezembro(self):
        a = 1
        if self.data_suspeita.month == 12 or self.data_confirmacao.month == 12 or self.data_inicio_isolamento_social.month == 12 or self.data_recuperacao.month == 12 or self.data_obito.month == 12:
            return a


auditlog.register(CV19_Relatos)


class CV19_Casos(models.Model):
    CASO = (
        ('Contacto', 'Contacto'),
        ('Suspeito', 'Suspeito'),
        ('Suspeito Validado', 'Suspeito Validado'),
        ('Infirmado', 'Infirmado'),
        ('Confirmado', 'Confirmado'),
        ('Recuperado', 'Recuperado'),
    )
    CASO_LOCAL = (
        ('Domicílio', 'Domicílio'),
        ('Unidade', 'Unidade'),
    )
    SITUACAO_FINAL = (
        ('Levantado Isolamento', 'Levantado Isolamento'),
        ('Retoma Serviço', 'Retoma Serviço'),
        ('Outro', 'Outro'),
    )
    LOCAL_ISOLAMENTO_SOCIAL = (
        ("Unidade", "Unidade"),
        ("Domicílio ", "Domicílio "),
    )
    ALTERACAO = (
        ("", ""),
        ("ALTERAÇÃO DE SITUAÇÃO ", "ALTERAÇÃO DE SITUAÇÃO "),
    )
    INDICACAO_CURSO = (
        ("", ""),
        ("8º CFGCPE", "8º CFGCPE"),
        ("9º CFGCPE", "9º CFGCPE"),
        ("4º CPCB", "4º CPCB"),
        ("IT-E", "IT-E"),
        ("CCNA R&S", "CCNA R&S"),
        ("CCNA-V", "CCNA-Voice"),
        ("MTA-WS", "MTA-WS"),
        ("MTA-SP", "MTA-ShPoint"),
        ("MSC-Pr", "MSC-Praças"),
        ("MOS", "MOfficeSpec"),
        ("Oper525", "Oper525"),
        ("CGSis525", "CGSis525"),
        ("OperBMS", "OperBMS"),
        ("ConfBMS", "ConfBMS"),
        ("OpGE", "OperadorGE"),
        ("FEGE", "FEGE"),
    )
    RAMO = (
        ("Exército", "Exército"),
        ("Força Aérea", "Força Aérea"),
        ("Marinha", "Marinha"),
    )

    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'CV19 - Caso'
        verbose_name_plural = 'CV19 - Casos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_cv19_casos', on_delete=models.CASCADE)
    caso = models.CharField(max_length=255, null=True,  blank=False, choices=CASO, verbose_name='Caso')
    caso_local = models.CharField(max_length=255, null=True, blank=False, choices=CASO_LOCAL, verbose_name='Local')
    data_inicio_caso = models.DateField(null=True, blank=False, verbose_name='Data de início')
    data_fim_caso = models.DateField(null=True, blank=False, verbose_name='Data de fim')
    situacao_final = models.CharField(max_length=255, null=True, blank=True, choices=SITUACAO_FINAL, verbose_name='Situação Final')
    data_situacao_final = models.DateField(null=True, blank=True, verbose_name='Data')
    adicionado = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    indicacao_curso = models.CharField(max_length=255, choices=INDICACAO_CURSO, null=True, blank=True, verbose_name='Curso')
    alteracao = models.CharField(max_length=255, choices=ALTERACAO, null=True, blank=True, verbose_name='Alteração?')
    distrito = models.ForeignKey(Distritos, null=True, blank=True, verbose_name='Distrito', on_delete=models.SET_NULL)
    data_suspeita = models.DateField(null=True, blank=True, verbose_name='Data da suspeita')
    data_confirmacao = models.DateField(null=True, blank=True, verbose_name='Data da confirmação')
    data_inicio_isolamento_social = models.DateField(null=True, blank=True, verbose_name='Data do início do isolamento social')
    local_isolamento_social = models.CharField(max_length=255, null=True, blank=True, choices=LOCAL_ISOLAMENTO_SOCIAL, verbose_name='Local do isolamento social')
    data_recuperacao = models.DateField(null=True, blank=True, verbose_name='Data da recuperação')
    local_recuperacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Local da recuperação')
    medidas_tomadas_unidade_militar_civil = models.CharField(max_length=500, null=True, blank=True, verbose_name='Medidas tomadas pela unidade, pelo militar/civil')
    observacoes = models.CharField(max_length=5000, null=True, blank=True, verbose_name='Observações')
    verificacao_btm = models.BooleanField(null=True, blank=True, verbose_name='Verificado')
    verificacao_sois = models.BooleanField(null=True, blank=True, verbose_name='Verificado')

    link = models.CharField(max_length=5000, null=True, blank=True, verbose_name='Link Epidemiológico')
    data_suspeito_validado = models.DateField(null=True, blank=True, verbose_name='Data do Suspeito Validado')
    data_caso_infirmado = models.DateField(null=True, blank=True, verbose_name='Data do Caso Infirmado')
    data_obito = models.DateField(null=True, blank=True, verbose_name='Data do Óbito')

    def ultimo_caso(self):
        ultimo_caso = CV19_Casos.objects.reverse()[0]
        return ultimo_caso.caso

    def dezembro(self):
        a = 1
        if self.data_suspeita.month == 12 or self.data_confirmacao.month == 12 or self.data_inicio_isolamento_social.month == 12 or self.data_recuperacao.month == 12 or self.data_obito.month == 12:
            return a

    def __str__(self):
        return '{} - {} {}  ({}/{})'.format(self.user, self.caso, self.caso_local, self.data_inicio_caso, self.data_fim_caso)

    def clean(self):
        data_inicio_caso = self.data_inicio_caso
        data_fim_caso = self.data_fim_caso

        # if data_inicio_caso > data_fim_caso:
        #     raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        # else:

        if CV19_Casos.objects.exclude(id=self.id).filter(user_id=self.user_id).filter(

                    Q(data_inicio_caso__gte=self.data_inicio_caso, data_fim_caso__lte=self.data_fim_caso) |
                    Q(data_fim_caso__gte=self.data_inicio_caso, data_fim_caso__lte=self.data_fim_caso) |
                    Q(data_inicio_caso__lte=self.data_fim_caso, data_fim_caso__gte=self.data_fim_caso) |
                    Q(data_inicio_caso__lte=self.data_inicio_caso, data_fim_caso__gte=self.data_inicio_caso)

            ).exists():
                raise ValidationError("Já existe um caso marcado nessas datas!")


auditlog.register(CV19_Casos)
