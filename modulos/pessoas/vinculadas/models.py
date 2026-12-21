# O import * vem primeiro para que os imports explícitos abaixo prevaleçam
# sobre nomes iguais que ele traga. Outros módulos fazem import * deste
# ficheiro, por isso nomes aqui não usados (ex.: File, BytesIO) mantêm-se.
from modulos.pessoas.naovinculadas.models import *

from datetime import datetime, timedelta
from decimal import Decimal
from io import BytesIO

import barcode
from auditlog.signals import post_log
from barcode.writer import ImageWriter
from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.validators import MaxValueValidator, RegexValidator
from django.db import models, router, transaction
from django.db.models import Index, Max, Q
from django.dispatch import receiver
from django.forms import ModelChoiceField
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from modulos.administracao.models import FormandosUEOOrigem
from modulos.anos import anos_aplicacao_choices


class PessoaVinculadaChoiceField(ModelChoiceField):

    def label_from_instance(self, obj):
        # return f'{obj.user.username} - {obj.user.pessoa_vinculada_identificacao.posto_categoria_civil} - {obj.nome} - {obj.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna}'

        identificacao = obj.user.pessoa_vinculada_identificacao
        colocacao = obj.user.pessoa_vinculada_colocacao
        carreira = obj.user.pessoa_vinculada_carreira_qualificacao

        username = obj.user.username
        posto = identificacao.posto_abreviatura
        nome = obj.nome
        subunidade = colocacao.subunidade.abreviatura_interna if colocacao and colocacao.subunidade else ""
        forma_servico = identificacao.forma_prestacao_servico.abreviatura if identificacao.forma_prestacao_servico and identificacao.forma_prestacao_servico.abreviatura != "QP" else ""
        arma_servico = carreira.arma_servico.abreviatura if carreira and carreira.arma_servico else ""

        sufixo = f"{forma_servico} {arma_servico}".strip()
        return f"{username} - {posto} {sufixo if sufixo else ''} - {nome}"


class PessoaVinculada(models.Model):
    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada à Unidade'
        verbose_name_plural = 'Pessoas Vinculadas à Unidade'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada', on_delete=models.CASCADE)
    nome = models.CharField(max_length=200, null=True, verbose_name='Nome completo')
    apelido_em_uso = models.CharField(max_length=20, null=True, verbose_name='Apelido em uso')
    genero = models.ForeignKey(Generos, null=True, verbose_name='Género', on_delete=models.SET_NULL)
    acesso_a_aplicacao = models.BooleanField(default=True, verbose_name='Acesso à aplicação')
    conta_administrativa = models.BooleanField(default=False, verbose_name='Conta administrativa')
    nsap = models.CharField(max_length=10, unique=True, null=True, blank=True, verbose_name='NSAP (N.º Pessoal do SIG)')

    def __str__(self):
        identificacao = self.user.pessoa_vinculada_identificacao
        colocacao = self.user.pessoa_vinculada_colocacao
        carreira = self.user.pessoa_vinculada_carreira_qualificacao

        username = self.user.username
        posto = identificacao.posto_abreviatura
        nome = self.nome
        subunidade = colocacao.subunidade.abreviatura_interna if colocacao and colocacao.subunidade else ""
        forma_servico = identificacao.forma_prestacao_servico.abreviatura if identificacao.forma_prestacao_servico and identificacao.forma_prestacao_servico.abreviatura != "QP" else ""
        arma_servico = carreira.arma_servico.abreviatura if carreira and carreira.arma_servico else ""

        sufixo = f"{forma_servico} {arma_servico}".strip()
        return f"{username} - {posto} {sufixo if sufixo else ''} - {nome}{' - ' + subunidade if subunidade else ''}"

    def get_success_url(self, **kwargs):
        return reverse("profile", kwargs={'pk': self.id})

    # ------------------------------------------------------------------
    # Formatação do nome
    #
    # Exemplo usado em todos os métodos abaixo:
    #   NIM 01508298, SAj, QP, arma Tm, subunidade CCS,
    #   nome 'FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA', apelido 'FONSECA'.
    #
    # Onde aparece a arma (Tm), quem não é QP mostra a forma de prestação
    # de serviço (ex.: RC). Nos métodos que o indicam, os civis não mostram
    # nem forma nem arma.
    # ------------------------------------------------------------------

    def _valor(self, caminho):
        """Segue 'a.b.c' a partir da pessoa. Devolve '' se um passo faltar, for vazio ou der erro."""
        try:
            atual = self
            for atributo in caminho.split('.'):
                atual = getattr(atual, atributo)
                if atual is None:
                    return ''
            return atual or ''
        except Exception:
            return ''

    def _forma_ou_arma(self, civis_sem_forma_arma=True):
        """'Tm' (arma, se QP) ou 'RC' (forma, se não QP); '' para civis quando pedido."""
        if civis_sem_forma_arma and self._valor('user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral') == 'Civil':
            return ''
        forma = self._valor('user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura')
        if forma == 'QP':
            return self._valor('user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura')
        return forma

    @staticmethod
    def _juntar(*partes):
        return ' '.join(p for p in partes if p).strip()

    def _nim(self):
        return self._valor('user.username')

    def _posto(self):
        return self._valor('user.pessoa_vinculada_identificacao.posto_abreviatura')

    def _primeiro_nome(self):
        """'FILIPE'"""
        partes = (self.nome or '').split()
        return partes[0] if partes else ''

    def _primeiro_nome_mais_apelido(self) -> str:
        """'FILIPE FONSECA' (sem repetir se o primeiro nome já for o apelido)"""
        primeiro = self._primeiro_nome()
        apelido = (self.apelido_em_uso or '').strip()
        if primeiro and apelido and primeiro.casefold() == apelido.casefold():
            return primeiro
        return self._juntar(primeiro, apelido)

    def _primeira_letra_mais_apelido(self) -> str:
        """'F. FONSECA'"""
        primeiro = self._primeiro_nome()
        inicial = primeiro[0].upper() + '.' if primeiro else ''
        apelido = (self.apelido_em_uso or '').strip().upper()
        return self._juntar(inicial, apelido)

    def _tem_nome_apelido_e_posto(self):
        return self.nome and self.apelido_em_uso and self.user.pessoa_vinculada_identificacao.posto_categoria_civil

    def nim(self):
        """'01508298'"""
        return '{}'.format(self.user.username)

    @property
    def qualificacao_abreviatura(self):
        """Abreviatura da qualificação conforme a categoria (Oficial/Sargento/Praça) e o regime (QP ou RC/RCE/RV)."""
        identificacao = getattr(self.user, 'pessoa_vinculada_identificacao', None)
        carreira = getattr(self.user, 'pessoa_vinculada_carreira_qualificacao', None)
        forma_servico = getattr(getattr(identificacao, 'forma_prestacao_servico', None), 'abreviatura', '')
        categoria = getattr(getattr(identificacao, 'categoria_militar', None), 'extenso', '')
        categorias = {'Oficial': 'oficial', 'Sargento': 'sargento', 'Praça': 'praca'}
        regimes = {'QP': 'qp', 'RCE': 'rc_rv', 'RC': 'rc_rv', 'RV': 'rc_rv'}
        if carreira is None or categoria not in categorias or forma_servico not in regimes:
            return ''
        qualificacao = getattr(carreira, f'qualificacao_{categorias[categoria]}_{regimes[forma_servico]}')
        return getattr(qualificacao, 'abreviatura', '')

    def nome_apelido_em_uso(self):
        """'FILIPE FONSECA' (sem apelido: o nome completo)"""
        if self.nome and self.apelido_em_uso:
            return '{} {}'.format(self.nome.split()[0], self.apelido_em_uso)
        return '{}'.format(self.nome)

    def nim_posto_nome_apelido_em_uso(self):
        """'01508298 SAj FILIPE FONSECA' (sem apelido ou posto: o nome completo)"""
        if self._tem_nome_apelido_e_posto():
            return '{} {} {} {}'.format(self.user.username, self.user.pessoa_vinculada_identificacao.posto_abreviatura, self.nome.split()[0], self.apelido_em_uso)
        return '{}'.format(self.nome)

    def nim_posto_nome(self):
        """'01508298 SAj FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA' (sem apelido ou posto: o nome completo)"""
        if self._tem_nome_apelido_e_posto():
            return '{} {} {}'.format(self.user.username, self.user.pessoa_vinculada_identificacao.posto_abreviatura, self.nome)
        return '{}'.format(self.nome)

    def posto_nome_apelido_em_uso(self):
        """'SAj FILIPE FONSECA' (sem apelido ou posto: o nome completo)"""
        if self._tem_nome_apelido_e_posto():
            return '{} {} {}'.format(self.user.pessoa_vinculada_identificacao.posto_abreviatura, self.nome.split()[0], self.apelido_em_uso)
        return '{}'.format(self.nome)

    @property
    def nim_posto_forma_arma(self) -> str:
        """'01508298 SAj Tm' (civis sem forma/arma)"""
        return self._juntar(self._nim(), self._posto(), self._forma_ou_arma())

    @property
    def forma_arma_ou_servico(self) -> str:
        """'SAj Tm' (civis sem forma/arma)"""
        return self._juntar(self._posto(), self._forma_ou_arma())

    @property
    def nim_posto_forma_arma_nome(self) -> str:
        """'01508298 SAj Tm FILIPE FONSECA' (civis também mostram forma/arma)"""
        return self._juntar(self._nim(), self._posto(), self._forma_ou_arma(civis_sem_forma_arma=False), self._primeiro_nome_mais_apelido())

    @property
    def nim_posto_forma_arma_nome_abreviado(self) -> str:
        """'01508298 SAj Tm F. FONSECA' (civis também mostram forma/arma)"""
        return self._juntar(self._nim(), self._posto(), self._forma_ou_arma(civis_sem_forma_arma=False), self._primeira_letra_mais_apelido())

    @property
    def posto_forma_arma_nome_abreviado(self) -> str:
        """'SAj Tm F. FONSECA' (civis também mostram forma/arma)"""
        return self._juntar(self._posto(), self._forma_ou_arma(civis_sem_forma_arma=False), self._primeira_letra_mais_apelido())

    @property
    def posto_forma_arma_primeiro_e_ultimo_nome(self) -> str:
        """'SAj Tm FILIPE FONSECA' (civis sem forma/arma)"""
        return self._juntar(self._posto(), self._forma_ou_arma(), self._primeiro_nome(), self._valor('apelido_em_uso'))

    @property
    def nim_posto_forma_arma_primeiro_e_ultimo_nome(self) -> str:
        """'01508298 SAj Tm FILIPE FONSECA' (civis sem forma/arma)"""
        return self._juntar(self._nim(), self._posto(), self._forma_ou_arma(), self._primeiro_nome(), self._valor('apelido_em_uso'))

    @property
    def nim_posto_forma_arma_nome_completo(self) -> str:
        """'01508298 SAj Tm FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA' (civis sem forma/arma)"""
        return f"{self.nim_posto_forma_arma} {self.nome or ''}".strip()

    def identificacao_ordem_servico(self):
        """'01508298 - SAj Tm FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA / CCS' (civis sem forma/arma)"""
        user = self.user
        ident = getattr(user, 'pessoa_vinculada_identificacao', None)
        coloc = getattr(user, 'pessoa_vinculada_colocacao', None)
        carreira = getattr(user, 'pessoa_vinculada_carreira_qualificacao', None)

        nim = user.username if user.username else '----'
        subunidade = (
            coloc.subunidade.abreviatura_interna
            if coloc and coloc.subunidade and coloc.subunidade.abreviatura_interna
            else ''
        )
        if not ident:
            return f'{nim} - {self.nome} / {subunidade}'

        situacao_geral = ident.situacao_geral.situacao_geral if ident.situacao_geral else None
        posto = ident.posto_abreviatura if ident.posto_categoria_civil else ''
        forma = ident.forma_prestacao_servico.abreviatura if ident.forma_prestacao_servico else ''
        arma_servico = carreira.arma_servico.abreviatura if carreira and carreira.arma_servico else ''

        if situacao_geral == 'Militar' and forma == 'QP':
            return f'{nim} - {posto} {arma_servico} {self.nome} / {subunidade}'
        if situacao_geral == 'Militar':
            return f'{nim} - {posto} {forma} {self.nome} / {subunidade}'
        # Civil, ou situação geral desconhecida
        return f'{nim} - {posto} {self.nome} / {subunidade}'

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculada.objects.create(user=instance)
        else:
            instance.pessoa_vinculada.save()


auditlog.register(PessoaVinculada)


# Dados Biográficos

# Identificação

class PessoaVinculadaIdentificacao(models.Model):
    RAMO_CHOICES = (
        ('Marinha', 'Marinha'),
        ('Exército', 'Exército'),
        ('Força Aérea', 'Força Aérea'),
    )

    ramo = models.CharField(max_length=11, choices=RAMO_CHOICES, default='Exército', verbose_name='Ramo')

    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Dados Biográficos - Elemento de Identificação'
        verbose_name_plural = 'Dados Biográficos - Elementos de Identificação'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_identificacao', on_delete=models.CASCADE)
    situacao_geral = models.ForeignKey(SituacoesGerais, null=True, verbose_name='Situação Geral', on_delete=models.SET_NULL)
    situacao_atual = models.ForeignKey(SituacoesAtuais, null=True, blank=False, verbose_name='Situação Atual', on_delete=models.SET_NULL)
    posto_categoria_civil = ChainedForeignKey(PostosCategoriasCivis, chained_field="situacao_geral", chained_model_field="situacao_geral", null=True, blank=False, show_all=False, auto_choose=True, sort=True, verbose_name='Posto/Categoria Civil', on_delete=models.SET_NULL)
    data_posto_categoria_civil = models.DateField(null=True, blank=True, verbose_name='Data de Antiguidade')
    numero_ordem_servico_posto_categoria_civil = models.CharField(max_length=10, null=True, blank=True, verbose_name='Nº da OS')
    classificacao = models.DecimalField(null=True, blank=True, max_digits=5, decimal_places=2, verbose_name='Classificação')
    categoria_militar = ChainedForeignKey(CategoriasMilitares, chained_field="posto_categoria_civil", chained_model_field="postos_categorias_civis", null=True, blank=True, show_all=False, auto_choose=True, sort=True, verbose_name='Categoria', on_delete=models.SET_NULL)
    subcategoria_militar = ChainedForeignKey(SubCategoriasMilitares, chained_field="posto_categoria_civil", chained_model_field="postos_categorias_civis", null=True, blank=True, show_all=False, auto_choose=True, sort=True, verbose_name='SubCategoria', on_delete=models.SET_NULL)
    forma_prestacao_servico = ChainedForeignKey(FormasPrestacaoServico, chained_field="posto_categoria_civil", chained_model_field="postos_categorias_civis", null=True, blank=False, show_all=False, auto_choose=True, sort=True, verbose_name='Forma de Prestação de Serviço', on_delete=models.SET_NULL)
    extensao_posto = ChainedForeignKey(ExtensoesPosto, chained_field="posto_categoria_civil", chained_model_field="postos_categorias_civis", null=True, blank=True, show_all=False, auto_choose=False, sort=True, verbose_name='Extensão Posto', on_delete=models.SET_NULL)
    data_inicio_situacao = models.DateField(null=True, blank=True, verbose_name='Data de Início da Situação')
    data_fim_situacao = models.DateField(null=True, blank=True, verbose_name='Data de Fim da Situação')
    codigo_antiguidade_relativa = models.DecimalField(null=True, blank=False, max_digits=6, decimal_places=3, verbose_name='Código de Antiguidade Relativa')
    numero_ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Nº de Ordem')
    em_formacao = models.BooleanField(default=False, verbose_name='Em formação')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.user)

    def save(self, *args, **kwargs):
        using = kwargs.get('using') or router.db_for_write(type(self), instance=self)
        update_fields = kwargs.get('update_fields')
        guardar_situacao = update_fields is None or bool(
            {'situacao_atual', 'situacao_atual_id'} & set(update_fields)
        )
        with transaction.atomic(using=using):
            super().save(*args, **kwargs)
            if guardar_situacao and self.situacao_atual_id:
                permite_subunidade = SituacoesAtuais.objects.using(using).filter(
                    pk=self.situacao_atual_id, situacao_atual__in=('Ativo', 'Adido')
                ).exists()
                if not permite_subunidade:
                    # Atualiza diretamente para preservar a situação escolhida,
                    # sem interpretar esta limpeza como uma transferência.
                    PessoaVinculadaColocacaoGeral.objects.using(using).filter(
                        user_id=self.user_id
                    ).update(subunidade=None, data_colocacao_subunidade=None)

    def clean(self):
        if PessoaVinculadaIdentificacao.objects.exclude(id=self.id).exclude(numero_ordem__isnull=True).exclude(numero_ordem=0).filter(
                Q(numero_ordem=self.numero_ordem) &
                Q(situacao_atual__situacao_atual="Ativo")
        ).exists():
            raise ValidationError("Já existe este número de ordem!")

    @property
    def posto_abreviatura(self):
        if not self.posto_categoria_civil:
            return ''
        return self.posto_categoria_civil.designacao_para_ramo(self.ramo)

    @property
    def posto_extenso(self):
        if not self.posto_categoria_civil:
            return ''
        return self.posto_categoria_civil.designacao_para_ramo(self.ramo, extenso=True)

    def acesso_a_aplicacao(self):
        return '{}'.format(self.user.pessoa_vinculada.acesso_a_aplicacao)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaIdentificacao.objects.create(user=instance, codigo_antiguidade_relativa='0.00')
        else:
            instance.pessoa_vinculada_identificacao.save()


auditlog.register(PessoaVinculadaIdentificacao)


# Foto
class PessoaVinculadaFoto(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Dados Biográficos - Foto'
        verbose_name_plural = 'Dados Biográficos - Fotos'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_foto', on_delete=models.CASCADE)
    foto = models.FileField(upload_to='img_fotos_pessoas/', blank=True, null=True, verbose_name='Foto')
    foto_lateral = models.FileField(upload_to='img_fotos_pessoas/', blank=True, null=True, verbose_name='Foto Lateral')

    @staticmethod
    def _url_atual(foto):
        if not foto:
            return ''
        url = foto.url
        try:
            versao = foto.storage.get_modified_time(foto.name).timestamp()
        except (OSError, NotImplementedError):
            return url
        return f'{url}{"&" if "?" in url else "?"}v={versao:.6f}'

    @property
    def url_frontal(self):
        return self._url_atual(self.foto)

    @property
    def url_lateral(self):
        return self._url_atual(self.foto_lateral)

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaFoto.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_foto.save()


auditlog.register(PessoaVinculadaFoto)


class PessoaVinculadaFiliacao(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Filiação'
        verbose_name_plural = 'Dados Biográficos - Filiações'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_filiacao',
                                on_delete=models.CASCADE)
    nome_pai = models.CharField(max_length=200, null=True, blank=True, verbose_name='Nome do Pai')
    nome_mae = models.CharField(max_length=200, null=True, blank=True, verbose_name='Nome da Mãe')
    data_nascimento_pai = models.DateField(null=True, blank=True, verbose_name='Data de Nascimento')
    data_nascimento_mae = models.DateField(null=True, blank=True, verbose_name='Data de Nascimento')

    def __str__(self):
        return '{}, {}'.format(self.nome_pai, self.nome_mae)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaFiliacao.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_filiacao.save()


auditlog.register(PessoaVinculadaFiliacao)


class PessoaVinculadaNaturalidade(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Naturalidade'
        verbose_name_plural = 'Dados Biográficos - Naturalidades'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_naturalidade',
                                on_delete=models.CASCADE)
    data_nascimento = models.DateField(null=True, blank=True, verbose_name='Data de Nascimento')
    pais = models.ForeignKey(Paises,
                             null=True,
                             blank=True,
                             verbose_name='País',
                             on_delete=models.SET_NULL)
    posto_consular = ChainedForeignKey(PostosConsulares,
                                       chained_field="pais",
                                       chained_model_field="pais",
                                       null=True,
                                       blank=True,
                                       show_all=False,
                                       auto_choose=True,
                                       sort=True,
                                       verbose_name='Posto Consular',
                                       on_delete=models.SET_NULL)
    distrito = ChainedForeignKey(Distritos,
                                 chained_field="pais",
                                 chained_model_field="pais",
                                 null=True,
                                 blank=True,
                                 show_all=False,
                                 auto_choose=True,
                                 sort=True,
                                 verbose_name='Distrito',
                                 on_delete=models.SET_NULL)
    concelho = ChainedForeignKey(Concelhos,
                                 chained_field="distrito",
                                 chained_model_field="distrito",
                                 null=True,
                                 blank=True,
                                 show_all=False,
                                 auto_choose=True,
                                 sort=True,
                                 verbose_name='Concelho',
                                 on_delete=models.SET_NULL)
    freguesia = ChainedForeignKey(Freguesias,
                                  chained_field="concelho",
                                  chained_model_field="concelho",
                                  null=True,
                                  blank=True,
                                  show_all=False,
                                  auto_choose=True,
                                  sort=True,
                                  verbose_name='Freguesia',
                                  on_delete=models.SET_NULL)

    def __str__(self):
        return '{}, {}'.format(self.data_nascimento, self.pais)

    def idade_atual(self):
        agora = timezone.now()
        if self.data_nascimento != None:
            ano_nascimento = self.data_nascimento.year
            idade = agora.year - ano_nascimento - (
                    [timezone.now().month, timezone.now().day] < [self.data_nascimento.month,
                                                                  self.data_nascimento.day])
            return idade

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaNaturalidade.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_naturalidade.save()


auditlog.register(PessoaVinculadaNaturalidade)


class PessoaVinculadaEstadoCivil(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Estado Civil'
        verbose_name_plural = 'Dados Biográficos - Estados Civis'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_estado_civil',
                                on_delete=models.CASCADE)
    estado_civil = models.ForeignKey(TiposEstadosCivis, null=True, blank=True, verbose_name='Estado Civil',
                                     on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de Início')
    nome_conjuge = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nome do Cônjuge')

    def __str__(self):
        return '{}'.format(self.estado_civil)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaEstadoCivil.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_estado_civil.save()


auditlog.register(PessoaVinculadaEstadoCivil)


class PessoaVinculadaDescendentes(models.Model):
    class Meta:
        ordering = ['-data_nascimento']
        verbose_name = 'Dados Biográficos - Descendente'
        verbose_name_plural = 'Dados Biográficos - Descendentes'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_descendentes', on_delete=models.CASCADE)
    genero = models.ForeignKey(Generos, null=True, blank=True, verbose_name='Género', on_delete=models.CASCADE)
    nome = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nome')
    data_nascimento = models.DateField(null=True, blank=True, verbose_name='Data de Nascimento')
    data_obito = models.DateField(null=True, blank=True, verbose_name='Data de Óbito')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PessoaVinculadaDescendentes)


class PessoaVinculadaResidencia(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Residência'
        verbose_name_plural = 'Dados Biográficos - Residências'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_residencia',
                                on_delete=models.CASCADE)
    distrito = models.ForeignKey(Distritos, null=True, blank=True, verbose_name='Distrito', on_delete=models.CASCADE)
    concelho = ChainedForeignKey(Concelhos,
                                 chained_field="distrito",
                                 chained_model_field="distrito",
                                 null=True,
                                 blank=True,
                                 show_all=False,
                                 auto_choose=True,
                                 sort=True,
                                 verbose_name='Concelho',
                                 on_delete=models.SET_NULL)
    freguesia = ChainedForeignKey(Freguesias,
                                  chained_field="concelho",
                                  chained_model_field="concelho",
                                  null=True,
                                  blank=True,
                                  show_all=False,
                                  auto_choose=True,
                                  sort=True,
                                  verbose_name='Freguesia',
                                  on_delete=models.SET_NULL)
    morada = models.CharField(max_length=200, null=True, blank=True, verbose_name='Morada')
    codigo_postal = models.CharField(max_length=7, null=True, blank=True,
                                     verbose_name='Código Postal (formato: 7 dígitos)')

    def codigo_postal_formatado(self):
        if self.codigo_postal:
            return '{}-{}'.format(self.codigo_postal[:4], self.codigo_postal[-3:])

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaResidencia.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_residencia.save()


auditlog.register(PessoaVinculadaResidencia)


class PessoaVinculadaContactos(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Contacto'
        verbose_name_plural = 'Dados Biográficos - Contactos'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_contactos',
                                on_delete=models.CASCADE)
    email = models.EmailField(max_length=200, null=True, blank=True, verbose_name='Email')
    numero_telefone = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telefone')
    numero_telemovel = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telemóvel')
    emergencia_nome_contatar = models.CharField(max_length=200, null=True, blank=True,
                                                verbose_name='Nome da Pessoa a Contatar')
    emergencia_numero_telefone = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telefone')
    emergencia_numero_telemovel = models.CharField(max_length=200, null=True, blank=True, verbose_name='Telemóvel')
    emergencia_morada = models.CharField(max_length=200, null=True, blank=True, verbose_name='Morada')
    emergencia_codigo_postal = models.CharField(max_length=7, null=True, blank=True,
                                                verbose_name='Código Postal (formato: 7 dígitos)')
    emergencia_localidade = models.ForeignKey(Freguesias, null=True, blank=True, verbose_name='Localidade',
                                              on_delete=models.CASCADE)

    def __str__(self):
        return '{} {} {}'.format(self.email, self.numero_telefone, self.numero_telemovel)

    def emergencia_codigo_postal_formatado(self):
        if self.emergencia_codigo_postal:
            return '{}-{}'.format(self.emergencia_codigo_postal[:4], self.emergencia_codigo_postal[-3:])

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaContactos.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_contactos.save()


auditlog.register(PessoaVinculadaContactos)


class PessoaVinculadaOutrosDados(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Outro Dado'
        verbose_name_plural = 'Dados Biográficos - Outros Dados'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_outros_dados', on_delete=models.CASCADE)
    numero_cartao_cidadao = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº do Cartão Cidadão')
    data_validade_cartao_cidadao = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    numero_identificacao_fiscal = models.CharField(max_length=300, null=True, blank=True, verbose_name='NIF')
    numero_seguranca_social = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº da Segurança Social')
    numero_utente_saude = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº de Utente de Saúde')
    data_validade_bim = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    data_validade_cim = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    numero_adm = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº do Cartão da ADM')
    data_validade_cartao_adm = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    numero_carta_conducao_civil = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº da Carta Condução Civil')
    data_validade_carta_conducao_civil = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    numero_carta_conducao_militar = models.CharField(max_length=300, null=True, blank=True, verbose_name='Nº da Carta Condução Militar')
    data_validade_carta_conducao_militar = models.DateField(null=True, blank=True, verbose_name='Data de Validade')
    numero_identificacao_bancaria = models.CharField(max_length=21, null=True, blank=True, verbose_name='NIB (21 dígitos)')
    chave_movel_digital_valida = models.BooleanField(default=False, verbose_name='Assinatura/Chave Móvel Digital válida')
    fav_assinada = models.BooleanField(default=False, verbose_name='Já assinou pelo menos uma vez uma FAV.')
    email_siammfa = models.EmailField(blank=True, verbose_name='E-mail SIAMMFA')
    compromisso_etica_assinado = models.BooleanField(
        default=False,
        verbose_name='Assinou a declaração de compromisso de tomada de conhecimento do Código de Ética e Conduta do Exército',
    )
    notificacao_nota_apresentacao_assinada = models.BooleanField(
        default=False,
        verbose_name='Assinou a Notificação de tomada de conhecimento do teor da Nota de Apresentação',
    )
    numero_nota_apresentacao = models.CharField(max_length=100, blank=True, verbose_name='N.º Nota')
    registo_criminal_entregue = models.BooleanField(default=False, verbose_name='Já entregou o Registo Criminal')
    autorizacao_rgpd = models.BooleanField(default=False, verbose_name='Autorização RGPD')

    def __str__(self):
        return 'CC: {}'.format(self.numero_cartao_cidadao)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaOutrosDados.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_outros_dados.save()


auditlog.register(PessoaVinculadaOutrosDados)


class PessoaVinculadaFormacaoAcademica(models.Model):
    HABILITACOES = (
        ("", ""),
        ("MENOS DE 4 ANOS DE ESCOLARIDADE", "MENOS DE 4 ANOS DE ESCOLARIDADE"),
        ("4 ANOS DE ESCOLARIDADE (1.º ciclo do ensino básico)", "4 ANOS DE ESCOLARIDADE (1.º ciclo do ensino básico)"),
        ("6 ANOS DE ESCOLARIDADE (2.º ciclo do ensino básico)", "6 ANOS DE ESCOLARIDADE (2.º ciclo do ensino básico)"),
        ("9.º ANO (3.º ciclo do ensino básico)", "9.º ANO (3.º ciclo do ensino básico)"),
        ("11.º ANO", "11.º ANO"),
        ("12.º ANO", "12.º ANO"),
        ("CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível III)", "CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível III)"),
        ("CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível IV)", "CURSO TECNOLÓGICO/PROFISSIONAL/OUTROS (Nível IV)"),
        ("BACHARELATO", "BACHARELATO"),
        ("LICENCIATURA", "LICENCIATURA"),
        ("PÓS-GRADUAÇÃO", "PÓS-GRADUAÇÃO"),
        ("MESTRADO", "MESTRADO"),
        ("DOUTORAMENTO", "DOUTORAMENTO"),
        ("CURSO DE ESPECIALIZAÇÃO TECNOLÓGICA", "CURSO DE ESPECIALIZAÇÃO TECNOLÓGICA"),
        ("HABILITAÇÃO IGNORADA", "HABILITAÇÃO IGNORADA"),
    )

    class Meta:
        ordering = ['user']
        verbose_name = 'Dados Biográficos - Formação Académica'
        verbose_name_plural = 'Dados Biográficos - Formações Académicas'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_formacao_academica', on_delete=models.CASCADE)
    habilitacoes_literarias = models.CharField(max_length=300, choices=HABILITACOES, null=True, blank=True, verbose_name='Habilitações Literárias')
    area = models.CharField(max_length=300, null=True, blank=True, verbose_name='Área')
    estuda = models.BooleanField(default=False, verbose_name='Estuda?')
    estatuto_trabalhador_estudante = models.BooleanField(default=False, verbose_name='Estatuto Trabalhador/Estudante?')
    dispensa_horas = models.BooleanField(default=False, verbose_name='Dispensa de horas?')
    horas_pedidas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Horas pedidas')
    estabelecimento_ensino = models.CharField(max_length=300, null=True, blank=True, verbose_name='Estabelecimento de Ensino')
    curso = models.CharField(max_length=300, null=True, blank=True, verbose_name='Curso')
    via_ensino = models.CharField(max_length=300, null=True, blank=True, verbose_name='Via de Ensino')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaFormacaoAcademica.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_formacao_academica.save()


auditlog.register(PessoaVinculadaFormacaoAcademica)


#  Pessoa Vinculada - Colocação - Geral

class PessoaVinculadaColocacaoGeral(models.Model):
    class Meta:
        ordering = ['subunidade__abreviatura']
        verbose_name = 'Colocação - Geral'
        verbose_name_plural = 'Colocações - Gerais'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_colocacao',
                                on_delete=models.CASCADE)
    unidade_estabelecimento_orgao = models.ForeignKey(UnidadesEstabelecimentosOrgaos,
                                                      null=True,
                                                      blank=False,
                                                      verbose_name='Unidade/Estabelecimento/Orgão',
                                                      on_delete=models.SET_NULL)
    data_colocacao_unidade_estabelecimento_orgao = models.DateField(null=True, blank=True,
                                                                    verbose_name='Data de Colocação na U/E/O')
    ordem_servico_colocacao_unidade_estabelecimento_orgao = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS da Colocação na U/E/O')
    data_colocacao_btm = models.DateField(null=True, blank=True, verbose_name='Data colocação no BTm (se aplicavél)')
    ordem_servico_colocacao_btm = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS da Colocação no BTm')
    subunidade = models.ForeignKey(Subunidades, null=True, blank=True, verbose_name='Subunidade', related_name='subunidade', on_delete=models.SET_NULL)
    cmd_seccmd = models.BooleanField(default=False, verbose_name='Não Orgânico')
    data_colocacao_subunidade = models.DateField(null=True, blank=True, verbose_name='Data de Colocação na Subunidade')
    ordem_servico_colocacao_subunidade = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS da Colocação na Subunidade')
    gmp = models.ForeignKey(GMP, null=True, blank=True, verbose_name='GMP', on_delete=models.SET_NULL)
    agps = models.ForeignKey(AGPS, null=True, blank=True, verbose_name='AGPSP', on_delete=models.SET_NULL)
    cenge = models.BooleanField(default=False, verbose_name='CenGE')
    compge_cmd_seccmd = models.BooleanField(default=False, verbose_name='Comando/Secção de Comando')
    compge_pel1 = models.BooleanField(default=False, verbose_name='Pelotão Apoio')
    compge_pel2 = models.BooleanField(default=False, verbose_name='Pelotão GE (Médio)')
    compge_pel3 = models.BooleanField(default=False, verbose_name='Pelotão GE (Ligeiro)')

    def __str__(self):
        return '{}'.format(self.subunidade)

    def save(self, *args, **kwargs):
        using = kwargs.get('using') or router.db_for_write(type(self), instance=self)
        update_fields = kwargs.get('update_fields')
        guardar_subunidade = update_fields is None or bool(
            {'subunidade', 'subunidade_id'} & set(update_fields)
        )
        with transaction.atomic(using=using):
            retirada = (
                guardar_subunidade and not self._state.adding
                and self.subunidade_id is None
                and type(self).objects.using(using).filter(
                    pk=self.pk, subunidade__isnull=False
                ).exists()
            )
            if retirada:
                self.data_colocacao_subunidade = None
                if update_fields is not None:
                    kwargs['update_fields'] = set(update_fields) | {'data_colocacao_subunidade'}
            super().save(*args, **kwargs)
            if retirada:
                transferido, _ = SituacoesAtuais.objects.using(using).get_or_create(
                    situacao_atual='Transferido'
                )
                PessoaVinculadaIdentificacao.objects.using(using).filter(
                    user_id=self.user_id
                ).update(situacao_atual=transferido)

    def clean(self):

        if self.cenge == True and self.cmd_seccmd == False:
            raise ValidationError("Se pertence ao CenGE, também tem de colocar o visto em Não Orgânico!")

        if self.compge_cmd_seccmd == True and (
                self.compge_pel1 == True or self.compge_pel2 == True or self.compge_pel3 == True):
            raise ValidationError("Só pode ter uma colocação interna!")
        elif self.compge_pel1 == True and (
                self.compge_cmd_seccmd == True or self.compge_pel2 == True or self.compge_pel3 == True):
            raise ValidationError("Só pode ter uma colocação interna!")
        elif self.compge_pel2 == True and (
                self.compge_cmd_seccmd == True or self.compge_pel1 == True or self.compge_pel3 == True):
            raise ValidationError("Só pode ter uma colocação interna!")
        elif self.compge_pel3 == True and (
                self.compge_cmd_seccmd == True or self.compge_pel1 == True or self.compge_pel2 == True):
            raise ValidationError("Só pode ter uma colocação interna!")

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaColocacaoGeral.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_colocacao.save()


auditlog.register(PessoaVinculadaColocacaoGeral)


#  Pessoa Vinculada - Colocação - Funções Não Orgânicas/Impedimento

class PessoaVinculadaImpedimentoFuncaoCargo(models.Model):
    class Meta:
        ordering = ['funcao']
        verbose_name = 'Colocação - Impedimento/Funcão/Cargo'
        verbose_name_plural = 'Colocação - Impedimentos/Funções/Cargos'

    user = models.ForeignKey(User, null=True, related_name='pessoa_vinculada_impedimento_funcao_cargo',
                             on_delete=models.CASCADE)
    funcao = models.ForeignKey(ImpedimentoFuncaoCargo,
                               null=True,
                               blank=True,
                               verbose_name='Função/Impedimento',
                               on_delete=models.SET_NULL)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de início de funções')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de fim de funções')
    ordem_servico = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS de início funções')

    def __str__(self):
        return '{}'.format(self.funcao)


auditlog.register(PessoaVinculadaImpedimentoFuncaoCargo)


# Pessoa Vinculada - Carreira - Geral


class PessoaVinculadaCarreiraGeral(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Carreira - Geral'
        verbose_name_plural = 'Carreira - Geral'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_carreira_geral', on_delete=models.CASCADE)
    data_incorporacao = models.DateField(null=True, blank=True, verbose_name='Data de Incorporação')
    turno = models.CharField(max_length=20, null=True, blank=True, verbose_name='Turno')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaCarreiraGeral.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_carreira_geral.save()


auditlog.register(PessoaVinculadaCarreiraGeral)


class PessoaVinculadaCarreiraQualificacao(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Carreira - Qualificação'
        verbose_name_plural = 'Carreira - Qualificações'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_carreira_qualificacao',
                                on_delete=models.CASCADE)
    arma_servico = models.ForeignKey(ArmasServicos, null=True, blank=True, verbose_name='Arma/Serviço',
                                     on_delete=models.CASCADE)
    area_funcional = models.ForeignKey(AreasFuncionais, null=True, blank=True, verbose_name='Área Funcional',
                                       on_delete=models.CASCADE)
    qualificacao_oficial_qp = models.ForeignKey(QualificacoesOficiaisQP,
                                                null=True,
                                                blank=True,
                                                verbose_name='Qualificação',
                                                on_delete=models.SET_NULL)
    qualificacao_sargento_qp = models.ForeignKey(QualificacoesSargentosQP,
                                                 null=True,
                                                 blank=True,
                                                 verbose_name='Qualificação',
                                                 on_delete=models.SET_NULL)
    qualificacao_praca_qp = models.ForeignKey(QualificacoesPracasQP,
                                              null=True,
                                              blank=True,
                                              verbose_name='Qualificação',
                                              on_delete=models.SET_NULL)
    qualificacao_oficial_rc_rv = models.ForeignKey(QualificacoesOficiaisRCRV,
                                                   null=True,
                                                   blank=True,
                                                   verbose_name='Qualificação',
                                                   on_delete=models.SET_NULL)
    qualificacao_sargento_rc_rv = models.ForeignKey(QualificacoesSargentosRCRV,
                                                    null=True,
                                                    blank=True,
                                                    verbose_name='Qualificação',
                                                    on_delete=models.SET_NULL)
    qualificacao_praca_rc_rv = models.ForeignKey(QualificacoesPracasRCRV,
                                                 null=True,
                                                 blank=True,
                                                 verbose_name='Qualificação',
                                                 on_delete=models.SET_NULL)

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaCarreiraQualificacao.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_carreira_qualificacao.save()


auditlog.register(PessoaVinculadaCarreiraQualificacao)


class PessoaVinculadaCarreiraCursos(models.Model):
    class Meta:
        ordering = ['curso']
        verbose_name = 'Carreira - Cursos'
        verbose_name_plural = 'Carreira - Cursos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_cursos', on_delete=models.CASCADE)
    curso = models.ForeignKey(Cursos, null=True, blank=True, verbose_name='Curso', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Início do Curso')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Fim do Curso')
    numero_ordem_servico = models.CharField(max_length=10, null=True, blank=True,
                                            verbose_name='Nº da OS')
    data_ordem_servico = models.DateField(null=True, blank=True, verbose_name='Data de publicação em Ordem Serviço')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {}'.format(self.user, self.curso)


auditlog.register(PessoaVinculadaCarreiraCursos)


class PessoaVinculadaCarreiraCertificacoes(models.Model):
    class Meta:
        ordering = ['data']
        verbose_name = 'Carreira - Certificação'
        verbose_name_plural = 'Carreira - Certificações'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_certificacoes', on_delete=models.CASCADE)
    certificacao = models.ForeignKey(Certificacoes, null=True, blank=True, verbose_name='Certificação', on_delete=models.CASCADE)
    data = models.DateField(null=True, blank=True, verbose_name='Data da Certificação')
    validade = models.DateField(null=True, blank=True, verbose_name='Validade')
    certificado = models.FileField(upload_to='files_pessoas_certificados/', null=True, blank=True, verbose_name='Certificado (pdf)')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {}'.format(self.user, self.certificacao)


auditlog.register(PessoaVinculadaCarreiraCertificacoes)


class PessoaVinculadaGestaoDiasMerito(models.Model):
    TIPO = (
        ("Mérito", "Mérito"),
        ("Mérito - FND", "Mérito - FND"),
        ("Férias - FND", "Férias - FND"),
        ("Dispensa", "Dispensa"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'Pessoa Vinculada - Gestão de Dias de Mérito'
        verbose_name_plural = 'Pessoa Vinculada - Gestão de Dias de Mérito'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_gestao_dias_merito', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPO, null=True, blank=False, verbose_name='Tipo')
    numero_dias = models.PositiveIntegerField(null=True, blank=False, verbose_name='Nº de dias')
    data = models.DateField(null=True, blank=False, verbose_name='Data')
    ordem_servico = models.CharField(max_length=30, null=True, blank=True, verbose_name='Publicação')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    fechado = models.BooleanField(default=False, verbose_name='Fechado')

    def __str__(self):
        return '{} - {} - {} - {}'.format(self.user, self.tipo, self.numero_dias, self.observacoes)

    @property
    def dias_gozados(self):
        """
        Dias já gozados desta concessão: licenças ligadas que já terminaram,
        com passaporte pronto e não anuladas (mesma regra das férias gozadas).
        """
        licencas = self.pessoavinculadasituacaodiariaindividual_set.filter(
            anulado=False, verificacao=True, data_hora_fim__lte=timezone.now(),
        ).select_related('artigo')
        return sum(licenca.total_dias_licenca or 0 for licenca in licencas)

    @property
    def limite_merito(self):
        date_format = "%Y-%m-%d"
        a = datetime.strptime(str(timezone.now().date()), date_format)
        b = datetime.strptime(str(self.data), date_format)
        delta = b - a
        return delta.days + 365

    @property
    def limite_dispensa(self):
        date_format = "%Y-%m-%d"
        a = datetime.strptime(str(timezone.now().date()), date_format)
        b = datetime.strptime(str(self.data), date_format)
        delta = b - a
        return delta.days + 30

    @property
    def data_limite_merito(self):
        return self.data + timedelta(days=365)

    @property
    def data_limite_dispensa(self):
        return self.data + timedelta(days=30)


auditlog.register(PessoaVinculadaGestaoDiasMerito)


# SECÇÃO DE FORMACAO


class FeriasEscolares(models.Model):
    class Meta:
        ordering = ['-data_inicio']
        verbose_name = 'Secção de Formação - Formação - Férias Escolares'
        verbose_name_plural = 'Secção de Formação - Formação - Férias Escolares'

    designacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação')
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de Início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de Fim')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {} a {}'.format(self.designacao, self.data_inicio, self.data_fim)

    def clean(self):
        data_inicio = self.data_inicio
        data_fim = self.data_fim

        if data_inicio > data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        else:
            if FeriasEscolares.objects.exclude(id=self.id).filter(
                    Q(data_inicio__gte=self.data_inicio, data_fim__lt=self.data_fim) |
                    Q(data_fim__gt=self.data_inicio, data_fim__lte=self.data_fim) |
                    Q(data_inicio__lt=self.data_fim, data_fim__gt=self.data_fim) |
                    Q(data_inicio__lt=self.data_inicio, data_fim__gt=self.data_inicio)

            ).exists():
                raise ValidationError("Já existe uma situação diária marcada nessa(s) data(s)!")


class OfertaFormativaTipo(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Formação - Oferta Formativa - Tipo'
        verbose_name_plural = 'Secção de Formação - Formação - Oferta Formativa - Tipos'

    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo')

    def __str__(self):
        return '{}'.format(self.tipo)


auditlog.register(OfertaFormativaTipo)


class SecFormGabinete(models.Model):
    """Gabinete da Secção de Formação (gerido na página Formadores > Gabinetes)."""
    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Secção de Formação - Gabinete'
        verbose_name_plural = 'Secção de Formação - Gabinetes'

    nome = models.CharField(max_length=255, verbose_name='Gabinete')
    area = models.CharField(max_length=255, null=True, blank=True, verbose_name='Área')
    descricao = models.CharField(max_length=1000, null=True, blank=True, verbose_name='Descrição')
    ordem = models.PositiveIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(SecFormGabinete)


class OfertaFormativaPublicoAlvo(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Formação - Oferta Formativa - Publico Alvo'
        verbose_name_plural = 'Secção de Formação - Formação - Oferta Formativa - Publico Alvo'

    publico_alvo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Público Alvo')

    def __str__(self):
        return '{}'.format(self.publico_alvo)


auditlog.register(OfertaFormativaPublicoAlvo)


class OfertaFormativaEnquadramento(models.Model):
    """Enquadramento da oferta formativa no Anuário (ex.: Cursos de Formação Contínua)."""
    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Secção de Formação - Formação - Oferta Formativa - Enquadramento'
        verbose_name_plural = 'Secção de Formação - Formação - Oferta Formativa - Enquadramentos'

    nome = models.CharField(max_length=255, unique=True, verbose_name='Enquadramento')
    ordem = models.PositiveIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(OfertaFormativaEnquadramento)


class FormadoresInternos(models.Model):
    class Meta:
        ordering = ['formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Secção de Formação - Formador Interno'
        verbose_name_plural = 'Secção de Formação - Formadores Internos'

    formador = models.OneToOneField(PessoaVinculada, null=True, blank=True, related_name="formadores_formador", verbose_name="Formador", on_delete=models.CASCADE)
    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo')
    gabinete = models.ManyToManyField(SecFormGabinete, blank=True, related_name='formadores_internos', verbose_name='Gabinete')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    data_inativacao = models.DateField(null=True, blank=True, verbose_name='Data de inativação')

    # Só estas situações mantêm o formador interno ativo na Bolsa
    SITUACOES_ATIVAS = ('Ativo', 'Adido')

    def __str__(self):
        return '{}'.format(self.formador)

    @classmethod
    def sincronizar_estado(cls, user_ids=None):
        """Inativa os formadores internos cuja situação atual não é Ativo nem Adido."""
        qs = cls.objects.filter(ativo=True, formador__isnull=False).exclude(
            formador__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=cls.SITUACOES_ATIVAS)
        if user_ids is not None:
            qs = qs.filter(formador__user_id__in=user_ids)
        return qs.update(ativo=False, data_inativacao=timezone.localdate())


auditlog.register(FormadoresInternos)


@receiver(post_save, sender=PessoaVinculadaIdentificacao)
def formador_interno_sincronizar_situacao(sender, instance, **kwargs):
    FormadoresInternos.sincronizar_estado(user_ids=[instance.user_id])


class FormadoresExternos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Formador Externo'
        verbose_name_plural = 'Secção de Formação - Formadores Externos'

    grau = models.CharField(max_length=255, null=True, blank=True, verbose_name='Grau')
    cc = models.CharField(max_length=255, null=True, blank=True, verbose_name='CC')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    area = models.CharField(max_length=255, null=True, blank=True, verbose_name='Área')
    foto = models.FileField(upload_to='img_fotos_formadores_externos/', blank=True, null=True, verbose_name='Foto')
    telefone = models.CharField(max_length=255, null=True, blank=True, verbose_name='Telefone')
    email = models.CharField(max_length=255, null=True, blank=True, verbose_name='Email')
    formacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Formação')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    data_inativacao = models.DateField(null=True, blank=True, verbose_name='Data de inativação')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(FormadoresExternos)


def numero_por_extenso(n):
    unidades = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove"]
    especiais = ["dez", "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
    dezenas = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]

    if 0 <= n < 10:
        return unidades[n]
    elif 10 <= n < 20:
        return especiais[n - 10]
    elif 20 <= n < 100:
        unidade = n % 10
        dezena = n // 10
        if unidade == 0:
            return dezenas[dezena]
        else:
            return f"{dezenas[dezena]} e {unidades[unidade]}"
    else:
        return "Número fora do intervalo"


_UNIDADES = ('zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove')
_ESPECIAIS = ('dez', 'onze', 'doze', 'treze', 'catorze', 'quinze', 'dezasseis', 'dezassete', 'dezoito', 'dezanove')
_DEZENAS = ('', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa')


def _extenso_ate_cem(n, feminino=False):
    if n == 100:
        return 'cem'
    if n < 10:
        palavra = _UNIDADES[n]
    elif n < 20:
        return _ESPECIAIS[n - 10]
    else:
        dezena, unidade = divmod(n, 10)
        if unidade == 0:
            return _DEZENAS[dezena]
        return f'{_DEZENAS[dezena]} e {_extenso_ate_cem(unidade, feminino)}'
    if feminino:
        palavra = {'um': 'uma', 'dois': 'duas'}.get(palavra, palavra)
    return palavra


def _centesimas(valor):
    if isinstance(valor, bool) or not isinstance(valor, (Decimal, int, float)):
        return None
    centesimas = Decimal(valor) * 100
    if not centesimas.is_finite() or centesimas != centesimas.to_integral_value():
        return None
    return int(centesimas)


def classificacao_extenso_valores(valor):
    centesimas = _centesimas(valor)
    if centesimas is None or not 1000 <= centesimas <= 2000:
        return ''
    inteiros, resto = divmod(centesimas, 100)
    texto = f'{_extenso_ate_cem(inteiros)} valores'
    if resto:
        sufixo = 'centésima' if resto == 1 else 'centésimas'
        texto += f' e {_extenso_ate_cem(resto, feminino=True)} {sufixo}'
    return texto


def classificacao_extenso_percentagem(valor):
    centesimas = _centesimas(valor)
    if centesimas is None or centesimas % 100 or not 50 <= centesimas // 100 <= 100:
        return ''
    return f'{_extenso_ate_cem(centesimas // 100)} por cento'


# Números de dias por extenso (masculino). Fora destes valores devolve None.
DIAS_POR_EXTENSO = {n: _extenso_ate_cem(n) for n in (*range(32), 45, 60, 90)}
DIAS_POR_EXTENSO.update({120: 'cento e vinte', 150: 'cento e cinquenta'})


class OfertaFormativa(models.Model):
    TIPO_VALOR = (
        ("%", "%"),
        ("Valores", "Valores"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Oferta Formativa'
        verbose_name_plural = 'Secção de Formação - Ofertas Formativas'

    tipo = models.ForeignKey(OfertaFormativaTipo, null=True, blank=True, related_name='oferta_formativa_tipo', verbose_name='Tipo', on_delete=models.CASCADE)
    gabinete = models.ForeignKey(SecFormGabinete, null=True, blank=True, related_name='oferta_formativa_gabinete', verbose_name='Gabinete', on_delete=models.PROTECT)
    enquadramentos = models.ManyToManyField(OfertaFormativaEnquadramento, blank=True, related_name='ofertas_formativas', verbose_name='Enquadramento')
    designacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação')
    designacao_abreviada = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação abreviada')
    finalidade = models.CharField(max_length=1000, null=True, blank=True, verbose_name='Descrição')
    objetivos_gerais = models.CharField(max_length=1500, null=True, blank=True, verbose_name='Objetivos Gerais')
    publico_alvo = models.ManyToManyField(OfertaFormativaPublicoAlvo, blank=True, verbose_name='Público Alvo')
    com_classificacao = models.DecimalField(null=True, blank=False, max_digits=5, decimal_places=2, verbose_name='Classificação mínima')
    tipo_valor = models.CharField(max_length=10, choices=TIPO_VALOR, null=True, blank=True, verbose_name='Tipo de valor')
    sem_classificacao = models.BooleanField(default=True, verbose_name='Sem classificação (Com/Sem Aproveitamento)')
    ativa = models.BooleanField(default=False, verbose_name='Ativa')
    duf = models.PositiveIntegerField(null=True, blank=True, verbose_name='Duração do Curso (DUF)')
    com_certificado_melhor_classificado = models.BooleanField(default=False, verbose_name='Certificado de Melhor Classificado')
    dividido = models.BooleanField(default=False, verbose_name='Curso dividido em duas partes')

    def __str__(self):
        return '[{}] {}'.format(self.tipo, self.designacao)

    # Função que retorna o valor duf formatado com o número por extenso
    def duf_por_extenso(self):
        if self.duf is not None:
            duf_texto = numero_por_extenso(self.duf)
            return f"{self.duf:02} ({duf_texto})"
        return None  # Caso duf seja None


auditlog.register(OfertaFormativa)


class Modulos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Oferta Formativa - Módulo'
        verbose_name_plural = 'Secção de Formação - Oferta Formativa - Módulos'

    oferta_formativa = models.ForeignKey(OfertaFormativa, null=True, related_name='oferta_formativa_modulos', on_delete=models.CASCADE)
    area_curricular_formacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Área Curricular de Formação')
    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código')
    designacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Designação')
    tempo_formacao_diurno_teoria = models.PositiveIntegerField(null=True, blank=True, verbose_name='Tempo de Formação - Diurno - Teoria')
    tempo_formacao_diurno_pratica = models.PositiveIntegerField(null=True, blank=True, verbose_name='Tempo de Formação - Diurno - Prática')
    tempo_formacao_noturno_teoria = models.PositiveIntegerField(null=True, blank=True, verbose_name='Tempo de Formação - Noturno - Teoria')
    tempo_formacao_noturno_pratica = models.PositiveIntegerField(null=True, blank=True, verbose_name='Tempo de Formação - Noturno - Prática')
    tempo_formacao_nao_presencial = models.PositiveIntegerField(null=True, blank=True, verbose_name='Tempo de Formação - Não Presencial')
    dias_instrucao = models.PositiveIntegerField(null=True, blank=True, verbose_name='Dias Instrução')
    dias_campo = models.PositiveIntegerField(null=True, blank=True, verbose_name='Dias Campo')
    horas_diurnas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Horas Diúrnas')
    horas_noturnas = models.PositiveIntegerField(null=True, blank=True, verbose_name='Horas Noturnas')

    def __str__(self):
        return '{} - {} - {}'.format(self.oferta_formativa, self.codigo, self.designacao)

    @property
    def total_horas(self):
        if self.tempo_formacao_diurno_teoria != None:
            tfdt = self.tempo_formacao_diurno_teoria
        else:
            tfdt = 0

        if self.tempo_formacao_diurno_pratica != None:
            tfdp = self.tempo_formacao_diurno_pratica
        else:
            tfdp = 0

        if self.tempo_formacao_noturno_teoria != None:
            tfnt = self.tempo_formacao_noturno_teoria
        else:
            tfnt = 0

        if self.tempo_formacao_noturno_pratica != None:
            tfnp = self.tempo_formacao_noturno_pratica
        else:
            tfnp = 0

        if self.tempo_formacao_nao_presencial != None:
            tfnpr = self.tempo_formacao_nao_presencial
        else:
            tfnpr = 0

        total = tfdt + tfdp + tfnt + tfnp + tfnpr

        return total


auditlog.register(Modulos)


class PFA(models.Model):
    class Meta:
        ordering = ['ano']
        verbose_name = 'Secção de Formação - PFA'
        verbose_name_plural = 'Secção de Formação - PFAs'

    ano = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ano')
    estado = models.BooleanField(default=False, verbose_name='Aprovado')
    ativo = models.BooleanField(default=False, verbose_name='Ativo')
    data_aprovacao = models.DateField(null=True, blank=True, verbose_name='Data da aprovação')
    data_os = models.DateField(null=True, blank=True, verbose_name='Data da OS')
    ordem_servico = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {} ({})'.format(self.ano, self.estado, self.data_aprovacao)


class PFACursos(models.Model):
    ESTADO_CURSO_PFA = (
        ("Confirmado", "Confirmado"),
        ("Suspenso", "Suspenso"),
        ("Cancelado", "Cancelado"),
        ("Adiado", "Adiado"),
        ("Pendente", "Pendente"),
    )

    class Meta:
        ordering = ['oferta_formativa__gabinete__area', 'data_inicio']
        verbose_name = 'Secção de Formação - Formação - PFA - Curso'
        verbose_name_plural = 'Secção de Formação - Formação - PFA - Cursos'

    numero = models.CharField(max_length=255, null=True, blank=True, verbose_name='Número')
    pfa = models.ForeignKey(PFA, null=True, blank=True, related_name='pfa_cursos', verbose_name='PFA', on_delete=models.CASCADE)
    oferta_formativa = models.ForeignKey(OfertaFormativa, null=True, blank=True, related_name='pfa_cursos_oferta_formativa', verbose_name='Designação do Curso', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de Início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de Fim')
    necessidades_a = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - Oficiais')
    necessidades_b = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - Sargentos')
    necessidades_c = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - Praças')
    necessidades_d = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - Civis')
    necessidades_e = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - ???')
    necessidades_f = models.PositiveIntegerField(null=True, blank=True, verbose_name='Necessidades Formação Validadas - Outros')
    efetivo_max = models.PositiveIntegerField(null=True, blank=True, verbose_name='Efetivo máximo')
    efetivo_min = models.PositiveIntegerField(null=True, blank=True, verbose_name='Efetivo minimo')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    estado = models.CharField(max_length=255, choices=ESTADO_CURSO_PFA, null=True, blank=True, verbose_name='Estado')

    def __str__(self):
        return '{} - {} {} - {} a {}'.format(self.pfa.ano, self.numero, self.oferta_formativa.designacao, self.data_inicio, self.data_fim)

    @property
    def so_numero(self):
        numstr = str(self.numero)
        if numstr[0] == '0':
            return numstr[1:]
        else:
            return numstr

    @property
    def segundo_dia_curso(self):
        return self.data_inicio + timedelta(days=1)


auditlog.register(PFACursos)


class FormacaoEmCurso(models.Model):
    OBJETIVOS_RELATORIO = (
        ("foram", "foram"),
        ("não foram", "não foram"),
    )

    PERIODO_MODO = (
        ("", ""),
        ("Presencial", "Presencial"),
        ("eLearning", "eLearning"),
        ("Suspenso", "Suspenso"),
    )
    PROVENIENCIA_AUMENTOS = (
        ("", ""),
        ("VM", "VM - Mancebos"),
        ("VR", "VR - Reclassificação"),
        ("VF", "VF - Fileiras Exército"),
        ("VE", "VE - Curso Anterior"),
        ("VU", "VU - De Outras Unidades"),
        ("VO", "VO - Outras Proviniências"),
        ("VC", "VC - Rec/Inst Repetentes"),
    )

    class Meta:
        ordering = ['-numero_ordem_mci1_ano', '-numero_ordem_mci1']
        verbose_name = 'Secção de Formação - Formação - Formação em Curso - PFA'
        verbose_name_plural = 'Secção de Formação - Formação - Formações em Curso - PFA'

    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo')
    codigo_curso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código do Curso')
    ano = models.CharField(max_length=4, null=True, blank=True, verbose_name='Ano')
    oferta_formativa = models.ForeignKey(OfertaFormativa, null=True, blank=True, related_name='formacao_em_curso_oferta_formativa', verbose_name='Oferta Formativa', on_delete=models.CASCADE)
    pfa = models.ForeignKey(PFACursos, null=True, blank=True, related_name='formacao_em_curso_pfa_cursos', verbose_name='Designação do Curso', on_delete=models.CASCADE)
    p1_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 1 - Início')
    p1_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 1 - Fim')
    p1_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 1 - Modo')
    p1_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 1 - Observações')
    p2_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 2 - Início')
    p2_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 2 - Fim')
    p2_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 2 - Modo')
    p2_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 2 - Observações')
    p3_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 3 - Início')
    p3_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 3 - Fim')
    p3_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 3 - Modo')
    p3_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 3 - Observações')
    p4_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 4 - Início')
    p4_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 4 - Fim')
    p4_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 4 - Modo')
    p4_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 4 - Observações')
    p5_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 5 - Início')
    p5_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 5 - Fim')
    p5_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 5 - Modo')
    p5_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 5 - Observações')
    p6_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 6 - Início')
    p6_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 6 - Fim')
    p6_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 6 - Modo')
    p6_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 6 - Observações')
    p7_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 7 - Início')
    p7_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 7 - Fim')
    p7_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 7 - Modo')
    p7_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 7 - Observações')
    p8_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 8 - Início')
    p8_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 8 - Fim')
    p8_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 8 - Modo')
    p8_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 8 - Observações')
    p9_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 9 - Início')
    p9_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 9 - Fim')
    p9_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 9 - Modo')
    p9_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 9 - Observações')
    p10_data_inicio = models.DateField(null=True, blank=True, verbose_name='Periodo 10 - Início')
    p10_data_fim = models.DateField(null=True, blank=True, verbose_name='Periodo 10 - Fim')
    p10_modo = models.CharField(max_length=255, choices=PERIODO_MODO, null=True, blank=True, verbose_name='Periodo 10 - Modo')
    p10_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Periodo 10 - Observações')
    proveniencia_aumentos = models.CharField(max_length=50, choices=PROVENIENCIA_AUMENTOS, null=True, blank=True, verbose_name='Proveniência/Aumentos')
    numero_ordem_mci1 = models.PositiveIntegerField(null=True, blank=False, verbose_name='Número Ordem do Mapa CI 1')
    numero_ordem_mci1_ano = models.PositiveIntegerField(null=True, blank=False, verbose_name='Ano')
    diretor_curso = models.ForeignKey(FormadoresInternos, null=True, blank=True, related_name="formacao_em_curso_diretor_curso", verbose_name="Diretor Curso", on_delete=models.CASCADE)
    objetivos_aprendizagem = models.CharField(max_length=255, choices=OBJETIVOS_RELATORIO, null=True, blank=True, verbose_name='Objetivos aprendizagem')
    objetivos_finais = models.CharField(max_length=255, choices=OBJETIVOS_RELATORIO, null=True, blank=True, verbose_name='Objetivos finais')
    proposta_sugestoes = models.TextField(max_length=1000, null=True, blank=True, verbose_name='Propostas/Sugestões')

    def __str__(self):
        if self.pfa != "" and self.pfa != None:
            return '[{}] {}'.format(self.codigo_curso, self.pfa)
        elif self.oferta_formativa != "" and self.oferta_formativa != None:
            return '[{}] {}'.format(self.codigo_curso, self.oferta_formativa)

    def clean(self):
        if (self.p1_modo != "" and self.p1_data_inicio != None and self.p1_data_fim != None) and self.p1_data_inicio > self.p1_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p2_modo != "" and self.p2_data_inicio != None and self.p2_data_fim != None) and self.p2_data_inicio > self.p2_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p3_modo != "" and self.p3_data_inicio != None and self.p3_data_fim != None) and self.p3_data_inicio > self.p3_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p4_modo != "" and self.p4_data_inicio != None and self.p4_data_fim != None) and self.p4_data_inicio > self.p4_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p5_modo != "" and self.p5_data_inicio != None and self.p5_data_fim != None) and self.p5_data_inicio > self.p5_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p6_modo != "" and self.p6_data_inicio != None and self.p6_data_fim != None) and self.p6_data_inicio > self.p6_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p7_modo != "" and self.p7_data_inicio != None and self.p7_data_fim != None) and self.p7_data_inicio > self.p7_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p8_modo != "" and self.p8_data_inicio != None and self.p8_data_fim != None) and self.p8_data_inicio > self.p8_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p9_modo != "" and self.p9_data_inicio != None and self.p9_data_fim != None) and self.p9_data_inicio > self.p9_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        elif (self.p10_modo != "" and self.p10_data_inicio != None and self.p10_data_fim != None) and self.p10_data_inicio > self.p10_data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")

        elif self.p1_modo != "" and self.p1_data_inicio == None and self.p1_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p1_modo != "" and self.p1_data_inicio != None and self.p1_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p1_modo != "" and self.p1_data_inicio == None and self.p1_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p1_modo == "" and self.p1_data_inicio != None and self.p1_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p1_modo == "" and self.p1_data_inicio == None and self.p1_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p1_modo == "" and self.p1_data_inicio != None and self.p1_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p2_modo != "" and self.p2_data_inicio == None and self.p2_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p2_modo != "" and self.p2_data_inicio != None and self.p2_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p2_modo != "" and self.p2_data_inicio == None and self.p2_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p2_modo == "" and self.p2_data_inicio != None and self.p2_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p2_modo == "" and self.p2_data_inicio == None and self.p2_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p2_modo == "" and self.p2_data_inicio != None and self.p2_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p3_modo != "" and self.p3_data_inicio == None and self.p3_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p3_modo != "" and self.p3_data_inicio != None and self.p3_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p3_modo != "" and self.p3_data_inicio == None and self.p3_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p3_modo == "" and self.p3_data_inicio != None and self.p3_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p3_modo == "" and self.p3_data_inicio == None and self.p3_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p3_modo == "" and self.p3_data_inicio != None and self.p3_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p4_modo != "" and self.p4_data_inicio == None and self.p4_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p4_modo != "" and self.p4_data_inicio != None and self.p4_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p4_modo != "" and self.p4_data_inicio == None and self.p4_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p4_modo == "" and self.p4_data_inicio != None and self.p4_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p4_modo == "" and self.p4_data_inicio == None and self.p4_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p4_modo == "" and self.p4_data_inicio != None and self.p4_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p5_modo != "" and self.p5_data_inicio == None and self.p5_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p5_modo != "" and self.p5_data_inicio != None and self.p5_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p5_modo != "" and self.p5_data_inicio == None and self.p5_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p5_modo == "" and self.p5_data_inicio != None and self.p5_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p5_modo == "" and self.p5_data_inicio == None and self.p5_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p5_modo == "" and self.p5_data_inicio != None and self.p5_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p6_modo != "" and self.p6_data_inicio == None and self.p6_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p6_modo != "" and self.p6_data_inicio != None and self.p6_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p6_modo != "" and self.p6_data_inicio == None and self.p6_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p6_modo == "" and self.p6_data_inicio != None and self.p6_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p6_modo == "" and self.p6_data_inicio == None and self.p6_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p6_modo == "" and self.p6_data_inicio != None and self.p6_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p7_modo != "" and self.p7_data_inicio == None and self.p7_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p7_modo != "" and self.p7_data_inicio != None and self.p7_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p7_modo != "" and self.p7_data_inicio == None and self.p7_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p7_modo == "" and self.p7_data_inicio != None and self.p7_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p7_modo == "" and self.p7_data_inicio == None and self.p7_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p7_modo == "" and self.p7_data_inicio != None and self.p7_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p8_modo != "" and self.p8_data_inicio == None and self.p8_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p8_modo != "" and self.p8_data_inicio != None and self.p8_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p8_modo != "" and self.p8_data_inicio == None and self.p8_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p8_modo == "" and self.p8_data_inicio != None and self.p8_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p8_modo == "" and self.p8_data_inicio == None and self.p8_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p8_modo == "" and self.p8_data_inicio != None and self.p8_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p9_modo != "" and self.p9_data_inicio == None and self.p9_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p9_modo != "" and self.p9_data_inicio != None and self.p9_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p9_modo != "" and self.p9_data_inicio == None and self.p9_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p9_modo == "" and self.p9_data_inicio != None and self.p9_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p9_modo == "" and self.p9_data_inicio == None and self.p9_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p9_modo == "" and self.p9_data_inicio != None and self.p9_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

        elif self.p10_modo != "" and self.p10_data_inicio == None and self.p10_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p10_modo != "" and self.p10_data_inicio != None and self.p10_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p10_modo != "" and self.p10_data_inicio == None and self.p10_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p10_modo == "" and self.p10_data_inicio != None and self.p10_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p10_modo == "" and self.p10_data_inicio == None and self.p10_data_fim != None:
            raise ValidationError("Período(s) incompleto(s)!")
        elif self.p10_modo == "" and self.p10_data_inicio != None and self.p10_data_fim == None:
            raise ValidationError("Período(s) incompleto(s)!")

    @property
    def numero_mci1(self):
        a = self.numero_ordem_mci1
        b = str(self.numero_ordem_mci1_ano)[-2:]
        if a > 0 and a < 10:
            return '0{}/{}'.format(a, b)
        else:
            return '{}/{}'.format(a, b)


auditlog.register(FormacaoEmCurso)


class FormacaoEmCursoFormadores(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Formação em Curso - Formador'
        verbose_name_plural = 'Secção de Formação - Formação em Curso - Formadores'

    formacao_em_curso = models.ForeignKey(FormacaoEmCurso, null=True, blank=True, related_name="formacao_em_curso_formadores", verbose_name="Formação em Curso", on_delete=models.CASCADE)
    formador_interno = models.ForeignKey(FormadoresInternos, null=True, blank=True, related_name="formacao_em_curso_formador_interno", verbose_name="Formador Interno", on_delete=models.CASCADE)
    formador_externo = models.ForeignKey(FormadoresExternos, null=True, blank=True, related_name="formacao_em_curso_formador_externo", verbose_name="Formador Externo", on_delete=models.CASCADE)
    modulos = models.ManyToManyField(Modulos, blank=False, verbose_name='Módulos')
    ano = models.CharField(choices=anos_aplicacao_choices, max_length=4, null=True, blank=False, verbose_name='Ano')
    data = models.DateField(null=True, blank=True, verbose_name='Data da OS')
    ordem_servico = models.CharField(max_length=20, null=True, blank=True, verbose_name='Nº da OS')

    def __str__(self):
        return '{}'.format(self.formacao_em_curso)

    def clean(self):
        if self.formador_interno == None and self.formador_externo == None:
            raise ValidationError("Tem de atribuir um formador!")


auditlog.register(FormacaoEmCursoFormadores)


class FormandosFormacaoEmCurso(models.Model):
    APROVEITAMENTO = (
        ("", ""),
        ("Com Aproveitamento", "Com Aproveitamento"),
        ("Sem Aproveitamento", "Sem Aproveitamento"),
    )
    DIPLOMA_CERTIFICADO = (
        ("Nota Classificativa", "Nota Classificativa"),
        ("Com Aproveitamento", "Com Aproveitamento"),
        ("Frequência", "Frequência"),
    )
    AUMENTO_ABATE = (
        ("", ""),
        ("Aumento", "Aumento"),
        ("Abate", "Abate"),
    )
    AUMENTO_ABATE_MOTIVOS = (
        ("", ""),
        ("EE", "EE - Deficiências Académicas"),
        ("EC", "EC - Motivos Disciplinares"),
        ("EP", "EP - Desistência do Próprio"),
        ("EF", "EF - Causas Médicas/Físicas"),
        ("ER", "ER - Reclassificação"),
        ("ED", "ED - Deserção"),
        ("EO", "EO - Objector de Consciência"),
        ("EA", "EA - Amparo"),
        ("EM", "EM - Outros Motivos"),
        ("EU", "EU - Transferidos P/ Outras Unidades"),
    )

    class Meta:
        ordering = ['formacao_em_curso__pfa__data_inicio']
        verbose_name = 'Secção de Formação - Formando - Formação em Curso'
        verbose_name_plural = 'Secção de Formação - Formandos - Formações em Curso'
        constraints = [
            models.UniqueConstraint(fields=['user', 'formacao_em_curso'],
                                    name='unique_formando_user_curso'),
        ]

    user = models.ForeignKey(User, null=True, blank=True, related_name='formando_formacao_em_curso', on_delete=models.CASCADE)
    user_nao_vinculado = models.ForeignKey(PessoaNaoVinculada, null=True, blank=True, related_name='formando_nao_vinculado_formacao_em_curso', on_delete=models.CASCADE)
    formacao_em_curso = models.ForeignKey(FormacaoEmCurso, null=True, blank=False, verbose_name='Formação em curso', on_delete=models.CASCADE)
    classificacao = models.DecimalField(null=True, blank=False, max_digits=5, decimal_places=2, verbose_name='Classificação')
    classificacao_ib = models.DecimalField(null=True, blank=False, max_digits=5, decimal_places=2, verbose_name='Classificação IB')
    data_fim_ib = models.DateField(null=True, blank=True, verbose_name='Data de fim IB')
    data_inicio_ic = models.DateField(null=True, blank=True, verbose_name='Data de início IC')
    aproveitamento = models.CharField(max_length=20, choices=APROVEITAMENTO, null=True, blank=True, verbose_name='Aproveitamento')
    diploma_certificado = models.CharField(max_length=20, choices=DIPLOMA_CERTIFICADO, null=True, blank=True, verbose_name='Diploma/Certiticado')
    numero_diploma_certificado = models.CharField(max_length=20, null=True, blank=True, verbose_name='Numero do Diploma/Certiticado')
    aumento_abate = models.CharField(max_length=20, choices=AUMENTO_ABATE, null=True, blank=True, verbose_name='Aumento/Abate')
    aumento_abate_motivo = models.CharField(max_length=255, choices=AUMENTO_ABATE_MOTIVOS, null=True, blank=True, verbose_name='Motivo')
    nr_guia_marcha = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Guia Marcha')
    data_apresentacao = models.DateTimeField(null=True, blank=True, verbose_name='Data Apresentação')
    data_fecho = models.DateTimeField(null=True, blank=True, verbose_name='Data Fecho')
    guia_marcha_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    secr_cmd_fecho = models.BooleanField(default=False, verbose_name="Fechada")
    secr_cmd_fecho_os = models.CharField(max_length=50, null=True, blank=True, verbose_name="N.º da O.S.")
    secr_cmd_fecho_os_data = models.DateField(null=True, blank=True, verbose_name="Data Publicação O.S.")

    def __str__(self):
        return '{} - {}'.format(self.user, self.classificacao)

    def clean(self):
        super().clean()
        if self.user_id and self.formacao_em_curso_id:
            if type(self).objects.filter(user_id=self.user_id, formacao_em_curso_id=self.formacao_em_curso_id).exclude(pk=self.pk).exists():
                raise ValidationError({'formacao_em_curso': 'Este militar já está inscrito neste curso.'})

    @property
    def cassificaco_extenso_valores(self):
        return classificacao_extenso_valores(self.classificacao)

    @property
    def cassificaco_extenso_percentagem(self):
        return classificacao_extenso_percentagem(self.classificacao)


auditlog.register(FormandosFormacaoEmCurso)


class FormandosPerfil(models.Model):
    RAMO = (
        ("", ""),
        ("Exército", "Exército"),
        ("Força Aérea", "Força Aérea"),
        ("Marinha", "Marinha"),
        ("GNR", "GNR"),
        ("GF", "GF"),
        ("PSP", "PSP"),
    )
    ARMA_SERVICO = (
        ("", ""),
        ("INF", "INF"),
        ("ART", "ART"),
        ("CAV", "CAV"),
        ("ENG", "ENG"),
        ("TM", "TM"),
        ("ADM MIL", "ADM MIL"),
        ("S.SAÚDE", "S.SAÚDE"),
        ("S.MAT", "S.MAT"),
        ("SGE", "SGE"),
        ("BFANF", "BFANF"),
        ("PQ", "PQ"),
        ("PESSEC", "PESSEC"),
    )
    PROVENIENCIA_AUMENTOS = (
        ("", ""),
        ("VM", "VM - Mancebos"),
        ("VR", "VR - Reclassificação"),
        ("VF", "VF - Fileiras Exército"),
        ("VE", "VE - Curso Anterior"),
        ("VU", "VU - De Outras Unidades"),
        ("VO", "VO - Outras Proviniências"),
        ("VC", "VC - Rec/Inst Repetentes"),
    )

    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Secção de Formação - Formando - Perfil'
        verbose_name_plural = 'Secção de Formação - Formandos - Perfis'

    user = models.ForeignKey(User, null=True, blank=True, related_name='formando_perfil', on_delete=models.CASCADE)
    user_nao_vinculado = models.ForeignKey(PessoaNaoVinculada, null=True, blank=True, related_name='formando_nao_vinculado_perfil', on_delete=models.CASCADE)
    ueo = models.ForeignKey(FormandosUEOOrigem, null=True, blank=False, related_name='formando_perfil_ueo', verbose_name='UEO de proveniência', on_delete=models.CASCADE)
    numero_cartao = models.PositiveIntegerField(validators=[MaxValueValidator(100)], null=True, blank=True, verbose_name='Número do cartão')
    tipo_cartao = models.CharField(max_length=1, null=True, blank=True, verbose_name='Tipo')
    cartao_acesso = models.BooleanField(default=False, verbose_name='Cartão Acesso')
    cartao_parqueamento = models.BooleanField(default=False, verbose_name='Cartão Parqueamento')
    marca = models.CharField(max_length=50, null=True, blank=True, verbose_name='Marca')
    matricula = models.CharField(max_length=50, null=True, blank=True, verbose_name='Matrícula')
    ca_devolvido = models.BooleanField(default=False, verbose_name='Devolvido')
    ca_data_devolvido = models.DateField(null=True, blank=True, verbose_name='Data')
    cp_devolvido = models.BooleanField(default=False, verbose_name='Devolvido')
    cp_data_devolvido = models.DateField(null=True, blank=True, verbose_name='Data')
    tpo = models.BooleanField(default=False, verbose_name='TPO')
    cfs = models.BooleanField(default=False, verbose_name='CFS')
    nr_cfs = models.CharField(max_length=50, null=True, blank=True, verbose_name='Nº do CFS')
    observacoes = models.CharField(max_length=50, null=True, blank=True, verbose_name='Observações')
    observacoes_listagem = models.TextField(blank=True, default='', verbose_name='Observações')
    entrada_gesdoc = models.CharField(max_length=255, blank=True, default='', verbose_name='Entrada GesDoc/Documentação')
    ramo_fonte = models.CharField(max_length=50, choices=RAMO, null=True, blank=True, verbose_name='Ramo/Fonte')
    arma_servico = models.CharField(max_length=50, choices=ARMA_SERVICO, null=True, blank=True, verbose_name='Arma/Serviço')
    proveniencia_aumentos = models.CharField(max_length=50, choices=PROVENIENCIA_AUMENTOS, null=True, blank=True, verbose_name='Proveniência/Aumentos')

    def __str__(self):
        return '{} - {}'.format(self.user, self.numero_cartao)

    def clean(self):
        if FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=True) &
                Q(cartao_parqueamento=True) &
                Q(ca_devolvido=False) &
                Q(cp_devolvido=False)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")

        elif FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=True) &
                Q(cartao_parqueamento=True) &
                Q(ca_devolvido=False) &
                Q(cp_devolvido=True)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")

        elif FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=True) &
                Q(cartao_parqueamento=False) &
                Q(ca_devolvido=False) &
                Q(cp_devolvido=False)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")

        elif FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=True) &
                Q(cartao_parqueamento=False) &
                Q(ca_devolvido=False) &
                Q(cp_devolvido=True)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")

        elif FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=False) &
                Q(cartao_parqueamento=True) &
                Q(ca_devolvido=False) &
                Q(cp_devolvido=False)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")

        elif FormandosPerfil.objects.exclude(id=self.id).exclude(numero_cartao__isnull=True).exclude(numero_cartao=0).filter(
                Q(numero_cartao=self.numero_cartao) &
                Q(cartao_acesso=False) &
                Q(cartao_parqueamento=True) &
                Q(ca_devolvido=True) &
                Q(cp_devolvido=False)
        ).exists():
            raise ValidationError("Já existe um cartão com esse número")


auditlog.register(FormandosPerfil)

class FormandosControloRequisicoes(models.Model):
    inscricao = models.OneToOneField(FormandosFormacaoEmCurso, on_delete=models.PROTECT,
                                    related_name='controlo_requisicoes', verbose_name='Inscrição na formação')
    tipo_cartao = models.CharField(max_length=1, default='F', editable=False,
                                  validators=[RegexValidator(r'^F$', 'O tipo de cartão da Formação é F.')])
    cartao_acesso = models.BooleanField(default=False, verbose_name='Cartão de acesso')
    numero_cartao = models.PositiveIntegerField(null=True, blank=True, verbose_name='Número do cartão')
    ca_data_entrega = models.DateField(null=True, blank=True, verbose_name='Data de entrega ao formando')
    ca_devolvido = models.BooleanField(default=False, verbose_name='Cartão de acesso devolvido')
    ca_data_devolvido = models.DateField(null=True, blank=True, verbose_name='Data de devolução')
    cartao_parqueamento = models.BooleanField(default=False, verbose_name='Cartão de parqueamento')
    cp_data_entrega = models.DateField(null=True, blank=True, verbose_name='Data de entrega ao formando')
    cp_devolvido = models.BooleanField(default=False, verbose_name='Cartão de parqueamento devolvido')
    cp_data_devolvido = models.DateField(null=True, blank=True, verbose_name='Data de devolução')
    marca_modelo = models.CharField(max_length=100, blank=True, verbose_name='Marca / Modelo da viatura')
    matricula = models.CharField(max_length=50, blank=True, verbose_name='Matrícula')

    class Meta:
        verbose_name = 'Formando - Controlo de requisições por formação'
        verbose_name_plural = 'Formandos - Controlo de requisições por formação'
        constraints = [
            models.CheckConstraint(condition=Q(tipo_cartao='F'), name='secform_requisicao_tipo_f'),
            models.UniqueConstraint(fields=['numero_cartao'], condition=Q(
                cartao_acesso=True, ca_devolvido=False, numero_cartao__isnull=False),
                name='secform_cartao_acesso_em_uso_unico'),
        ]

    def __str__(self):
        return f'Requisição da inscrição {self.inscricao_id}'

    def save(self, *args, **kwargs):
        self.marca_modelo = (self.marca_modelo or '').upper()
        self.matricula = (self.matricula or '').upper()
        return super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        errors = {}
        if self.tipo_cartao != 'F':
            errors['tipo_cartao'] = 'O tipo de cartão tem de ser F.'
        if self.cartao_acesso and (not self.numero_cartao or self.numero_cartao < 1):
            errors['numero_cartao'] = 'Indique um número de cartão superior a zero.'
        for prefix, requested, returned in (('ca', self.cartao_acesso, self.ca_devolvido),
                                             ('cp', self.cartao_parqueamento, self.cp_devolvido)):
            entrega = getattr(self, prefix + '_data_entrega')
            devolucao = getattr(self, prefix + '_data_devolvido')
            if requested and not entrega:
                errors[prefix + '_data_entrega'] = 'Indique a data de entrega ao formando.'
            if returned and not requested:
                errors[prefix + '_devolvido'] = 'Este cartão não foi requisitado.'
            if returned and not devolucao:
                errors[prefix + '_data_devolvido'] = 'Indique a data da devolução.'
            if requested and returned and entrega and devolucao and devolucao < entrega:
                errors[prefix + '_data_devolvido'] = 'A devolução não pode ser anterior à entrega.'
        if errors:
            raise ValidationError(errors)


auditlog.register(FormandosControloRequisicoes)


class FormandosGestaoCartoes(models.Model):
    numero_inicial = models.PositiveIntegerField(verbose_name='Número inicial')
    numero_final = models.PositiveIntegerField(verbose_name='Número final')

    class Meta:
        verbose_name = 'Formação - Intervalo de cartões de acesso'
        constraints = [
            models.CheckConstraint(condition=Q(pk=1), name='secform_cartoes_config_unica'),
            models.CheckConstraint(condition=Q(numero_inicial__gte=1) & Q(numero_final__gte=models.F('numero_inicial')),
                                   name='secform_cartoes_intervalo_valido'),
        ]

    def save(self, *args, **kwargs):
        self.pk = 1
        return super().save(*args, **kwargs)


auditlog.register(FormandosGestaoCartoes)



# Secção de Pessoal - Controlo

class PessoaVinculadaCondecoracoesMedalhas(models.Model):
    class Meta:
        ordering = ['medalha__ordem', 'classe__ordem']
        verbose_name = 'Condecoração - Medalha'
        verbose_name_plural = 'Condecorações - Medalhas'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_condecoracoes_medalhas', on_delete=models.CASCADE)
    medalha = models.ForeignKey(CondecoracoesMedalha, null=True, blank=True, verbose_name='Medalha', on_delete=models.CASCADE)
    classe = models.ForeignKey(CondecoracoesMedalhaClasses, null=True, blank=True, verbose_name='Classe', on_delete=models.CASCADE)
    despacho_nota = models.CharField(max_length=300, null=True, blank=True, verbose_name='Despacho/N.º Nota')
    data_rececao = models.DateField(null=True, blank=True, verbose_name='Data de receção')
    data_imposicao = models.DateField(null=True, blank=True, verbose_name='Data de imposição')
    notificacao = models.BooleanField(default=False, verbose_name='Notificação')
    data_treino = models.DateField(null=True, blank=True, verbose_name='Data dos treinos')
    data_cerimonia = models.DateField(null=True, blank=True, verbose_name='Data da cerimónia')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')
    disponibilidade = models.BooleanField(default=False, verbose_name='Disponibilidade')
    impor_dia_unidade = models.BooleanField(default=False, verbose_name='Impor no dia da unidade')

    def __str__(self):
        return '{} - {}, {}'.format(self.user, self.medalha, self.classe)


auditlog.register(PessoaVinculadaCondecoracoesMedalhas)


class PessoaVinculadaCondecoracoesDescontosTempoMCE(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Condecoração - Medalha Comportamento Exemplar - Periodo a descontar'
        verbose_name_plural = 'Condecorações - Medalhas Comportamento Exemplar - Periodos a descontar'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_condecoracoes_periodos_descontar_mce', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de Início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de Fim')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {} a {}'.format(self.user, self.data_inicio, self.data_fim)

    @property
    def total_dias(self):
        nr_dias = self.data_fim - self.data_inicio
        return nr_dias.days


auditlog.register(PessoaVinculadaCondecoracoesDescontosTempoMCE)


class PessoaVinculadaCondecoracoesMCE(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Condecoração - Medalha Comportamento Exemplar'
        verbose_name_plural = 'Condecorações - Medalhas Comportamento Exemplar'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_condecoracoes_mce', on_delete=models.CASCADE)
    ouro = models.BooleanField(default=False, verbose_name='Pedida')
    data_ouro = models.DateField(null=True, blank=True, verbose_name='Data do pedido (Ouro)')
    observacoes_ouro = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações (Ouro)')
    prata = models.BooleanField(default=False, verbose_name='Pedida')
    data_prata = models.DateField(null=True, blank=True, verbose_name='Data do pedido (Prata)')
    observacoes_prata = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações (Prata)')
    cobre = models.BooleanField(default=False, verbose_name='Pedida')
    data_cobre = models.DateField(null=True, blank=True, verbose_name='Data do pedido (Cobre)')
    observacoes_cobre = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações (Cobre)')

    def __str__(self):
        return '{}'.format(self.user)


auditlog.register(PessoaVinculadaCondecoracoesMCE)


# Situação Diária

class PessoaVinculadaSituacaoDiariaIndividual(models.Model):
    PAMEEX_TIPO = (
        ('PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio', 'PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio'),
        ('PAMEEx - Patrulha de vigilância e dissuasão', 'PAMEEx - Patrulha de vigilância e dissuasão'),
        ('Faunos', 'Faunos'),
    )

    class Meta:
        ordering = ['data_hora_inicio']
        verbose_name = 'Pessoa Vinculada - Situação Diária'
        verbose_name_plural = 'Pessoa Vinculada - Situações Diárias'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_situacao_diaria_individual', on_delete=models.CASCADE)
    situacao_diaria = models.ForeignKey(SituacoesDiarias, null=True, blank=False, verbose_name='Situação', on_delete=models.CASCADE)
    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de fim')
    artigo = models.ForeignKey(ArtigosPassaportes, null=True, blank=True, verbose_name='Artigo', on_delete=models.CASCADE)
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    autorizacao = models.BooleanField(default=False, verbose_name='Autorizado')
    verificacao = models.BooleanField(default=False, verbose_name='Passaporte pronto')
    lancamento_os_inicio = models.BooleanField(default=False, verbose_name='Início')
    lancamento_os_inicio_nr_os = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nº OS')
    lancamento_os_apresentacao = models.BooleanField(default=False, verbose_name='Apresentação')
    lancamento_os_apresentacao_nr_os = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nº OS')
    alteracao = models.BooleanField(default=False, verbose_name='Alteração ao Planeamento')
    alteracao_referencias = models.CharField(max_length=255, null=True, blank=True, verbose_name='Referência')
    continuacao_licenca = models.BooleanField(default=False, verbose_name='Continuação de Licença')
    gestao_dia_merito = models.ForeignKey(PessoaVinculadaGestaoDiasMerito, null=True, blank=True, verbose_name='Dia de Mérito', on_delete=models.CASCADE)
    pameex_tipo = models.CharField(max_length=255, null=True, choices=PAMEEX_TIPO, blank=True, verbose_name='Tipo')
    pameex_local = models.ForeignKey(Concelhos, null=True, blank=True, verbose_name='Local/Concelho', on_delete=models.CASCADE)
    anulado = models.BooleanField(default=False, verbose_name='Anulado')
    anulado_motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')
    transitar = models.BooleanField(default=False, verbose_name='Transitar para o ano seguinte')
    transitar_motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')
    secform = models.BooleanField(default=False, verbose_name='Sim')
    formacao_em_curso = models.ForeignKey(FormacaoEmCurso, null=True, blank=True, verbose_name='Formação em curso', on_delete=models.CASCADE)
    lancado_sig = models.BooleanField(default=False, verbose_name='Sim')

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        if update_fields is not None and not {'anulado', 'anulado_motivo', 'situacao_diaria', 'situacao_diaria_id'}.intersection(update_fields):
            return super().save(*args, **kwargs)

        using = kwargs.get('using') or router.db_for_write(type(self), instance=self)
        situacoes = type(self).objects.using(using)
        with transaction.atomic(using=using):
            anterior_anulada = self.pk and (
                situacoes.select_for_update().filter(pk=self.pk).values_list('anulado', flat=True).first()
            )
            self._auditoria_anulacao = None
            try:
                super().save(*args, **kwargs)
            finally:
                auditoria = self.__dict__.pop('_auditoria_anulacao', None)
            if not self.anulado and not anterior_anulada:
                return

            estado = situacoes.filter(pk=self.pk).values(
                'anulado', 'anulado_motivo', 'situacao_diaria__codigo_situacao',
            ).get()
            acompanhamento = AnulacaoLicencaSecretaria.objects.using(using).filter(
                licenca_id=self.pk, reativada_em__isnull=True,
            )
            if estado['anulado'] and estado['situacao_diaria__codigo_situacao'] == 'L001':
                motivo = estado['anulado_motivo'] or ''
                acompanhamento.update_or_create(
                    licenca_id=self.pk,
                    defaults={'motivo': motivo},
                    create_defaults={
                        'motivo': motivo,
                        'anulada_em': auditoria.timestamp if auditoria else timezone.now(),
                        'anulada_por_id': auditoria.actor_id if auditoria else None,
                    },
                )
            elif anterior_anulada and not estado['anulado']:
                acompanhamento.update(reativada_em=timezone.now())

    def __str__(self):
        return '{} - {} de {} a {}'.format(self.user, self.situacao_diaria.situacao, self.data_hora_inicio, self.data_hora_fim)

    def clean(self):
        data_hora_inicio = self.data_hora_inicio
        data_hora_fim = self.data_hora_fim
        if data_hora_inicio is None or data_hora_fim is None:
            return

        if data_hora_inicio >= data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser maior que a Data/Hora de fim!")
        else:
            if PessoaVinculadaSituacaoDiariaIndividual.objects.exclude(id=self.id).exclude(anulado__exact=True).filter(
                    user_id=self.user_id).filter(

                Q(data_hora_inicio__gte=self.data_hora_inicio, data_hora_fim__lt=self.data_hora_fim) |
                Q(data_hora_fim__gt=self.data_hora_inicio, data_hora_fim__lte=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_fim, data_hora_fim__gt=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_inicio, data_hora_fim__gt=self.data_hora_inicio)

            ).exists():
                raise ValidationError("Já existe uma situação diária marcada nessa(s) data(s)!")

    @property
    def previsao_data_1(self):
        data_1 = timezone.now()
        return (self.data_hora_inicio <= data_1) and (self.data_hora_fim > data_1)

    @property
    def ausente_data_1(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now()
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_1(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now()
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def total_dias_licenca(self):
        if not (self.artigo and self.data_hora_inicio and self.data_hora_fim):
            return None

        regra = self.artigo.observacoes
        if regra == 'Artigo referidos a toque de ordem do dia útil anterior':
            return self.dias_uteis_comeca_proprio_dia if self.continuacao_licenca else self.dias_uteis_comeca_dia_anterior
        if regra == 'Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)':
            return self.dias_uteis_comeca_proprio_dia
        if regra == 'Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)':
            return self.dias_corridos_comeca_proprio_dia
        return None

    @property
    def dias_corridos_comeca_proprio_dia(self):
        oneday = timedelta(days=1)
        dt = self.data_hora_inicio.date()
        total_days = 0
        while (dt < self.data_hora_fim.date()):
            total_days += 1
            dt += oneday
        return total_days

    @property
    def dias_uteis_comeca_dia_anterior(self):
        feriados = FeriadosGlobal.objects.values_list('data', flat=True)
        oneday = timedelta(days=1)
        dt = self.data_hora_inicio.date() + oneday
        total_days = 0
        while (dt < self.data_hora_fim.date()):
            if not dt.isoweekday() in (6, 7) and dt not in feriados:
                total_days += 1
            dt += oneday
        return total_days

    @property
    def dias_uteis_comeca_proprio_dia(self):
        feriados = FeriadosGlobal.objects.values_list('data', flat=True)
        oneday = timedelta(days=1)
        dt = self.data_hora_inicio.date()
        total_days = 0
        while (dt < self.data_hora_fim.date()):
            if not dt.isoweekday() in (6, 7) and dt not in feriados:
                total_days += 1
            dt += oneday
        return total_days

    @property
    def inicio_mes_dezembro(self):
        return self.data_hora_inicio.month == 12

    @property
    def fim_mes_dezembro(self):
        return self.data_hora_fim.month == 12

    @property
    def data_hora_fim_sig(self):
        dt = self.data_hora_fim
        dtsig = dt - timedelta(days=1)
        return dtsig

    @property
    def ferias_militares_comeca_contar(self):
        if not self.artigo:
            return None
        feriados = FeriadosGlobal.objects.values_list('data', flat=True)
        dt = self.data_hora_inicio.date()

        seg_ter_qua_qui__normal = dt.isoweekday() in (1, 2, 3, 4) and ((dt + timedelta(days=1)) not in feriados)
        sex__normal = dt.isoweekday() == 5 and ((dt + timedelta(days=3)) not in feriados)

        seg__ter_fer = dt.isoweekday() == 1 and ((dt + timedelta(days=1)) in feriados)
        ter__qua_fer = dt.isoweekday() == 2 and ((dt + timedelta(days=1)) in feriados)
        qua__qui_fer = dt.isoweekday() == 3 and ((dt + timedelta(days=1)) in feriados)
        qui__sex_fer = dt.isoweekday() == 4 and ((dt + timedelta(days=1)) in feriados)
        sex__seg_fer = dt.isoweekday() == 5 and ((dt + timedelta(days=3)) in feriados)

        seg__ter_qua_fer = dt.isoweekday() == 1 and ((dt + timedelta(days=1)) in feriados) and (
                (dt + timedelta(days=2)) in feriados)
        ter__qua_qui_fer = dt.isoweekday() == 2 and ((dt + timedelta(days=1)) in feriados) and (
                (dt + timedelta(days=2)) in feriados)
        qua__qui_sex_fer = dt.isoweekday() == 3 and ((dt + timedelta(days=1)) in feriados) and (
                (dt + timedelta(days=2)) in feriados)
        qui__sex_seg_fer = dt.isoweekday() == 4 and ((dt + timedelta(days=1)) in feriados) and (
                (dt + timedelta(days=4)) in feriados)
        sex__seg_ter_fer = dt.isoweekday() == 5 and ((dt + timedelta(days=3)) in feriados) and (
                (dt + timedelta(days=4)) in feriados)

        # Dias Normais (Começa a contar no dia seguinte)
        if seg_ter_qua_qui__normal and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=1)

        # Sexta-Feira (Só começa a contar os dias apartir de Segunda-feira)
        elif sex__normal and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)


        # Segunda-feira e Terça é feriado
        elif seg__ter_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=2)

        # Terça-feira e Quarta é feriado
        elif ter__qua_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=2)

        # Quarta-feira e Quinta é feriado
        elif qua__qui_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=2)

        # Quinta-feira e Sexta é feriado
        elif qui__sex_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=4)

        # Sexta-feira e Segunda é feriado
        elif sex__seg_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=4)

        # Segunda-feira e Terça e Quarta é feriado
        elif seg__ter_qua_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)

        # Terça-feira e Quarta e Quinta é feriado
        elif ter__qua_qui_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)

        # Quarta-feira e Quinta e Sexta é feriado
        elif qua__qui_sex_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)

        # Quinta-feira e Sexta e Segunda é feriado
        elif qui__sex_seg_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=5)

        # Quinta-feira e Sexta e Segunda é feriado
        elif sex__seg_ter_fer and (
                self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM") and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=5)

        else:
            return self.data_hora_inicio

    @property
    def ferias_militares_normal_sex_seg(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)
        else:
            return self.data_hora_inicio

    @property
    def ferias_militares_normal(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=1)
        else:
            return self.data_hora_inicio

    @property
    def ferias_militares_um_feriado_sex_ter_ou_qui_seg(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=4)
        else:
            return self.data_hora_inicio

    @property
    def ferias_militares_um_feriado(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=2)
        else:
            return self.data_hora_inicio

    @property
    def ano_atual(self):
        return self.data_hora_inicio.year

    def dias_corridos_comeca_proprio_dia_extenso(self):
        return DIAS_POR_EXTENSO.get(self.dias_corridos_comeca_proprio_dia)

    def dias_uteis_comeca_dia_anterior_extenso(self):
        return DIAS_POR_EXTENSO.get(self.dias_uteis_comeca_dia_anterior)

    def dias_uteis_comeca_proprio_dia_extenso(self):
        return DIAS_POR_EXTENSO.get(self.dias_uteis_comeca_proprio_dia)


auditlog.register(PessoaVinculadaSituacaoDiariaIndividual)


@receiver(post_log, sender=PessoaVinculadaSituacaoDiariaIndividual)
def guardar_auditoria_anulacao(sender, instance, changes, log_entry, **kwargs):
    alteracao = (changes or {}).get('anulado')
    if log_entry and hasattr(instance, '_auditoria_anulacao') and alteracao and str(alteracao[1]).lower() == 'true':
        instance._auditoria_anulacao = log_entry


class AnulacaoLicencaSecretaria(models.Model):
    licenca = models.ForeignKey(
        PessoaVinculadaSituacaoDiariaIndividual, on_delete=models.CASCADE, related_name='anulacoes_secretaria',
    )
    anulada_em = models.DateTimeField(null=True, blank=True)
    anulada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+',
    )
    importada = models.BooleanField(default=False)
    alerta_reativado = models.BooleanField(default=False)
    motivo = models.CharField(max_length=255, blank=True)
    tratada_em = models.DateTimeField(null=True, blank=True)
    tratada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+',
    )
    reativada_em = models.DateTimeField(null=True, blank=True)
    reativacao_vista_em = models.DateTimeField(null=True, blank=True)
    reativacao_vista_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+',
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['licenca'], condition=Q(reativada_em__isnull=True), name='vinculadas_licenca_anulacao_aberta',
            ),
        ]

    @classmethod
    def abrangidas(cls):
        return cls.objects.filter(
            licenca__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=('Ativo', 'Adido'),
            licenca__user__pessoa_vinculada_colocacao__subunidade_id__isnull=False,
        )


# Gestão de Licença Para Férias

def anos_controlo_ferias():
    """Anos do controlo anual de férias: de 2019 até ao ano atual + 10."""
    return anos_aplicacao_choices()


class PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais(models.Model):
    class Meta:
        unique_together = ['user', 'ano']
        ordering = ['ano']
        verbose_name = 'Pessoa Vinculada - Gestão de Licença Para Férias - Controlo Anual'
        verbose_name_plural = 'Pessoa Vinculada - Gestão de Licenças Para Férias - Controlos Anuais'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_gestao_licencas_para_ferias', on_delete=models.CASCADE)
    ano = models.CharField(choices=anos_controlo_ferias, max_length=4, null=True, verbose_name='Ano')
    dias_ferias_ano_anterior = models.PositiveIntegerField(default=0, null=True, blank=False, verbose_name='Dia(s) de Férias do Ano Anterior')
    dias_ferias_ano_corrente = models.PositiveIntegerField(default=0, null=True, blank=False, verbose_name='Dia(s) de Férias do Ano Corrente')
    dias_ferias_tempo_servico = models.PositiveIntegerField(default=0, null=True, blank=False, verbose_name='Dia(s) de Férias do Tempo de Serviço')
    dias_ferias_outros = models.PositiveIntegerField(default=0, null=True, blank=False, verbose_name='Outros')

    def __str__(self):
        return '{} - {}/{}/{}/{}'.format(self.ano, self.dias_ferias_ano_anterior, self.dias_ferias_ano_corrente,
                                         self.dias_ferias_tempo_servico, self.dias_ferias_outros)

    def int_ano(self):
        int_ano_i = int(self.ano)
        return int_ano_i


auditlog.register(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais)


class PessoaVinculadaServicoInternoUnidade(models.Model):
    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada - Serviço Interno da Unidade'
        verbose_name_plural = 'Pessoa Vinculada - Serviços Internos da Unidade'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_servico_interno_unidade', on_delete=models.CASCADE)
    escala_1 = models.ForeignKey(EscalasServicoUnidade, null=True, blank=True, related_name='pessoa_vinculada_servico_interno_unidade_escala_1', verbose_name='Escala 1', on_delete=models.CASCADE)
    escala_2 = models.ForeignKey(EscalasServicoUnidade, null=True, blank=True, related_name='pessoa_vinculada_servico_interno_unidade_escala_2', verbose_name='Escala 2', on_delete=models.CASCADE)
    escala_3 = models.ForeignKey(EscalasServicoUnidade, null=True, blank=True, related_name='pessoa_vinculada_servico_interno_unidade_escala_3', verbose_name='Escala 3', on_delete=models.CASCADE)

    def __str__(self):
        if not self.escala_1 and not self.escala_2 and not self.escala_3:
            return '{}'.format(self.user)
        elif self.escala_1 and not self.escala_2 and not self.escala_3:
            return '{} - {}'.format(self.user, self.escala_1.escala)
        elif self.escala_2 and not self.escala_1 and not self.escala_3:
            return '{} - {}'.format(self.user, self.escala_2.escala)
        elif self.escala_3 and not self.escala_1 and not self.escala_2:
            return '{} - {}'.format(self.user, self.escala_3.escala)
        elif self.escala_1 and self.escala_2 and not self.escala_3:
            return '{} - {} / {}'.format(self.user, self.escala_1.escala, self.escala_2.escala)
        elif self.escala_1 and self.escala_3 and not self.escala_2:
            return '{} - {} / {}'.format(self.user, self.escala_1.escala, self.escala_3.escala)
        elif not self.escala_1 and self.escala_2 and self.escala_3:
            return '{} - {} / {}'.format(self.user, self.escala_2.escala, self.escala_3.escala)
        elif self.escala_1 and self.escala_2 and self.escala_3:
            return '{} - {} / {} / {}'.format(self.user, self.escala_1.escala, self.escala_2.escala,
                                              self.escala_3.escala)

    def clean(self):
        if self.escala_1 != '' and self.escala_1 != None or self.escala_2 != '' and self.escala_2 != None or self.escala_3 != '' and self.escala_3 != None:
            if (self.escala_1 == self.escala_2) and (self.escala_1 != None and self.escala_2 != None):
                raise ValidationError("A escala 1 é igual à escala 2!")
            elif (self.escala_1 == self.escala_3) and (self.escala_1 != None and self.escala_3 != None):
                raise ValidationError("A escala 1 é igual à escala 3!")
            elif (self.escala_2 == self.escala_3) and (self.escala_2 != None and self.escala_3 != None):
                raise ValidationError("A escala 2 é igual à escala 3!")

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaServicoInternoUnidade.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_servico_interno_unidade.save()


auditlog.register(PessoaVinculadaServicoInternoUnidade)


class PessoaVinculadaServicoExterno(models.Model):
    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada - Serviço Externo'
        verbose_name_plural = 'Pessoa Vinculada - Serviços Externos'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_servico_externo',
                                on_delete=models.CASCADE)
    escala_1 = models.ForeignKey(EscalaServicoExternoFuncoes, null=True, blank=True,
                                 related_name='pessoa_vinculada_servico_externo_escala_1',
                                 verbose_name='Escala 1', on_delete=models.CASCADE)
    escala_2 = models.ForeignKey(EscalaServicoExternoFuncoes, null=True, blank=True,
                                 related_name='pessoa_vinculada_servico_externo_escala_2',
                                 verbose_name='Escala 2', on_delete=models.CASCADE)
    escala_3 = models.ForeignKey(EscalaServicoExternoFuncoes, null=True, blank=True,
                                 related_name='pessoa_vinculada_servico_externo_escala_3',
                                 verbose_name='Escala 3', on_delete=models.CASCADE)

    def __str__(self):
        if not self.escala_1 and not self.escala_2 and not self.escala_3:
            return '{}'.format(self.user)
        elif self.escala_1 and not self.escala_2 and not self.escala_3:
            return '{} - {}'.format(self.user, self.escala_1)
        elif self.escala_2 and not self.escala_1 and not self.escala_3:
            return '{} - {}'.format(self.user, self.escala_2)
        elif self.escala_3 and not self.escala_1 and not self.escala_2:
            return '{} - {}'.format(self.user, self.escala_3)
        elif self.escala_1 and self.escala_2 and not self.escala_3:
            return '{} - {} / {}'.format(self.user, self.escala_1, self.escala_2)
        elif self.escala_1 and self.escala_3 and not self.escala_2:
            return '{} - {} / {}'.format(self.user, self.escala_1, self.escala_3)
        elif not self.escala_1 and self.escala_2 and self.escala_3:
            return '{} - {} / {}'.format(self.user, self.escala_2, self.escala_3)
        elif self.escala_1 and self.escala_2 and self.escala_3:
            return '{} - {} / {} / {}'.format(self.user, self.escala_1, self.escala_2,
                                              self.escala_3)

    def clean(self):
        if self.escala_1 != '' and self.escala_1 != None or self.escala_2 != '' and self.escala_2 != None or self.escala_3 != '' and self.escala_3 != None:
            if (self.escala_1 == self.escala_2) and (self.escala_1 != None and self.escala_2 != None):
                raise ValidationError("A escala 1 é igual à escala 2!")
            elif (self.escala_1 == self.escala_3) and (self.escala_1 != None and self.escala_3 != None):
                raise ValidationError("A escala 1 é igual à escala 3!")
            elif (self.escala_2 == self.escala_3) and (self.escala_2 != None and self.escala_3 != None):
                raise ValidationError("A escala 2 é igual à escala 3!")

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaServicoExterno.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_servico_externo.save()


auditlog.register(PessoaVinculadaServicoExterno)




class PessoaVinculadaGestaoPAF(models.Model):
    SEMESTRE = (
        ('1', '1º Semestre'),
        ('2', '2º Semestre'),
    )

    CLASSIFICACAO = (
        ('Cumpre', 'Cumpre'),
        ('Não Cumpre', 'Não Cumpre'),
        ('F-Incap. Temporária', 'F-Incap. Temporária'),
        ('F-Incap. Permanente', 'F-Incap. Permanente'),
        ('F-Ausente em Missão', 'F-Ausente em Missão'),
        ('F-Outros Motivos', 'F-Outros Motivos'),
    )

    class Meta:
        unique_together = ('user', 'ano', 'semestre')
        ordering = [
            'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
            'ano',
            'semestre'
        ]
        verbose_name = 'Pessoa Vinculada - Gestão das PAF'
        verbose_name_plural = 'Pessoa Vinculada - Gestão das PAF'
        indexes = [
            Index(fields=['ano', 'semestre']),
            Index(fields=['user', 'ano', 'semestre']),
        ]

    user = models.ForeignKey(User, related_name='pessoa_vinculada_gestao_paf', on_delete=models.CASCADE)
    ano = models.CharField(max_length=4, null=True, blank=False, verbose_name='Ano')
    semestre = models.CharField(choices=SEMESTRE, max_length=30, null=True, verbose_name='Semestre')
    dispensa = models.BooleanField(default=False, verbose_name='Dispensado')
    observacoes_subunidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações (Subunidade)')
    realizacao = models.BooleanField(default=False, verbose_name='Realizadas')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    classificacao = models.CharField(choices=CLASSIFICACAO, max_length=30, null=True, blank=True, verbose_name='Classificação')
    observacoes_efm = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações (EFM)')

    def __str__(self):
        return f'{self.user} - {self.ano}/{self.semestre}: {self.classificacao}'

    def clean(self):
        """
        Regras:
        - Se classificacao for uma "F-*", então NÃO pode estar realizado nem ter data.
        - Se NÃO for uma "F-*":
            - Se realizacao=True => data e classificacao obrigatórias.
            - Se realizacao=False => não deve ter data nem classificacao.
        """
        falta_codes = {
            "F-Incap. Temporária",
            "F-Incap. Permanente",
            "F-Ausente em Missão",
            "F-Outros Motivos",
        }

        realizacao = bool(self.realizacao)
        data_preenchida = self.data is not None
        classificacao = (self.classificacao or "").strip()
        classificacao_preenchida = bool(classificacao)

        e_falta = classificacao in falta_codes

        # Se é falta, não pode ter realização nem data
        if e_falta:
            if realizacao or data_preenchida:
                raise ValidationError("Se a classificação for uma falta (F-*), não pode marcar 'Realizadas' nem preencher data.")
            return

        # Não é falta:
        if realizacao:
            if not data_preenchida or not classificacao_preenchida:
                raise ValidationError("Se o militar realizou as provas, tem de preencher obrigatoriamente Data e Classificação.")
        else:
            if data_preenchida or classificacao_preenchida:
                raise ValidationError("Se o militar NÃO realizou as provas, não deve preencher Data nem Classificação (a menos que seja falta F-*).")


auditlog.register(PessoaVinculadaGestaoPAF)


class PessoaVinculadaAlimentacaoDinheiro(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'PessoaVinculada - Alimentação em Dinheiro'
        verbose_name_plural = 'PessoaVinculada - Alimentação em Dinheiro'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_alimentacao_dinheiro', on_delete=models.CASCADE)
    estado = models.BooleanField(default=False, verbose_name='Ativa')
    ordem_servico = models.CharField(max_length=30, null=True, blank=True, verbose_name='Publicação')
    data = models.DateField(null=True, blank=False, verbose_name='Data')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaAlimentacaoDinheiro.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_alimentacao_dinheiro.save()


auditlog.register(PessoaVinculadaAlimentacaoDinheiro)


# SECRETARIA DO COMANDO

class GuiasMarcha(models.Model):
    class Meta:
        ordering = ['-ano', '-numero']
        verbose_name = 'SecrCmd - Guia de Marcha'
        verbose_name_plural = 'SecrCmd - Guias de Marcha'
        unique_together = ('numero', 'ano')

    individual = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    individual_pedido = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name='pessoa_vinculada_guia_marcha_pessoa_pedido', on_delete=models.CASCADE)
    coletiva_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_11 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_12 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_13 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_14 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_15 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_16 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_17 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_18 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_19 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_20 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_21 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_22 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_23 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_24 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_25 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_26 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_27 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_28 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_29 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_30 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_31 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_32 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_33 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_34 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_35 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_36 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_37 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_38 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_39 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_40 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_41 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_42 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_43 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_44 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_45 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_46 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_47 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_48 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_49 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_50 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_51 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_52 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_53 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_54 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_55 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_56 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_57 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_58 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_59 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_60 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_61 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_62 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_63 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_64 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_65 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_66 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_11 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_12 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_13 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_14 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_15 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_16 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_17 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_18 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_19 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_20 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_21 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_22 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_23 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_24 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_25 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_26 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_27 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_28 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_29 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_30 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_31 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_32 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_33 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_34 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_35 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_36 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_37 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_38 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_39 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_40 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_41 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_42 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_43 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_44 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_45 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_46 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_47 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_48 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_49 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_50 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_51 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_52 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_53 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_54 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_55 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_56 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_57 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_58 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_59 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_60 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_61 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_62 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_63 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_64 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_65 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    coletiva_observacoes_66 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_11 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_12 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_13 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_14 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_15 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_16 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_17 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_18 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_19 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_20 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_21 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_22 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_23 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_24 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_25 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_26 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_27 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_28 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_29 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_30 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_31 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_32 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_33 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_34 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_35 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_36 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_37 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_38 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_39 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_40 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_41 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_42 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_43 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_44 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_45 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_46 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_47 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_48 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_49 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    anexos_50 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    tipo = models.CharField(max_length=70, null=True, blank=True, verbose_name='Tipo')
    numero = models.PositiveIntegerField(null=True, blank=True, verbose_name='Número')
    ano = models.CharField(max_length=70, null=True, blank=True, verbose_name='Ano')
    numero_aut = models.CharField(max_length=70, null=True, blank=True, verbose_name='Nº Aut.')
    unidade_superior = models.CharField(max_length=70, null=True, blank=True, verbose_name='Unidade Superior')
    unidade = models.CharField(max_length=70, null=True, blank=True, verbose_name='Un (a)')
    subunidade = models.CharField(max_length=70, null=True, blank=True, verbose_name='Subunidade')
    em_virtude_de_l1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    em_virtude_de_l2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    marcha_deste = models.CharField(max_length=255, null=True, blank=True, verbose_name='Marcha deste')
    em = models.CharField(max_length=255, null=True, blank=True, verbose_name='Em')
    para = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    para_pedido = models.ForeignKey(DestinoGuiasMarcha, null=True, blank=True, related_name='pessoa_vinculada_guia_marcha_destino', on_delete=models.CASCADE)
    a_fim_de_l1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    a_fim_de_l2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    pela_seguinte_via = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    pela_seguinte_via_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    data_hora_inicio = models.DateTimeField(null=True, blank=True, verbose_name='')
    data_hora_fim = models.DateTimeField(null=True, blank=True, verbose_name='')
    situacao_administrativa = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    estado_pagamento = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    guia_transferencia_vencimentos = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    entidade_suporta_custos = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    atividade_pa_l10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    publicacao_marcha = models.CharField(max_length=20, null=True, blank=True, verbose_name='')
    data_publicacao_marcha = models.DateField(null=True, blank=True, verbose_name='Data Publicação Marcha')
    publicacao_regresso = models.CharField(max_length=20, null=True, blank=True, verbose_name='')
    data_publicacao_regresso = models.DateField(null=True, blank=True, verbose_name='Data Publicação Regresso')
    pameex = models.BooleanField(default=False, verbose_name='PAMEEx')
    destino_interno_1 = models.BooleanField(default=False, verbose_name='Secção Pessoal')
    destino_interno_2 = models.BooleanField(default=False, verbose_name='Matrícula')
    destino_interno_3 = models.BooleanField(default=False, verbose_name='Financeira')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    delegacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    funcao_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    nome_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    posto_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    colocacao_transfererencia = models.BooleanField(default=False, verbose_name='')
    ignorar_alertas = models.BooleanField(default=False, verbose_name='Ignorar Alertas')

    def __str__(self):
        return '{}/{}'.format(self.numero, self.ano)

    @property
    def inicio_mes_dezembro(self):
        return self.data_hora_inicio.month == 12

    @property
    def fim_mes_dezembro(self):
        return self.data_hora_fim.month == 12


auditlog.register(GuiasMarcha)


def validar_numero(valor):
    if len(valor) != 4:
        raise ValidationError("Tem de ter exatamente 4 números. (Ex. 0012)")


class GuiasMarchaExternas(models.Model):
    TIPO_GUIA_MARCHA = (
        ("Individual", "Individual"),
        ("Coletiva", "Coletiva"),
    )

    ARQUIVAMENTO = (
        ("RTm", "RTm"),
        ("Unidade Origem", "Unidade Origem"),
    )

    class Meta:
        ordering = ['-data_hora_apresentacao']
        verbose_name = 'SecrCmd - Guia de Marcha - Externa'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Externas'

    tipo = models.CharField(max_length=255, null=False, choices=TIPO_GUIA_MARCHA, blank=True, verbose_name='Tipo')
    numero = models.CharField(max_length=4, null=True, blank=True, verbose_name='Número', validators=[RegexValidator(regex=r'^\d{4}$'), validar_numero])
    origem = models.ForeignKey(DestinoGuiasMarcha, null=True, blank=False, verbose_name='Origem', on_delete=models.CASCADE)
    identificacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Identificação')
    data_hora_apresentacao = models.DateTimeField(null=True, blank=True, verbose_name='Data de Apresentação')
    arquivamento = models.CharField(max_length=255, choices=ARQUIVAMENTO, null=True, blank=False, verbose_name='Arquivamento')
    pedido_vp = models.BooleanField(default=False, verbose_name='Pedido uso Viatura Própria')
    envio_copia_vp = models.BooleanField(default=False, verbose_name='Cópia enviada para Unidade Origem (VP)')
    data_envio = models.DateField(null=True, blank=True, verbose_name='Data de Envio')
    publicada_os = models.BooleanField(default=False, verbose_name='Publicada em O.S.')
    entregue = models.BooleanField(default=False, verbose_name='Entregue ao militar')
    data_entrega = models.DateField(null=True, blank=True, verbose_name='Data de Entrega')
    ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem Serviço')
    data_ordem_servico = models.DateField(null=True, blank=True, verbose_name='Data de publicação em Ordem Serviço')
    conclusao = models.BooleanField(default=False, verbose_name='Concluída')
    data_conclusao = models.DateField(null=True, blank=True, verbose_name='Data de Conclusão')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    publicada_os_regresso = models.BooleanField(default=False, verbose_name='Publicada em O.S. - Regresso')
    ordem_servico_regresso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem Serviço - Regresso')
    data_ordem_servico_regresso = models.DateField(null=True, blank=True, verbose_name='Data de publicação em O.S. - Regresso')
    curso_formacao = models.BooleanField(default=False, verbose_name='Curso/Formação')
    ignorar_alertas = models.BooleanField(default=False, verbose_name='Ignorar Alertas')

    def __str__(self):
        return '{} / {}'.format(self.numero, self.origem)


auditlog.register(GuiasMarchaExternas)


class GuiasMarchaExternasSinopses(models.Model):
    class Meta:
        ordering = ['-numero']
        verbose_name = 'SecrCmd - Externa - Sinopse'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Externas - Sinopses'

    numero = models.CharField(max_length=255, null=True, blank=False, verbose_name='Número')
    destino = models.ForeignKey(DestinoGuiasMarcha, null=True, blank=False, verbose_name='Destino', on_delete=models.CASCADE)
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Entrada GesDoc')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    via_a_devolver = models.CharField(max_length=255, null=True, blank=True, verbose_name='Via a devolver')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    guias_marcha = models.ManyToManyField(GuiasMarchaExternas, blank=False, verbose_name='Guias de Marcha')
    recebido = models.BooleanField(default=False, verbose_name='Recebido')
    data_recebido = models.DateField(null=True, blank=True, verbose_name='Data de Recebido')

    def __str__(self):
        return '{} / {}'.format(self.numero, self.data, self.destino)


auditlog.register(GuiasMarchaExternasSinopses)


class GuiasMarchaInternasSinopses(models.Model):
    class Meta:
        ordering = ['-numero']
        verbose_name = 'SecrCmd - Guia de Marcha - Externa - Sinopse'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Externas - Sinopses'

    numero = models.CharField(max_length=255, null=True, blank=False, verbose_name='Número')
    destino = models.ForeignKey(DestinoGuiasMarcha, null=True, blank=False, verbose_name='Destino', on_delete=models.CASCADE)
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Entrada GesDoc')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    via_a_devolver = models.CharField(max_length=255, null=True, blank=True, verbose_name='Via a devolver')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    guias_marcha = models.ManyToManyField(GuiasMarcha, blank=False, verbose_name='Guias de Marcha')
    recebido = models.BooleanField(default=False, verbose_name='Recebido')
    data_recebido = models.DateField(null=True, blank=True, verbose_name='Data de Recebido')

    def __str__(self):
        return '{} / {}'.format(self.numero, self.data, self.destino)


auditlog.register(GuiasMarchaInternasSinopses)


class SinopsesManuais(models.Model):
    class Meta:
        ordering = ['-numero']
        verbose_name = 'SecrCmd - Sinopse Manual'
        verbose_name_plural = 'SecrCmd - Sinopses Manuais'

    numero = models.CharField(max_length=255, null=True, blank=False, verbose_name='Número')
    destino = models.CharField(max_length=255, null=True, blank=False, verbose_name='Destino')
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Entrada GesDoc')
    morada = models.CharField(max_length=255, null=True, blank=True, verbose_name='Morada')
    codigo_postal = models.CharField(max_length=8, null=True, blank=True, verbose_name='Código Postal (formato 1234-567)')
    localidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Localidade')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    via_a_devolver = models.CharField(max_length=255, null=True, blank=True, verbose_name='Via a devolver')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    item1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 1')
    item2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 2')
    item3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 3')
    item4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 4')
    item5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 5')
    item6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 6')
    item7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 7')
    item8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 8')
    item9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 9')
    item10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Item 10')
    observacoes1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 1')
    observacoes2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 2')
    observacoes3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 3')
    observacoes4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 4')
    observacoes5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 5')
    observacoes6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 6')
    observacoes7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 7')
    observacoes8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 8')
    observacoes9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 9')
    observacoes10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações 10')
    quantidade1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 1')
    quantidade2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 2')
    quantidade3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 3')
    quantidade4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 4')
    quantidade5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 5')
    quantidade6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 6')
    quantidade7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 7')
    quantidade8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 8')
    quantidade9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 9')
    quantidade10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Quantidade 10')
    recebido = models.BooleanField(default=False, verbose_name='Recebido')
    data_recebido = models.DateField(null=True, blank=True, verbose_name='Data de Recebido')

    def __str__(self):
        return '{} / {}'.format(self.numero, self.data, self.destino)

    def codigo_postal_formatado(self):
        if self.codigo_postal:
            return '{}-{}'.format(self.codigo_postal[:4], self.codigo_postal[-3:])

    def morada_completa(self):
        if self.codigo_postal and self.morada and self.localidade:
            return '{}, {}-{} - {}'.format(self.morada, self.codigo_postal[:4], self.codigo_postal[-3:], self.localidade)


auditlog.register(SinopsesManuais)


## Pedido de VAP antigo ##
class GuiasMarchaAutorizacaoVAP(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'SecrCmd - Guia de Marcha - Pedido Autorização VAP'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Pedidos Autorização VAP'

    requisitante = models.CharField(max_length=255, null=True, blank=True, verbose_name='Requisitante')
    unidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Unidade')
    localidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Localidade')
    destino = models.CharField(max_length=255, null=True, blank=True, verbose_name='Destino')
    despacho = models.CharField(max_length=255, null=True, blank=True, verbose_name='Despacho')
    matricula = models.CharField(max_length=255, null=True, blank=True, verbose_name='Matricula')
    transporta_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 1')
    transporta_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 2')
    transporta_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 3')
    transporta_4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 4')
    transporta_5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 5')
    transporta_6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Transporta 6')
    opcao_1 = models.BooleanField(default=False, verbose_name='Opção 1')
    opcao_2 = models.BooleanField(default=False, verbose_name='Opção 2')
    opcao_3 = models.BooleanField(default=False, verbose_name='Opção 3')
    opcao_4 = models.BooleanField(default=False, verbose_name='Opção 4')
    opcao_5 = models.BooleanField(default=False, verbose_name='Opção 5')
    data = models.DateField(null=True, blank=True, verbose_name='Data')

    def __str__(self):
        return '{} / {}'.format(self.data, self.requisitante)


auditlog.register(GuiasMarchaAutorizacaoVAP)


## Novo pedido de VAP 2024 ##
class GuiasMarchaPedidoVAP(models.Model):
    ESTADO_ATUAL_VAP = (
        ("", ""),
        ("Em processamento", "Em processamento"),
        ("Processado", "Processado"),
        ("Anulado", "Anulado"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'SecrCmd - Guia de Marcha - Pedido VAP'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Pedidos VAP'

    guia_marcha = models.OneToOneField(GuiasMarcha, related_name='pessoa_vinculada_guia_marcha_pedido_vap', on_delete=models.CASCADE)
    despacho = models.CharField(max_length=255, null=True, blank=True, verbose_name='Despacho')
    matricula = models.CharField(max_length=255, null=True, blank=True, verbose_name='Matricula')
    transporta_1 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_1', max_length=255, null=True, blank=True, verbose_name='Transporta 1', on_delete=models.SET_NULL)
    transporta_2 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_2', max_length=255, null=True, blank=True, verbose_name='Transporta 2', on_delete=models.SET_NULL)
    transporta_3 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_3', max_length=255, null=True, blank=True, verbose_name='Transporta 3', on_delete=models.SET_NULL)
    transporta_4 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_4', max_length=255, null=True, blank=True, verbose_name='Transporta 4', on_delete=models.SET_NULL)
    transporta_5 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_5', max_length=255, null=True, blank=True, verbose_name='Transporta 5', on_delete=models.SET_NULL)
    transporta_6 = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_vap_transporta_6', max_length=255, null=True, blank=True, verbose_name='Transporta 6', on_delete=models.SET_NULL)
    guia_marcha_transporta_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 1')
    guia_marcha_transporta_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 2')
    guia_marcha_transporta_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 3')
    guia_marcha_transporta_4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 4')
    guia_marcha_transporta_5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 5')
    guia_marcha_transporta_6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='GM Transporta 6')
    opcao_1 = models.BooleanField(default=False, verbose_name='Opção 1')
    opcao_2 = models.BooleanField(default=False, verbose_name='Opção 2')
    opcao_3 = models.BooleanField(default=False, verbose_name='Opção 3')
    opcao_4 = models.BooleanField(default=False, verbose_name='Opção 4')
    opcao_5 = models.BooleanField(default=False, verbose_name='Opção 5')
    opcao_6 = models.BooleanField(default=False, verbose_name='Opção 6')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    estado = models.CharField(max_length=255, choices=ESTADO_ATUAL_VAP, null=True, blank=True, verbose_name='Estado atual')
    data_estado = models.DateField(null=True, blank=True, verbose_name='Data')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    conta_corrente = models.CharField(max_length=255, null=True, blank=True, verbose_name='Conta Corrente')
    ida_volta = models.BooleanField(default=True, verbose_name='Ida e Volta')
    data_regresso_gm = models.DateField(null=True, blank=True, verbose_name='Data de Regresso')
    distancia_manual = models.PositiveIntegerField(null=True, blank=True, verbose_name='Distância (manual)')
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Entrada GesDoc')

    def __str__(self):
        return '[{}] {} / {}'.format(self.id, self.data, self.guia_marcha.individual)

    def contar_transportados(self):
        campos_transporte = [
            self.transporta_1,
            self.transporta_2,
            self.transporta_3,
            self.transporta_4,
            self.transporta_5,
            self.transporta_6,
        ]
        return sum(1 for campo in campos_transporte if campo) + 1


auditlog.register(GuiasMarchaPedidoVAP)


class GuiasMarchaRequisicaoTransporteMotivos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'SecrCmd - Guia de Marcha - Requisição de Transporte - Motivo'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Requisições de Transporte - Motivos'

    motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')
    codigo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Código')

    def __str__(self):
        return '{}'.format(self.motivo)


auditlog.register(GuiasMarchaRequisicaoTransporteMotivos)


class GuiasMarchaRequisicaoTransporte(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'SecrCmd - Guia de Marcha - Requisições de Transporte'
        verbose_name_plural = 'SecrCmd - Guias de Marcha - Requisições de Transporte'

    exemplar_nr = models.CharField(max_length=2, null=True, blank=True, verbose_name='Exemplar n.º')
    requisicao_nr_1 = models.PositiveIntegerField(null=True, blank=True, verbose_name='', validators=[MaxValueValidator(999)])
    requisicao_nr_2 = models.CharField(max_length=1, null=True, blank=True, verbose_name='')
    requisicao_nr_3 = models.CharField(max_length=1, null=True, blank=True, verbose_name='')
    requisita_se_a = models.CharField(max_length=255, null=True, blank=True, verbose_name='Requisita-se a:')
    via_ferea_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c11 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c12 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c13 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c14 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c15 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c16 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c17 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    utente_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 1')
    utente_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 2')
    utente_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 3')
    motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')
    pessoal = models.BooleanField(default=False, verbose_name='Pessoal')
    familiar = models.BooleanField(default=False, verbose_name='Familiar')
    quadro = models.BooleanField(default=False, verbose_name='QP')
    obrigatorio = models.BooleanField(default=False, verbose_name='SMO')
    despacho_que_autoriza = models.CharField(max_length=255, null=True, blank=True, verbose_name='Despacho')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    delegacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    funcao_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    nome_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    posto_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')

    def __str__(self):
        return '[611{}] {}'.format(self.requisicao_nr_1, self.requisita_se_a)

    def nr_primeiro_digito(self):
        nr = self.requisicao_nr_1
        if nr > 99:
            p_nr = int(str(nr)[:1])
        else:
            p_nr = 0

        return p_nr

    def nr_segundo_digito(self):
        nr = self.requisicao_nr_1
        if nr > 9:
            p_nr = int(str(nr)[:1])
        else:
            p_nr = 0

        return p_nr

    def nr_terceiro_digito(self):
        nr = self.requisicao_nr_1
        p_nr = int(str(nr)[-1:])
        return p_nr

    def duplicado_exemplar_nr(self):
        nr = self.exemplar_nr
        dup_nr = int(nr) + 1
        return dup_nr


auditlog.register(GuiasMarchaRequisicaoTransporte)


# SOIS

class PessoaVinculadaCredenciacoes(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'SOIS - Credenciação'
        verbose_name_plural = 'SOIS - Credenciações'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_credenciacoes', on_delete=models.CASCADE)
    funcao = models.CharField(max_length=50, null=True, blank=True, verbose_name='Função a credenciar')
    data_inicio_funcao = models.DateField(null=True, blank=True, verbose_name='Data de inicío de função')
    grau = models.ForeignKey(GrausCredenciacoes, verbose_name='Grau', on_delete=models.CASCADE)
    aguardar_despacho = models.BooleanField(default=False, verbose_name='Aguardar despacho')
    data_inicio_processo = models.DateField(null=True, blank=True, verbose_name='Data de início do processo')
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de fim')
    nr_certificado = models.CharField(max_length=300, null=True, blank=True, verbose_name='N.º Certificado')
    data_despacho = models.DateField(null=True, blank=True, verbose_name='Data do despacho')
    despacho = models.CharField(max_length=300, null=True, blank=True, verbose_name='Despacho')
    alteracoes_obs = models.CharField(max_length=40, null=True, blank=True, verbose_name='Alterações/Obs.')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')
    abaixamento = models.BooleanField(default=False, verbose_name='Abaixamento')

    def __str__(self):
        return '{}'.format(self.grau.grau_abreviatura)


auditlog.register(PessoaVinculadaCredenciacoes)


class SOISRegistoCorrespondencia(models.Model):
    TIPO_CORRESPONDENCIA = (
        ("Entrada", "Entrada"),
        ("Saída", "Saída"),
    )

    class Meta:
        ordering = ['pk']
        verbose_name = 'SOIS - Registo de Correspondência'
        verbose_name_plural = 'SOIS - Registos de Correspondência'

    tipo = models.CharField(max_length=255, choices=TIPO_CORRESPONDENCIA, null=True, blank=True, verbose_name='Tipo')
    numero_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nr.º GesDoc')
    numero = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nr.º')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    assunto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Assunto')
    remetente = models.CharField(max_length=255, null=True, blank=True, verbose_name='Remetente')
    classificacao_seguranca = models.CharField(max_length=255, null=True, blank=True, verbose_name='Classificação de Segurança')
    numero_correspondencia = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nr.º Correspondência')
    data_correspondencia = models.DateField(null=True, blank=True, verbose_name='Data da Correspondência')
    processo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Processo')
    destino = models.CharField(max_length=255, null=True, blank=True, verbose_name='Destino')
    recepcao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Recepção')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '[{}] {} - {} - {}'.format(self.tipo, self.numero, self.data, self.assunto)


auditlog.register(SOISRegistoCorrespondencia)


class SOISEstadoAlerta(models.Model):
    ESTADO_ALERTA = (
        ("A", "Alfa"),
        ("B", "Bravo"),
        ("C", "Charlie"),
        ("D", "Delta"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'SOIS - Estado Alerta'
        verbose_name_plural = 'SOIS - Estado Alerta'

    estado_alerta = models.CharField(max_length=255, choices=ESTADO_ALERTA, null=True, blank=True, verbose_name='Estado de Alerta')
    data_hora_inicio = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de Início')
    medidas = models.CharField(max_length=255, null=True, blank=True, verbose_name='Com as medidas:')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - Desde {} ({})/ Medidas: {}'.format(self.estado_alerta, self.data_hora_inicio, self.observacoes, self.medidas)


auditlog.register(SOISEstadoAlerta)


class SOISEstadoPameex(models.Model):
    ESTADO_PAMEEX = (
        ("Desativado", "Desativado"),
        ("Verde", "Verde"),
        ("Azul", "Azul"),
        ("Amarelo", "Amarelo"),
        ("Laranja", "Laranja"),
        ("Vermelho", "Vermelho"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'SOIS - Estado PAMEEx'
        verbose_name_plural = 'SOIS - Estado PAMEEx'

    grau_prontidao = models.CharField(max_length=255, choices=ESTADO_PAMEEX, null=True, blank=True, verbose_name='Estado de Alerta/Grau de prontidão')
    data_hora_inicio = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de Início')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - Desde {}'.format(self.grau_prontidao, self.data_hora_inicio)


auditlog.register(SOISEstadoPameex)


class SOISRequerimentos(models.Model):
    FINALIDADE = (
        ("", ""),
        ("Utilização das infraestruturas desportivas", "Utilização das infraestruturas desportivas"),
        ("Outra", "Outra"),
    )

    class Meta:
        ordering = ['ano', 'numero']
        verbose_name = 'SOIS - Requerimento'
        verbose_name_plural = 'SOIS - Requerimentos'

    numero = models.PositiveIntegerField(null=True, blank=False, verbose_name='Número do Requerimento/Autorização')
    ano = models.PositiveIntegerField(null=True, blank=False, verbose_name='Ano')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    finalidade = models.CharField(max_length=255, choices=FINALIDADE, null=True, blank=False, verbose_name='Tipo')
    finalidade_outra = models.CharField(max_length=255, null=True, blank=True, verbose_name='Finalidade (Outra)')
    nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome do requerente')
    nr_cc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º do CC')
    data_hora_inicio = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de Início')
    data_hora_fim = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora de Fim')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '[{}/{}] {} - {} [De {} a {}]'.format(self.numero, self.ano, self.nome, self.nr_cc, self.data_hora_inicio, self.data_hora_fim)


auditlog.register(SOISRequerimentos)


class SOISMaterial(models.Model):
    class Meta:
        ordering = ['material']
        verbose_name = 'SOIS - Material'
        verbose_name_plural = 'SOIS - Materiais'

    material = models.CharField(max_length=255, null=True, blank=True, verbose_name='Material')
    foto = models.FileField(upload_to='img_fotos_material_sois/', blank=True, null=True, verbose_name='Foto')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.material)


auditlog.register(SOISMaterial)


class SOISRequisicaoMaterial(models.Model):
    class Meta:
        ordering = ['material']
        verbose_name = 'SOIS - Requisição de Material'
        verbose_name_plural = 'SOIS - Requisição de Materiais'

    material = models.ForeignKey(SOISMaterial, related_name='sois_material_requisitado', verbose_name='Material', on_delete=models.CASCADE)
    quantidade_requisitada = models.PositiveIntegerField(null=True, blank=True, verbose_name='Quantidade requisitada')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    quantidade_recebida = models.PositiveIntegerField(null=True, blank=True, verbose_name='Quantidade recebida')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}: {} / {}'.format(self.material, self.quantidade_requisitada, self.quantidade_recebida)


auditlog.register(SOISRequisicaoMaterial)


class SOISEntregaMaterial(models.Model):
    class Meta:
        ordering = ['material']
        verbose_name = 'SOIS - Entrega de Material'
        verbose_name_plural = 'SOIS - Entrega de Materiais'

    material = models.ForeignKey(SOISMaterial, related_name='sois_material_entregue', verbose_name='Material', on_delete=models.CASCADE)
    quantidade_entregue = models.PositiveIntegerField(null=True, blank=True, verbose_name='Quantidade entregue')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    user = models.ForeignKey(PessoaVinculada, related_name='sois_material_entregue_pessoa', null=True, blank=True, verbose_name='Entregue a:', on_delete=models.CASCADE)
    entregue_nim = models.CharField(max_length=255, null=True, blank=True, verbose_name='NIM')
    entregue_posto = models.ForeignKey(PostosCategoriasCivis, related_name='sois_material_posto', null=True, blank=True, verbose_name='Posto', on_delete=models.CASCADE)
    entregue_nome = models.CharField(max_length=255, null=True, blank=True, verbose_name='Nome')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}: {} / {}'.format(self.material, self.quantidade_entregue, self.data)


auditlog.register(SOISEntregaMaterial)


# MATERIAL ATRIBUIDO A PESSOA

class PessoaVinculadaMaterialAtribuido(models.Model):
    class Meta:
        ordering = ['tipo']
        verbose_name = 'Pessoa Vinculada - Material Atribuído'
        verbose_name_plural = 'Pessoas Vinculadas - Materiais Atribuídos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_material_atribuido', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Tipo')
    descricao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Descrição')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    numero = models.CharField(max_length=255, null=True, blank=True, verbose_name='Número/Identificação')
    data = models.DateField(null=True, blank=True, verbose_name='Data de Atribuíção')

    def __str__(self):
        return '{} - {} - {}'.format(self.tipo, self.descricao, self.numero)


auditlog.register(PessoaVinculadaMaterialAtribuido)


# DISPENSA DE DSERVIÇO

class PessoaVinculadaDispensaServico(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Pessoa Vinculada - Dispensa de Serviço'
        verbose_name_plural = 'Pessoa Vinculada - Dispensas de Serviço'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_dispensa_escala', on_delete=models.CASCADE)
    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de fim')
    ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem Serviço')
    data_ordem_servico = models.DateField(null=True, blank=True, verbose_name='Data de publicação em Ordem Serviço')
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º GesDoc')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - De: {}; Até: {}'.format(self.user.pessoa_vinculada.nim_posto_nome_apelido_em_uso, self.data_hora_inicio, self.data_hora_fim)

    def clean(self):
        data_hora_inicio = self.data_hora_inicio
        data_hora_fim = self.data_hora_fim

        if data_hora_inicio >= data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser maior que a Data/Hora de fim!")

        elif data_hora_inicio == data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser igual á Data/Hora de fim!")

        elif PessoaVinculadaDispensaServico.objects.exclude(id=self.id).filter(user_id=self.user_id).filter(
                Q(data_hora_inicio__gte=self.data_hora_inicio, data_hora_fim__lt=self.data_hora_fim) |
                Q(data_hora_fim__gt=self.data_hora_inicio, data_hora_fim__lte=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_fim, data_hora_fim__gt=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_inicio, data_hora_fim__gt=self.data_hora_inicio)).exists():
            raise ValidationError("Já existe uma dispensa marcada nessa(s) data(s)!")


auditlog.register(PessoaVinculadaDispensaServico)


# Pessoa Vinculada - Pedido de Parqueamento

class SOISPedidoParqueamento(models.Model):
    class Meta:
        ordering = ['numero']
        verbose_name = 'SOIS - Pedido de Parqueamento'
        verbose_name_plural = 'SOIS - Pedidos de Parqueamento'
        unique_together = ('numero', 'user_interno', 'user_externo')

    user_interno = models.OneToOneField(User, unique=True, null=True, blank=True, related_name='pessoa_vinculada_user_interno', on_delete=models.CASCADE)
    user_externo = models.OneToOneField(PessoaNaoVinculada, unique=True, null=True, blank=True, related_name='pessoa_vinculada_user_externo', on_delete=models.CASCADE)
    numero = models.PositiveIntegerField(null=True, unique=True, blank=True, verbose_name='Nº do Cartão')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    viatura_1_marca = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 1 - Marca')
    viatura_1_matricula = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 1 - Matricula')
    viatura_2_marca = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 2 - Marca')
    viatura_2_matricula = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 2 - Matricula')
    viatura_3_marca = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 3 - Marca')
    viatura_3_matricula = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 3 - Matricula')
    viatura_4_marca = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 4 - Marca')
    viatura_4_matricula = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 4 - Matricula')
    viatura_5_marca = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 5 - Marca')
    viatura_5_matricula = models.CharField(max_length=200, null=True, blank=True, verbose_name='Viatura 5 - Matricula')
    imp_viatura_1_matricula = models.BooleanField(null=True, verbose_name='Imprimir Matrícula 1')
    imp_viatura_2_matricula = models.BooleanField(null=True, verbose_name='Imprimir Matrícula 2')
    imp_viatura_3_matricula = models.BooleanField(null=True, verbose_name='Imprimir Matrícula 3')
    imp_viatura_4_matricula = models.BooleanField(null=True, verbose_name='Imprimir Matrícula 4')
    imp_viatura_5_matricula = models.BooleanField(null=True, verbose_name='Imprimir Matrícula 5')
    frequencia_curso = models.BooleanField(default=False, verbose_name='Frequência de Curso')
    frequencia_curso_data_inicio = models.DateField(null=True, blank=True, verbose_name='Frequência de Curso - Data de Início')
    frequencia_curso_data_fim = models.DateField(null=True, blank=True, verbose_name='Frequência de Curso - Data de Fim')
    colocacao_unidade = models.BooleanField(default=False, verbose_name='Colocação na Unidade')
    diligencia = models.BooleanField(default=False, verbose_name='Diligência')
    diligencia_data_inicio = models.DateField(null=True, blank=True, verbose_name='Diligência - Data de Início')
    diligencia_data_fim = models.DateField(null=True, blank=True, verbose_name='Diligência - Data de Fim')
    outra_situacao = models.BooleanField(default=False, verbose_name='Outra situação')
    outra_situacao_descricao = models.CharField(max_length=200, null=True, blank=True, verbose_name='Outra situação - Descrição')
    dua_livrete = models.FileField(upload_to='files_sois_pedido_parqueamento/', null=True, blank=True, verbose_name='Documento Único Automóvel/Livrete (pdf)')
    infracao_1_data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao_1_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')
    infracao_2_data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao_2_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')
    infracao_3_data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao_3_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')
    infracao_4_data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao_4_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')
    infracao_5_data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao_5_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')
    bloqueado = models.BooleanField(default=False, verbose_name='Bloqueado')
    bloqueado_data_inicio = models.DateField(null=True, blank=True, verbose_name='Início')
    bloqueado_data_fim = models.DateField(null=True, blank=True, verbose_name='Início')
    bloqueado_observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.numero)

    def clean(self):
        user_i = self.user_interno
        user_e = self.user_externo

        if SOISPedidoParqueamento.objects.exclude(id=self.id).filter(numero=self.numero).exists():
            raise ValidationError("Já existe um cartão com esse número!")

        elif user_i:
            if SOISPedidoParqueamento.objects.exclude(id=self.id).filter(user_interno=self.user_interno.id).exists():
                raise ValidationError("Esta pessoa já tem um cartão atribuído!")

        elif user_e:
            if SOISPedidoParqueamento.objects.exclude(id=self.id).filter(user_externo=self.user_externo.id).exists():
                raise ValidationError("Esta pessoa já tem um cartão atribuído!")


auditlog.register(SOISPedidoParqueamento)


# SOIS Cartões Magnéticos

class SOISCartoesMagneticos(models.Model):
    class Meta:
        ordering = ['numero']
        verbose_name = 'SOIS - Pedido de Cartão Magnético'
        verbose_name_plural = 'SOIS - Pedido de Cartões Magnéticos'

    user_interno = models.OneToOneField(User, unique=True, null=True, blank=True, related_name='pessoa_vinculada_user_interno_cartoes_magneticos', on_delete=models.CASCADE)
    user_externo = models.OneToOneField(PessoaNaoVinculada, null=True, blank=True, related_name='pessoa_vinculada_user_externo_cartoes_magneticos', on_delete=models.CASCADE)
    numero = models.PositiveIntegerField(null=True, blank=True, verbose_name='Nº do Cartão')
    cartao_iden = models.CharField(max_length=200, null=True, blank=True, verbose_name='Cartão ID')
    sicave_iden = models.CharField(max_length=200, null=True, blank=True, verbose_name='SICAVE ID')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    frequencia_curso = models.BooleanField(default=False, verbose_name='Frequência de Curso')
    frequencia_curso_data_inicio = models.DateField(null=True, blank=True, verbose_name='Frequência de Curso - Data de Início')
    frequencia_curso_data_fim = models.DateField(null=True, blank=True, verbose_name='Frequência de Curso - Data de Fim')
    colocacao_unidade = models.BooleanField(default=False, verbose_name='Colocação na Unidade')
    diligencia = models.BooleanField(default=False, verbose_name='Diligência')
    diligencia_data_inicio = models.DateField(null=True, blank=True, verbose_name='Diligência - Data de Início')
    diligencia_data_fim = models.DateField(null=True, blank=True, verbose_name='Diligência - Data de Fim')
    outra_situacao = models.BooleanField(default=False, verbose_name='Outra situação')
    outra_situacao_descricao = models.CharField(max_length=200, null=True, blank=True, verbose_name='Outra situação - Descrição')
    observacoes = models.CharField(max_length=200, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.numero)

    def clean(self):
        user_i = self.user_interno
        user_e = self.user_externo

        if SOISCartoesMagneticos.objects.exclude(numero__isnull=True).exclude(numero__exact=0).exclude(id=self.id).filter(numero=self.numero).exists():
            raise ValidationError("Já existe um cartão magnético com esse número!")

        if SOISCartoesMagneticos.objects.exclude(cartao_iden__isnull=True).exclude(cartao_iden__exact='').exclude(id=self.id).filter(cartao_iden=self.cartao_iden).exists():
            raise ValidationError("Já existe esse Cartão ID!")

        if self.sicave_iden is not None or self.sicave_iden != "":
            if SOISCartoesMagneticos.objects.exclude(sicave_iden__isnull=True).exclude(sicave_iden__exact='').exclude(id=self.id).filter(sicave_iden=self.sicave_iden).exists():
                raise ValidationError("Já existe esse SICAVE ID!")

        if user_i:
            if SOISCartoesMagneticos.objects.exclude(id=self.id).filter(user_interno=self.user_interno.id).exists():
                raise ValidationError("Esta pessoa já tem um cartão atribuído!")

        if user_e:
            if SOISCartoesMagneticos.objects.exclude(id=self.id).filter(user_externo=self.user_externo.id).exists():
                raise ValidationError("Esta pessoa já tem um cartão atribuído!")


auditlog.register(SOISCartoesMagneticos)


class PessoaVinculadaFuncoes(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Pessoas Vinculadas - Função'
        verbose_name_plural = 'Pessoas Vinculadas - Funções'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_funcao', on_delete=models.CASCADE)
    funcao = models.CharField(max_length=50, null=True, blank=True, verbose_name='Função - Abreviada')
    funcao_extenso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Função - Extenso')
    chefe_hierarquico = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_dependencia_hierarquica', null=True, blank=True, verbose_name='Chefe hierárquico', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de início de funções')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de fim de funções')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaFuncoes.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_funcao.save()


auditlog.register(PessoaVinculadaFuncoes)


class PessoaVinculadaRequerimentos(models.Model):
    class Meta:
        unique_together = ['numero', 'ano']
        ordering = ['-numero', '-ano']
        verbose_name = 'Requerimento'
        verbose_name_plural = 'Requerimentos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_requerimentos', on_delete=models.CASCADE)
    numero = models.PositiveIntegerField(null=True, blank=False, verbose_name='Número')
    ano = models.PositiveIntegerField(null=True, blank=False, verbose_name='Ano')
    data_requerimento = models.DateField(null=True, blank=True, verbose_name='Data do Requerimento')
    data_entrada = models.DateField(null=True, blank=True, verbose_name='Data da Entrada')
    assunto = models.CharField(max_length=300, null=True, blank=True, verbose_name='Assunto')
    processo = models.CharField(max_length=300, null=True, blank=True, verbose_name='Processo')
    saida = models.BooleanField(default=False, verbose_name='Saída')
    nao_saiu = models.BooleanField(default=False, verbose_name='Não Saiu')
    curso = models.BooleanField(default=False, verbose_name='Oferecimento para Curso')
    data_inicio_curso = models.DateField(null=True, blank=True, verbose_name='Data do início do Curso')
    data_fim_curso = models.DateField(null=True, blank=True, verbose_name='Data do fim do Curso')
    data_saida = models.DateField(null=True, blank=True, verbose_name='Data da Saída')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}/{} - {} - {}'.format(self.numero, self.ano, self.user, self.assunto)

    def clean(self):
        data_inicio_curso = self.data_inicio_curso
        data_fim_curso = self.data_fim_curso

        if self.curso == True and self.data_inicio_curso and self.data_fim_curso:

            if data_inicio_curso > data_fim_curso:
                raise ValidationError("Data/Hora de início do curso não pode ser maior que a Data/Hora de fim do curso!")
            else:
                if PessoaVinculadaRequerimentos.objects.exclude(id=self.id).filter(
                        user_id=self.user_id).filter(
                    Q(data_inicio_curso__gte=self.data_inicio_curso, data_fim_curso__lt=self.data_fim_curso) |
                    Q(data_fim_curso__gt=self.data_inicio_curso, data_fim_curso__lte=self.data_fim_curso) |
                    Q(data_inicio_curso__lt=self.data_fim_curso, data_fim_curso__gt=self.data_fim_curso) |
                    Q(data_inicio_curso__lt=self.data_inicio_curso, data_fim_curso__gt=self.data_inicio_curso)
                ).exists():
                    raise ValidationError("Já existe um oferecimento do militar/civil para essa(s) data(s)!")

        elif self.curso == False and self.data_inicio_curso and self.data_fim_curso:
            raise ValidationError("Falta o visto no Oferecimento para Curso!")

        elif self.curso == False and not self.data_inicio_curso and self.data_fim_curso:
            raise ValidationError("Falta o visto no Oferecimento para Curso!")

        elif self.curso == False and self.data_inicio_curso and not self.data_fim_curso:
            raise ValidationError("Falta o visto no Oferecimento para Curso!")

        elif self.curso == True and not self.data_inicio_curso and not self.data_fim_curso:
            raise ValidationError("Faltam as datas de início e fim do Curso!")

        elif self.curso == True and not self.data_inicio_curso and self.data_fim_curso:
            raise ValidationError("Falta a data de início do Curso!")

        elif self.curso == True and self.data_inicio_curso and not self.data_fim_curso:
            raise ValidationError("Falta a data de fim do Curso!")


auditlog.register(PessoaVinculadaRequerimentos)


class ControloCursosFormacoes(models.Model):
    class Meta:
        ordering = ['-data_inicio']
        verbose_name = 'Contolo de Curso/Formação'
        verbose_name_plural = 'Contolo de Cursos/Formações'

    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de fim')
    edicao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Edição')
    curso = models.CharField(max_length=255, null=True, blank=True, verbose_name='Curso/Formação')
    pre_requisitos = models.CharField(max_length=1000, null=True, blank=True, verbose_name='Curso/Formação')
    local = models.CharField(max_length=255, null=True, blank=True, verbose_name='Local')
    aprovado = models.BooleanField(default=False, verbose_name='Aprovado para divulgação?')

    def __str__(self):
        if self.edicao:
            return '[{}] {} - {} a {}'.format(self.edicao, self.curso, self.data_inicio, self.data_fim)
        else:
            return '{} - {} a {}'.format(self.curso, self.data_inicio, self.data_fim)

    @property
    def data_limite_subunidade(self):
        data = self.data_inicio - relativedelta(days=64)
        return data

    @property
    def data_limite_sig_form(self):
        data = self.data_inicio - relativedelta(days=61)
        return data


auditlog.register(ControloCursosFormacoes)


class PessoaVinculadaOferecimentoCursosFormacoes(models.Model):
    class Meta:
        unique_together = ['user', 'curso']
        ordering = ['user']
        verbose_name = 'Pessoa Vinculada - Oferecimento para Curso/Formação'
        verbose_name_plural = 'Pessoas Vinculadas - Oferecimentos para Cursos/Formações'

    user = models.ForeignKey(PessoaVinculada, null=True, blank=False, verbose_name='Militar/Civil', on_delete=models.CASCADE)
    curso = models.ForeignKey(ControloCursosFormacoes, null=True, blank=False, verbose_name='Curso/Formação', on_delete=models.CASCADE)
    data_oferecimento = models.DateField(null=True, blank=True, verbose_name='Data do requerimento')
    nr_mod16 = models.CharField(max_length=10, null=True, blank=True, verbose_name='N.º do requerimento')
    preenche_pre_requisitos = models.BooleanField(default=False, verbose_name='Preenche os requisitos (se aplicável)?')
    despacho = models.CharField(max_length=255, null=True, blank=True, verbose_name='Proposta despacho')
    prioridade = models.PositiveIntegerField(null=True, blank=True, verbose_name='Prioridade')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.user, self.curso)


auditlog.register(PessoaVinculadaOferecimentoCursosFormacoes)


class VerificacaoLouvor(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Pessoal - Matrícula - Verificação de Louvor'
        verbose_name_plural = 'Secção de Pessoal - Matrícula - Verificação de Louvores'

    texto = models.CharField(max_length=20000, null=True, blank=True, verbose_name="Texto")

    def __str__(self):
        return '{}'.format(self.texto)


auditlog.register(VerificacaoLouvor)


# Pessoa Vinculada - Carreira - Justiça e Disciplina


class PessoaVinculadaCarreiraJDLouvores(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Pessoa Vinculada - Carreira - Justiça e Disciplina - Louvor'
        verbose_name_plural = 'Pessoa Vinculada - Carreira - Justiça e Disciplina - Louvores'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_jd_louvores', on_delete=models.CASCADE)
    entidade = models.ForeignKey(EntidadesLouvores, null=True, blank=True, verbose_name='Entidade', on_delete=models.CASCADE)
    data = models.DateField(null=True, blank=True, verbose_name='Data do Louvor')
    ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem de Serviço')
    texto = models.CharField(max_length=30000, null=True, blank=True, verbose_name="Texto")
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    elegivel_para = models.CharField(max_length=255, null=True, blank=False, verbose_name='Elegível para:')
    verificacao = models.BooleanField(default=True, verbose_name='Verificado')
    louvor_fora_un = models.BooleanField(default=False, verbose_name='Não cconcedido pelo RTm')
    observacoes_fora_un = models.CharField(max_length=255, null=True, blank=True, verbose_name='FND, Outra Un, etc...')

    def __str__(self):
        return '{} - {} - {}'.format(self.data, self.user, self.entidade)


auditlog.register(PessoaVinculadaCarreiraJDLouvores)


class PessoaVinculadaCarreiraJDCondecoracoes(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Pessoa Vinculada - Carreira - Justiça e Disciplina - Louvor'
        verbose_name_plural = 'Pessoa Vinculada - Carreira - Justiça e Disciplina - Condecorações'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_jd_condecoracoes', on_delete=models.CASCADE)
    condecoracao = models.ForeignKey(TiposCondecoracoes, null=True, blank=True, verbose_name='Condecoração', on_delete=models.CASCADE)
    louvores_cativos = models.ManyToManyField(PessoaVinculadaCarreiraJDLouvores, blank=True, verbose_name='Louvor(es) Cativo(s)')
    data = models.DateField(null=True, blank=True, verbose_name='Data da Condecoração')
    ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem de Serviço')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {} - {}'.format(self.data, self.user, self.condecoracao)


auditlog.register(PessoaVinculadaCarreiraJDCondecoracoes)


class CadeiaComando(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Unidade - Cadeia Comando'
        verbose_name_plural = 'Unidade - Cadeia Comando'

    ordem = models.PositiveIntegerField(null=True, blank=True, verbose_name='Ordem')
    entidade = models.CharField(max_length=255, null=True, blank=True, verbose_name='Entidade')
    abreviatura = models.CharField(max_length=255, null=True, blank=True, verbose_name='Abreviatura')
    militar = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_cadeia_comando', on_delete=models.CASCADE)
    ativo = models.BooleanField(null=True, verbose_name='Ativo')
    interino = models.BooleanField(null=True, verbose_name='Interino?')

    def __str__(self):
        return '{}'.format(self.entidade)


class CadeiaComandoGestaoAusencias(models.Model):
    TIPO_SUBSTITUICAO = (
        ("Em suplência", "Em suplência"),
        ("Em exercício de funções", "Em exercício de funções"),
        ("No impedimento de", "No impedimento de"),
    )

    class Meta:
        ordering = ['data_hora_inicio']
        verbose_name = 'Unidade - Cadeia Comando - Gestão de Ausência'
        verbose_name_plural = 'Unidade - Cadeia Comando - Gestão de Ausências'

    entidade = models.ForeignKey(CadeiaComando, related_name='cadeia_comando_entidade', verbose_name='Entidade', on_delete=models.CASCADE)
    substituto = models.ForeignKey(PessoaVinculada, related_name='pessoa_vinculada_substituicao', verbose_name='Desempenha a função:', on_delete=models.CASCADE)
    tipo_substituicao = models.CharField(max_length=255, choices=TIPO_SUBSTITUICAO, null=True, blank=False, verbose_name='Tipo')
    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de fim')
    motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')

    def __str__(self):
        return 'O {}, {} ausente de {} a {} | {} {}: {}'.format(self.entidade, self.entidade.militar.posto_nome_apelido_em_uso(), self.data_hora_inicio, self.data_hora_fim.date(), self.entidade, self.tipo_substituicao, self.substituto.posto_nome_apelido_em_uso())

    def clean(self):
        data_hora_inicio = self.data_hora_inicio
        data_hora_fim = self.data_hora_fim

        if data_hora_inicio >= data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser maior que a Data/Hora de fim!")
        elif data_hora_inicio == data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser igual á Data/Hora de fim!")
        else:
            if CadeiaComandoGestaoAusencias.objects.exclude(id=self.id).filter(
                    entidade_id=self.entidade_id).filter(

                Q(data_hora_inicio__gte=self.data_hora_inicio, data_hora_fim__lt=self.data_hora_fim) |
                Q(data_hora_fim__gt=self.data_hora_inicio, data_hora_fim__lte=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_fim, data_hora_fim__gt=self.data_hora_fim) |
                Q(data_hora_inicio__lt=self.data_hora_inicio, data_hora_fim__gt=self.data_hora_inicio)

            ).exists():
                raise ValidationError("Já existe uma ausência marcada nessa(s) data(s)!")


################ RESERVA 8 ###############

class Reserva8(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Reserva 8'
        verbose_name_plural = 'Reserva 8'

    user = models.OneToOneField(User, unique=True, related_name='reserva_8',
                                on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            Reserva8.objects.create(user=instance)
        else:
            instance.reserva_8.save()


################ RESERVA 9 ###############

class Reserva9(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Reserva 9'
        verbose_name_plural = 'Reserva 9'

    user = models.OneToOneField(User, unique=True, related_name='reserva_9', on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            Reserva9.objects.create(user=instance)
        else:
            instance.reserva_9.save()


################ RESERVA 10 ###############

class Reserva10(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Reserva 10'
        verbose_name_plural = 'Reserva 10'

    user = models.OneToOneField(User, unique=True, related_name='reserva_10', on_delete=models.CASCADE)
    barcode = models.FileField(upload_to='img_barcode/', blank=True, null=True, verbose_name='Código Barras (NIM)')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            Reserva10.objects.create(user=instance)
        else:
            instance.reserva_10.save()


############################################# TESTE #############################################


class Teste(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Reserva 10'
        verbose_name_plural = 'Reserva 10'
        managed = False

    teste = models.CharField(max_length=255, null=True, blank=True, verbose_name="Teste")

    def __str__(self):
        return '{}'.format(self.teste)


# ESCALAS DE SERVIÇO - NOVO


class PessoaVinculadaEscalasServico(models.Model):
    class Meta:
        ordering = [
            'escala_servico__ordem',
            'pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'
        ]
        verbose_name = 'SecrCmd - Serviços - Escala de Serviço (Novo)'
        verbose_name_plural = 'SecrCmd - Serviços - Escalas de Serviço (Novo)'

    # Campos existentes
    pessoa_vinculada = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name="pessoa_vinculada_escalas_servico", verbose_name="Pessoa Vinculada", on_delete=models.CASCADE)
    escala_servico = models.ForeignKey(EscalasServico, null=True, blank=False, verbose_name='Escala de Serviço', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=False, verbose_name='Data de Início')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de Fim')
    dias_ate_primeiro_servico = models.PositiveSmallIntegerField(
        default=7,
        blank=False,
        verbose_name='Dias até ao primeiro serviço',
    )
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    escala_a = models.BooleanField(default=False, verbose_name='Escala A')
    escala_b = models.BooleanField(default=False, verbose_name='Escala B')
    escala_outra = models.BooleanField(default=False, verbose_name='Outra')
    seg = models.BooleanField(default=False, verbose_name='Segunda')
    ter = models.BooleanField(default=False, verbose_name='Terça')
    qua = models.BooleanField(default=False, verbose_name='Quarta')
    qui = models.BooleanField(default=False, verbose_name='Quinta')
    sex = models.BooleanField(default=False, verbose_name='Sexta')
    sab = models.BooleanField(default=False, verbose_name='Sábado')
    dom = models.BooleanField(default=False, verbose_name='Domingo')

    def clean(self):
        # Salvaguarda dados antigos/importados sem valor. Na base de dados o
        # campo é obrigatório, mas a regra funcional continua sempre nos 7 dias.
        if self.dias_ate_primeiro_servico in (None, ''):
            self.dias_ate_primeiro_servico = 7
        if not self.data_inicio:
            raise ValidationError({'data_inicio': 'A data de início é obrigatória.'})

        qs = PessoaVinculadaEscalasServico.objects.filter(
            pessoa_vinculada=self.pessoa_vinculada,
            escala_servico=self.escala_servico
        ).exclude(id=self.id)

        for entry in qs:
            inicio = entry.data_inicio
            fim = entry.data_fim

            # Se a data de fim for nula, é considerado um período "aberto"
            if not fim:
                if self.data_fim is None or self.data_inicio <= fim or self.data_inicio >= inicio:
                    raise ValidationError({
                        'pessoa_vinculada': f'Essa pessoa já está adicionada à escala desde {inicio.strftime("%d/%m/%Y")} com período aberto.'
                    })
            else:
                # Condição de sobreposição de períodos
                if self.data_fim is None:
                    if self.data_inicio <= fim:
                        raise ValidationError({
                            'pessoa_vinculada': f'Essa pessoa já esteve adicionada à escala nesse período ({inicio.strftime("%d/%m/%Y")} - {fim.strftime("%d/%m/%Y")}).'
                        })
                elif not (self.data_fim < inicio or self.data_inicio > fim):
                    raise ValidationError({
                        'pessoa_vinculada': f'Essa pessoa já esteve adicionada à escala nesse período ({inicio.strftime("%d/%m/%Y")} - {fim.strftime("%d/%m/%Y")}).'
                    })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return '[{}] {}'.format(self.escala_servico.nome, self.pessoa_vinculada)


auditlog.register(PessoaVinculadaEscalasServico)


class PessoaVinculadaEscalasServicoDispensas(models.Model):
    class Meta:
        ordering = ['escalamento__escala_servico__ordem', 'escalamento__pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'SecrCmd - Serviços - Escala de Serviço - Dispensa (Novo)'
        verbose_name_plural = 'SecrCmd - Serviços - Escalas de Serviço Dispensas (Novo)'

    escalamento = models.ForeignKey(PessoaVinculadaEscalasServico, null=True, related_name="pessoa_vinculada_escalas_servico_dispensas", blank=False, verbose_name='Escalamento', on_delete=models.CASCADE)
    dispensa_data_inicio = models.DateField(null=True, blank=False, verbose_name='Data/Hora de início')
    dispensa_data_fim = models.DateField(null=True, blank=False, verbose_name='Data/Hora de fim')
    dispensa_ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem Serviço')
    dispensa_data_ordem_servico = models.DateField(null=True, blank=True, verbose_name='Data de publicação em Ordem Serviço')
    dispensa_nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º GesDoc')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def clean(self):
        # Validação: A data de fim deve ser maior que a data de início
        if self.dispensa_data_fim <= self.dispensa_data_inicio:
            raise ValidationError(
                _('A data de fim deve ser maior que a data de início.')
            )

        # Validação: Não permitir períodos sobrepostos
        conflitos = PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento=self.escalamento,
            dispensa_data_inicio__lt=self.dispensa_data_fim,
            dispensa_data_fim__gt=self.dispensa_data_inicio
        ).exclude(pk=self.pk)

        if conflitos.exists():
            raise ValidationError(
                _('O período de dispensa sobrepõe outro período existente.')
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return '{} | Dispensa de {} até {}'.format(self.escalamento, self.dispensa_data_inicio, self.dispensa_data_fim)


auditlog.register(PessoaVinculadaEscalasServicoDispensas)


class PessoaVinculadaEscalasServicoPrevisao(models.Model):
    """Linha de trabalho da previsão, independente do livro de escala definitivo."""

    ORIGEM = (
        ('AUTOMATICA', 'Automática'),
        ('MANUAL', 'Manual'),
    )
    PT_PD = (
        ('', '---'),
        ('PT', 'PT'),
        ('PD', 'PD'),
    )

    class Meta:
        ordering = ['data_servico', 'indice']
        verbose_name = 'SecrCmd - Serviço - Previsão de escala'
        verbose_name_plural = 'SecrCmd - Serviços - Previsões de escala'
        constraints = [
            models.UniqueConstraint(
                fields=['escala_servico', 'data_servico', 'indice'],
                name='unique_previsao_escala_dia_indice'
            )
        ]

    escala_servico = models.ForeignKey(
        EscalasServico, related_name='previsoes', on_delete=models.CASCADE,
        verbose_name='Escala de Serviço'
    )
    data_servico = models.DateField(verbose_name='Dia do serviço')
    indice = models.PositiveIntegerField(default=1, verbose_name='N.º do efetivo')
    efetivo = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, related_name='previsoes_como_efetivo',
        on_delete=models.SET_NULL, verbose_name='Efetivo'
    )
    pt_pd = models.CharField(max_length=2, blank=True, default='', choices=PT_PD, verbose_name='PT/PD')
    efetivo_pt_pd = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, related_name='previsoes_como_efetivo_pt_pd',
        on_delete=models.SET_NULL, verbose_name='Efetivo PT/PD'
    )
    reserva = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, related_name='previsoes_como_reserva',
        on_delete=models.SET_NULL, verbose_name='Reserva'
    )
    validado = models.BooleanField(default=False, verbose_name='Validado')
    origem = models.CharField(max_length=10, choices=ORIGEM, default='MANUAL', verbose_name='Origem')
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return '{} - {} ({})'.format(self.escala_servico, self.data_servico, self.indice)


auditlog.register(PessoaVinculadaEscalasServicoPrevisao)


class PessoaVinculadaEscalasServicoPrevisaoTroca(models.Model):
    """Um elo da cadeia de trocas associada a uma nomeação nominal."""

    class Meta:
        ordering = ['previsao__data_servico', 'previsao__indice', 'ordem']
        verbose_name = 'SecrCmd - Serviço - Troca da previsão'
        verbose_name_plural = 'SecrCmd - Serviços - Trocas da previsão'
        constraints = [
            models.UniqueConstraint(
                fields=['previsao', 'ordem'],
                name='unique_troca_previsao_ordem'
            )
        ]

    previsao = models.ForeignKey(
        PessoaVinculadaEscalasServicoPrevisao,
        related_name='trocas',
        on_delete=models.CASCADE,
        verbose_name='Previsão'
    )
    escala_servico = models.ForeignKey(
        EscalasServico,
        related_name='trocas_previsao',
        on_delete=models.CASCADE,
        verbose_name='Escala de Serviço'
    )
    titular_servico = models.ForeignKey(
        PessoaVinculada,
        related_name='trocas_previsao_como_titular',
        on_delete=models.CASCADE,
        verbose_name='Titular do serviço'
    )
    interveniente_origem = models.ForeignKey(
        PessoaVinculada,
        related_name='trocas_previsao_como_origem',
        on_delete=models.CASCADE,
        verbose_name='Interveniente original'
    )
    interveniente_substituto = models.ForeignKey(
        PessoaVinculada,
        related_name='trocas_previsao_como_substituto',
        on_delete=models.CASCADE,
        verbose_name='Interveniente substituto'
    )
    ordem = models.PositiveIntegerField(default=1, verbose_name='Ordem na cadeia')
    data_submissao = models.DateField(default=timezone.localdate, verbose_name='Data de submissão')
    observacoes = models.TextField(null=True, blank=True, verbose_name='Observações')
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return '{}: {} → {}'.format(
            self.previsao,
            self.interveniente_origem,
            self.interveniente_substituto,
        )


auditlog.register(PessoaVinculadaEscalasServicoPrevisaoTroca)


class PessoaVinculadaEscalasServicoLivrosEscala(models.Model):
    ESCALA = (
        ("", ""),
        ("A", "A"),
        ("B", "B"),
    )
    PT_PD = (
        ("", ""),
        ("PT", "PT"),
        ("PD", "PD"),
    )

    class Meta:
        ordering = ['-data_livro_escala']
        verbose_name = 'SecrCmd - Serviços - Livro de Escala - Efetivo (Novo)'
        verbose_name_plural = 'SecrCmd - Serviços - Livros de Escala - Efetivos (Novo)'

    livro_escala = models.ForeignKey(EscalasServicoLivrosEscala, null=True, blank=False, verbose_name='Livro de Escala', on_delete=models.CASCADE)
    data_livro_escala = models.DateField(null=True, blank=False, verbose_name='Data')
    escala = models.CharField(max_length=255, null=True, blank=True, choices=ESCALA, verbose_name='Escala')
    efetivo = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name="pessoa_vinculada_escalas_servico_livro_escalas_efetivo", verbose_name="Efetivo", on_delete=models.CASCADE)
    pt_pd = models.CharField(max_length=255, null=True, blank=True, choices=PT_PD, verbose_name='Por troca/destroca')
    efetivo_pt_pd = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name="pessoa_vinculada_escalas_servico_livro_escalas_pt_pd_efetivo", verbose_name="Efetivo (PT/PD)", on_delete=models.CASCADE)
    reserva = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name="pessoa_vinculada_escalas_servico_livro_escalas_reserva", verbose_name="Reserva", on_delete=models.CASCADE)
    ordem_servico = models.CharField(max_length=255, null=True, blank=True, verbose_name='Ordem Serviço')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Obs.')

    def is_feriado_ou_fim_de_semana(self):
        if not self.data_livro_escala:
            return False

        if self.data_livro_escala.weekday() in [5, 6]:
            return True

        from modulos.administracao.models import FeriadosGlobal
        return FeriadosGlobal.objects.filter(data=self.data_livro_escala).exists()


auditlog.register(PessoaVinculadaEscalasServicoLivrosEscala)


class PessoaVinculadaGestaoContratualPedidoAvaliacao(models.Model):
    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada - Gestão Contratual - Pedido Avaliação'
        verbose_name_plural = 'Pessoas Vinculadas - Gestão Contratual - Pedidos de Avaliação'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_gestao_contratual_pedido_avaliacao', on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    pedir_fav = models.BooleanField(default=True, verbose_name='Pedido Fav')
    motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name="Motivo")
    fav_criada = models.BooleanField(default=True, verbose_name='FAv criada')
    data = models.DateField(null=True, blank=True, verbose_name='Data')

    def __str__(self):
        return '{}'.format(self.user)


auditlog.register(PessoaVinculadaGestaoContratualPedidoAvaliacao)


class PessoaVinculadaControloAtavioApresentacao(models.Model):
    class Meta:
        ordering = ['user__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada - Controlo do Atavio e Apresentação'
        verbose_name_plural = 'Pessoa Vinculada - Controlo do Atavio e Apresentação'

    user = models.ForeignKey(PessoaVinculada, verbose_name="Pessoa", on_delete=models.CASCADE)
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    infracao = models.CharField(max_length=255, null=True, blank=True, verbose_name='Infração')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    arquivada = models.BooleanField(default=False, verbose_name='Arquivada')


auditlog.register(PessoaVinculadaControloAtavioApresentacao)


class PessoaVinculadaAlteracoesIndividuais(models.Model):
    class Meta:
        ordering = ["-data", "tipo", "identificacao"]
        verbose_name = "Secção de Pessoal - Alteração Individual"
        verbose_name_plural = "Secção de Pessoal - Alterações Individuais"

    tipo = models.ForeignKey(TiposAlteracaoIndividual, null=True, blank=False, on_delete=models.SET_NULL, verbose_name="Tipo")
    data = models.DateField(null=True, blank=False, verbose_name="Data")
    identificacao = models.TextField(null=True, blank=False, verbose_name="Identificacao")
    forma_prestacao_servico = models.TextField(null=True, blank=False, verbose_name="Forma Prestação Serviço")
    subunidade = models.TextField(null=True, blank=True, verbose_name="Subunidade")
    gesdoc_externa = models.TextField(null=True, blank=True, verbose_name="GesDoc (Externo)")
    gesdoc_interno = models.TextField(null=True, blank=True, verbose_name="GesDoc (Interno)")
    motivo = models.TextField(null=True, blank=True, verbose_name="Motivo")
    ordem_servico = models.TextField(null=True, blank=True, verbose_name="O.S.")
    referencias = models.TextField(null=True, blank=True, verbose_name="Referências")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")


auditlog.register(PessoaVinculadaAlteracoesIndividuais)


## NOVA GESTÃO CONTRATUAL


class GestaoContratualMilitar(models.Model):
    REGIME_CHOICES = (
        ('RV', 'Regime Voluntário'),
        ('RC', 'Regime de Contrato'),
        ('RCE', 'Regime de Contrato Especial'),
    )

    RCE_ANOS_CHOICES = (
        (14, '14 anos'),
        (18, '18 anos'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        related_name='gestao_contratual_militar',
        on_delete=models.CASCADE,
        verbose_name='Militar'
    )

    data_incorporacao = models.DateField(null=True, blank=True, verbose_name='Data de Incorporação')
    data_fim_instrucao_complementar = models.DateField(null=True, blank=True, verbose_name='Data do fim da Instrução Complementar')
    regime_inicial = models.CharField(max_length=3, choices=REGIME_CHOICES, null=True, blank=True, verbose_name='Regime Inicial')

    # Mantém-se no model por compatibilidade, mas a lógica passa a usar o helper abaixo
    rce_total_anos_maximos = models.PositiveSmallIntegerField(
        choices=RCE_ANOS_CHOICES,
        null=True,
        blank=True,
        verbose_name='Total máximo de anos de serviço em RCE'
    )

    transita_para_rce = models.BooleanField(default=False, verbose_name='Transita para RCE')
    data_inicio_rce = models.DateField(null=True, blank=True, verbose_name='Data de início do RCE')

    rce_total_anos_maximos_transicao = models.PositiveSmallIntegerField(
        choices=RCE_ANOS_CHOICES,
        null=True,
        blank=True,
        verbose_name='RCE Máximo'
    )

    nao_vai_renovar = models.BooleanField(default=False, verbose_name='Não Vai Renovar')
    data_indicacao_nao_renova = models.DateField(null=True, blank=True, verbose_name='Data desta indicação')
    nota_ultimo_contrato = models.TextField(null=True, blank=True, verbose_name='Nota (Último contrato)')
    observacoes = models.TextField(null=True, blank=True, verbose_name='Observações')

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Gestão Contratual - Base'
        verbose_name_plural = 'Gestão Contratual - Base'

    def __str__(self):
        return f'Gestão contratual - {self.user}'

    @property
    def tem_alerta_renovacao_index(self):
        """
        Indica se existe pelo menos um contrato com alerta de renovação ativo.
        """
        return any(
            contrato.mostrar_alerta_renovacao_index
            for contrato in self.contratos.all()
        )

    @property
    def contrato_seguinte_ao_atual(self):
        """
        Devolve o contrato imediatamente a seguir ao contrato atual.
        """
        atual = self.contrato_atual
        if not atual:
            return self.proximo_contrato

        contratos = list(self.contratos.order_by('ordem_visualizacao', 'id'))

        for idx, contrato in enumerate(contratos):
            if contrato.id == atual.id:
                proximo_idx = idx + 1
                if proximo_idx < len(contratos):
                    return contratos[proximo_idx]
                return None

        return None

    @property
    def dias_ate_inicio_contrato_seguinte(self):
        """
        Número de dias entre hoje e o início do contrato seguinte ao atual.
        """
        proximo = self.contrato_seguinte_ao_atual
        hoje = timezone.localdate()

        if not proximo or not proximo.data_inicio:
            return None

        return (proximo.data_inicio - hoje).days

    @property
    def processo_renovacao_contrato_seguinte_concluido(self):
        """
        O processo de renovação só está concluído quando, no contrato seguinte
        ao atual, as 3 flags estiverem True.
        """
        proximo = self.contrato_seguinte_ao_atual
        if not proximo:
            return False

        return all([
            proximo.declaracao_ok,
            proximo.fav_ok,
            proximo.publicacao_os_ok,
        ])

    @property
    def alerta_renovacao_ativo(self):
        """
        Ativa o alerta quando:
        - existe contrato atual
        - existe contrato seguinte
        - faltam entre 0 e 90 dias para o início do contrato seguinte
        - e o processo de renovação ainda não está concluído
        """
        proximo = self.contrato_seguinte_ao_atual
        if not proximo:
            return False

        dias = self.dias_ate_inicio_contrato_seguinte
        if dias is None:
            return False

        if not (0 <= dias <= 90):
            return False

        return not self.processo_renovacao_contrato_seguinte_concluido

    @property
    def rce_total_anos_efetivo(self):
        """
        Campo efetivo usado para cálculos.
        Prioridade:
        1) rce_total_anos_maximos_transicao
        2) rce_total_anos_maximos
        """
        return self.rce_total_anos_maximos_transicao or self.rce_total_anos_maximos

    def clean(self):
        if self.regime_inicial in ['RC', 'RCE'] and not self.data_fim_instrucao_complementar:
            raise ValidationError('Para RC ou RCE inicial, a data do fim da Instrução Complementar é obrigatória.')

        if self.regime_inicial == 'RCE' and not self.rce_total_anos_efetivo:
            raise ValidationError('Para regime inicial RCE, deve indicar 14 ou 18 anos.')

        if self.transita_para_rce and self.regime_inicial in ['RV', 'RC']:
            if not self.data_inicio_rce:
                raise ValidationError('Se assinalar transição para RCE, deve indicar a data de início do RCE.')
            if not self.rce_total_anos_efetivo:
                raise ValidationError('Se assinalar transição para RCE, deve indicar 14 ou 18 anos.')

        if self.data_incorporacao and self.data_inicio_rce and self.data_inicio_rce < self.data_incorporacao:
            raise ValidationError('A data de início do RCE não pode ser anterior à data de incorporação.')

    @staticmethod
    def _calcular_fim_contrato(data_inicio, anos=0, meses=0, dias=0):
        if not data_inicio:
            return None
        return data_inicio + relativedelta(years=anos, months=meses, days=dias) - timedelta(days=1)

    def _cursor_final_rce_por_inicio_real(self, data_inicio_rce, anos_totais, dias_ja_contados=0):
        """
        Calcula o cursor final do RCE.

        Regra:
        - O RCE começa na data real de entrada em RCE.
        - Se não houvesse tempo anterior contado, 14 anos a começar em
          19/12/2025 terminariam em 18/12/2039.
          Isto corresponde a um cursor final de 19/12/2039.
        - O tempo anterior que já contou nas fileiras reduz esse cursor final.

        Exemplo:
        data_inicio_rce = 19/12/2025
        anos_totais = 14
        dias_ja_contados = 126

        cursor final = 19/12/2039 - 126 dias = 15/08/2039
        fim visual do último contrato = 14/08/2039
        """
        if not data_inicio_rce or not anos_totais:
            return None

        if dias_ja_contados < 0:
            dias_ja_contados = 0

        return data_inicio_rce + relativedelta(years=anos_totais) - timedelta(days=dias_ja_contados)

    def _inicio_primeiro_regime(self):
        if self.regime_inicial == 'RV':
            return self.data_incorporacao

        if self.regime_inicial == 'RC':
            return self.data_fim_instrucao_complementar + timedelta(days=1)

        if self.regime_inicial == 'RCE':
            # REGRA:
            # se houver data_inicio_rce, começa exatamente aí
            if self.data_inicio_rce:
                return self.data_inicio_rce
            return self.data_fim_instrucao_complementar + timedelta(days=1)

        return None

    def _dias_inclusivos(self, data_inicio, data_fim):
        """
        Devolve o total de dias entre duas datas, incluindo ambas.
        """
        if not data_inicio or not data_fim or data_fim < data_inicio:
            return 0
        return (data_fim - data_inicio).days + 1

    def _dias_servico_inicial_ate_limite(self, data_limite):
        """
        Conta tempo militar inicial antes do 1.º contrato/regime.

        Regra:
        - Se existir data_fim_instrucao_complementar, o período de IC
          não conta para os 14/18 anos.
        - Portanto, com IC, este método devolve 0.
        - Se não existir IC, mantém-se a lógica anterior:
          conta desde a incorporação até à véspera do 1.º regime.
        """
        if not self.data_incorporacao or not data_limite:
            return 0

        if self.data_fim_instrucao_complementar:
            return 0

        inicio_primeiro_regime = self._inicio_primeiro_regime()
        if not inicio_primeiro_regime:
            return 0

        if inicio_primeiro_regime <= self.data_incorporacao:
            return 0

        fim_util = min(
            inicio_primeiro_regime - timedelta(days=1),
            data_limite - timedelta(days=1)
        )

        if fim_util < self.data_incorporacao:
            return 0

        return self._dias_inclusivos(self.data_incorporacao, fim_util)

    def _dias_servico_militar_ate(self, data_limite, regimes=None):
        """
        Conta o tempo militar contabilizável até uma data limite:
        - período inicial desde a incorporação até à véspera do 1.º regime
        - contratos dos regimes indicados
        - desconta intervalos
        - não conta hiatos fora das fileiras
        """
        if not self.data_incorporacao or not data_limite:
            return 0

        total = 0

        # 1) Tempo militar inicial antes do primeiro regime
        total += self._dias_servico_inicial_ate_limite(data_limite)

        # 2) Tempo dentro dos contratos
        total += self._dias_servico_contados_ate(
            data_limite=data_limite,
            regimes=regimes
        )

        return total

    def _duracoes_rc(self):
        return [
            {'numero': 1, 'anos': 2, 'meses': 0, 'dias': 0},
            {'numero': 2, 'anos': 1, 'meses': 0, 'dias': 0},
            {'numero': 3, 'anos': 1, 'meses': 0, 'dias': 0},
            {'numero': 4, 'anos': 1, 'meses': 0, 'dias': 0},
            {'numero': 5, 'anos': 1, 'meses': 0, 'dias': 0},
        ]

    def _overlap_days(self, inicio1, fim1, inicio2, fim2):
        inicio = max(inicio1, inicio2)
        fim = min(fim1, fim2)
        if inicio > fim:
            return 0
        return (fim - inicio).days + 1

    def _dias_servico_em_contrato_ate_limite(self, contrato, data_limite):
        if not contrato.data_inicio:
            return 0

        inicio = contrato.data_inicio
        fim_real = contrato.fim_visual

        if not fim_real or inicio >= data_limite:
            return 0

        fim_util = min(fim_real, data_limite - timedelta(days=1))
        if fim_util < inicio:
            return 0

        dias_brutos = (fim_util - inicio).days + 1
        dias_intervalos = 0

        for intervalo in contrato.intervalos.all():
            dias_intervalos += self._overlap_days(
                inicio, fim_util,
                intervalo.data_inicio, intervalo.data_fim
            )

        return max(dias_brutos - dias_intervalos, 0)

    def _dias_servico_contados_ate(self, data_limite, regimes=None):
        if not self.data_incorporacao or not data_limite:
            return 0

        qs = self.contratos.all()
        if regimes:
            qs = qs.filter(regime__in=regimes)

        contratos = qs.prefetch_related('intervalos').order_by('ordem_visualizacao', 'id')

        total = 0
        for contrato in contratos:
            total += self._dias_servico_em_contrato_ate_limite(contrato, data_limite)

        return total

    def _fim_natural_cadeia_rv_rc(self):
        """
        Calcula o fim natural da cadeia RV/RC sem considerar interrupções.
        """
        if not self.data_incorporacao or not self.regime_inicial:
            return None

        if self.regime_inicial not in ['RV', 'RC']:
            return None

        inicio = self._inicio_primeiro_regime()
        if not inicio:
            return None

        fim_natural = None
        inicios_manuais = {
            (c.regime, c.numero_contrato): c.data_inicio_manual
            for c in self.contratos.all()
            if c.data_inicio_manual
        }

        if self.regime_inicial == 'RV':
            fim_rv = self._calcular_fim_contrato(data_inicio=inicios_manuais.get(('RV', 1), inicio), anos=1)
            fim_natural = fim_rv
            proximo_inicio = fim_rv + timedelta(days=1)
        else:
            proximo_inicio = inicio

        for item in self._duracoes_rc():
            proximo_inicio = inicios_manuais.get(('RC', item['numero']), proximo_inicio)
            fim_rc = self._calcular_fim_contrato(
                data_inicio=proximo_inicio,
                anos=item['anos'],
                meses=item.get('meses', 0),
                dias=item.get('dias', 0),
            )
            fim_natural = fim_rc
            proximo_inicio = fim_rc + timedelta(days=1)

        return fim_natural

    def _precisa_interrupcao_para_entrar_em_rce(self):
        """
        Só precisa de interrupção se a entrada em RCE acontecer ainda durante
        a cadeia natural RV/RC.
        """
        if not self.transita_para_rce or not self.data_inicio_rce:
            return False

        fim_natural = self._fim_natural_cadeia_rv_rc()
        if not fim_natural:
            return False

        return self.data_inicio_rce <= fim_natural

    def _tem_interrupcao_valida_para_rce(self):
        """
        Se a data de entrada em RCE já for posterior ao fim natural do último RC,
        não é necessária interrupção.
        """
        if not self.transita_para_rce or not self.data_inicio_rce:
            return False

        if not self._precisa_interrupcao_para_entrar_em_rce():
            return True

        return self.contratos.filter(
            regime__in=['RV', 'RC'],
            data_interrupcao__isnull=False,
            data_interrupcao__lt=self.data_inicio_rce
        ).exists()

    def _precisa_interrupcao_para_entrar_em_rce(self):
        """
        Determina se, para a data_inicio_rce indicada, é obrigatória uma interrupção.

        Regra:
        - Se a entrada em RCE acontecer DURANTE o RV/RC, precisa de interrupção.
        - Se a entrada em RCE for APÓS o fim natural do último RC possível,
          não precisa de interrupção.
        """
        if not self.transita_para_rce or not self.data_inicio_rce:
            return False

        fim_natural = self._fim_natural_cadeia_rv_rc()
        if not fim_natural:
            return False

        return self.data_inicio_rce <= fim_natural

    def _tem_interrupcao_valida_para_rce(self):
        """
        Só exige interrupção válida quando a entrada em RCE acontece ainda dentro
        da cadeia natural RV/RC.

        Se a data_inicio_rce já for posterior ao fim natural da cadeia RV/RC,
        devolve True porque não é necessário interromper contrato nenhum.
        """
        if not self.transita_para_rce or not self.data_inicio_rce:
            return False

        if not self._precisa_interrupcao_para_entrar_em_rce():
            return True

        return self.contratos.filter(
            regime__in=['RV', 'RC'],
            data_interrupcao__isnull=False,
            data_interrupcao__lt=self.data_inicio_rce
        ).exists()

    def _duracoes_rce_inicial(self, anos_totais, data_inicio_real_rce):
        """
        Regime inicial = RCE.

        Regra:
        - O RCE começa na data real de início do RCE.
        - Se existir IC, o tempo da IC não conta.
        - Se não existir IC e houver tempo entre incorporação e início do RCE,
          esse tempo anterior conta e reduz os 14/18 anos.
        """
        if not self.data_incorporacao or not data_inicio_real_rce or not anos_totais:
            return []

        dias_servico_ja_contados = self._dias_servico_militar_ate(
            data_limite=data_inicio_real_rce,
            regimes=['RCE']
        )

        cursor_servico_atual = data_inicio_real_rce
        cursor_final_servico = self._cursor_final_rce_por_inicio_real(
            data_inicio_rce=data_inicio_real_rce,
            anos_totais=anos_totais,
            dias_ja_contados=dias_servico_ja_contados
        )

        if not cursor_final_servico or cursor_servico_atual >= cursor_final_servico:
            return []

        contratos = []
        numero = 1

        primeiro_fim_servico = min(
            cursor_servico_atual + relativedelta(years=4),
            cursor_final_servico
        )

        if primeiro_fim_servico > cursor_servico_atual:
            rd = relativedelta(primeiro_fim_servico, cursor_servico_atual)
            contratos.append({
                'numero': numero,
                'anos': rd.years,
                'meses': rd.months,
                'dias': rd.days,
            })
            numero += 1
            cursor_servico_atual = primeiro_fim_servico

        while cursor_servico_atual < cursor_final_servico:
            proximo_fim_servico = min(
                cursor_servico_atual + relativedelta(years=2),
                cursor_final_servico
            )

            rd = relativedelta(proximo_fim_servico, cursor_servico_atual)

            contratos.append({
                'numero': numero,
                'anos': rd.years,
                'meses': rd.months,
                'dias': rd.days,
            })

            numero += 1
            cursor_servico_atual = proximo_fim_servico

        return contratos

    def _duracoes_rce_transicao(self, anos_totais):
        """
        RV/RC -> RCE

        Regra:
        - O RCE começa sempre em data_inicio_rce.
        - Os 14/18 anos contam a partir da entrada em RCE.
        - O tempo militar anterior já prestado reduz esse período.
        - Se houve interrupção antes do RCE, conta só até à data de interrupção.
        - Contratos RC antigos que ainda estejam na BD não podem entrar nesta conta.
        """
        if not self.data_inicio_rce or not anos_totais:
            return []

        data_limite_contagem = self.data_inicio_rce

        interrupcao = (
            self.contratos
            .filter(
                regime__in=['RV', 'RC'],
                data_interrupcao__isnull=False,
                data_interrupcao__lt=self.data_inicio_rce
            )
            .order_by('data_interrupcao')
            .first()
        )

        if interrupcao:
            data_limite_contagem = interrupcao.data_interrupcao + timedelta(days=1)

        dias_servico_ja_contados = self._dias_servico_militar_ate(
            data_limite=data_limite_contagem,
            regimes=['RV', 'RC']
        )

        cursor_servico_atual = self.data_inicio_rce

        cursor_final_servico = (
                self.data_inicio_rce
                + relativedelta(years=anos_totais)
                - timedelta(days=dias_servico_ja_contados)
        )

        if cursor_servico_atual >= cursor_final_servico:
            return []

        contratos = []
        numero = 1

        primeiro_fim_servico = min(
            cursor_servico_atual + relativedelta(years=4),
            cursor_final_servico
        )

        if primeiro_fim_servico > cursor_servico_atual:
            rd = relativedelta(primeiro_fim_servico, cursor_servico_atual)
            contratos.append({
                'numero': numero,
                'anos': rd.years,
                'meses': rd.months,
                'dias': rd.days,
            })
            numero += 1
            cursor_servico_atual = primeiro_fim_servico

        while cursor_servico_atual < cursor_final_servico:
            proximo_fim_servico = min(
                cursor_servico_atual + relativedelta(years=2),
                cursor_final_servico
            )

            rd = relativedelta(proximo_fim_servico, cursor_servico_atual)

            contratos.append({
                'numero': numero,
                'anos': rd.years,
                'meses': rd.months,
                'dias': rd.days,
            })

            numero += 1
            cursor_servico_atual = proximo_fim_servico

        return contratos

    def regenerar_contratos(self):
        if not self.data_incorporacao or not self.regime_inicial:
            return

        contratos_existentes = {
            (c.regime, c.numero_contrato): c
            for c in self.contratos.all()
        }

        chaves_geradas = []
        proximo_inicio = self._inicio_primeiro_regime()
        if not proximo_inicio:
            return

        parar_tudo = False
        houve_transicao_para_rce = False

        if self.regime_inicial == 'RV':
            chave = ('RV', 1)
            contrato = contratos_existentes.get(chave)
            if not contrato:
                contrato = ContratoMilitar(gestao_contratual=self, regime='RV', numero_contrato=1)

            contrato.data_inicio = contrato.data_inicio_manual or proximo_inicio
            contrato.duracao_anos = 1
            contrato.duracao_meses = 0
            contrato.duracao_dias = 0
            contrato.data_fim = self._calcular_fim_contrato(data_inicio=contrato.data_inicio, anos=1)
            contrato.save()
            contrato.recalcular_fim()

            chaves_geradas.append(chave)

            if contrato.data_interrupcao:
                if self.transita_para_rce and self.data_inicio_rce and contrato.data_interrupcao < self.data_inicio_rce:
                    houve_transicao_para_rce = True
                    proximo_inicio = self.data_inicio_rce
                else:
                    parar_tudo = True
            else:
                proximo_inicio = contrato.fim_visual + timedelta(days=1)

        usar_rc = self.regime_inicial in ['RV', 'RC']

        if self.regime_inicial == 'RC':
            proximo_inicio = self._inicio_primeiro_regime()

        if usar_rc and not parar_tudo and not houve_transicao_para_rce:
            for item in self._duracoes_rc():
                existente = contratos_existentes.get(('RC', item['numero']))
                inicio_este_contrato = (existente.data_inicio_manual if existente else None) or proximo_inicio

                if self.transita_para_rce and self.data_inicio_rce and inicio_este_contrato >= self.data_inicio_rce:
                    break

                chave = ('RC', item['numero'])
                contrato = contratos_existentes.get(chave)
                if not contrato:
                    contrato = ContratoMilitar(gestao_contratual=self, regime='RC', numero_contrato=item['numero'])

                contrato.data_inicio = inicio_este_contrato
                contrato.duracao_anos = item['anos']
                contrato.duracao_meses = 0
                contrato.duracao_dias = 0
                contrato.data_fim = self._calcular_fim_contrato(data_inicio=contrato.data_inicio, anos=item['anos'])
                contrato.save()
                contrato.recalcular_fim()

                chaves_geradas.append(chave)

                if contrato.data_interrupcao:
                    if self.transita_para_rce and self.data_inicio_rce and contrato.data_interrupcao < self.data_inicio_rce:
                        houve_transicao_para_rce = True
                        proximo_inicio = self.data_inicio_rce
                        break
                    else:
                        parar_tudo = True
                        break

                proximo_inicio = contrato.fim_visual + timedelta(days=1)

        if self.regime_inicial == 'RCE' and not parar_tudo:
            data_inicio_real_rce = self._inicio_primeiro_regime()
            proximo_inicio = data_inicio_real_rce

            for item in self._duracoes_rce_inicial(self.rce_total_anos_efetivo, data_inicio_real_rce):
                chave = ('RCE', item['numero'])
                contrato = contratos_existentes.get(chave)
                if not contrato:
                    contrato = ContratoMilitar(gestao_contratual=self, regime='RCE', numero_contrato=item['numero'])

                contrato.data_inicio = contrato.data_inicio_manual or proximo_inicio
                contrato.duracao_anos = item['anos']
                contrato.duracao_meses = item['meses']
                contrato.duracao_dias = item['dias']
                contrato.data_fim = self._calcular_fim_contrato(
                    data_inicio=contrato.data_inicio,
                    anos=item['anos'],
                    meses=item['meses'],
                    dias=item['dias']
                )
                contrato.save()
                contrato.recalcular_fim()

                chaves_geradas.append(chave)

                if contrato.data_interrupcao:
                    parar_tudo = True
                    break

                proximo_inicio = contrato.fim_visual + timedelta(days=1)

        if (
                self.regime_inicial in ['RV', 'RC']
                and self.transita_para_rce
                and self.data_inicio_rce
                and not parar_tudo
                and self._tem_interrupcao_valida_para_rce()
        ):
            proximo_inicio = self.data_inicio_rce

            for item in self._duracoes_rce_transicao(self.rce_total_anos_efetivo):
                chave = ('RCE', item['numero'])
                contrato = contratos_existentes.get(chave)
                if not contrato:
                    contrato = ContratoMilitar(gestao_contratual=self, regime='RCE', numero_contrato=item['numero'])

                contrato.data_inicio = contrato.data_inicio_manual or proximo_inicio
                contrato.duracao_anos = item['anos']
                contrato.duracao_meses = item['meses']
                contrato.duracao_dias = item['dias']
                contrato.data_fim = self._calcular_fim_contrato(
                    data_inicio=contrato.data_inicio,
                    anos=item['anos'],
                    meses=item['meses'],
                    dias=item['dias']
                )
                contrato.save()
                contrato.recalcular_fim()

                chaves_geradas.append(chave)

                if contrato.data_interrupcao:
                    parar_tudo = True
                    break

                proximo_inicio = contrato.fim_visual + timedelta(days=1)

        for chave, contrato in contratos_existentes.items():
            if chave not in chaves_geradas:
                contrato.delete()

    @property
    def ultimo_contrato(self):
        return self.contratos.order_by('ordem_visualizacao', 'id').last()

    @property
    def fim_ultimo_contrato(self):
        ultimo = self.ultimo_contrato
        return ultimo.fim_visual if ultimo else None

    @property
    def fim_servico_previsto(self):
        """
        Último dia de serviço previsto (o dia seguinte é a passagem à disponibilidade).

        Com «Não vai renovar», é o fim do contrato atual (ou do último, se nenhum
        estiver a decorrer), ou a data de interrupção, se existir. Caso contrário,
        é o fim do último contrato. Usa contratos.all() para aproveitar prefetch.
        """
        contratos = list(self.contratos.all())
        if not contratos:
            return None
        ultimo = contratos[-1]
        if not self.nao_vai_renovar:
            return ultimo.fim_visual
        hoje = timezone.localdate()
        atual = next(
            (c for c in contratos if c.data_inicio and c.fim_visual and c.data_inicio <= hoje <= c.fim_visual),
            None,
        )
        referencia = atual or ultimo
        return referencia.data_interrupcao or referencia.fim_visual

    @classmethod
    def user_ids_servico_terminado(cls, data=None):
        """Utilizadores cujo fim de serviço previsto já passou (antes de `data`, por omissão hoje)."""
        data = data or timezone.localdate()
        return [
            gestao.user_id
            for gestao in cls.objects.prefetch_related('contratos')
            if gestao.fim_servico_previsto and gestao.fim_servico_previsto < data
        ]

    @property
    def tempo_ate_fim_servico_texto(self):
        """
        Tempo desde hoje até ao fim do serviço previsto, ex.: '1 ano, 3 meses e 2 dias'.
        Vazio se não houver data ou se já tiver passado.
        """
        fim = self.fim_servico_previsto
        hoje = timezone.localdate()
        if not fim or fim < hoje:
            return ''
        rd = relativedelta(fim, hoje)
        partes = []
        if rd.years:
            partes.append(f'{rd.years} ano{"s" if rd.years != 1 else ""}')
        if rd.months:
            partes.append(f'{rd.months} {"mês" if rd.months == 1 else "meses"}')
        if rd.days:
            partes.append(f'{rd.days} dia{"s" if rd.days != 1 else ""}')
        if not partes:
            return '0 dias'
        return partes[0] if len(partes) == 1 else ', '.join(partes[:-1]) + ' e ' + partes[-1]

    @property
    def tempo_restante_global(self):
        fim = self.fim_ultimo_contrato
        hoje = timezone.localdate()

        if not fim:
            return '-'
        if hoje > fim:
            return 'Terminado'

        rd = relativedelta(fim + timedelta(days=1), hoje)
        return f'{rd.years}a {rd.months}m {rd.days}d'

    @property
    def contrato_atual(self):
        """
        Contrato em vigor hoje.
        """
        hoje = timezone.localdate()

        for contrato in self.contratos.order_by('ordem_visualizacao', 'id'):
            if contrato.data_inicio and contrato.fim_visual:
                if contrato.data_inicio <= hoje <= contrato.fim_visual:
                    return contrato
        return None

    @property
    def proximo_contrato(self):
        """
        Primeiro contrato futuro, caso não exista contrato atual.
        """
        hoje = timezone.localdate()

        for contrato in self.contratos.order_by('ordem_visualizacao', 'id'):
            if contrato.data_inicio and contrato.data_inicio > hoje:
                return contrato
        return None

    @property
    def tempo_restante_global_extenso(self):
        """
        Tempo desde hoje até ao fim do último contrato.

        Exemplos:
        3 anos 6 meses 15 dias
        4 meses 12 dias
        8 dias
        Terminado
        """

        fim = self.fim_ultimo_contrato
        hoje = timezone.localdate()

        if not fim:
            return '-'

        if hoje > fim:
            return 'Terminado'

        rd = relativedelta(fim + timedelta(days=1), hoje)

        partes = []

        if rd.years > 0:
            partes.append(
                f'{rd.years} ano{"s" if rd.years != 1 else ""}'
            )

        if rd.months > 0:
            partes.append(
                f'{rd.months} {"mês" if rd.months == 1 else "meses"}'
            )

        if rd.days > 0:
            partes.append(
                f'{rd.days} dia{"s" if rd.days != 1 else ""}'
            )

        if not partes:
            return '0 dias'

        return ' '.join(partes)


auditlog.register(GestaoContratualMilitar)


class ContratoMilitar(models.Model):
    REGIME_CHOICES = (
        ('RV', 'Regime Voluntário'),
        ('RC', 'Regime de Contrato'),
        ('RCE', 'Regime de Contrato Especial'),
    )

    gestao_contratual = models.ForeignKey(
        GestaoContratualMilitar,
        related_name='contratos',
        on_delete=models.CASCADE
    )

    regime = models.CharField(max_length=3, choices=REGIME_CHOICES, verbose_name='Regime')
    numero_contrato = models.PositiveIntegerField(verbose_name='N.º do Contrato')
    ordem_visualizacao = models.PositiveIntegerField(default=0, verbose_name='Ordem de visualização')

    data_inicio = models.DateField(null=True, blank=True, verbose_name='Data de início')
    data_inicio_manual = models.DateField(null=True, blank=True, verbose_name='Data de início manual')
    data_fim = models.DateField(null=True, blank=True, verbose_name='Data de fim')
    data_fim_ajustada = models.DateField(null=True, blank=True, verbose_name='Data de fim ajustada')

    duracao_anos = models.PositiveSmallIntegerField(default=0)
    duracao_meses = models.PositiveSmallIntegerField(default=0)
    duracao_dias = models.PositiveSmallIntegerField(default=0)

    declaracao_ok = models.BooleanField(default=False, verbose_name='Declaração')
    fav_ok = models.BooleanField(default=False, verbose_name='FAV')
    publicacao_os_ok = models.BooleanField(default=False, verbose_name='Publicação em OS')

    numero_ordem_servico = models.CharField(max_length=50, null=True, blank=True, verbose_name='N.º Ordem de Serviço')
    data_interrupcao = models.DateField(null=True, blank=True, verbose_name='Data de interrupção deste contrato')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    class Meta:
        verbose_name = 'Gestão Contratual - Contrato'
        verbose_name_plural = 'Gestão Contratual - Contratos'
        ordering = ['ordem_visualizacao', 'id']
        unique_together = ('gestao_contratual', 'regime', 'numero_contrato')

    def __str__(self):
        return f'{self.get_regime_display()} #{self.numero_contrato} - {self.gestao_contratual.user}'

    def save(self, *args, **kwargs):
        if self.regime == 'RV':
            self.ordem_visualizacao = 10
        elif self.regime == 'RC':
            self.ordem_visualizacao = 100 + self.numero_contrato
        elif self.regime == 'RCE':
            self.ordem_visualizacao = 200 + self.numero_contrato
        super().save(*args, **kwargs)

    @property
    def mostrar_alerta_renovacao_index(self):
        """
        No index queremos o mesmo comportamento do gráfico:
        - para contratos não RV
        - aparece 90 dias antes do início do contrato
        - continua a aparecer depois do contrato começar e mesmo depois de terminar
        - desaparece apenas quando Declaração, FAV e Publicação em OS estiverem True
        """
        if self.regime == 'RV':
            return False

        if not self.data_inicio:
            return False

        if self.processo_renovacao_concluido:
            return False

        hoje = timezone.localdate()
        data_alerta = self.data_inicio_alerta_renovacao

        if not data_alerta:
            return False

        return hoje >= data_alerta

    @property
    def processo_renovacao_concluido(self):
        """
        O processo de renovação deste contrato está concluído quando
        Declaração, FAV e Publicação em OS estiverem todas True.
        """
        return all([
            self.declaracao_ok,
            self.fav_ok,
            self.publicacao_os_ok,
        ])

    @property
    def data_inicio_alerta_renovacao(self):
        """
        O alerta começa 90 dias antes do início deste contrato.
        """
        if not self.data_inicio:
            return None
        return self.data_inicio - timedelta(days=90)

    @property
    def mostrar_alerta_renovacao_grafico(self):
        """
        Regras:
        - o alerta é por contrato
        - aparece 90 dias antes do início deste contrato
        - continua a aparecer depois do contrato começar e mesmo depois de terminar
        - só desaparece quando as 3 flags estiverem todas True

        Nota:
        - em RV não faz sentido mostrar processo de renovação
        """
        if self.regime == 'RV':
            return False

        if not self.data_inicio:
            return False

        if self.processo_renovacao_concluido:
            return False

        hoje = timezone.localdate()
        data_alerta = self.data_inicio_alerta_renovacao

        if not data_alerta:
            return False

        return hoje >= data_alerta

    @property
    def total_dias_intervalos(self):
        return sum(intervalo.total_dias for intervalo in self.intervalos.all())

    @property
    def designacao_curta(self):
        return 'RV' if self.regime == 'RV' else f'{self.regime} #{self.numero_contrato}'

    @property
    def duracao_extenso(self):
        partes = []
        if self.duracao_anos:
            partes.append(f'{self.duracao_anos} ano(s)')
        if self.duracao_meses:
            partes.append(f'{self.duracao_meses} mês(es)')
        if self.duracao_dias:
            partes.append(f'{self.duracao_dias} dia(s)')
        return ', '.join(partes) if partes else '0 dias'

    def recalcular_fim(self):
        if not self.data_inicio or not self.data_fim:
            return

        data_final = self.data_fim + timedelta(days=self.total_dias_intervalos)

        if self.data_interrupcao and self.data_inicio <= self.data_interrupcao <= data_final:
            data_final = self.data_interrupcao

        self.data_fim_ajustada = data_final
        self.save(update_fields=['data_fim_ajustada'])

    @property
    def fim_visual(self):
        return self.data_fim_ajustada or self.data_fim

    @property
    def esta_a_decorrer(self):
        hoje = timezone.localdate()
        return bool(self.data_inicio and self.fim_visual and self.data_inicio <= hoje <= self.fim_visual)

    @property
    def terminado(self):
        hoje = timezone.localdate()
        return bool(self.fim_visual and hoje > self.fim_visual)

    @property
    def tempo_restante(self):
        """
        Regras:
        - Se o contrato já terminou -> 'Terminado'
        - Se o contrato está a decorrer -> tempo desde hoje até ao fim do contrato
        - Se o contrato ainda não começou -> mostrar a duração total do contrato
        """
        hoje = timezone.localdate()
        fim = self.fim_visual

        if not self.data_inicio or not fim:
            return '-'

        # Já terminou
        if hoje > fim:
            return 'Terminado'

        # Ainda não começou
        if hoje < self.data_inicio:
            return self.duracao_extenso

        # Está a decorrer
        rd = relativedelta(fim + timedelta(days=1), hoje)
        return f'{rd.years}a {rd.months}m {rd.days}d'


auditlog.register(ContratoMilitar)


class ContratoMilitarIntervalo(models.Model):
    contrato = models.ForeignKey(
        ContratoMilitar,
        related_name='intervalos',
        on_delete=models.CASCADE
    )

    data_inicio = models.DateField(verbose_name='Início')
    data_fim = models.DateField(verbose_name='Fim')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    class Meta:
        verbose_name = 'Gestão Contratual - Intervalo'
        verbose_name_plural = 'Gestão Contratual - Intervalos'
        ordering = ['data_inicio', 'id']

    def __str__(self):
        return f'Intervalo {self.data_inicio} - {self.data_fim}'

    def clean(self):
        if self.data_fim < self.data_inicio:
            raise ValidationError('A data de fim não pode ser anterior à data de início.')

    @property
    def total_dias(self):
        return (self.data_fim - self.data_inicio).days + 1


auditlog.register(ContratoMilitarIntervalo)


class PessoaVinculadaHorarioCivis(models.Model):
    MODALIDADE_HORARIO = (
        ("Horário flexível", "Horário flexível"),
        ("Horário rígido", "Horário rígido"),
        ("Horário desfasado", "Horário desfasado"),
        ("Jornada contínua", "Jornada contínua"),
        ("Meia jornada", "Meia jornada"),
        ("Trabalho por turnos", "Trabalho por turnos"),
        ("Outro", "Outro"),
    )

    class Meta:
        ordering = [
            'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
            '-data_inicio',
            '-id'
        ]
        verbose_name = 'Horário Civil'
        verbose_name_plural = 'Horários Civis'

    user = models.ForeignKey(
        User,
        related_name='pessoa_vinculada_horario_civis',
        on_delete=models.CASCADE
    )
    modalidade = models.CharField(
        max_length=255,
        choices=MODALIDADE_HORARIO,
        null=False,
        blank=False,
        verbose_name='Modalidade'
    )
    data_inicio = models.DateField(
        null=False,
        blank=False,
        verbose_name='Data de Início'
    )
    data_fim = models.DateField(
        null=False,
        blank=False,
        verbose_name='Data de Fim'
    )
    ordem_servico = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        verbose_name='O. S.'
    )

    def __str__(self):
        return f'{self.user} - {self.modalidade} - {self.data_inicio} a {self.data_fim}'

    def clean(self):
        if self.data_inicio and self.data_fim and self.data_inicio > self.data_fim:
            raise ValidationError("A Data de Início não pode ser maior que a Data de Fim.")

        if self.user_id and self.data_inicio and self.data_fim:
            sobreposicao = PessoaVinculadaHorarioCivis.objects.exclude(id=self.id).filter(
                user_id=self.user_id,
                data_inicio__lte=self.data_fim,
                data_fim__gte=self.data_inicio
            )

            if sobreposicao.exists():
                raise ValidationError("Já existe um horário registado para esta pessoa dentro deste período.")

    @property
    def aplicacao(self):
        return f'{self.data_inicio.strftime("%d/%m/%Y")} a {self.data_fim.strftime("%d/%m/%Y")}'

    @property
    def horarios_formatados(self):
        periodos = self.periodos.all().order_by('hora_inicio', 'hora_fim')
        if not periodos:
            return '-'

        return ' / '.join([
            f'{p.hora_inicio.strftime("%H:%M")} às {p.hora_fim.strftime("%H:%M")}'
            for p in periodos
        ])


auditlog.register(PessoaVinculadaHorarioCivis)


class PessoaVinculadaHorarioCivisPeriodo(models.Model):
    horario_civil = models.ForeignKey(
        PessoaVinculadaHorarioCivis,
        related_name='periodos',
        on_delete=models.CASCADE
    )
    hora_inicio = models.TimeField(verbose_name='Hora de Início')
    hora_fim = models.TimeField(verbose_name='Hora de Fim')

    class Meta:
        ordering = ['hora_inicio', 'hora_fim']
        verbose_name = 'Período Horário Civil'
        verbose_name_plural = 'Períodos Horários Civis'

    def __str__(self):
        return f'{self.hora_inicio} - {self.hora_fim}'

    def clean(self):
        if self.hora_inicio and self.hora_fim and self.hora_inicio >= self.hora_fim:
            raise ValidationError("A Hora de Início tem de ser menor que a Hora de Fim.")


auditlog.register(PessoaVinculadaHorarioCivisPeriodo)


class PessoaVinculadaPedidosAutorizacao(models.Model):
    ESTADO_PENDENTE = 'pendente'
    ESTADO_APROVADO = 'aprovado'
    ESTADO_RECUSADO = 'recusado'
    ESTADOS = (
        (ESTADO_PENDENTE, 'Pendente'),
        (ESTADO_APROVADO, 'Aprovado'),
        (ESTADO_RECUSADO, 'Recusado'),
    )

    class Meta:
        ordering = ['-data_hora_inicio']
        verbose_name = 'Pessoa Vinculada - Pedido de Autorização'
        verbose_name_plural = 'Dados Biográficos - Pedidos de Autorização'

    quem_pede_autorizacao = models.ForeignKey(User, related_name='pessoa_vinculada_pedidos_autorizacao', on_delete=models.CASCADE)
    tipo = models.ForeignKey(TiposPedidosAutorizacao, null=True, blank=False, verbose_name='Tipo de Autorização', on_delete=models.SET_NULL)
    descricao = models.CharField(max_length=255, null=True, blank=False, verbose_name='Descrição')
    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de Início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de Fim')
    quem_autoriza = models.ForeignKey(User, related_name='pessoa_vinculada_pedidos_autorizacao_quem_autoriza', on_delete=models.CASCADE)
    criado_em = models.DateTimeField(default=timezone.now, editable=False, db_index=True,
                                     verbose_name='Data/Hora do requerimento')
    criado_por = models.ForeignKey(
        User, null=True, blank=True, editable=False, on_delete=models.PROTECT,
        related_name='pedidos_autorizacao_submetidos', verbose_name='Requerido por',
    )
    estado = models.CharField(max_length=12, choices=ESTADOS, default=ESTADO_PENDENTE, db_index=True,
                              verbose_name='Estado')
    decidido_por = models.ForeignKey(User, null=True, blank=True,
                                     related_name='pessoa_vinculada_pedidos_autorizacao_decididos',
                                     on_delete=models.PROTECT, verbose_name='Decidido por')
    decidido_em = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora da decisão')
    observacoes_decisao = models.CharField(max_length=500, null=True, blank=True,
                                           verbose_name='Observações da decisão')

    def clean(self):
        super().clean()
        if self.data_hora_inicio and self.data_hora_fim and self.data_hora_inicio >= self.data_hora_fim:
            raise ValidationError('A data/hora de início tem de ser anterior à data/hora de fim.')

    def save(self, *args, **kwargs):
        # O conteúdo do pedido decidido é imutável. Apenas a decisão pode ser revista
        # explicitamente pelo fluxo próprio do aprovador.
        alteracao_decisao = kwargs.pop('alteracao_decisao', False)
        if self.pk:
            anterior = type(self).objects.filter(pk=self.pk).first()
            if anterior and not anterior.pode_ser_alterado and not alteracao_decisao:
                raise ValidationError('Um pedido decidido não pode ser alterado.')
            if anterior and alteracao_decisao:
                campos_pedido = (
                    'quem_pede_autorizacao_id', 'tipo_id', 'descricao',
                    'data_hora_inicio', 'data_hora_fim', 'quem_autoriza_id', 'criado_em', 'criado_por_id',
                )
                if any(getattr(self, campo) != getattr(anterior, campo) for campo in campos_pedido):
                    raise ValidationError('Ao rever uma decisão não é permitido alterar os dados do pedido.')
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if not self.pode_ser_alterado:
            raise ValidationError('Um pedido decidido não pode ser eliminado.')
        return super().delete(*args, **kwargs)

    @property
    def pode_ser_alterado(self):
        return self.estado == self.ESTADO_PENDENTE

    def __str__(self):
        return '{} - {} - {}'.format(self.quem_pede_autorizacao, self.tipo, self.descricao)


auditlog.register(PessoaVinculadaPedidosAutorizacao)


# ============================================================
# Guias de Marcha (novo sistema)
# Pedidos (Área Individual) -> Guias de Marcha (Secretaria de Comando)
# ============================================================
def _gravar_com_numero_anual(obj, save, args, kwargs):
    """Grava `obj` atribuindo-lhe o número seguinte do seu `ano` (último + 1).

    Se outro registo gravado ao mesmo tempo ficar com o mesmo número, tenta o seguinte."""
    from django.db import IntegrityError
    for _tentativa in range(5):
        ultimo = type(obj).objects.filter(ano=obj.ano).aggregate(m=Max('numero'))['m'] or 0
        obj.numero = ultimo + 1
        try:
            with transaction.atomic():
                return save(*args, **kwargs)
        except IntegrityError:
            continue
    raise ValidationError('Não foi possível atribuir número. Tente gravar novamente.')


class GuiaDeMarchaPedido(models.Model):
    """Pedido de Guia de Marcha feito na Área Individual.

    Fica «por enviar» até o requerente o efetivar; depois de enviado passa para a
    Secretaria de Comando, que gera a Guia de Marcha a partir dele (ou o anula)."""
    ESTADO_RASCUNHO = 'rascunho'
    ESTADO_ENVIADO = 'enviado'
    ESTADO_GERADO = 'gerado'
    ESTADO_ANULADO = 'anulado'
    ESTADOS = (
        (ESTADO_RASCUNHO, 'Por enviar'),
        (ESTADO_ENVIADO, 'Enviado à Secretaria de Comando'),
        (ESTADO_GERADO, 'Guia de Marcha gerada'),
        (ESTADO_ANULADO, 'Anulado'),
    )
    VIA_VM = 'VM'
    VIA_VP = 'VP'
    VIA_MP = 'MP'
    VIAS = (
        (VIA_VM, 'VM - Viatura Militar'),
        (VIA_VP, 'VP - Viatura Própria'),
        (VIA_MP, 'MP - Meios Próprios'),
    )
    CONDUTOR_NOMEADO = 'nomeado'
    CONDUTOR_A_NOMEAR = 'secr_cmd'
    CONDUTOR_OPCOES = (
        (CONDUTOR_NOMEADO, 'Condutor já nomeado'),
        (CONDUTOR_A_NOMEAR, 'Condutor a nomear pela Secretaria de Comando'),
    )

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'Guia de Marcha - Pedido'
        verbose_name_plural = 'Guias de Marcha - Pedidos'
        constraints = [models.UniqueConstraint(fields=['ano', 'numero'], name='gm_pedido_numero_ano_unico')]

    numero = models.PositiveIntegerField(null=True, blank=True, editable=False, verbose_name='Número')
    ano = models.PositiveSmallIntegerField(null=True, blank=True, editable=False, db_index=True, verbose_name='Ano')

    titular = models.ForeignKey(PessoaVinculada, related_name='guias_de_marcha_pedidos_titular', on_delete=models.PROTECT,
                                verbose_name='Em nome de')
    referencias = models.CharField(max_length=500, null=True, blank=True, verbose_name='Referências/Despacho')
    destino = models.ForeignKey('administracao.DestinoGuiasMarcha', null=True, blank=True, related_name='guias_de_marcha_pedidos',
                                on_delete=models.PROTECT, verbose_name='Destino')
    destino_texto = models.CharField(max_length=255, null=True, blank=True, verbose_name='Destino (manual)')
    data_hora_inicio = models.DateTimeField(verbose_name='Data/Hora início')
    so_ida = models.BooleanField(default=False, verbose_name='Só ida')
    data_hora_regresso = models.DateTimeField(null=True, blank=True, verbose_name='Data/Hora regresso (previsão)')
    a_fim_de = models.CharField(max_length=500, verbose_name='A fim de')
    via = models.CharField(max_length=2, choices=VIAS, verbose_name='Via a seguir')
    via_observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações da via')
    condutor_opcao = models.CharField(max_length=10, choices=CONDUTOR_OPCOES, null=True, blank=True, verbose_name='Condutor (VM)')
    condutor = models.ForeignKey(PessoaVinculada, null=True, blank=True, related_name='guias_de_marcha_pedidos_condutor',
                                 on_delete=models.PROTECT, verbose_name='Condutor')
    custo_primeiro_dia = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, verbose_name='1.º dia')
    custo_dias_intermedios = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, verbose_name='Dias intermédios')
    custo_ultimo_dia = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, verbose_name='Último dia')
    custo_total = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, verbose_name='Total')
    estado = models.CharField(max_length=10, choices=ESTADOS, default=ESTADO_RASCUNHO, db_index=True, verbose_name='Estado')
    criado_por = models.ForeignKey(User, related_name='guias_de_marcha_pedidos_criados', on_delete=models.PROTECT,
                                   verbose_name='Pedido por')
    criado_em = models.DateTimeField(default=timezone.now, editable=False, db_index=True, verbose_name='Data/Hora do pedido')
    enviado_em = models.DateTimeField(null=True, blank=True, db_index=True, verbose_name='Enviado em')
    # Anulação: pedida por quem fez o pedido; decidida pela Secretaria de Comando (que também pode anular por iniciativa própria)
    anulacao_pedida_em = models.DateTimeField(null=True, blank=True, db_index=True, verbose_name='Anulação pedida em')
    anulacao_motivo = models.CharField(max_length=500, null=True, blank=True, verbose_name='Motivo do pedido de anulação')
    anulacao_recusada_em = models.DateTimeField(null=True, blank=True, verbose_name='Pedido de anulação recusado em')
    anulado_em = models.DateTimeField(null=True, blank=True, verbose_name='Anulado em')
    anulado_por = models.ForeignKey(User, null=True, blank=True, related_name='guias_de_marcha_pedidos_anulados',
                                    on_delete=models.PROTECT, verbose_name='Anulado por')
    anulacao_observacoes = models.CharField(max_length=500, null=True, blank=True, verbose_name='Observações da anulação')
    # Controlo do pessoal nas Escalas de Serviço (Secretaria de Comando): o pedido só sai de «por gerar GM»
    # quando a guia está gerada E as escalas verificadas
    escalas_verificado = models.BooleanField(default=False, db_index=True, verbose_name='Verificado nas Escalas de Serviço')
    escalas_verificado_em = models.DateTimeField(null=True, blank=True, verbose_name='Escalas verificadas em')
    escalas_verificado_por = models.ForeignKey(User, null=True, blank=True, related_name='guias_de_marcha_pedidos_escalas_verificadas',
                                               on_delete=models.PROTECT, verbose_name='Escalas verificadas por')

    def clean(self):
        super().clean()
        tem_destino, tem_texto = bool(self.destino_id), bool((self.destino_texto or '').strip())
        if tem_destino and tem_texto:
            raise ValidationError('Escolha um destino da lista ou escreva-o manualmente, não as duas coisas.')
        if not tem_destino and not tem_texto:
            raise ValidationError('Indique o destino.')
        if not self.so_ida and not self.data_hora_regresso:
            raise ValidationError({'data_hora_regresso': 'Indique a data/hora de regresso ou assinale «Só ida».'})
        if self.data_hora_inicio and self.data_hora_regresso and self.data_hora_regresso <= self.data_hora_inicio:
            raise ValidationError('A data/hora de regresso tem de ser posterior à data/hora de início.')
        if self.via == self.VIA_VM:
            if not self.condutor_opcao:
                raise ValidationError('Na Viatura Militar indique se o condutor já está nomeado ou se é a nomear pela Secretaria de Comando.')
            if self.condutor_opcao == self.CONDUTOR_NOMEADO and not self.condutor_id:
                raise ValidationError('Escolha o militar que será o condutor.')

    def save(self, *args, **kwargs):
        # O número só é atribuído ao gravar pela primeira vez: último número do ano + 1 (recomeça em 1 em cada ano).
        if self.numero:
            return super().save(*args, **kwargs)
        self.ano = timezone.localtime(self.criado_em or timezone.now()).year
        return _gravar_com_numero_anual(self, super().save, args, kwargs)

    @property
    def numero_ano(self):
        """'2/26', '67/26'…"""
        return '{}/{:02d}'.format(self.numero, self.ano % 100) if self.numero and self.ano else ''

    @property
    def destino_nome(self):
        return str(self.destino) if self.destino_id else (self.destino_texto or '')

    @property
    def pode_ser_alterado(self):
        return self.estado == self.ESTADO_RASCUNHO

    # A anulação pode ser pedida depois de efetivado o pedido, mesmo que a Guia de Marcha já tenha sido gerada
    ESTADOS_ANULAVEIS = (ESTADO_ENVIADO, ESTADO_GERADO)

    @classmethod
    def filtro_anulacao_pendente(cls):
        return models.Q(estado__in=cls.ESTADOS_ANULAVEIS, anulacao_pedida_em__isnull=False, anulacao_recusada_em__isnull=True)

    @classmethod
    def filtro_por_tratar(cls):
        """«Pedidos por gerar GM»: por gerar, ou gerados mas sem verificação das escalas, ou com anulação por decidir."""
        return (models.Q(estado=cls.ESTADO_ENVIADO) | models.Q(estado=cls.ESTADO_GERADO, escalas_verificado=False)
                | cls.filtro_anulacao_pendente())

    @classmethod
    def filtro_sem_verificacao_escalas(cls):
        return models.Q(estado__in=cls.ESTADOS_ANULAVEIS, escalas_verificado=False)

    @property
    def anulacao_pendente(self):
        """Quem pediu solicitou a anulação e a Secretaria de Comando ainda não decidiu."""
        return self.estado in self.ESTADOS_ANULAVEIS and self.anulacao_pedida_em is not None and self.anulacao_recusada_em is None

    @property
    def pode_pedir_anulacao(self):
        return self.estado in self.ESTADOS_ANULAVEIS and self.anulacao_pedida_em is None

    def __str__(self):
        return 'Pedido de GM n.º {} - {}'.format(self.numero_ano or self.pk, self.titular)


auditlog.register(GuiaDeMarchaPedido)


class GuiaDeMarchaPedidoPessoa(models.Model):
    """Pessoal que consta do pedido. A ordem 0 é sempre o titular."""

    class Meta:
        ordering = ['pedido', 'ordem']
        verbose_name = 'Guia de Marcha - Pedido - Pessoa'
        verbose_name_plural = 'Guias de Marcha - Pedidos - Pessoas'
        constraints = [models.UniqueConstraint(fields=['pedido', 'pessoa'], name='gm_pedido_pessoa_unica')]

    pedido = models.ForeignKey(GuiaDeMarchaPedido, related_name='pessoas', on_delete=models.CASCADE)
    pessoa = models.ForeignKey(PessoaVinculada, related_name='guias_de_marcha_pedidos_pessoa', on_delete=models.PROTECT)
    ordem = models.PositiveSmallIntegerField(default=0)
    # Identificação à data do pedido (o posto ou a subunidade podem mudar depois)
    identificacao = models.CharField(max_length=255, blank=True, default='')
    subunidade = models.CharField(max_length=50, blank=True, default='')

    def __str__(self):
        return '{} / {}'.format(self.identificacao, self.subunidade) if self.subunidade else self.identificacao


auditlog.register(GuiaDeMarchaPedidoPessoa)


class GuiaDeMarchaPedidoIndicacao(models.Model):
    """Outras indicações, numeradas a), b), c)… pela ordem."""

    class Meta:
        ordering = ['pedido', 'ordem']
        verbose_name = 'Guia de Marcha - Pedido - Outra indicação'
        verbose_name_plural = 'Guias de Marcha - Pedidos - Outras indicações'

    pedido = models.ForeignKey(GuiaDeMarchaPedido, related_name='indicacoes', on_delete=models.CASCADE)
    ordem = models.PositiveSmallIntegerField(default=0)
    texto = models.CharField(max_length=500)

    @property
    def letra(self):
        return '{})'.format(chr(ord('a') + self.ordem)) if self.ordem < 26 else '{})'.format(self.ordem + 1)

    def __str__(self):
        return '{} {}'.format(self.letra, self.texto)


auditlog.register(GuiaDeMarchaPedidoIndicacao)


class GuiaDeMarchaAssinante(models.Model):
    """Quem assina as Guias de Marcha. Só um está «em uso» e é o que aparece por defeito nas guias novas."""

    class Meta:
        ordering = ['-ativo', 'nome']
        verbose_name = 'Guia de Marcha - Quem assina'
        verbose_name_plural = 'Guias de Marcha - Quem assina'

    delegacao = models.CharField(max_length=100, blank=True, default='', verbose_name='Delegação')
    funcao = models.CharField(max_length=100, verbose_name='Quem é (j)')
    nome = models.CharField(max_length=200, verbose_name='Nome')
    posto = models.CharField(max_length=100, verbose_name='Posto')
    ativo = models.BooleanField(default=False, db_index=True, verbose_name='Em uso')

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.ativo:
                type(self).objects.exclude(pk=self.pk).filter(ativo=True).update(ativo=False)
            return super().save(*args, **kwargs)

    @classmethod
    def em_uso(cls):
        return cls.objects.filter(ativo=True).first()

    def __str__(self):
        return '{} — {} ({})'.format(self.funcao, self.nome, self.posto)


auditlog.register(GuiaDeMarchaAssinante)


class GuiaDeMarcha(models.Model):
    """Guia de Marcha (novo sistema), gerada pela Secretaria de Comando — a partir de um pedido ou não."""
    ESTADO_PAGAMENTO_PREDEFINIDO = 'Continua a vencer por esta Unidade.'
    MESES_DTG = ('JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEC')

    class Meta:
        ordering = ['-ano', '-numero']
        verbose_name = 'Guia de Marcha'
        verbose_name_plural = 'Guias de Marcha'
        constraints = [models.UniqueConstraint(fields=['ano', 'numero'], name='gm_numero_ano_unico')]

    numero = models.PositiveIntegerField(verbose_name='Número')
    ano = models.PositiveSmallIntegerField(db_index=True, verbose_name='Ano')
    pedido = models.OneToOneField(GuiaDeMarchaPedido, null=True, blank=True, related_name='guia', on_delete=models.SET_NULL,
                                  verbose_name='Pedido de origem')
    numero_autorizacao = models.CharField(max_length=100, blank=True, default='', verbose_name='Autorização n.º')
    unidade_superior = models.CharField(max_length=30, default='CFT', verbose_name='CMD')
    unidade = models.CharField(max_length=30, default='RTm', verbose_name='U/E/O')
    subunidade = models.CharField(max_length=30, blank=True, default='', verbose_name='SubU/E/O')
    em_virtude_de = models.CharField(max_length=500, blank=True, default='', verbose_name='Em virtude de (a)')
    marcha_deste = models.CharField(max_length=200, default='Regimento de Transmissões', verbose_name='Marcha deste (b)')
    em = models.CharField(max_length=100, default='Porto', verbose_name='em (c)')
    destino = models.ForeignKey('administracao.DestinoGuiasMarcha', related_name='guias_de_marcha', on_delete=models.PROTECT,
                                verbose_name='para (b)')
    a_fim_de = models.CharField(max_length=500, verbose_name='A fim de (d)')
    titular = models.ForeignKey(PessoaVinculada, related_name='guias_de_marcha_titular', on_delete=models.PROTECT,
                                verbose_name='o/a (e)')
    titular_identificacao = models.CharField(max_length=255, blank=True, default='', verbose_name='Identificação do titular')
    via = models.CharField(max_length=30, verbose_name='pela seguinte via (f)')
    via_complemento = models.CharField(max_length=255, blank=True, default='', verbose_name='Complemento da via')
    data_hora_inicio = models.DateTimeField(verbose_name='Data-hora do início da marcha')
    data_hora_fim = models.DateTimeField(verbose_name='Data-hora previsível de fim da marcha')
    situacao_administrativa = models.CharField(max_length=255, blank=True, default='', verbose_name='Situação administrativa')
    estado_pagamento = models.CharField(max_length=255, blank=True, default=ESTADO_PAGAMENTO_PREDEFINIDO,
                                        verbose_name='Estado de pagamento')
    guia_transferencia_vencimentos = models.CharField(max_length=255, blank=True, default='',
                                                      verbose_name='Guia de Transferência de Vencimentos (g)')
    entidade_suporta_custos = models.CharField(max_length=255, blank=True, default='', verbose_name='Entidade que suporta os custos (h)')
    atividade_pa = models.CharField(max_length=255, blank=True, default='', verbose_name='Atividade do PA (i)')
    data = models.DateField(default=timezone.localdate, verbose_name='Data')
    # Quem assina: cópia do assinante em uso no momento em que a guia é criada (as guias antigas não mudam)
    assinatura_delegacao = models.CharField(max_length=100, blank=True, default='', verbose_name='Delegação')
    assinatura_funcao = models.CharField(max_length=100, blank=True, default='', verbose_name='Quem é (j)')
    assinatura_nome = models.CharField(max_length=200, blank=True, default='', verbose_name='Nome de quem assina')
    assinatura_posto = models.CharField(max_length=100, blank=True, default='', verbose_name='Posto de quem assina')
    triplicado = models.BooleanField(default=False, verbose_name='Colocação/Transferência/Curso > 60 dias (triplicado)')
    # Controlo da Secretaria de Comando (não sai na guia)
    nr_gesdoc = models.CharField(max_length=50, blank=True, default='', verbose_name='Entrada GesDoc')
    publicacao_marcha = models.CharField(max_length=50, blank=True, default='', verbose_name='Publicação Marcha')
    data_publicacao_marcha = models.DateField(null=True, blank=True, verbose_name='Data da publicação da marcha')
    publicacao_regresso = models.CharField(max_length=50, blank=True, default='', verbose_name='Publicação Regresso')
    data_publicacao_regresso = models.DateField(null=True, blank=True, verbose_name='Data da publicação do regresso')
    distribuicao_seccao_pessoal = models.BooleanField(default=False, verbose_name='Distribuição: Secção Pessoal')
    distribuicao_financeira = models.BooleanField(default=False, verbose_name='Distribuição: Financeira')
    criado_por = models.ForeignKey(User, related_name='guias_de_marcha_criadas', on_delete=models.PROTECT, verbose_name='Criada por')
    criado_em = models.DateTimeField(default=timezone.now, editable=False, db_index=True, verbose_name='Criada em')
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name='Atualizada em')

    def save(self, *args, **kwargs):
        """O número escolhido (ou o proposto) é usado se estiver livre no ano. Se já estiver ocupado — outra guia
        gravada entretanto noutro computador, ou um número repetido — grava na mesma, sem erro, com o seguinte livre."""
        from django.db import IntegrityError
        if not self.ano:
            self.ano = timezone.localdate().year
        if self.numero and not type(self).objects.filter(ano=self.ano, numero=self.numero).exclude(pk=self.pk).exists():
            try:
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                pass  # gravado ao mesmo tempo por outra pessoa: fica com o número seguinte
        return _gravar_com_numero_anual(self, super().save, args, kwargs)

    @classmethod
    def proximo_numero(cls, ano=None):
        ano = ano or timezone.localdate().year
        return (cls.objects.filter(ano=ano).aggregate(m=Max('numero'))['m'] or 0) + 1

    @classmethod
    def dtg(cls, valor):
        """Data-hora no formato militar: 261430NOV26 (dezembro = DEC, como nas guias antigas)."""
        if not valor:
            return ''
        valor = timezone.localtime(valor)
        return '{:%d%H%M}{}{:%y}'.format(valor, cls.MESES_DTG[valor.month - 1], valor)

    @property
    def dtg_inicio(self):
        return self.dtg(self.data_hora_inicio)

    @property
    def dtg_fim(self):
        return self.dtg(self.data_hora_fim)

    @property
    def via_completa(self):
        return '{} - {}'.format(self.via, self.via_complemento) if self.via_complemento else self.via

    @property
    def numero_ano(self):
        return '{}/{}'.format(self.numero, self.ano)

    @property
    def anulada(self):
        """O pedido de origem foi anulado pela Secretaria de Comando depois de a guia ter sido gerada."""
        return bool(self.pedido_id) and self.pedido.estado == GuiaDeMarchaPedido.ESTADO_ANULADO

    @property
    def anulacao_pendente(self):
        return bool(self.pedido_id) and self.pedido.anulacao_pendente

    def pessoas_adicionais(self):
        return self.pessoas.filter(tipo=GuiaDeMarchaPessoa.TIPO_ADICIONAL)

    def averbamentos(self):
        return self.pessoas.filter(tipo=GuiaDeMarchaPessoa.TIPO_AVERBAMENTO)

    def folhas_pessoal(self):
        """Folhas do pessoal adicional (22 linhas cada, como no modelo): tantas quantas as necessárias.

        Cada folha: {'linhas': [...], 'vazias': range(n), 'pagina': n.º da página na cópia}. A 1.ª página é a frente."""
        por_folha = GuiaDeMarchaPessoa.LINHAS_POR_FOLHA
        pessoas = list(self.pessoas_adicionais())
        grupos = [pessoas[i:i + por_folha] for i in range(0, len(pessoas), por_folha)] or [[]]
        return [{'linhas': g, 'vazias': range(por_folha - len(g)), 'pagina': n + 2, 'primeira': n == 0}
                for n, g in enumerate(grupos)]

    def utilizadores(self):
        """Quem consta da guia (titular, pessoal adicional e averbamentos): são estes que a recebem na Área Individual."""
        ids = {self.titular.user_id} | set(self.pessoas.values_list('pessoa__user_id', flat=True))
        return User.objects.filter(pk__in=ids)

    def __str__(self):
        return 'Guia de Marcha {} - {}'.format(self.numero_ano, self.titular)


auditlog.register(GuiaDeMarcha)


class GuiaDeMarchaPessoa(models.Model):
    """Pessoal adicional e averbamentos (verso da guia)."""
    TIPO_ADICIONAL = 'adicional'
    TIPO_AVERBAMENTO = 'averbamento'
    TIPOS = ((TIPO_ADICIONAL, 'Pessoal adicional'), (TIPO_AVERBAMENTO, 'Averbamento'))
    LINHAS_POR_FOLHA = 22  # linhas da tabela do pessoal adicional em cada folha
    MAXIMO = {TIPO_ADICIONAL: 220, TIPO_AVERBAMENTO: 11}  # o pessoal adicional passa para as folhas que forem precisas

    class Meta:
        ordering = ['guia', 'tipo', 'ordem']
        verbose_name = 'Guia de Marcha - Pessoa'
        verbose_name_plural = 'Guias de Marcha - Pessoas'

    guia = models.ForeignKey(GuiaDeMarcha, related_name='pessoas', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=12, choices=TIPOS, db_index=True)
    ordem = models.PositiveSmallIntegerField(default=0)
    pessoa = models.ForeignKey(PessoaVinculada, related_name='guias_de_marcha_pessoa', on_delete=models.PROTECT)
    identificacao = models.CharField(max_length=255, blank=True, default='', verbose_name='Identificação (nome completo / subunidade)')
    nota = models.CharField(max_length=150, blank=True, default='', verbose_name='Nota')

    @property
    def texto(self):
        return '{} {}'.format(self.identificacao, self.nota).strip()

    def __str__(self):
        return self.texto


auditlog.register(GuiaDeMarchaPessoa)


class GuiaDeMarchaIndicacao(models.Model):
    """Outras indicações da guia (máximo 5 linhas)."""
    MAXIMO = 5

    class Meta:
        ordering = ['guia', 'ordem']
        verbose_name = 'Guia de Marcha - Outra indicação'
        verbose_name_plural = 'Guias de Marcha - Outras indicações'

    guia = models.ForeignKey(GuiaDeMarcha, related_name='indicacoes', on_delete=models.CASCADE)
    ordem = models.PositiveSmallIntegerField(default=0)
    texto = models.CharField(max_length=255)

    def __str__(self):
        return self.texto


auditlog.register(GuiaDeMarchaIndicacao)


class GuiaDeMarchaAviso(models.Model):
    """Aviso individual (sino do cabeçalho): guia gerada para quem pediu / quem consta da guia, pedido anulado…"""
    TIPO_GUIA_GERADA = 'guia_gerada'
    TIPO_PEDIDO_ANULADO = 'pedido_anulado'
    TIPO_ANULACAO_RECUSADA = 'anulacao_recusada'
    TIPOS = (
        (TIPO_GUIA_GERADA, 'Guia de Marcha gerada'),
        (TIPO_PEDIDO_ANULADO, 'Pedido anulado'),
        (TIPO_ANULACAO_RECUSADA, 'Pedido de anulação recusado'),
    )

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'Guia de Marcha - Aviso'
        verbose_name_plural = 'Guias de Marcha - Avisos'

    user = models.ForeignKey(User, related_name='guias_de_marcha_avisos', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    texto = models.CharField(max_length=300)
    guia = models.ForeignKey(GuiaDeMarcha, null=True, blank=True, related_name='avisos', on_delete=models.CASCADE)
    pedido = models.ForeignKey(GuiaDeMarchaPedido, null=True, blank=True, related_name='avisos', on_delete=models.CASCADE)
    criado_em = models.DateTimeField(default=timezone.now, db_index=True)
    lido_em = models.DateTimeField(null=True, blank=True, db_index=True)

    def __str__(self):
        return '{} - {}'.format(self.user, self.texto)


class _GuiaDeMarchaCompatVP:
    """Expõe uma GuiaDeMarcha com os nomes da guia antiga, para os documentos de VP (iguais aos antigos)."""

    def __init__(self, guia):
        self._guia = guia
        self.id = guia.id
        self.individual_pedido = guia.titular
        self.individual = guia.titular_identificacao
        self.para = str(guia.destino)
        self.para_pedido = guia.destino
        self.em_virtude_de_l1 = guia.em_virtude_de
        self.data_hora_inicio = guia.data_hora_inicio
        self.data_hora_fim = guia.data_hora_fim
        self.data = guia.data
        self.numero = guia.numero
        self.ano = guia.ano


class GuiaDeMarchaPedidoVP(models.Model):
    """Pedido de autorização para utilização de Viatura Própria (VP) de uma Guia de Marcha do novo sistema.

    Mesmos campos do antigo pedido de VAP; o pessoal transportado é uma lista (pessoa a pessoa)."""
    ESTADOS = (
        ("", ""),
        ("Em processamento", "Em processamento"),
        ("Processado", "Processado"),
        ("Anulado", "Anulado"),
    )
    MOTIVOS = (  # opção -> código do ValorKmVAP
        (1, 'IS'), (2, 'CTC'), (3, 'CTS'), (4, 'CI60'), (5, 'D'), (6, 'CI'),
    )
    MAXIMO_TRANSPORTADOS = 6

    class Meta:
        ordering = ['-id']
        verbose_name = 'Guia de Marcha - Pedido de VP'
        verbose_name_plural = 'Guias de Marcha - Pedidos de VP'

    guia = models.OneToOneField(GuiaDeMarcha, related_name='pedido_vp', on_delete=models.CASCADE, verbose_name='Guia de Marcha')
    despacho = models.CharField(max_length=255, null=True, blank=True, verbose_name='Despacho')
    matricula = models.CharField(max_length=255, null=True, blank=True, verbose_name='Matrícula')
    opcao_1 = models.BooleanField(default=False, verbose_name='Opção 1')
    opcao_2 = models.BooleanField(default=False, verbose_name='Opção 2')
    opcao_3 = models.BooleanField(default=False, verbose_name='Opção 3')
    opcao_4 = models.BooleanField(default=False, verbose_name='Opção 4')
    opcao_5 = models.BooleanField(default=False, verbose_name='Opção 5')
    opcao_6 = models.BooleanField(default=False, verbose_name='Opção 6')
    data = models.DateField(default=timezone.localdate, null=True, blank=True, verbose_name='Data')
    estado = models.CharField(max_length=255, choices=ESTADOS, null=True, blank=True, verbose_name='Estado atual')
    data_estado = models.DateField(null=True, blank=True, verbose_name='Data do estado')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    conta_corrente = models.CharField(max_length=255, null=True, blank=True, verbose_name='Conta Corrente')
    ida_volta = models.BooleanField(default=True, verbose_name='Ida e Volta')
    data_regresso_gm = models.DateField(null=True, blank=True, verbose_name='Data de Regresso')
    distancia_manual = models.PositiveIntegerField(null=True, blank=True, verbose_name='Distância (manual)')
    nr_gesdoc = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º Entrada GesDoc')
    criado_por = models.ForeignKey(User, null=True, blank=True, related_name='guias_de_marcha_pedidos_vp', on_delete=models.SET_NULL,
                                   verbose_name='Criado por')
    criado_em = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Criado em')

    def __str__(self):
        return 'VP da Guia de Marcha {}'.format(self.guia.numero_ano)

    @property
    def pode_ser_alterado(self):
        """Como nos pedidos de VAP: só enquanto a Financeira não lhe deu estado."""
        return not self.estado

    @property
    def opcao(self):
        for numero, _codigo in self.MOTIVOS:
            if getattr(self, 'opcao_{}'.format(numero)):
                return numero
        return None

    @property
    def codigo_motivo(self):
        return dict(self.MOTIVOS).get(self.opcao)

    # --- Compatibilidade com os documentos do pedido de VAP (guia antiga) ---
    @property
    def guia_marcha(self):
        return _GuiaDeMarchaCompatVP(self.guia)

    def _lista_transportados(self):
        if not hasattr(self, '_cache_transportados'):
            self._cache_transportados = list(self.transportados.select_related(
                'pessoa__user__pessoa_vinculada_identificacao').order_by('ordem'))
        return self._cache_transportados

    def _transportado(self, indice):
        lista = self._lista_transportados()
        return lista[indice] if indice < len(lista) else None

    def contar_transportados(self):
        return len(self._lista_transportados()) + 1


for _n in range(1, GuiaDeMarchaPedidoVP.MAXIMO_TRANSPORTADOS + 1):
    setattr(GuiaDeMarchaPedidoVP, 'transporta_{}'.format(_n),
            property(lambda self, i=_n - 1: getattr(self._transportado(i), 'pessoa', None)))
    setattr(GuiaDeMarchaPedidoVP, 'guia_marcha_transporta_{}'.format(_n),
            property(lambda self, i=_n - 1: getattr(self._transportado(i), 'guia_texto', '') or None))

auditlog.register(GuiaDeMarchaPedidoVP)


class GuiaDeMarchaPedidoVPTransportado(models.Model):
    """Utente transportado na viatura própria, nas mesmas condições."""

    class Meta:
        ordering = ['pedido', 'ordem']
        verbose_name = 'Guia de Marcha - Pedido de VP - Transportado'
        verbose_name_plural = 'Guias de Marcha - Pedidos de VP - Transportados'

    pedido = models.ForeignKey(GuiaDeMarchaPedidoVP, related_name='transportados', on_delete=models.CASCADE)
    ordem = models.PositiveSmallIntegerField(default=0)
    pessoa = models.ForeignKey(PessoaVinculada, related_name='guias_de_marcha_vp_transportado', on_delete=models.PROTECT)
    guia_texto = models.CharField(max_length=50, blank=True, default='', verbose_name='Guia de Marcha do transportado')

    def __str__(self):
        return str(self.pessoa)


auditlog.register(GuiaDeMarchaPedidoVPTransportado)


# ============================================================
# Guias de Marcha (novo sistema) — Requisições de Transporte e Relações de Guias de Marcha
# (independentes das antigas; mesma mecânica)
# ============================================================
class GuiaDeMarchaRequisicaoMotivo(models.Model):
    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Guia de Marcha - Requisição de Transporte - Motivo'
        verbose_name_plural = 'Guias de Marcha - Requisições de Transporte - Motivos'

    ordem = models.PositiveSmallIntegerField(default=0, verbose_name='Ordem')
    codigo = models.CharField(max_length=20, blank=True, default='', verbose_name='Código')
    motivo = models.CharField(max_length=255, verbose_name='Motivo')

    def __str__(self):
        return self.motivo


auditlog.register(GuiaDeMarchaRequisicaoMotivo)


class GuiaDeMarchaRequisicaoTransporte(models.Model):
    """Requisição de Transporte de Pessoal (impresso 611xxx): os mesmos campos da requisição antiga."""

    class Meta:
        ordering = ['-data', '-requisicao_nr_1']
        verbose_name = 'Guia de Marcha - Requisição de Transporte'
        verbose_name_plural = 'Guias de Marcha - Requisições de Transporte'

    exemplar_nr = models.CharField(max_length=2, null=True, blank=True, verbose_name='Exemplar n.º')
    requisicao_nr_1 = models.PositiveIntegerField(null=True, blank=True, verbose_name='', validators=[MaxValueValidator(999)])
    requisicao_nr_2 = models.CharField(max_length=1, null=True, blank=True, verbose_name='')
    requisicao_nr_3 = models.CharField(max_length=1, null=True, blank=True, verbose_name='')
    requisita_se_a = models.CharField(max_length=255, null=True, blank=True, verbose_name='Requisita-se a:')
    via_ferea_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_ferea_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c10 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c11 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c12 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c13 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c14 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c15 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c16 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_rodoviaria_c17 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c4 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c5 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c6 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c7 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c8 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    via_fluvial_maritima_c9 = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    utente_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 1')
    utente_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 2')
    utente_3 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Utente 3')
    motivo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Motivo')
    pessoal = models.BooleanField(default=False, verbose_name='Pessoal')
    familiar = models.BooleanField(default=False, verbose_name='Familiar')
    quadro = models.BooleanField(default=False, verbose_name='QP')
    obrigatorio = models.BooleanField(default=False, verbose_name='SMO')
    despacho_que_autoriza = models.CharField(max_length=255, null=True, blank=True, verbose_name='Despacho')
    data = models.DateField(null=True, blank=True, verbose_name='Data')
    delegacao = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    funcao_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    nome_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    posto_quem_assina = models.CharField(max_length=255, null=True, blank=True, verbose_name='')
    guia = models.ForeignKey(GuiaDeMarcha, null=True, blank=True, related_name='requisicoes_transporte', on_delete=models.SET_NULL,
                             verbose_name='Guia de Marcha')
    criado_por = models.ForeignKey(User, null=True, blank=True, related_name='guias_de_marcha_requisicoes', on_delete=models.SET_NULL)
    criado_em = models.DateTimeField(default=timezone.now, editable=False)

    def __str__(self):
        return '[611{}] {}'.format(self.numero_formatado, self.requisita_se_a or '')

    @property
    def numero_formatado(self):
        """Os três dígitos do número (ex.: 7 -> «007»), como no impresso 611xxx."""
        return '{:03d}'.format(self.requisicao_nr_1) if self.requisicao_nr_1 is not None else ''

    # Os mesmos métodos da requisição antiga (usados pelo documento)
    def nr_primeiro_digito(self):
        return int(self.numero_formatado[0]) if self.numero_formatado else 0

    def nr_segundo_digito(self):
        return int(self.numero_formatado[1]) if self.numero_formatado else 0

    def nr_terceiro_digito(self):
        return int(self.numero_formatado[2]) if self.numero_formatado else 0

    def duplicado_exemplar_nr(self):
        try:
            return int(self.exemplar_nr) + 1
        except (TypeError, ValueError):
            return ''

    @property
    def tipos(self):
        tipos = []
        if self.via_ferea_c1 or self.via_ferea_c5:
            tipos.append('Via Férrea')
        if self.via_rodoviaria_c1 or self.via_rodoviaria_c5 or self.via_rodoviaria_c9:
            tipos.append('Via Rodoviária')
        if self.via_fluvial_maritima_c1 or self.via_fluvial_maritima_c5:
            tipos.append('Via Fluvial ou Marítima')
        return tipos

    @property
    def trajetos(self):
        """Partida/Destino de cada linha preenchida do impresso."""
        pares = [('via_ferea_c3', 'via_ferea_c4'), ('via_ferea_c7', 'via_ferea_c8'),
                 ('via_rodoviaria_c3', 'via_rodoviaria_c4'), ('via_rodoviaria_c7', 'via_rodoviaria_c8'),
                 ('via_rodoviaria_c11', 'via_rodoviaria_c12'),
                 ('via_fluvial_maritima_c3', 'via_fluvial_maritima_c4'), ('via_fluvial_maritima_c7', 'via_fluvial_maritima_c8')]
        return ['{} / {}'.format(getattr(self, a) or '', getattr(self, b) or '').strip(' /')
                for a, b in pares if getattr(self, a) or getattr(self, b)]

    @property
    def utentes(self):
        return [u for u in (self.utente_1, self.utente_2, self.utente_3) if u]


auditlog.register(GuiaDeMarchaRequisicaoTransporte)


class GuiaDeMarchaRelacao(models.Model):
    """Relação das Guias de Marcha entregues à Secção de Pessoal, à Financeira ou à Financeira (VP)."""
    DESTINO_SECPES = 'Secção Pessoal'
    DESTINO_FIN = 'Financeira'
    DESTINO_FIN_VP = 'Financeira-VP'
    DESTINOS = ((DESTINO_SECPES, 'Secção Pessoal'), (DESTINO_FIN, 'Financeira'), (DESTINO_FIN_VP, 'Financeira-VP'))

    class Meta:
        ordering = ['-ano', '-numero']
        verbose_name = 'Guia de Marcha - Relação'
        verbose_name_plural = 'Guias de Marcha - Relações'
        constraints = [models.UniqueConstraint(fields=['ano', 'numero'], name='gm_relacao_numero_ano_unico')]

    numero = models.PositiveIntegerField(null=True, blank=True, verbose_name='Número')
    ano = models.PositiveSmallIntegerField(db_index=True, verbose_name='Ano')
    destino = models.CharField(max_length=20, choices=DESTINOS, verbose_name='Destino')
    guias = models.ManyToManyField(GuiaDeMarcha, related_name='relacoes', verbose_name='Guias de Marcha')
    criado_por = models.ForeignKey(User, null=True, blank=True, related_name='guias_de_marcha_relacoes', on_delete=models.SET_NULL)
    criado_em = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Criada em')

    def save(self, *args, **kwargs):
        if not self.ano:
            self.ano = timezone.localdate().year
        if self.numero:
            return super().save(*args, **kwargs)
        return _gravar_com_numero_anual(self, super().save, args, kwargs)

    @property
    def numero_ano(self):
        return '{}/{}'.format(self.numero, self.ano)

    def __str__(self):
        return 'Relação {} - {}'.format(self.numero_ano, self.destino)


auditlog.register(GuiaDeMarchaRelacao)


class GuiaDeMarchaOpcao(models.Model):
    """Opções editáveis das Guias de Marcha: Entidade que suporta os custos (h) e Atividade do PA (i)."""
    TIPO_ENTIDADE = 'entidade'
    TIPO_ATIVIDADE = 'atividade'
    TIPOS = ((TIPO_ENTIDADE, 'Entidade que suporta os custos (h)'), (TIPO_ATIVIDADE, 'Atividade do PA (i)'))

    class Meta:
        ordering = ['tipo', 'ordem', 'valor']
        verbose_name = 'Guia de Marcha - Opção'
        verbose_name_plural = 'Guias de Marcha - Opções'
        constraints = [models.UniqueConstraint(fields=['tipo', 'valor'], name='gm_opcao_tipo_valor_unica')]

    tipo = models.CharField(max_length=10, choices=TIPOS, db_index=True, verbose_name='Lista')
    valor = models.CharField(max_length=255, verbose_name='Opção')
    ordem = models.PositiveSmallIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return self.valor


auditlog.register(GuiaDeMarchaOpcao)


# ====================================================================== Sinopses (novo sistema)
class Sinopse(models.Model):
    """Sinopse da Secretaria de Comando (novo sistema, independente das sinopses antigas).

    Um só modelo para os três tipos: Guias de Marcha Internas (novas), Guias de Marcha Externas e Manual.
    O número é anual e partilhado pelos três tipos (N/AAAA)."""
    TIPO_INTERNAS = 'internas'
    TIPO_EXTERNAS = 'externas'
    TIPO_MANUAL = 'manual'
    TIPOS = ((TIPO_INTERNAS, 'GM Internas'), (TIPO_EXTERNAS, 'GM Externas'), (TIPO_MANUAL, 'Manual'))
    MAXIMO_ITENS = 10

    class Meta:
        ordering = ['-ano', '-numero']
        verbose_name = 'Sinopse'
        verbose_name_plural = 'Sinopses'
        constraints = [models.UniqueConstraint(fields=['ano', 'numero'], name='sinopse_numero_ano_unico')]

    tipo = models.CharField(max_length=10, choices=TIPOS, db_index=True, verbose_name='Tipo')
    numero = models.PositiveIntegerField(verbose_name='Número')
    ano = models.PositiveSmallIntegerField(db_index=True, verbose_name='Ano')
    data = models.DateField(verbose_name='Data')
    nr_gesdoc = models.CharField(max_length=255, blank=True, default='', verbose_name='N.º Entrada GesDoc')
    destino = models.ForeignKey(DestinoGuiasMarcha, null=True, blank=True, on_delete=models.PROTECT, related_name='sinopses',
                                verbose_name='Destino')
    # Sinopse manual: destino escrito à mão
    destino_texto = models.CharField(max_length=255, blank=True, default='', verbose_name='Destino')
    morada = models.CharField(max_length=255, blank=True, default='', verbose_name='Morada')
    codigo_postal = models.CharField(max_length=8, blank=True, default='', verbose_name='Código Postal')
    localidade = models.CharField(max_length=255, blank=True, default='', verbose_name='Localidade')
    via_a_devolver = models.CharField(max_length=255, blank=True, default='', verbose_name='Devolver depois de assinada pela seguinte via')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')
    outras_indicacoes = models.TextField(blank=True, default='', verbose_name='Outras indicações')
    guias_internas = models.ManyToManyField('GuiaDeMarcha', blank=True, related_name='sinopses', verbose_name='Guias de Marcha Internas')
    guias_externas = models.ManyToManyField(GuiasMarchaExternas, blank=True, related_name='sinopses_novas',
                                            verbose_name='Guias de Marcha Externas')
    recebido = models.BooleanField(default=False, verbose_name='Recebido')
    data_recebido = models.DateField(null=True, blank=True, verbose_name='Data de Recebido')
    criado_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='+')
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return 'Sinopse n.º {}'.format(self.numero_ano)

    @property
    def numero_ano(self):
        return '{:02d}/{}'.format(self.numero or 0, self.ano)

    @property
    def destino_nome(self):
        return self.destino_texto if self.tipo == self.TIPO_MANUAL else (self.destino.nome if self.destino else '')

    @property
    def endereco(self):
        if self.tipo != self.TIPO_MANUAL:
            return (self.destino.morada_completa() or '') if self.destino else ''
        texto = self.morada
        if self.codigo_postal:
            texto += ', {}'.format(self.codigo_postal)
        if self.localidade:
            texto += ' - {}'.format(self.localidade)
        return texto

    @staticmethod
    def numeros_ocupados(ano):
        """Números já usados no ano: os desta versão e os das sinopses antigas (não se repetem números)."""
        ocupados = set(Sinopse.objects.filter(ano=ano).values_list('numero', flat=True))
        for modelo in (GuiasMarchaInternasSinopses, GuiasMarchaExternasSinopses, SinopsesManuais):
            for numero in modelo.objects.filter(data__year=ano).values_list('numero', flat=True):
                try:
                    ocupados.add(int(str(numero or '').split('/', 1)[0].strip()))
                except ValueError:
                    pass
        return ocupados

    @classmethod
    def proximo_numero(cls, ano=None):
        ano = ano or timezone.localdate().year
        return max(cls.numeros_ocupados(ano) or {0}) + 1

    def save(self, *args, **kwargs):
        """O número escolhido é usado se estiver livre no ano; se já estiver ocupado (outra sinopse gravada entretanto,
        nesta ou na versão antiga), grava na mesma, sem erro, com o número seguinte livre."""
        from django.db import IntegrityError
        if not self.ano:
            self.ano = (self.data or timezone.localdate()).year
        for _tentativa in range(6):
            ocupados = Sinopse.numeros_ocupados(self.ano)
            if self.pk:
                ocupados.discard(type(self).objects.filter(pk=self.pk).values_list('numero', flat=True).first())
            if not self.numero or self.numero in ocupados:
                self.numero = max(ocupados or {0}) + 1
            try:
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.numero = None
        raise ValidationError('Não foi possível atribuir número. Tente gravar novamente.')

    def guias(self):
        if self.tipo == self.TIPO_INTERNAS:
            return self.guias_internas.all()
        if self.tipo == self.TIPO_EXTERNAS:
            return self.guias_externas.all()
        return []


auditlog.register(Sinopse)


class SinopseItem(models.Model):
    """Linhas da sinopse manual: quantidade, descrição e observações."""

    class Meta:
        ordering = ['sinopse', 'ordem', 'pk']
        verbose_name = 'Sinopse - Item'
        verbose_name_plural = 'Sinopses - Itens'

    sinopse = models.ForeignKey(Sinopse, on_delete=models.CASCADE, related_name='itens')
    ordem = models.PositiveSmallIntegerField(default=0)
    quantidade = models.CharField(max_length=255, blank=True, default='', verbose_name='Quantidade')
    descricao = models.CharField(max_length=255, verbose_name='Descrição')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')

    def __str__(self):
        return self.descricao


auditlog.register(SinopseItem)
