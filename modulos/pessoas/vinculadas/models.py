from django.urls import reverse
import datetime
from django.utils import timezone
from datetime import timedelta, datetime
from dateutil.relativedelta import relativedelta
from django.forms import ModelChoiceField
from django.core.files import File
from modulos.pessoas.naovinculadas.models import *
from django.core.validators import MaxValueValidator
from modulos.administracao.models import FormandosUEOOrigem
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from decimal import Decimal
from django.db.models import Max
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
from django.db import router, transaction
from django.dispatch import receiver
from auditlog.signals import post_log
from datetime import timedelta
from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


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

    def nim(self):
        return '{}'.format(self.user.username)

    @property
    def qualificacao_abreviatura(self):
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
        if self.nome and self.apelido_em_uso:
            n = self.nome.split()
            return '{} {}'.format(n[0], self.apelido_em_uso)
        else:
            return '{}'.format(self.nome)

    def nim_posto_nome_apelido_em_uso(self):
        if self.nome and self.apelido_em_uso and self.user.pessoa_vinculada_identificacao.posto_categoria_civil:
            n = self.nome.split()
            return '{} {} {} {}'.format(self.user.username, self.user.pessoa_vinculada_identificacao.posto_abreviatura, n[0], self.apelido_em_uso)
        else:
            return '{}'.format(self.nome)

    def nim_posto_nome(self):
        if self.nome and self.apelido_em_uso and self.user.pessoa_vinculada_identificacao.posto_categoria_civil:
            n = self.nome.split()
            return '{} {} {}'.format(self.user.username, self.user.pessoa_vinculada_identificacao.posto_abreviatura, self.nome)
        else:
            return '{}'.format(self.nome)

    def posto_nome_apelido_em_uso(self):
        if self.nome and self.apelido_em_uso and self.user.pessoa_vinculada_identificacao.posto_categoria_civil:
            n = self.nome.split()
            return '{} {} {}'.format(self.user.pessoa_vinculada_identificacao.posto_abreviatura, n[0], self.apelido_em_uso)
        else:
            return '{}'.format(self.nome)

    def apelido_nome(self):
        if self.nome and self.apelido_em_uso:
            n = self.nome.split()
            return '{}, {}'.format(self.apelido_em_uso, n[0])
        else:
            return '{}'.format(self.nome)

    def nome_resumido_completo(self):
        # Pega o username
        username = self.user.username if self.user else ""

        # Pega o posto ou categoria civil
        posto_categoria_civil = (
            self.user.pessoa_vinculada_identificacao.posto_abreviatura
            if hasattr(self.user, 'pessoa_vinculada_identificacao') and
               hasattr(self.user.pessoa_vinculada_identificacao, 'posto_categoria_civil')
            else ""
        )

        # Pega a primeira letra do nome com um ponto
        primeira_letra = self.nome[0] + "." if self.nome else ""

        # Monta o nome reduzido
        nome_reduzido = f"{primeira_letra} {self.apelido_em_uso}" if self.apelido_em_uso else primeira_letra

        # Retorna o formato desejado
        return f"{username} {posto_categoria_civil}{nome_reduzido}".strip()

    def _primeiro_nome_mais_apelido(self) -> str:
        """
        Ex.: nome='FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA', apelido='FONSECA'
             -> 'FILIPE FONSECA'
        """
        nome = (self.nome or "").strip()
        apelido = (self.apelido_em_uso or "").strip()

        if not nome and not apelido:
            return ""

        partes = [p for p in nome.split() if p]
        primeiro = partes[0] if partes else ""

        # Evita repetir caso o primeiro já seja o apelido
        if primeiro and apelido and primeiro.casefold() == apelido.casefold():
            return primeiro

        if primeiro and apelido:
            return f"{primeiro} {apelido}".strip()

        return (primeiro or apelido).strip()

    @property
    def nim_posto_forma_arma_nome(self) -> str:
        """
        - QP:   '<NIM> <Posto> <Arma> <PrimeiroNome Apelido>'
        - Não QP: '<NIM> <Posto> <Forma> <PrimeiroNome Apelido>'
        Ex.: '01508298 SAj Tm FILIPE FONSECA'  (QP)
             '02134509 1Cb RCE JOÃO PIRES'     (RCE)
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        nim = get(self, "user.username")
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")

        nome_fmt = self._primeiro_nome_mais_apelido()
        meio = arma if (forma == "QP") else forma

        partes = [nim, posto, meio, nome_fmt]
        return " ".join([p for p in partes if p]).strip()

    def _primeira_letra_mais_apelido(self) -> str:
        """
        Ex.: nome='FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA', apelido='FONSECA'
             -> 'F. FONSECA'
        """
        nome = (self.nome or "").strip()
        apelido = (self.apelido_em_uso or "").strip()

        if not nome and not apelido:
            return ""

        partes = [p for p in nome.split() if p]
        inicial = partes[0][0].upper() + "." if partes else ""
        apelido_fmt = apelido.upper() if apelido else ""

        return f"{inicial} {apelido_fmt}".strip()

    @property
    def nim_posto_forma_arma_nome_abreviado(self) -> str:
        """
        - QP:   '<NIM> <Posto> <Arma> F. FONSECA'
        - Não QP: '<NIM> <Posto> <Forma> F. FONSECA'
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        nim = get(self, "user.username")
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")

        nome_abrev = self._primeira_letra_mais_apelido()
        meio = arma if (forma == "QP") else forma

        partes = [nim, posto, meio, nome_abrev]
        return " ".join([p for p in partes if p]).strip()

    @property
    def nim_posto_forma_arma_nome_abreviado_subunidade(self) -> str:
        """Identificação abreviada seguida da abreviatura interna da subunidade."""
        identificacao = self.nim_posto_forma_arma_nome_abreviado
        try:
            subunidade = self.user.pessoa_vinculada_colocacao.subunidade
            abreviatura = (subunidade.abreviatura_interna or '').strip() if subunidade else ''
        except (AttributeError, PessoaVinculadaColocacaoGeral.DoesNotExist):
            abreviatura = ''

        return '{} / {}'.format(identificacao, abreviatura) if abreviatura else identificacao

    @property
    def posto_forma_arma_nome_abreviado(self) -> str:
        """
        - QP:   '<Posto> <Arma> F. FONSECA'
        - Não QP: '<Posto> <Forma> F. FONSECA'
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")

        nome_abrev = self._primeira_letra_mais_apelido()
        meio = arma if (forma == "QP") else forma

        partes = [posto, meio, nome_abrev]
        return " ".join([p for p in partes if p]).strip()

    @property
    def posto_forma_arma_primeiro_e_ultimo_nome(self) -> str:
        """
        Exemplo de saída:
          - QP Militar:     'SAj Tm FILIPE FONSECA'
          - Não QP Militar: 'SAj RC FILIPE FONSECA'
          - Civil:          'AssTec FILIPE FONSECA'
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        # Campos base
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")
        situacao_geral = get(self, "user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral")

        # Primeiro nome
        nome_completo = get(self, "nome")
        primeiro_nome = nome_completo.split()[0] if nome_completo else ""

        # Apelido em uso
        apelido = get(self, "apelido_em_uso")

        # ----- LÓGICA -----
        if situacao_geral == "Civil":
            meio = ""  # Civil não tem forma nem arma
        else:
            meio = arma if forma == "QP" else forma

        partes = [posto, meio, primeiro_nome, apelido]

        return " ".join([p for p in partes if p]).strip()

    @property
    def forma_arma_ou_servico(self) -> str:
        """
        Exemplo de saída:
          - QP Militar:     '01508298 SAj Tm FILIPE FONSECA'
          - Não QP Militar: '01508298 SAj RC FILIPE FONSECA'
          - Civil:          '01508298 Téc FILIPE FONSECA'
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        # Campos base
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")
        situacao_geral = get(self, "user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral")

        # ----- LÓGICA -----
        if situacao_geral == "Civil":
            meio = ""  # Civil não tem forma nem arma
        else:
            meio = arma if forma == "QP" else forma

        partes = [posto, meio]

        return " ".join([p for p in partes if p]).strip()

    @property
    def nim_posto_forma_arma_primeiro_e_ultimo_nome(self) -> str:
        """
        Exemplo de saída:
          - QP Militar:     '01508298 SAj Tm FILIPE FONSECA'
          - Não QP Militar: '01508298 SAj RC FILIPE FONSECA'
          - Civil:          '01508298 Téc FILIPE FONSECA'
        """

        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        # Campos base
        nim = get(self, "user.username")
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")
        situacao_geral = get(self, "user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral")

        # Primeiro nome
        nome_completo = get(self, "nome")
        primeiro_nome = nome_completo.split()[0] if nome_completo else ""

        # Apelido em uso
        apelido = get(self, "apelido_em_uso")

        # ----- LÓGICA -----
        if situacao_geral == "Civil":
            meio = ""  # Civil não tem forma nem arma
        else:
            meio = arma if forma == "QP" else forma

        partes = [nim, posto, meio, primeiro_nome, apelido]

        return " ".join([p for p in partes if p]).strip()

    @property
    def nim_posto_forma_arma_nome_completo(self) -> str:
        """
        Exemplo de saída:
          - QP Militar:     '01508298 SCh Tm FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA'
          - Não QP Militar: '01508298 2Sarg RC FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA'
          - Civil:          '01508298 AssTec FILIPE MIGUEL DA COSTA OLIVEIRA DA FONSECA'
        """
        return f"{self.nim_posto_forma_arma} {self.nome or ''}".strip()

    @property
    def nim_posto_forma_arma(self) -> str:
        def get(obj, chain, default=""):
            try:
                cur = obj
                for a in chain.split("."):
                    cur = getattr(cur, a)
                    if cur is None:
                        return default
                return cur or default
            except Exception:
                return default

        # Campos base
        nim = get(self, "user.username")
        posto = get(self, "user.pessoa_vinculada_identificacao.posto_abreviatura")
        forma = get(self, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura")
        arma = get(self, "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura")
        situacao_geral = get(self, "user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral")

        # ----- LÓGICA -----
        if situacao_geral == "Civil":
            meio = ""  # Civil não tem forma nem arma
        else:
            meio = arma if forma == "QP" else forma

        partes = [nim, posto, meio]

        return " ".join([p for p in partes if p]).strip()

    def identificacao_ordem_servico(self):
        """
        Gera a identificação formatada para utilização em documentos e mapas.
        Formato:
        - "NIM" - "Posto/Categoria Civil" "Arma/Serviço ou Forma de Prestação" - "Nome" / "Subunidade"
        """

        # Atalhos úteis
        user = self.user
        ident = getattr(user, "pessoa_vinculada_identificacao", None)
        coloc = getattr(user, "pessoa_vinculada_colocacao", None)
        carreira = getattr(user, "pessoa_vinculada_carreira_qualificacao", None)

        # --- 1) NIM ---------------------------------------------------------
        nim = user.username if user.username else "----"

        # --- 2) Subunidade --------------------------------------------------
        subunidade = (
            coloc.subunidade.abreviatura_interna
            if coloc and coloc.subunidade and coloc.subunidade.abreviatura_interna
            else ""
        )

        # Se não existir identificação, devolver algo simples
        if not ident:
            return f"{nim} - {self.nome} / {subunidade}"

        situacao_geral = ident.situacao_geral.situacao_geral if ident.situacao_geral else None
        posto = ident.posto_abreviatura if ident.posto_categoria_civil else ""
        forma = ident.forma_prestacao_servico.abreviatura if ident.forma_prestacao_servico else ""
        arma_servico = carreira.arma_servico.abreviatura if carreira and carreira.arma_servico else ""

        # --- 3) CASO CIVIL --------------------------------------------------
        if situacao_geral == "Civil":
            return f"{nim} - {posto} {self.nome} / {subunidade}"

        # --- 4) CASO MILITAR + QP -------------------------------------------
        if situacao_geral == "Militar" and forma == "QP":
            return f"{nim} - {posto} {arma_servico} {self.nome} / {subunidade}"

        # --- 5) RESTANTES MILITARES (RC, RV, CTBM, VOL, etc.) ---------------
        if situacao_geral == "Militar":
            return f"{nim} - {posto} {forma} {self.nome} / {subunidade}"

        # --- 6) Fallback ----------------------------------------------------
        return f"{nim} - {posto} {self.nome} / {subunidade}"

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

    def posto_categoria_civil_nome(self):
        return '{} {}'.format(self.posto_abreviatura, self.user.pessoa_vinculada.nome)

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

    @property
    def mes_dezembro_data_inicio(self):
        return self.data_inicio.month == 12

    @property
    def mes_dezembro_data_fim(self):
        return self.data_fim.month == 12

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

    @property
    def mes_dezembro_data_inicio(self):
        return self.data_inicio.month == 12

    @property
    def mes_dezembro_data_fim(self):
        return self.data_fim.month == 12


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
    ANO = (
        ("2020", "2020"),
        ("2021", "2021"),
        ("2022", "2022"),
        ("2023", "2023"),
        ("2024", "2024"),
        ("2025", "2025"),
        ("2026", "2026"),
        ("2027", "2027"),
        ("2028", "2028"),
        ("2029", "2029"),
        ("2030", "2030"),
        ("2031", "2031"),
        ("2032", "2032"),
        ("2033", "2033"),
        ("2034", "2034"),
        ("2035", "2035"),
        ("2036", "2036"),
        ("2037", "2037"),
        ("2038", "2038"),
        ("2039", "2039"),
        ("2040", "2040"),
        ("2041", "2041"),
        ("2042", "2042"),
        ("2043", "2043"),
        ("2044", "2044"),
        ("2045", "2045"),
        ("2046", "2046"),
        ("2047", "2047"),
        ("2048", "2048"),
        ("2049", "2049"),
        ("2050", "2050"),
    )

    class Meta:
        ordering = ['id']
        verbose_name = 'Secção de Formação - Formação em Curso - Formador'
        verbose_name_plural = 'Secção de Formação - Formação em Curso - Formadores'

    formacao_em_curso = models.ForeignKey(FormacaoEmCurso, null=True, blank=True, related_name="formacao_em_curso_formadores", verbose_name="Formação em Curso", on_delete=models.CASCADE)
    formador_interno = models.ForeignKey(FormadoresInternos, null=True, blank=True, related_name="formacao_em_curso_formador_interno", verbose_name="Formador Interno", on_delete=models.CASCADE)
    formador_externo = models.ForeignKey(FormadoresExternos, null=True, blank=True, related_name="formacao_em_curso_formador_externo", verbose_name="Formador Externo", on_delete=models.CASCADE)
    modulos = models.ManyToManyField(Modulos, blank=False, verbose_name='Módulos')
    ano = models.CharField(choices=ANO, max_length=4, null=True, blank=False, verbose_name='Ano')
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
        if self.classificacao == Decimal('10.00'):
            return "dez valores"
        elif self.classificacao == Decimal('10.01'):
            return "dez valores e uma centésima"
        elif self.classificacao == Decimal('10.02'):
            return "dez valores e duas centésimas"
        elif self.classificacao == Decimal('10.03'):
            return "dez valores e três centésimas"
        elif self.classificacao == Decimal('10.04'):
            return "dez valores e quatro centésimas"
        elif self.classificacao == Decimal('10.05'):
            return "dez valores e cinco centésimas"
        elif self.classificacao == Decimal('10.06'):
            return "dez valores e seis centésimas"
        elif self.classificacao == Decimal('10.07'):
            return "dez valores e sete centésimas"
        elif self.classificacao == Decimal('10.08'):
            return "dez valores e oito centésimas"
        elif self.classificacao == Decimal('10.09'):
            return "dez valores e nove centésimas"
        elif self.classificacao == Decimal('10.10'):
            return "dez valores e dez centésimas"
        elif self.classificacao == Decimal('10.11'):
            return "dez valores e onze centésimas"
        elif self.classificacao == Decimal('10.12'):
            return "dez valores e doze centésimas"
        elif self.classificacao == Decimal('10.13'):
            return "dez valores e treze centésimas"
        elif self.classificacao == Decimal('10.14'):
            return "dez valores e catorze centésimas"
        elif self.classificacao == Decimal('10.15'):
            return "dez valores e quinze centésimas"
        elif self.classificacao == Decimal('10.16'):
            return "dez valores e dezasseis centésimas"
        elif self.classificacao == Decimal('10.17'):
            return "dez valores e dezassete centésimas"
        elif self.classificacao == Decimal('10.18'):
            return "dez valores e dezoito centésimas"
        elif self.classificacao == Decimal('10.19'):
            return "dez valores e dezanove centésimas"
        elif self.classificacao == Decimal('10.20'):
            return "dez valores e vinte centésimas"
        elif self.classificacao == Decimal('10.21'):
            return "dez valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('10.22'):
            return "dez valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('10.23'):
            return "dez valores e vinte e três centésimas"
        elif self.classificacao == Decimal('10.24'):
            return "dez valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('10.25'):
            return "dez valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('10.26'):
            return "dez valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('10.27'):
            return "dez valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('10.28'):
            return "dez valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('10.29'):
            return "dez valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('10.30'):
            return "dez valores e trinta centésimas"
        elif self.classificacao == Decimal('10.31'):
            return "dez valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('10.32'):
            return "dez valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('10.33'):
            return "dez valores e trinta e três centésimas"
        elif self.classificacao == Decimal('10.34'):
            return "dez valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('10.35'):
            return "dez valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('10.36'):
            return "dez valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('10.37'):
            return "dez valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('10.38'):
            return "dez valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('10.39'):
            return "dez valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('10.40'):
            return "dez valores e quarenta centésimas"
        elif self.classificacao == Decimal('10.41'):
            return "dez valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('10.42'):
            return "dez valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('10.43'):
            return "dez valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('10.44'):
            return "dez valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('10.45'):
            return "dez valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('10.46'):
            return "dez valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('10.47'):
            return "dez valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('10.48'):
            return "dez valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('10.49'):
            return "dez valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('10.50'):
            return "dez valores e cinquenta centésimas"
        elif self.classificacao == Decimal('10.51'):
            return "dez valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('10.52'):
            return "dez valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('10.53'):
            return "dez valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('10.54'):
            return "dez valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('10.55'):
            return "dez valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('10.56'):
            return "dez valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('10.57'):
            return "dez valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('10.58'):
            return "dez valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('10.59'):
            return "dez valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('10.60'):
            return "dez valores e sessenta centésimas"
        elif self.classificacao == Decimal('10.61'):
            return "dez valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('10.62'):
            return "dez valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('10.63'):
            return "dez valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('10.64'):
            return "dez valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('10.65'):
            return "dez valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('10.66'):
            return "dez valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('10.67'):
            return "dez valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('10.68'):
            return "dez valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('10.69'):
            return "dez valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('10.70'):
            return "dez valores e setenta centésimas"
        elif self.classificacao == Decimal('10.71'):
            return "dez valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('10.72'):
            return "dez valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('10.73'):
            return "dez valores e setenta e três centésimas"
        elif self.classificacao == Decimal('10.74'):
            return "dez valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('10.75'):
            return "dez valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('10.76'):
            return "dez valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('10.77'):
            return "dez valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('10.78'):
            return "dez valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('10.79'):
            return "dez valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('10.80'):
            return "dez valores e oitenta centésimas"
        elif self.classificacao == Decimal('10.81'):
            return "dez valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('10.82'):
            return "dez valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('10.83'):
            return "dez valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('10.84'):
            return "dez valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('10.85'):
            return "dez valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('10.86'):
            return "dez valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('10.87'):
            return "dez valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('10.88'):
            return "dez valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('10.89'):
            return "dez valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('10.90'):
            return "dez valores e noventa centésimas"
        elif self.classificacao == Decimal('10.91'):
            return "dez valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('10.92'):
            return "dez valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('10.93'):
            return "dez valores e noventa e três centésimas"
        elif self.classificacao == Decimal('10.94'):
            return "dez valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('10.95'):
            return "dez valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('10.96'):
            return "dez valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('10.97'):
            return "dez valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('10.98'):
            return "dez valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('10.99'):
            return "dez valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('11.00'):
            return "onze valores"
        elif self.classificacao == Decimal('11.01'):
            return "onze valores e uma centésima"
        elif self.classificacao == Decimal('11.02'):
            return "onze valores e duas centésimas"
        elif self.classificacao == Decimal('11.03'):
            return "onze valores e três centésimas"
        elif self.classificacao == Decimal('11.04'):
            return "onze valores e quatro centésimas"
        elif self.classificacao == Decimal('11.05'):
            return "onze valores e cinco centésimas"
        elif self.classificacao == Decimal('11.06'):
            return "onze valores e seis centésimas"
        elif self.classificacao == Decimal('11.07'):
            return "onze valores e sete centésimas"
        elif self.classificacao == Decimal('11.08'):
            return "onze valores e oito centésimas"
        elif self.classificacao == Decimal('11.09'):
            return "onze valores e nove centésimas"
        elif self.classificacao == Decimal('11.10'):
            return "onze valores e dez centésimas"
        elif self.classificacao == Decimal('11.11'):
            return "onze valores e onze centésimas"
        elif self.classificacao == Decimal('11.12'):
            return "onze valores e doze centésimas"
        elif self.classificacao == Decimal('11.13'):
            return "onze valores e treze centésimas"
        elif self.classificacao == Decimal('11.14'):
            return "onze valores e catorze centésimas"
        elif self.classificacao == Decimal('11.15'):
            return "onze valores e quinze centésimas"
        elif self.classificacao == Decimal('11.16'):
            return "onze valores e dezasseis centésimas"
        elif self.classificacao == Decimal('11.17'):
            return "onze valores e dezassete centésimas"
        elif self.classificacao == Decimal('11.18'):
            return "onze valores e dezoito centésimas"
        elif self.classificacao == Decimal('11.19'):
            return "onze valores e dezanove centésimas"
        elif self.classificacao == Decimal('11.20'):
            return "onze valores e vinte centésimas"
        elif self.classificacao == Decimal('11.21'):
            return "onze valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('11.22'):
            return "onze valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('11.23'):
            return "onze valores e vinte e três centésimas"
        elif self.classificacao == Decimal('11.24'):
            return "onze valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('11.25'):
            return "onze valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('11.26'):
            return "onze valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('11.27'):
            return "onze valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('11.28'):
            return "onze valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('11.29'):
            return "onze valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('11.30'):
            return "onze valores e trinta centésimas"
        elif self.classificacao == Decimal('11.31'):
            return "onze valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('11.32'):
            return "onze valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('11.33'):
            return "onze valores e trinta e três centésimas"
        elif self.classificacao == Decimal('11.34'):
            return "onze valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('11.35'):
            return "onze valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('11.36'):
            return "onze valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('11.37'):
            return "onze valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('11.38'):
            return "onze valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('11.39'):
            return "onze valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('11.40'):
            return "onze valores e quarenta centésimas"
        elif self.classificacao == Decimal('11.41'):
            return "onze valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('11.42'):
            return "onze valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('11.43'):
            return "onze valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('11.44'):
            return "onze valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('11.45'):
            return "onze valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('11.46'):
            return "onze valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('11.47'):
            return "onze valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('11.48'):
            return "onze valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('11.49'):
            return "onze valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('11.50'):
            return "onze valores e cinquenta centésimas"
        elif self.classificacao == Decimal('11.51'):
            return "onze valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('11.52'):
            return "onze valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('11.53'):
            return "onze valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('11.54'):
            return "onze valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('11.55'):
            return "onze valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('11.56'):
            return "onze valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('11.57'):
            return "onze valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('11.58'):
            return "onze valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('11.59'):
            return "onze valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('11.60'):
            return "onze valores e sessenta centésimas"
        elif self.classificacao == Decimal('11.61'):
            return "onze valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('11.62'):
            return "onze valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('11.63'):
            return "onze valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('11.64'):
            return "onze valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('11.65'):
            return "onze valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('11.66'):
            return "onze valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('11.67'):
            return "onze valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('11.68'):
            return "onze valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('11.69'):
            return "onze valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('11.70'):
            return "onze valores e setenta centésimas"
        elif self.classificacao == Decimal('11.71'):
            return "onze valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('11.72'):
            return "onze valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('11.73'):
            return "onze valores e setenta e três centésimas"
        elif self.classificacao == Decimal('11.74'):
            return "onze valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('11.75'):
            return "onze valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('11.76'):
            return "onze valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('11.77'):
            return "onze valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('11.78'):
            return "onze valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('11.79'):
            return "onze valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('11.80'):
            return "onze valores e oitenta centésimas"
        elif self.classificacao == Decimal('11.81'):
            return "onze valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('11.82'):
            return "onze valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('11.83'):
            return "onze valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('11.84'):
            return "onze valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('11.85'):
            return "onze valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('11.86'):
            return "onze valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('11.87'):
            return "onze valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('11.88'):
            return "onze valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('11.89'):
            return "onze valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('11.90'):
            return "onze valores e noventa centésimas"
        elif self.classificacao == Decimal('11.91'):
            return "onze valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('11.92'):
            return "onze valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('11.93'):
            return "onze valores e noventa e três centésimas"
        elif self.classificacao == Decimal('11.94'):
            return "onze valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('11.95'):
            return "onze valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('11.96'):
            return "onze valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('11.97'):
            return "onze valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('11.98'):
            return "onze valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('11.99'):
            return "onze valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('12.00'):
            return "doze valores"
        elif self.classificacao == Decimal('12.01'):
            return "doze valores e uma centésima"
        elif self.classificacao == Decimal('12.02'):
            return "doze valores e duas centésimas"
        elif self.classificacao == Decimal('12.03'):
            return "doze valores e três centésimas"
        elif self.classificacao == Decimal('12.04'):
            return "doze valores e quatro centésimas"
        elif self.classificacao == Decimal('12.05'):
            return "doze valores e cinco centésimas"
        elif self.classificacao == Decimal('12.06'):
            return "doze valores e seis centésimas"
        elif self.classificacao == Decimal('12.07'):
            return "doze valores e sete centésimas"
        elif self.classificacao == Decimal('12.08'):
            return "doze valores e oito centésimas"
        elif self.classificacao == Decimal('12.09'):
            return "doze valores e nove centésimas"
        elif self.classificacao == Decimal('12.10'):
            return "doze valores e dez centésimas"
        elif self.classificacao == Decimal('12.11'):
            return "doze valores e onze centésimas"
        elif self.classificacao == Decimal('12.12'):
            return "doze valores e doze centésimas"
        elif self.classificacao == Decimal('12.13'):
            return "doze valores e treze centésimas"
        elif self.classificacao == Decimal('12.14'):
            return "doze valores e catorze centésimas"
        elif self.classificacao == Decimal('12.15'):
            return "doze valores e quinze centésimas"
        elif self.classificacao == Decimal('12.16'):
            return "doze valores e dezasseis centésimas"
        elif self.classificacao == Decimal('12.17'):
            return "doze valores e dezassete centésimas"
        elif self.classificacao == Decimal('12.18'):
            return "doze valores e dezoito centésimas"
        elif self.classificacao == Decimal('12.19'):
            return "doze valores e dezanove centésimas"
        elif self.classificacao == Decimal('12.20'):
            return "doze valores e vinte centésimas"
        elif self.classificacao == Decimal('12.21'):
            return "doze valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('12.22'):
            return "doze valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('12.23'):
            return "doze valores e vinte e três centésimas"
        elif self.classificacao == Decimal('12.24'):
            return "doze valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('12.25'):
            return "doze valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('12.26'):
            return "doze valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('12.27'):
            return "doze valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('12.28'):
            return "doze valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('12.29'):
            return "doze valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('12.30'):
            return "doze valores e trinta centésimas"
        elif self.classificacao == Decimal('12.31'):
            return "doze valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('12.32'):
            return "doze valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('12.33'):
            return "doze valores e trinta e três centésimas"
        elif self.classificacao == Decimal('12.34'):
            return "doze valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('12.35'):
            return "doze valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('12.36'):
            return "doze valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('12.37'):
            return "doze valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('12.38'):
            return "doze valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('12.39'):
            return "doze valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('12.40'):
            return "doze valores e quarenta centésimas"
        elif self.classificacao == Decimal('12.41'):
            return "doze valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('12.42'):
            return "doze valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('12.43'):
            return "doze valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('12.44'):
            return "doze valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('12.45'):
            return "doze valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('12.46'):
            return "doze valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('12.47'):
            return "doze valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('12.48'):
            return "doze valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('12.49'):
            return "doze valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('12.50'):
            return "doze valores e cinquenta centésimas"
        elif self.classificacao == Decimal('12.51'):
            return "doze valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('12.52'):
            return "doze valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('12.53'):
            return "doze valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('12.54'):
            return "doze valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('12.55'):
            return "doze valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('12.56'):
            return "doze valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('12.57'):
            return "doze valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('12.58'):
            return "doze valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('12.59'):
            return "doze valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('12.60'):
            return "doze valores e sessenta centésimas"
        elif self.classificacao == Decimal('12.61'):
            return "doze valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('12.62'):
            return "doze valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('12.63'):
            return "doze valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('12.64'):
            return "doze valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('12.65'):
            return "doze valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('12.66'):
            return "doze valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('12.67'):
            return "doze valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('12.68'):
            return "doze valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('12.69'):
            return "doze valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('12.70'):
            return "doze valores e setenta centésimas"
        elif self.classificacao == Decimal('12.71'):
            return "doze valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('12.72'):
            return "doze valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('12.73'):
            return "doze valores e setenta e três centésimas"
        elif self.classificacao == Decimal('12.74'):
            return "doze valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('12.75'):
            return "doze valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('12.76'):
            return "doze valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('12.77'):
            return "doze valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('12.78'):
            return "doze valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('12.79'):
            return "doze valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('12.80'):
            return "doze valores e oitenta centésimas"
        elif self.classificacao == Decimal('12.81'):
            return "doze valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('12.82'):
            return "doze valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('12.83'):
            return "doze valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('12.84'):
            return "doze valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('12.85'):
            return "doze valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('12.86'):
            return "doze valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('12.87'):
            return "doze valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('12.88'):
            return "doze valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('12.89'):
            return "doze valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('12.90'):
            return "doze valores e noventa centésimas"
        elif self.classificacao == Decimal('12.91'):
            return "doze valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('12.92'):
            return "doze valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('12.93'):
            return "doze valores e noventa e três centésimas"
        elif self.classificacao == Decimal('12.94'):
            return "doze valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('12.95'):
            return "doze valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('12.96'):
            return "doze valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('12.97'):
            return "doze valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('12.98'):
            return "doze valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('12.99'):
            return "doze valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('13.00'):
            return "treze valores"
        elif self.classificacao == Decimal('13.01'):
            return "treze valores e uma centésima"
        elif self.classificacao == Decimal('13.02'):
            return "treze valores e duas centésimas"
        elif self.classificacao == Decimal('13.03'):
            return "treze valores e três centésimas"
        elif self.classificacao == Decimal('13.04'):
            return "treze valores e quatro centésimas"
        elif self.classificacao == Decimal('13.05'):
            return "treze valores e cinco centésimas"
        elif self.classificacao == Decimal('13.06'):
            return "treze valores e seis centésimas"
        elif self.classificacao == Decimal('13.07'):
            return "treze valores e sete centésimas"
        elif self.classificacao == Decimal('13.08'):
            return "treze valores e oito centésimas"
        elif self.classificacao == Decimal('13.09'):
            return "treze valores e nove centésimas"
        elif self.classificacao == Decimal('13.10'):
            return "treze valores e dez centésimas"
        elif self.classificacao == Decimal('13.11'):
            return "treze valores e onze centésimas"
        elif self.classificacao == Decimal('13.12'):
            return "treze valores e doze centésimas"
        elif self.classificacao == Decimal('13.13'):
            return "treze valores e treze centésimas"
        elif self.classificacao == Decimal('13.14'):
            return "treze valores e catorze centésimas"
        elif self.classificacao == Decimal('13.15'):
            return "treze valores e quinze centésimas"
        elif self.classificacao == Decimal('13.16'):
            return "treze valores e dezasseis centésimas"
        elif self.classificacao == Decimal('13.17'):
            return "treze valores e dezassete centésimas"
        elif self.classificacao == Decimal('13.18'):
            return "treze valores e dezoito centésimas"
        elif self.classificacao == Decimal('13.19'):
            return "treze valores e dezanove centésimas"
        elif self.classificacao == Decimal('13.20'):
            return "treze valores e vinte centésimas"
        elif self.classificacao == Decimal('13.21'):
            return "treze valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('13.22'):
            return "treze valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('13.23'):
            return "treze valores e vinte e três centésimas"
        elif self.classificacao == Decimal('13.24'):
            return "treze valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('13.25'):
            return "treze valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('13.26'):
            return "treze valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('13.27'):
            return "treze valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('13.28'):
            return "treze valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('13.29'):
            return "treze valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('13.30'):
            return "treze valores e trinta centésimas"
        elif self.classificacao == Decimal('13.31'):
            return "treze valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('13.32'):
            return "treze valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('13.33'):
            return "treze valores e trinta e três centésimas"
        elif self.classificacao == Decimal('13.34'):
            return "treze valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('13.35'):
            return "treze valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('13.36'):
            return "treze valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('13.37'):
            return "treze valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('13.38'):
            return "treze valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('13.39'):
            return "treze valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('13.40'):
            return "treze valores e quarenta centésimas"
        elif self.classificacao == Decimal('13.41'):
            return "treze valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('13.42'):
            return "treze valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('13.43'):
            return "treze valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('13.44'):
            return "treze valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('13.45'):
            return "treze valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('13.46'):
            return "treze valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('13.47'):
            return "treze valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('13.48'):
            return "treze valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('13.49'):
            return "treze valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('13.50'):
            return "treze valores e cinquenta centésimas"
        elif self.classificacao == Decimal('13.51'):
            return "treze valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('13.52'):
            return "treze valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('13.53'):
            return "treze valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('13.54'):
            return "treze valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('13.55'):
            return "treze valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('13.56'):
            return "treze valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('13.57'):
            return "treze valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('13.58'):
            return "treze valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('13.59'):
            return "treze valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('13.60'):
            return "treze valores e sessenta centésimas"
        elif self.classificacao == Decimal('13.61'):
            return "treze valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('13.62'):
            return "treze valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('13.63'):
            return "treze valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('13.64'):
            return "treze valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('13.65'):
            return "treze valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('13.66'):
            return "treze valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('13.67'):
            return "treze valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('13.68'):
            return "treze valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('13.69'):
            return "treze valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('13.70'):
            return "treze valores e setenta centésimas"
        elif self.classificacao == Decimal('13.71'):
            return "treze valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('13.72'):
            return "treze valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('13.73'):
            return "treze valores e setenta e três centésimas"
        elif self.classificacao == Decimal('13.74'):
            return "treze valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('13.75'):
            return "treze valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('13.76'):
            return "treze valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('13.77'):
            return "treze valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('13.78'):
            return "treze valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('13.79'):
            return "treze valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('13.80'):
            return "treze valores e oitenta centésimas"
        elif self.classificacao == Decimal('13.81'):
            return "treze valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('13.82'):
            return "treze valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('13.83'):
            return "treze valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('13.84'):
            return "treze valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('13.85'):
            return "treze valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('13.86'):
            return "treze valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('13.87'):
            return "treze valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('13.88'):
            return "treze valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('13.89'):
            return "treze valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('13.90'):
            return "treze valores e noventa centésimas"
        elif self.classificacao == Decimal('13.91'):
            return "treze valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('13.92'):
            return "treze valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('13.93'):
            return "treze valores e noventa e três centésimas"
        elif self.classificacao == Decimal('13.94'):
            return "treze valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('13.95'):
            return "treze valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('13.96'):
            return "treze valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('13.97'):
            return "treze valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('13.98'):
            return "treze valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('13.99'):
            return "treze valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('14.00'):
            return "catorze valores"
        elif self.classificacao == Decimal('14.01'):
            return "catorze valores e uma centésima"
        elif self.classificacao == Decimal('14.02'):
            return "catorze valores e duas centésimas"
        elif self.classificacao == Decimal('14.03'):
            return "catorze valores e três centésimas"
        elif self.classificacao == Decimal('14.04'):
            return "catorze valores e quatro centésimas"
        elif self.classificacao == Decimal('14.05'):
            return "catorze valores e cinco centésimas"
        elif self.classificacao == Decimal('14.06'):
            return "catorze valores e seis centésimas"
        elif self.classificacao == Decimal('14.07'):
            return "catorze valores e sete centésimas"
        elif self.classificacao == Decimal('14.08'):
            return "catorze valores e oito centésimas"
        elif self.classificacao == Decimal('14.09'):
            return "catorze valores e nove centésimas"
        elif self.classificacao == Decimal('14.10'):
            return "catorze valores e dez centésimas"
        elif self.classificacao == Decimal('14.11'):
            return "catorze valores e onze centésimas"
        elif self.classificacao == Decimal('14.12'):
            return "catorze valores e doze centésimas"
        elif self.classificacao == Decimal('14.13'):
            return "catorze valores e treze centésimas"
        elif self.classificacao == Decimal('14.14'):
            return "catorze valores e catorze centésimas"
        elif self.classificacao == Decimal('14.15'):
            return "catorze valores e catorze centésimas"
        elif self.classificacao == Decimal('14.16'):
            return "catorze valores e dezasseis centésimas"
        elif self.classificacao == Decimal('14.17'):
            return "catorze valores e dezassete centésimas"
        elif self.classificacao == Decimal('14.18'):
            return "catorze valores e dezoito centésimas"
        elif self.classificacao == Decimal('14.19'):
            return "catorze valores e dezanove centésimas"
        elif self.classificacao == Decimal('14.20'):
            return "catorze valores e vinte centésimas"
        elif self.classificacao == Decimal('14.21'):
            return "catorze valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('14.22'):
            return "catorze valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('14.23'):
            return "catorze valores e vinte e três centésimas"
        elif self.classificacao == Decimal('14.24'):
            return "catorze valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('14.25'):
            return "catorze valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('14.26'):
            return "catorze valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('14.27'):
            return "catorze valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('14.28'):
            return "catorze valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('14.29'):
            return "catorze valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('14.30'):
            return "catorze valores e trinta centésimas"
        elif self.classificacao == Decimal('14.31'):
            return "catorze valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('14.32'):
            return "catorze valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('14.33'):
            return "catorze valores e trinta e três centésimas"
        elif self.classificacao == Decimal('14.34'):
            return "catorze valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('14.35'):
            return "catorze valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('14.36'):
            return "catorze valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('14.37'):
            return "catorze valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('14.38'):
            return "catorze valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('14.39'):
            return "catorze valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('14.40'):
            return "catorze valores e quarenta centésimas"
        elif self.classificacao == Decimal('14.41'):
            return "catorze valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('14.42'):
            return "catorze valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('14.43'):
            return "catorze valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('14.44'):
            return "catorze valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('14.45'):
            return "catorze valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('14.46'):
            return "catorze valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('14.47'):
            return "catorze valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('14.48'):
            return "catorze valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('14.49'):
            return "catorze valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('14.50'):
            return "catorze valores e cinquenta centésimas"
        elif self.classificacao == Decimal('14.51'):
            return "catorze valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('14.52'):
            return "catorze valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('14.53'):
            return "catorze valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('14.54'):
            return "catorze valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('14.55'):
            return "catorze valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('14.56'):
            return "catorze valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('14.57'):
            return "catorze valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('14.58'):
            return "catorze valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('14.59'):
            return "catorze valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('14.60'):
            return "catorze valores e sessenta centésimas"
        elif self.classificacao == Decimal('14.61'):
            return "catorze valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('14.62'):
            return "catorze valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('14.63'):
            return "catorze valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('14.64'):
            return "catorze valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('14.65'):
            return "catorze valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('14.66'):
            return "catorze valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('14.67'):
            return "catorze valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('14.68'):
            return "catorze valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('14.69'):
            return "catorze valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('14.70'):
            return "catorze valores e setenta centésimas"
        elif self.classificacao == Decimal('14.71'):
            return "catorze valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('14.72'):
            return "catorze valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('14.73'):
            return "catorze valores e setenta e três centésimas"
        elif self.classificacao == Decimal('14.74'):
            return "catorze valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('14.75'):
            return "catorze valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('14.76'):
            return "catorze valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('14.77'):
            return "catorze valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('14.78'):
            return "catorze valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('14.79'):
            return "catorze valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('14.80'):
            return "catorze valores e oitenta centésimas"
        elif self.classificacao == Decimal('14.81'):
            return "catorze valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('14.82'):
            return "catorze valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('14.83'):
            return "catorze valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('14.84'):
            return "catorze valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('14.85'):
            return "catorze valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('14.86'):
            return "catorze valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('14.87'):
            return "catorze valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('14.88'):
            return "catorze valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('14.89'):
            return "catorze valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('14.90'):
            return "catorze valores e noventa centésimas"
        elif self.classificacao == Decimal('14.91'):
            return "catorze valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('14.92'):
            return "catorze valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('14.93'):
            return "catorze valores e noventa e três centésimas"
        elif self.classificacao == Decimal('14.94'):
            return "catorze valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('14.95'):
            return "catorze valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('14.96'):
            return "catorze valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('14.97'):
            return "catorze valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('14.98'):
            return "catorze valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('14.99'):
            return "catorze valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('15.00'):
            return "quinze valores"
        elif self.classificacao == Decimal('15.01'):
            return "quinze valores e uma centésima"
        elif self.classificacao == Decimal('15.02'):
            return "quinze valores e duas centésimas"
        elif self.classificacao == Decimal('15.03'):
            return "quinze valores e três centésimas"
        elif self.classificacao == Decimal('15.04'):
            return "quinze valores e quatro centésimas"
        elif self.classificacao == Decimal('15.05'):
            return "quinze valores e cinco centésimas"
        elif self.classificacao == Decimal('15.06'):
            return "quinze valores e seis centésimas"
        elif self.classificacao == Decimal('15.07'):
            return "quinze valores e sete centésimas"
        elif self.classificacao == Decimal('15.08'):
            return "quinze valores e oito centésimas"
        elif self.classificacao == Decimal('15.09'):
            return "quinze valores e nove centésimas"
        elif self.classificacao == Decimal('15.10'):
            return "quinze valores e dez centésimas"
        elif self.classificacao == Decimal('15.11'):
            return "quinze valores e onze centésimas"
        elif self.classificacao == Decimal('15.12'):
            return "quinze valores e doze centésimas"
        elif self.classificacao == Decimal('15.13'):
            return "quinze valores e treze centésimas"
        elif self.classificacao == Decimal('15.14'):
            return "quinze valores e catorze centésimas"
        elif self.classificacao == Decimal('15.15'):
            return "quinze valores e quinze centésimas"
        elif self.classificacao == Decimal('15.16'):
            return "quinze valores e dezasseis centésimas"
        elif self.classificacao == Decimal('15.17'):
            return "quinze valores e dezassete centésimas"
        elif self.classificacao == Decimal('15.18'):
            return "quinze valores e dezoito centésimas"
        elif self.classificacao == Decimal('15.19'):
            return "quinze valores e dezanove centésimas"
        elif self.classificacao == Decimal('15.20'):
            return "quinze valores e vinte centésimas"
        elif self.classificacao == Decimal('15.21'):
            return "quinze valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('15.22'):
            return "quinze valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('15.23'):
            return "quinze valores e vinte e três centésimas"
        elif self.classificacao == Decimal('15.24'):
            return "quinze valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('15.25'):
            return "quinze valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('15.26'):
            return "quinze valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('15.27'):
            return "quinze valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('15.28'):
            return "quinze valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('15.29'):
            return "quinze valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('15.30'):
            return "quinze valores e trinta centésimas"
        elif self.classificacao == Decimal('15.31'):
            return "quinze valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('15.32'):
            return "quinze valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('15.33'):
            return "quinze valores e trinta e três centésimas"
        elif self.classificacao == Decimal('15.34'):
            return "quinze valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('15.35'):
            return "quinze valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('15.36'):
            return "quinze valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('15.37'):
            return "quinze valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('15.38'):
            return "quinze valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('15.39'):
            return "quinze valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('15.40'):
            return "quinze valores e quarenta centésimas"
        elif self.classificacao == Decimal('15.41'):
            return "quinze valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('15.42'):
            return "quinze valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('15.43'):
            return "quinze valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('15.44'):
            return "quinze valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('15.45'):
            return "quinze valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('15.46'):
            return "quinze valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('15.47'):
            return "quinze valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('15.48'):
            return "quinze valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('15.49'):
            return "quinze valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('15.50'):
            return "quinze valores e cinquenta centésimas"
        elif self.classificacao == Decimal('15.51'):
            return "quinze valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('15.52'):
            return "quinze valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('15.53'):
            return "quinze valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('15.54'):
            return "quinze valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('15.55'):
            return "quinze valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('15.56'):
            return "quinze valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('15.57'):
            return "quinze valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('15.58'):
            return "quinze valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('15.59'):
            return "quinze valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('15.60'):
            return "quinze valores e sessenta centésimas"
        elif self.classificacao == Decimal('15.61'):
            return "quinze valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('15.62'):
            return "quinze valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('15.63'):
            return "quinze valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('15.64'):
            return "quinze valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('15.65'):
            return "quinze valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('15.66'):
            return "quinze valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('15.67'):
            return "quinze valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('15.68'):
            return "quinze valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('15.69'):
            return "quinze valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('15.70'):
            return "quinze valores e setenta centésimas"
        elif self.classificacao == Decimal('15.71'):
            return "quinze valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('15.72'):
            return "quinze valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('15.73'):
            return "quinze valores e setenta e três centésimas"
        elif self.classificacao == Decimal('15.74'):
            return "quinze valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('15.75'):
            return "quinze valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('15.76'):
            return "quinze valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('15.77'):
            return "quinze valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('15.78'):
            return "quinze valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('15.79'):
            return "quinze valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('15.80'):
            return "quinze valores e oitenta centésimas"
        elif self.classificacao == Decimal('15.81'):
            return "quinze valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('15.82'):
            return "quinze valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('15.83'):
            return "quinze valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('15.84'):
            return "quinze valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('15.85'):
            return "quinze valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('15.86'):
            return "quinze valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('15.87'):
            return "quinze valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('15.88'):
            return "quinze valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('15.89'):
            return "quinze valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('15.90'):
            return "quinze valores e noventa centésimas"
        elif self.classificacao == Decimal('15.91'):
            return "quinze valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('15.92'):
            return "quinze valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('15.93'):
            return "quinze valores e noventa e três centésimas"
        elif self.classificacao == Decimal('15.94'):
            return "quinze valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('15.95'):
            return "quinze valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('15.96'):
            return "quinze valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('15.97'):
            return "quinze valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('15.98'):
            return "quinze valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('15.99'):
            return "quinze valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('16.00'):
            return "dezasseis valores"
        elif self.classificacao == Decimal('16.01'):
            return "dezasseis valores e uma centésima"
        elif self.classificacao == Decimal('16.02'):
            return "dezasseis valores e duas centésimas"
        elif self.classificacao == Decimal('16.03'):
            return "dezasseis valores e três centésimas"
        elif self.classificacao == Decimal('16.04'):
            return "dezasseis valores e quatro centésimas"
        elif self.classificacao == Decimal('16.05'):
            return "dezasseis valores e cinco centésimas"
        elif self.classificacao == Decimal('16.06'):
            return "dezasseis valores e seis centésimas"
        elif self.classificacao == Decimal('16.07'):
            return "dezasseis valores e sete centésimas"
        elif self.classificacao == Decimal('16.08'):
            return "dezasseis valores e oito centésimas"
        elif self.classificacao == Decimal('16.09'):
            return "dezasseis valores e nove centésimas"
        elif self.classificacao == Decimal('16.10'):
            return "dezasseis valores e dez centésimas"
        elif self.classificacao == Decimal('16.11'):
            return "dezasseis valores e onze centésimas"
        elif self.classificacao == Decimal('16.12'):
            return "dezasseis valores e doze centésimas"
        elif self.classificacao == Decimal('16.13'):
            return "dezasseis valores e treze centésimas"
        elif self.classificacao == Decimal('16.14'):
            return "dezasseis valores e catorze centésimas"
        elif self.classificacao == Decimal('16.15'):
            return "dezasseis valores e quinze centésimas"
        elif self.classificacao == Decimal('16.16'):
            return "dezasseis valores e dezasseis centésimas"
        elif self.classificacao == Decimal('16.17'):
            return "dezasseis valores e dezassete centésimas"
        elif self.classificacao == Decimal('16.18'):
            return "dezasseis valores e dezoito centésimas"
        elif self.classificacao == Decimal('16.19'):
            return "dezasseis valores e dezanove centésimas"
        elif self.classificacao == Decimal('16.20'):
            return "dezasseis valores e vinte centésimas"
        elif self.classificacao == Decimal('16.21'):
            return "dezasseis valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('16.22'):
            return "dezasseis valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('16.23'):
            return "dezasseis valores e vinte e três centésimas"
        elif self.classificacao == Decimal('16.24'):
            return "dezasseis valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('16.25'):
            return "dezasseis valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('16.26'):
            return "dezasseis valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('16.27'):
            return "dezasseis valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('16.28'):
            return "dezasseis valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('16.29'):
            return "dezasseis valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('16.30'):
            return "dezasseis valores e trinta centésimas"
        elif self.classificacao == Decimal('16.31'):
            return "dezasseis valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('16.32'):
            return "dezasseis valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('16.33'):
            return "dezasseis valores e trinta e três centésimas"
        elif self.classificacao == Decimal('16.34'):
            return "dezasseis valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('16.35'):
            return "dezasseis valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('16.36'):
            return "dezasseis valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('16.37'):
            return "dezasseis valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('16.38'):
            return "dezasseis valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('16.39'):
            return "dezasseis valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('16.40'):
            return "dezasseis valores e quarenta centésimas"
        elif self.classificacao == Decimal('16.41'):
            return "dezasseis valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('16.42'):
            return "dezasseis valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('16.43'):
            return "dezasseis valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('16.44'):
            return "dezasseis valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('16.45'):
            return "dezasseis valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('16.46'):
            return "dezasseis valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('16.47'):
            return "dezasseis valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('16.48'):
            return "dezasseis valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('16.49'):
            return "dezasseis valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('16.50'):
            return "dezasseis valores e cinquenta centésimas"
        elif self.classificacao == Decimal('16.51'):
            return "dezasseis valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('16.52'):
            return "dezasseis valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('16.53'):
            return "dezasseis valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('16.54'):
            return "dezasseis valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('16.55'):
            return "dezasseis valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('16.56'):
            return "dezasseis valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('16.57'):
            return "dezasseis valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('16.58'):
            return "dezasseis valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('16.59'):
            return "dezasseis valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('16.60'):
            return "dezasseis valores e sessenta centésimas"
        elif self.classificacao == Decimal('16.61'):
            return "dezasseis valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('16.62'):
            return "dezasseis valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('16.63'):
            return "dezasseis valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('16.64'):
            return "dezasseis valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('16.65'):
            return "dezasseis valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('16.66'):
            return "dezasseis valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('16.67'):
            return "dezasseis valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('16.68'):
            return "dezasseis valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('16.69'):
            return "dezasseis valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('16.70'):
            return "dezasseis valores e setenta centésimas"
        elif self.classificacao == Decimal('16.71'):
            return "dezasseis valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('16.72'):
            return "dezasseis valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('16.73'):
            return "dezasseis valores e setenta e três centésimas"
        elif self.classificacao == Decimal('16.74'):
            return "dezasseis valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('16.75'):
            return "dezasseis valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('16.76'):
            return "dezasseis valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('16.77'):
            return "dezasseis valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('16.78'):
            return "dezasseis valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('16.79'):
            return "dezasseis valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('16.80'):
            return "dezasseis valores e oitenta centésimas"
        elif self.classificacao == Decimal('16.81'):
            return "dezasseis valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('16.82'):
            return "dezasseis valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('16.83'):
            return "dezasseis valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('16.84'):
            return "dezasseis valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('16.85'):
            return "dezasseis valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('16.86'):
            return "dezasseis valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('16.87'):
            return "dezasseis valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('16.88'):
            return "dezasseis valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('16.89'):
            return "dezasseis valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('16.90'):
            return "dezasseis valores e noventa centésimas"
        elif self.classificacao == Decimal('16.91'):
            return "dezasseis valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('16.92'):
            return "dezasseis valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('16.93'):
            return "dezasseis valores e noventa e três centésimas"
        elif self.classificacao == Decimal('16.94'):
            return "dezasseis valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('16.95'):
            return "dezasseis valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('16.96'):
            return "dezasseis valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('16.97'):
            return "dezasseis valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('16.98'):
            return "dezasseis valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('16.99'):
            return "dezasseis valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('17.00'):
            return "dezassete valores"
        elif self.classificacao == Decimal('17.01'):
            return "dezassete valores e uma centésima"
        elif self.classificacao == Decimal('17.02'):
            return "dezassete valores e duas centésimas"
        elif self.classificacao == Decimal('17.03'):
            return "dezassete valores e três centésimas"
        elif self.classificacao == Decimal('17.04'):
            return "dezassete valores e quatro centésimas"
        elif self.classificacao == Decimal('17.05'):
            return "dezassete valores e cinco centésimas"
        elif self.classificacao == Decimal('17.06'):
            return "dezassete valores e seis centésimas"
        elif self.classificacao == Decimal('17.07'):
            return "dezassete valores e sete centésimas"
        elif self.classificacao == Decimal('17.08'):
            return "dezassete valores e oito centésimas"
        elif self.classificacao == Decimal('17.09'):
            return "dezassete valores e nove centésimas"
        elif self.classificacao == Decimal('17.10'):
            return "dezassete valores e dez centésimas"
        elif self.classificacao == Decimal('17.11'):
            return "dezassete valores e onze centésimas"
        elif self.classificacao == Decimal('17.12'):
            return "dezassete valores e doze centésimas"
        elif self.classificacao == Decimal('17.13'):
            return "dezassete valores e treze centésimas"
        elif self.classificacao == Decimal('17.14'):
            return "dezassete valores e catorze centésimas"
        elif self.classificacao == Decimal('17.15'):
            return "dezassete valores e quinze centésimas"
        elif self.classificacao == Decimal('17.16'):
            return "dezassete valores e dezasseis centésimas"
        elif self.classificacao == Decimal('17.17'):
            return "dezassete valores e dezassete centésimas"
        elif self.classificacao == Decimal('17.18'):
            return "dezassete valores e dezoito centésimas"
        elif self.classificacao == Decimal('17.19'):
            return "dezassete valores e dezanove centésimas"
        elif self.classificacao == Decimal('17.20'):
            return "dezassete valores e vinte centésimas"
        elif self.classificacao == Decimal('17.21'):
            return "dezassete valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('17.22'):
            return "dezassete valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('17.23'):
            return "dezassete valores e vinte e três centésimas"
        elif self.classificacao == Decimal('17.24'):
            return "dezassete valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('17.25'):
            return "dezassete valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('17.26'):
            return "dezassete valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('17.27'):
            return "dezassete valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('17.28'):
            return "dezassete valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('17.29'):
            return "dezassete valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('17.30'):
            return "dezassete valores e trinta centésimas"
        elif self.classificacao == Decimal('17.31'):
            return "dezassete valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('17.32'):
            return "dezassete valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('17.33'):
            return "dezassete valores e trinta e três centésimas"
        elif self.classificacao == Decimal('17.34'):
            return "dezassete valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('17.35'):
            return "dezassete valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('17.36'):
            return "dezassete valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('17.37'):
            return "dezassete valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('17.38'):
            return "dezassete valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('17.39'):
            return "dezassete valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('17.40'):
            return "dezassete valores e quarenta centésimas"
        elif self.classificacao == Decimal('17.41'):
            return "dezassete valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('17.42'):
            return "dezassete valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('17.43'):
            return "dezassete valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('17.44'):
            return "dezassete valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('17.45'):
            return "dezassete valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('17.46'):
            return "dezassete valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('17.47'):
            return "dezassete valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('17.48'):
            return "dezassete valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('17.49'):
            return "dezassete valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('17.50'):
            return "dezassete valores e cinquenta centésimas"
        elif self.classificacao == Decimal('17.51'):
            return "dezassete valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('17.52'):
            return "dezassete valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('17.53'):
            return "dezassete valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('17.54'):
            return "dezassete valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('17.55'):
            return "dezassete valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('17.56'):
            return "dezassete valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('17.57'):
            return "dezassete valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('17.58'):
            return "dezassete valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('17.59'):
            return "dezassete valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('17.60'):
            return "dezassete valores e sessenta centésimas"
        elif self.classificacao == Decimal('17.61'):
            return "dezassete valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('17.62'):
            return "dezassete valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('17.63'):
            return "dezassete valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('17.64'):
            return "dezassete valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('17.65'):
            return "dezassete valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('17.66'):
            return "dezassete valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('17.67'):
            return "dezassete valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('17.68'):
            return "dezassete valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('17.69'):
            return "dezassete valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('17.70'):
            return "dezassete valores e setenta centésimas"
        elif self.classificacao == Decimal('17.71'):
            return "dezassete valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('17.72'):
            return "dezassete valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('17.73'):
            return "dezassete valores e setenta e três centésimas"
        elif self.classificacao == Decimal('17.74'):
            return "dezassete valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('17.75'):
            return "dezassete valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('17.76'):
            return "dezassete valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('17.77'):
            return "dezassete valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('17.78'):
            return "dezassete valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('17.79'):
            return "dezassete valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('17.80'):
            return "dezassete valores e oitenta centésimas"
        elif self.classificacao == Decimal('17.81'):
            return "dezassete valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('17.82'):
            return "dezassete valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('17.83'):
            return "dezassete valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('17.84'):
            return "dezassete valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('17.85'):
            return "dezassete valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('17.86'):
            return "dezassete valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('17.87'):
            return "dezassete valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('17.88'):
            return "dezassete valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('17.89'):
            return "dezassete valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('17.90'):
            return "dezassete valores e noventa centésimas"
        elif self.classificacao == Decimal('17.91'):
            return "dezassete valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('17.92'):
            return "dezassete valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('17.93'):
            return "dezassete valores e noventa e três centésimas"
        elif self.classificacao == Decimal('17.94'):
            return "dezassete valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('17.95'):
            return "dezassete valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('17.96'):
            return "dezassete valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('17.97'):
            return "dezassete valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('17.98'):
            return "dezassete valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('17.99'):
            return "dezassete valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('18.00'):
            return "dezoito valores"
        elif self.classificacao == Decimal('18.01'):
            return "dezoito valores e uma centésima"
        elif self.classificacao == Decimal('18.02'):
            return "dezoito valores e duas centésimas"
        elif self.classificacao == Decimal('18.03'):
            return "dezoito valores e três centésimas"
        elif self.classificacao == Decimal('18.04'):
            return "dezoito valores e quatro centésimas"
        elif self.classificacao == Decimal('18.05'):
            return "dezoito valores e cinco centésimas"
        elif self.classificacao == Decimal('18.06'):
            return "dezoito valores e seis centésimas"
        elif self.classificacao == Decimal('18.07'):
            return "dezoito valores e sete centésimas"
        elif self.classificacao == Decimal('18.08'):
            return "dezoito valores e oito centésimas"
        elif self.classificacao == Decimal('18.09'):
            return "dezoito valores e nove centésimas"
        elif self.classificacao == Decimal('18.10'):
            return "dezoito valores e dez centésimas"
        elif self.classificacao == Decimal('18.11'):
            return "dezoito valores e onze centésimas"
        elif self.classificacao == Decimal('18.12'):
            return "dezoito valores e doze centésimas"
        elif self.classificacao == Decimal('18.13'):
            return "dezoito valores e treze centésimas"
        elif self.classificacao == Decimal('18.14'):
            return "dezoito valores e catorze centésimas"
        elif self.classificacao == Decimal('18.15'):
            return "dezoito valores e quinze centésimas"
        elif self.classificacao == Decimal('18.16'):
            return "dezoito valores e dezasseis centésimas"
        elif self.classificacao == Decimal('18.17'):
            return "dezoito valores e dezassete centésimas"
        elif self.classificacao == Decimal('18.18'):
            return "dezoito valores e dezoito centésimas"
        elif self.classificacao == Decimal('18.19'):
            return "dezoito valores e dezanove centésimas"
        elif self.classificacao == Decimal('18.20'):
            return "dezoito valores e vinte centésimas"
        elif self.classificacao == Decimal('18.21'):
            return "dezoito valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('18.22'):
            return "dezoito valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('18.23'):
            return "dezoito valores e vinte e três centésimas"
        elif self.classificacao == Decimal('18.24'):
            return "dezoito valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('18.25'):
            return "dezoito valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('18.26'):
            return "dezoito valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('18.27'):
            return "dezoito valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('18.28'):
            return "dezoito valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('18.29'):
            return "dezoito valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('18.30'):
            return "dezoito valores e trinta centésimas"
        elif self.classificacao == Decimal('18.31'):
            return "dezoito valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('18.32'):
            return "dezoito valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('18.33'):
            return "dezoito valores e trinta e três centésimas"
        elif self.classificacao == Decimal('18.34'):
            return "dezoito valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('18.35'):
            return "dezoito valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('18.36'):
            return "dezoito valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('18.37'):
            return "dezoito valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('18.38'):
            return "dezoito valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('18.39'):
            return "dezoito valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('18.40'):
            return "dezoito valores e quarenta centésimas"
        elif self.classificacao == Decimal('18.41'):
            return "dezoito valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('18.42'):
            return "dezoito valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('18.43'):
            return "dezoito valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('18.44'):
            return "dezoito valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('18.45'):
            return "dezoito valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('18.46'):
            return "dezoito valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('18.47'):
            return "dezoito valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('18.48'):
            return "dezoito valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('18.49'):
            return "dezoito valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('18.50'):
            return "dezoito valores e cinquenta centésimas"
        elif self.classificacao == Decimal('18.51'):
            return "dezoito valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('18.52'):
            return "dezoito valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('18.53'):
            return "dezoito valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('18.54'):
            return "dezoito valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('18.55'):
            return "dezoito valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('18.56'):
            return "dezoito valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('18.57'):
            return "dezoito valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('18.58'):
            return "dezoito valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('18.59'):
            return "dezoito valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('18.60'):
            return "dezoito valores e sessenta centésimas"
        elif self.classificacao == Decimal('18.61'):
            return "dezoito valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('18.62'):
            return "dezoito valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('18.63'):
            return "dezoito valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('18.64'):
            return "dezoito valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('18.65'):
            return "dezoito valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('18.66'):
            return "dezoito valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('18.67'):
            return "dezoito valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('18.68'):
            return "dezoito valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('18.69'):
            return "dezoito valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('18.70'):
            return "dezoito valores e setenta centésimas"
        elif self.classificacao == Decimal('18.71'):
            return "dezoito valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('18.72'):
            return "dezoito valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('18.73'):
            return "dezoito valores e setenta e três centésimas"
        elif self.classificacao == Decimal('18.74'):
            return "dezoito valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('18.75'):
            return "dezoito valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('18.76'):
            return "dezoito valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('18.77'):
            return "dezoito valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('18.78'):
            return "dezoito valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('18.79'):
            return "dezoito valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('18.80'):
            return "dezoito valores e oitenta centésimas"
        elif self.classificacao == Decimal('18.81'):
            return "dezoito valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('18.82'):
            return "dezoito valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('18.83'):
            return "dezoito valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('18.84'):
            return "dezoito valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('18.85'):
            return "dezoito valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('18.86'):
            return "dezoito valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('18.87'):
            return "dezoito valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('18.88'):
            return "dezoito valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('18.89'):
            return "dezoito valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('18.90'):
            return "dezoito valores e noventa centésimas"
        elif self.classificacao == Decimal('18.91'):
            return "dezoito valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('18.92'):
            return "dezoito valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('18.93'):
            return "dezoito valores e noventa e três centésimas"
        elif self.classificacao == Decimal('18.94'):
            return "dezoito valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('18.95'):
            return "dezoito valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('18.96'):
            return "dezoito valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('18.97'):
            return "dezoito valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('18.98'):
            return "dezoito valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('18.99'):
            return "dezoito valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('19.00'):
            return "dezanove valores"
        elif self.classificacao == Decimal('19.01'):
            return "dezanove valores e uma centésima"
        elif self.classificacao == Decimal('19.02'):
            return "dezanove valores e duas centésimas"
        elif self.classificacao == Decimal('19.03'):
            return "dezanove valores e três centésimas"
        elif self.classificacao == Decimal('19.04'):
            return "dezanove valores e quatro centésimas"
        elif self.classificacao == Decimal('19.05'):
            return "dezanove valores e cinco centésimas"
        elif self.classificacao == Decimal('19.06'):
            return "dezanove valores e seis centésimas"
        elif self.classificacao == Decimal('19.07'):
            return "dezanove valores e sete centésimas"
        elif self.classificacao == Decimal('19.08'):
            return "dezanove valores e oito centésimas"
        elif self.classificacao == Decimal('19.09'):
            return "dezanove valores e nove centésimas"
        elif self.classificacao == Decimal('19.10'):
            return "dezanove valores e dez centésimas"
        elif self.classificacao == Decimal('19.11'):
            return "dezanove valores e onze centésimas"
        elif self.classificacao == Decimal('19.12'):
            return "dezanove valores e doze centésimas"
        elif self.classificacao == Decimal('19.13'):
            return "dezanove valores e treze centésimas"
        elif self.classificacao == Decimal('19.14'):
            return "dezanove valores e catorze centésimas"
        elif self.classificacao == Decimal('19.15'):
            return "dezanove valores e quinze centésimas"
        elif self.classificacao == Decimal('19.16'):
            return "dezanove valores e dezasseis centésimas"
        elif self.classificacao == Decimal('19.17'):
            return "dezanove valores e dezassete centésimas"
        elif self.classificacao == Decimal('19.18'):
            return "dezanove valores e dezoito centésimas"
        elif self.classificacao == Decimal('19.19'):
            return "dezanove valores e dezanove centésimas"
        elif self.classificacao == Decimal('19.20'):
            return "dezanove valores e vinte centésimas"
        elif self.classificacao == Decimal('19.21'):
            return "dezanove valores e vinte e uma centésimas"
        elif self.classificacao == Decimal('19.22'):
            return "dezanove valores e vinte e duas centésimas"
        elif self.classificacao == Decimal('19.23'):
            return "dezanove valores e vinte e três centésimas"
        elif self.classificacao == Decimal('19.24'):
            return "dezanove valores e vinte e quatro centésimas"
        elif self.classificacao == Decimal('19.25'):
            return "dezanove valores e vinte e cinco centésimas"
        elif self.classificacao == Decimal('19.26'):
            return "dezanove valores e vinte e seis centésimas"
        elif self.classificacao == Decimal('19.27'):
            return "dezanove valores e vinte e sete centésimas"
        elif self.classificacao == Decimal('19.28'):
            return "dezanove valores e vinte e oito centésimas"
        elif self.classificacao == Decimal('19.29'):
            return "dezanove valores e vinte e nove centésimas"
        elif self.classificacao == Decimal('19.30'):
            return "dezanove valores e trinta centésimas"
        elif self.classificacao == Decimal('19.31'):
            return "dezanove valores e trinta e uma centésimas"
        elif self.classificacao == Decimal('19.32'):
            return "dezanove valores e trinta e duas centésimas"
        elif self.classificacao == Decimal('19.33'):
            return "dezanove valores e trinta e três centésimas"
        elif self.classificacao == Decimal('19.34'):
            return "dezanove valores e trinta e quatro centésimas"
        elif self.classificacao == Decimal('19.35'):
            return "dezanove valores e trinta e cinco centésimas"
        elif self.classificacao == Decimal('19.36'):
            return "dezanove valores e trinta e seis centésimas"
        elif self.classificacao == Decimal('19.37'):
            return "dezanove valores e trinta e sete centésimas"
        elif self.classificacao == Decimal('19.38'):
            return "dezanove valores e trinta e oito centésimas"
        elif self.classificacao == Decimal('19.39'):
            return "dezanove valores e trinta e nove centésimas"
        elif self.classificacao == Decimal('19.40'):
            return "dezanove valores e quarenta centésimas"
        elif self.classificacao == Decimal('19.41'):
            return "dezanove valores e quarenta e uma centésimas"
        elif self.classificacao == Decimal('19.42'):
            return "dezanove valores e quarenta e duas centésimas"
        elif self.classificacao == Decimal('19.43'):
            return "dezanove valores e quarenta e três centésimas"
        elif self.classificacao == Decimal('19.44'):
            return "dezanove valores e quarenta e quatro centésimas"
        elif self.classificacao == Decimal('19.45'):
            return "dezanove valores e quarenta e cinco centésimas"
        elif self.classificacao == Decimal('19.46'):
            return "dezanove valores e quarenta e seis centésimas"
        elif self.classificacao == Decimal('19.47'):
            return "dezanove valores e quarenta e sete centésimas"
        elif self.classificacao == Decimal('19.48'):
            return "dezanove valores e quarenta e oito centésimas"
        elif self.classificacao == Decimal('19.49'):
            return "dezanove valores e quarenta e nove centésimas"
        elif self.classificacao == Decimal('19.50'):
            return "dezanove valores e cinquenta centésimas"
        elif self.classificacao == Decimal('19.51'):
            return "dezanove valores e cinquenta e uma centésimas"
        elif self.classificacao == Decimal('19.52'):
            return "dezanove valores e cinquenta e duas centésimas"
        elif self.classificacao == Decimal('19.53'):
            return "dezanove valores e cinquenta e três centésimas"
        elif self.classificacao == Decimal('19.54'):
            return "dezanove valores e cinquenta e quatro centésimas"
        elif self.classificacao == Decimal('19.55'):
            return "dezanove valores e cinquenta e cinco centésimas"
        elif self.classificacao == Decimal('19.56'):
            return "dezanove valores e cinquenta e seis centésimas"
        elif self.classificacao == Decimal('19.57'):
            return "dezanove valores e cinquenta e sete centésimas"
        elif self.classificacao == Decimal('19.58'):
            return "dezanove valores e cinquenta e oito centésimas"
        elif self.classificacao == Decimal('19.59'):
            return "dezanove valores e cinquenta e nove centésimas"
        elif self.classificacao == Decimal('19.60'):
            return "dezanove valores e sessenta centésimas"
        elif self.classificacao == Decimal('19.61'):
            return "dezanove valores e sessenta e uma centésimas"
        elif self.classificacao == Decimal('19.62'):
            return "dezanove valores e sessenta e duas centésimas"
        elif self.classificacao == Decimal('19.63'):
            return "dezanove valores e sessenta e três centésimas"
        elif self.classificacao == Decimal('19.64'):
            return "dezanove valores e sessenta e quatro centésimas"
        elif self.classificacao == Decimal('19.65'):
            return "dezanove valores e sessenta e cinco centésimas"
        elif self.classificacao == Decimal('19.66'):
            return "dezanove valores e sessenta e seis centésimas"
        elif self.classificacao == Decimal('19.67'):
            return "dezanove valores e sessenta e sete centésimas"
        elif self.classificacao == Decimal('19.68'):
            return "dezanove valores e sessenta e oito centésimas"
        elif self.classificacao == Decimal('19.69'):
            return "dezanove valores e sessenta e nove centésimas"
        elif self.classificacao == Decimal('19.70'):
            return "dezanove valores e setenta centésimas"
        elif self.classificacao == Decimal('19.71'):
            return "dezanove valores e setenta e uma centésimas"
        elif self.classificacao == Decimal('19.72'):
            return "dezanove valores e setenta e duas centésimas"
        elif self.classificacao == Decimal('19.73'):
            return "dezanove valores e setenta e três centésimas"
        elif self.classificacao == Decimal('19.74'):
            return "dezanove valores e setenta e quatro centésimas"
        elif self.classificacao == Decimal('19.75'):
            return "dezanove valores e setenta e cinco centésimas"
        elif self.classificacao == Decimal('19.76'):
            return "dezanove valores e setenta e seis centésimas"
        elif self.classificacao == Decimal('19.77'):
            return "dezanove valores e setenta e sete centésimas"
        elif self.classificacao == Decimal('19.78'):
            return "dezanove valores e setenta e oito centésimas"
        elif self.classificacao == Decimal('19.79'):
            return "dezanove valores e setenta e nove centésimas"
        elif self.classificacao == Decimal('19.80'):
            return "dezanove valores e oitenta centésimas"
        elif self.classificacao == Decimal('19.81'):
            return "dezanove valores e oitenta e uma centésimas"
        elif self.classificacao == Decimal('19.82'):
            return "dezanove valores e oitenta e duas centésimas"
        elif self.classificacao == Decimal('19.83'):
            return "dezanove valores e oitenta e três centésimas"
        elif self.classificacao == Decimal('19.84'):
            return "dezanove valores e oitenta e quatro centésimas"
        elif self.classificacao == Decimal('19.85'):
            return "dezanove valores e oitenta e cinco centésimas"
        elif self.classificacao == Decimal('19.86'):
            return "dezanove valores e oitenta e seis centésimas"
        elif self.classificacao == Decimal('19.87'):
            return "dezanove valores e oitenta e sete centésimas"
        elif self.classificacao == Decimal('19.88'):
            return "dezanove valores e oitenta e oito centésimas"
        elif self.classificacao == Decimal('19.89'):
            return "dezanove valores e oitenta e nove centésimas"
        elif self.classificacao == Decimal('19.90'):
            return "dezanove valores e noventa centésimas"
        elif self.classificacao == Decimal('19.91'):
            return "dezanove valores e noventa e uma centésimas"
        elif self.classificacao == Decimal('19.92'):
            return "dezanove valores e noventa e duas centésimas"
        elif self.classificacao == Decimal('19.93'):
            return "dezanove valores e noventa e três centésimas"
        elif self.classificacao == Decimal('19.94'):
            return "dezanove valores e noventa e quatro centésimas"
        elif self.classificacao == Decimal('19.95'):
            return "dezanove valores e noventa e cinco centésimas"
        elif self.classificacao == Decimal('19.96'):
            return "dezanove valores e noventa e seis centésimas"
        elif self.classificacao == Decimal('19.97'):
            return "dezanove valores e noventa e sete centésimas"
        elif self.classificacao == Decimal('19.98'):
            return "dezanove valores e noventa e oito centésimas"
        elif self.classificacao == Decimal('19.99'):
            return "dezanove valores e noventa e nove centésimas"
        elif self.classificacao == Decimal('20.00'):
            return "vinte valores"
        else:
            return ""

    @property
    def cassificaco_extenso_percentagem(self):
        if self.classificacao == Decimal('50.00'):
            return "cinquenta por cento"
        elif self.classificacao == Decimal('51.00'):
            return "cinquenta e uma centésimas"
        elif self.classificacao == Decimal('52.00'):
            return "cinquenta e dois por cento"
        elif self.classificacao == Decimal('53.00'):
            return "cinquenta e três por cento"
        elif self.classificacao == Decimal('54.00'):
            return "cinquenta e quatro por cento"
        elif self.classificacao == Decimal('55.00'):
            return "cinquenta e cinco por cento"
        elif self.classificacao == Decimal('56.00'):
            return "cinquenta e seis por cento"
        elif self.classificacao == Decimal('57.00'):
            return "cinquenta e sete por cento"
        elif self.classificacao == Decimal('58.00'):
            return "cinquenta e oito por cento"
        elif self.classificacao == Decimal('59.00'):
            return "cinquenta e nove por cento"
        elif self.classificacao == Decimal('60.00'):
            return "sessenta por cento"
        elif self.classificacao == Decimal('61.00'):
            return "sessenta e uma centésimas"
        elif self.classificacao == Decimal('62.00'):
            return "sessenta e dois por cento"
        elif self.classificacao == Decimal('63.00'):
            return "sessenta e três por cento"
        elif self.classificacao == Decimal('64.00'):
            return "sessenta e quatro por cento"
        elif self.classificacao == Decimal('65.00'):
            return "sessenta e cinco por cento"
        elif self.classificacao == Decimal('66.00'):
            return "sessenta e seis por cento"
        elif self.classificacao == Decimal('67.00'):
            return "sessenta e sete por cento"
        elif self.classificacao == Decimal('68.00'):
            return "sessenta e oito por cento"
        elif self.classificacao == Decimal('69.00'):
            return "sessenta e nove por cento"
        elif self.classificacao == Decimal('70.00'):
            return "setenta por cento"
        elif self.classificacao == Decimal('71.00'):
            return "setenta e uma centésimas"
        elif self.classificacao == Decimal('72.00'):
            return "setenta e dois por cento"
        elif self.classificacao == Decimal('73.00'):
            return "setenta e três por cento"
        elif self.classificacao == Decimal('74.00'):
            return "setenta e quatro por cento"
        elif self.classificacao == Decimal('75.00'):
            return "setenta e cinco por cento"
        elif self.classificacao == Decimal('76.00'):
            return "setenta e seis por cento"
        elif self.classificacao == Decimal('77.00'):
            return "setenta e sete por cento"
        elif self.classificacao == Decimal('78.00'):
            return "setenta e oito por cento"
        elif self.classificacao == Decimal('79.00'):
            return "setenta e nove por cento"
        elif self.classificacao == Decimal('80.00'):
            return "oitenta por cento"
        elif self.classificacao == Decimal('81.00'):
            return "oitenta e uma centésimas"
        elif self.classificacao == Decimal('82.00'):
            return "oitenta e dois por cento"
        elif self.classificacao == Decimal('83.00'):
            return "oitenta e três por cento"
        elif self.classificacao == Decimal('84.00'):
            return "oitenta e quatro por cento"
        elif self.classificacao == Decimal('85.00'):
            return "oitenta e cinco por cento"
        elif self.classificacao == Decimal('86.00'):
            return "oitenta e seis por cento"
        elif self.classificacao == Decimal('87.00'):
            return "oitenta e sete por cento"
        elif self.classificacao == Decimal('88.00'):
            return "oitenta e oito por cento"
        elif self.classificacao == Decimal('89.00'):
            return "oitenta e nove por cento"
        elif self.classificacao == Decimal('90.00'):
            return "noventa por cento"
        elif self.classificacao == Decimal('91.00'):
            return "noventa e uma centésimas"
        elif self.classificacao == Decimal('92.00'):
            return "noventa e dois por cento"
        elif self.classificacao == Decimal('93.00'):
            return "noventa e três por cento"
        elif self.classificacao == Decimal('94.00'):
            return "noventa e quatro por cento"
        elif self.classificacao == Decimal('95.00'):
            return "noventa e cinco por cento"
        elif self.classificacao == Decimal('96.00'):
            return "noventa e seis por cento"
        elif self.classificacao == Decimal('97.00'):
            return "noventa e sete por cento"
        elif self.classificacao == Decimal('98.00'):
            return "noventa e oito por cento"
        elif self.classificacao == Decimal('99.00'):
            return "noventa e nove por cento"
        elif self.classificacao == Decimal('100.00'):
            return "cem por cento"
        else:
            return ""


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
    PAMEEX_FAUNOS_LOCAL = (
        ('Vila Real', 'Vila Real'),
        ('Viana do Castelo', 'Viana do Castelo'),
    )

    class Meta:
        ordering = ['data_hora_inicio']
        verbose_name = 'Pessoa Vinculada - Situação Diária'
        verbose_name_plural = 'Pessoa Vinculada - Situações Diárias'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_situacao_diaria_individual', on_delete=models.CASCADE)
    situacao_diaria = models.ForeignKey(SituacoesDiarias, null=True, blank=False, verbose_name='Situação', on_delete=models.CASCADE)
    data_hora_inicio = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de início')
    data_hora_fim = models.DateTimeField(null=True, blank=False, verbose_name='Data/Hora de fim')
    numero_dias = models.IntegerField(null=True, blank=True, verbose_name='Nº de Dias')
    artigo = models.ForeignKey(ArtigosPassaportes, null=True, blank=True, verbose_name='Artigo', on_delete=models.CASCADE)
    artigo_faltas_civis = models.ForeignKey(ArtigosFaltasCivis, null=True, blank=True, verbose_name='Tipo de Situação / Falta', on_delete=models.CASCADE)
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
        elif data_hora_inicio == data_hora_fim:
            raise ValidationError("Data/Hora de início não pode ser igual á Data/Hora de fim!")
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
    def pr_jan_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 1, 10, 30).date())

    @property
    def au_jan_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 2, 10, 30).date())

    @property
    def au_jan_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 3, 10, 30).date())

    @property
    def au_jan_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 4, 10, 30).date())

    @property
    def au_jan_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 5, 10, 30).date())

    @property
    def au_jan_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 6, 10, 30).date())

    @property
    def au_jan_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 7, 10, 30).date())

    @property
    def au_jan_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 8, 10, 30).date())

    @property
    def au_jan_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 9, 10, 30).date())

    @property
    def au_jan_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 10, 10, 30).date())

    @property
    def au_jan_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 11, 10, 30).date())

    @property
    def au_jan_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 12, 10, 30).date())

    @property
    def au_jan_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 13, 10, 30).date())

    @property
    def au_jan_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 14, 10, 30).date())

    @property
    def au_jan_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 15, 10, 30).date())

    @property
    def au_jan_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 16, 10, 30).date())

    @property
    def au_jan_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 17, 10, 30).date())

    @property
    def au_jan_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 18, 10, 30).date())

    @property
    def au_jan_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 19, 10, 30).date())

    @property
    def au_jan_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 20, 10, 30).date())

    @property
    def au_jan_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 21, 10, 30).date())

    @property
    def au_jan_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 22, 10, 30).date())

    @property
    def au_jan_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 23, 10, 30).date())

    @property
    def au_jan_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 24, 10, 30).date())

    @property
    def au_jan_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 25, 10, 30).date())

    @property
    def au_jan_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 26, 10, 30).date())

    @property
    def au_jan_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 27, 10, 30).date())

    @property
    def au_jan_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 28, 10, 30).date())

    @property
    def au_jan_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 29, 10, 30).date())

    @property
    def au_jan_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 30, 10, 30).date())

    @property
    def au_jan_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jan_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 1, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 1, 31, 10, 30).date())

    @property
    def au_jan_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 1, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 1, 10, 30).date())

    @property
    def au_fev_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 2, 10, 30).date())

    @property
    def au_fev_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 3, 10, 30).date())

    @property
    def au_fev_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 4, 10, 30).date())

    @property
    def au_fev_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 5, 10, 30).date())

    @property
    def au_fev_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 6, 10, 30).date())

    @property
    def au_fev_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 7, 10, 30).date())

    @property
    def au_fev_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 8, 10, 30).date())

    @property
    def au_fev_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 9, 10, 30).date())

    @property
    def au_fev_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 10, 10, 30).date())

    @property
    def au_fev_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 11, 10, 30).date())

    @property
    def au_fev_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 12, 10, 30).date())

    @property
    def au_fev_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 13, 10, 30).date())

    @property
    def au_fev_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 14, 10, 30).date())

    @property
    def au_fev_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 15, 10, 30).date())

    @property
    def au_fev_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 16, 10, 30).date())

    @property
    def au_fev_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 17, 10, 30).date())

    @property
    def au_fev_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 18, 10, 30).date())

    @property
    def au_fev_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 19, 10, 30).date())

    @property
    def au_fev_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 20, 10, 30).date())

    @property
    def au_fev_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 21, 10, 30).date())

    @property
    def au_fev_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 22, 10, 30).date())

    @property
    def au_fev_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 23, 10, 30).date())

    @property
    def au_fev_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 24, 10, 30).date())

    @property
    def au_fev_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 25, 10, 30).date())

    @property
    def au_fev_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 26, 10, 30).date())

    @property
    def au_fev_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 27, 10, 30).date())

    @property
    def au_fev_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())

    @property
    def au_fev_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())

    @property
    def au_fev_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 28, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())

    @property
    def au_fev_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fev_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())

    @property
    def au_fev_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 1, 10, 30).date())

    @property
    def au_fevbi_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 2, 10, 30).date())

    @property
    def au_fevbi_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 3, 10, 30).date())

    @property
    def au_fevbi_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 4, 10, 30).date())

    @property
    def au_fevbi_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 5, 10, 30).date())

    @property
    def au_fevbi_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 6, 10, 30).date())

    @property
    def au_fevbi_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 7, 10, 30).date())

    @property
    def au_fevbi_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 8, 10, 30).date())

    @property
    def au_fevbi_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 9, 10, 30).date())

    @property
    def au_fevbi_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 10, 10, 30).date())

    @property
    def au_fevbi_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 11, 10, 30).date())

    @property
    def au_fevbi_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 12, 10, 30).date())

    @property
    def au_fevbi_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 13, 10, 30).date())

    @property
    def au_fevbi_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 14, 10, 30).date())

    @property
    def au_fevbi_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 15, 10, 30).date())

    @property
    def au_fevbi_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 16, 10, 30).date())

    @property
    def au_fevbi_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 17, 10, 30).date())

    @property
    def au_fevbi_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 18, 10, 30).date())

    @property
    def au_fevbi_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 19, 10, 30).date())

    @property
    def au_fevbi_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 20, 10, 30).date())

    @property
    def au_fevbi_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 21, 10, 30).date())

    @property
    def au_fevbi_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 22, 10, 30).date())

    @property
    def au_fevbi_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 23, 10, 30).date())

    @property
    def au_fevbi_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 24, 10, 30).date())

    @property
    def au_fevbi_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 25, 10, 30).date())

    @property
    def au_fevbi_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 26, 10, 30).date())

    @property
    def au_fevbi_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 27, 10, 30).date())

    @property
    def au_fevbi_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 28, 10, 30).date())

    @property
    def au_fevbi_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())

    @property
    def au_fevbi_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 29, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())

    @property
    def au_fevbi_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_fevbi_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 2, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 2, 29, 10, 30).date())

    @property
    def au_fevbi_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 2, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 1, 10, 30).date())

    @property
    def au_mar_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 2, 10, 30).date())

    @property
    def au_mar_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 3, 10, 30).date())

    @property
    def au_mar_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 4, 10, 30).date())

    @property
    def au_mar_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 5, 10, 30).date())

    @property
    def au_mar_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 6, 10, 30).date())

    @property
    def au_mar_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 7, 10, 30).date())

    @property
    def au_mar_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 8, 10, 30).date())

    @property
    def au_mar_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 9, 10, 30).date())

    @property
    def au_mar_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 10, 10, 30).date())

    @property
    def au_mar_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 11, 10, 30).date())

    @property
    def au_mar_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 12, 10, 30).date())

    @property
    def au_mar_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 13, 10, 30).date())

    @property
    def au_mar_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 14, 10, 30).date())

    @property
    def au_mar_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 15, 10, 30).date())

    @property
    def au_mar_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 16, 10, 30).date())

    @property
    def au_mar_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 17, 10, 30).date())

    @property
    def au_mar_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 18, 10, 30).date())

    @property
    def au_mar_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 19, 10, 30).date())

    @property
    def au_mar_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 20, 10, 30).date())

    @property
    def au_mar_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 21, 10, 30).date())

    @property
    def au_mar_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 22, 10, 30).date())

    @property
    def au_mar_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 23, 10, 30).date())

    @property
    def au_mar_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 24, 10, 30).date())

    @property
    def au_mar_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 25, 10, 30).date())

    @property
    def au_mar_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 26, 10, 30).date())

    @property
    def au_mar_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 27, 10, 30).date())

    @property
    def au_mar_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 28, 10, 30).date())

    @property
    def au_mar_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 29, 10, 30).date())

    @property
    def au_mar_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 30, 10, 30).date())

    @property
    def au_mar_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mar_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 3, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 3, 31, 10, 30).date())

    @property
    def au_mar_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 3, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 1, 10, 30).date())

    @property
    def au_abr_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 2, 10, 30).date())

    @property
    def au_abr_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 3, 10, 30).date())

    @property
    def au_abr_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 4, 10, 30).date())

    @property
    def au_abr_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 5, 10, 30).date())

    @property
    def au_abr_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 6, 10, 30).date())

    @property
    def au_abr_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 7, 10, 30).date())

    @property
    def au_abr_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 8, 10, 30).date())

    @property
    def au_abr_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 9, 10, 30).date())

    @property
    def au_abr_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 10, 10, 30).date())

    @property
    def au_abr_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 11, 10, 30).date())

    @property
    def au_abr_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 12, 10, 30).date())

    @property
    def au_abr_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 13, 10, 30).date())

    @property
    def au_abr_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 14, 10, 30).date())

    @property
    def au_abr_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 15, 10, 30).date())

    @property
    def au_abr_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 16, 10, 30).date())

    @property
    def au_abr_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 17, 10, 30).date())

    @property
    def au_abr_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 18, 10, 30).date())

    @property
    def au_abr_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 19, 10, 30).date())

    @property
    def au_abr_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 20, 10, 30).date())

    @property
    def au_abr_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 21, 10, 30).date())

    @property
    def au_abr_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 22, 10, 30).date())

    @property
    def au_abr_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 23, 10, 30).date())

    @property
    def au_abr_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 24, 10, 30).date())

    @property
    def au_abr_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 25, 10, 30).date())

    @property
    def au_abr_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 26, 10, 30).date())

    @property
    def au_abr_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 27, 10, 30).date())

    @property
    def au_abr_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 28, 10, 30).date())

    @property
    def au_abr_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 29, 10, 30).date())

    @property
    def au_abr_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 30, 10, 30).date())

    @property
    def au_abr_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_abr_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 4, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 4, 30, 10, 30).date())

    @property
    def au_abr_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 4, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 1, 10, 30).date())

    @property
    def au_mai_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 2, 10, 30).date())

    @property
    def au_mai_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 3, 10, 30).date())

    @property
    def au_mai_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 4, 10, 30).date())

    @property
    def au_mai_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 5, 10, 30).date())

    @property
    def au_mai_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 6, 10, 30).date())

    @property
    def au_mai_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 7, 10, 30).date())

    @property
    def au_mai_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 8, 10, 30).date())

    @property
    def au_mai_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 9, 10, 30).date())

    @property
    def au_mai_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 10, 10, 30).date())

    @property
    def au_mai_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 11, 10, 30).date())

    @property
    def au_mai_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 12, 10, 30).date())

    @property
    def au_mai_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 13, 10, 30).date())

    @property
    def au_mai_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 14, 10, 30).date())

    @property
    def au_mai_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 15, 10, 30).date())

    @property
    def au_mai_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 16, 10, 30).date())

    @property
    def au_mai_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 17, 10, 30).date())

    @property
    def au_mai_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 18, 10, 30).date())

    @property
    def au_mai_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 19, 10, 30).date())

    @property
    def au_mai_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 20, 10, 30).date())

    @property
    def au_mai_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 21, 10, 30).date())

    @property
    def au_mai_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 22, 10, 30).date())

    @property
    def au_mai_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 23, 10, 30).date())

    @property
    def au_mai_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 24, 10, 30).date())

    @property
    def au_mai_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 25, 10, 30).date())

    @property
    def au_mai_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 26, 10, 30).date())

    @property
    def au_mai_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 27, 10, 30).date())

    @property
    def au_mai_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 28, 10, 30).date())

    @property
    def au_mai_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 29, 10, 30).date())

    @property
    def au_mai_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 30, 10, 30).date())

    @property
    def au_mai_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_mai_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 5, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 5, 31, 10, 30).date())

    @property
    def au_mai_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 5, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 1, 10, 30).date())

    @property
    def au_jun_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 2, 10, 30).date())

    @property
    def au_jun_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 3, 10, 30).date())

    @property
    def au_jun_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 4, 10, 30).date())

    @property
    def au_jun_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 5, 10, 30).date())

    @property
    def au_jun_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 6, 10, 30).date())

    @property
    def au_jun_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 7, 10, 30).date())

    @property
    def au_jun_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 8, 10, 30).date())

    @property
    def au_jun_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 9, 10, 30).date())

    @property
    def au_jun_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 10, 10, 30).date())

    @property
    def au_jun_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 11, 10, 30).date())

    @property
    def au_jun_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 12, 10, 30).date())

    @property
    def au_jun_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 13, 10, 30).date())

    @property
    def au_jun_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 14, 10, 30).date())

    @property
    def au_jun_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 15, 10, 30).date())

    @property
    def au_jun_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 16, 10, 30).date())

    @property
    def au_jun_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 17, 10, 30).date())

    @property
    def au_jun_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 18, 10, 30).date())

    @property
    def au_jun_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 19, 10, 30).date())

    @property
    def au_jun_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 20, 10, 30).date())

    @property
    def au_jun_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 21, 10, 30).date())

    @property
    def au_jun_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 22, 10, 30).date())

    @property
    def au_jun_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 23, 10, 30).date())

    @property
    def au_jun_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 24, 10, 30).date())

    @property
    def au_jun_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 25, 10, 30).date())

    @property
    def au_jun_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 26, 10, 30).date())

    @property
    def au_jun_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 27, 10, 30).date())

    @property
    def au_jun_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 28, 10, 30).date())

    @property
    def au_jun_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 29, 10, 30).date())

    @property
    def au_jun_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 30, 10, 30).date())

    @property
    def au_jun_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jun_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 6, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 6, 30, 10, 30).date())

    @property
    def au_jun_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 6, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 1, 10, 30).date())

    @property
    def au_jul_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 2, 10, 30).date())

    @property
    def au_jul_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 3, 10, 30).date())

    @property
    def au_jul_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 4, 10, 30).date())

    @property
    def au_jul_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 5, 10, 30).date())

    @property
    def au_jul_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 6, 10, 30).date())

    @property
    def au_jul_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 7, 10, 30).date())

    @property
    def au_jul_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 8, 10, 30).date())

    @property
    def au_jul_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 9, 10, 30).date())

    @property
    def au_jul_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 10, 10, 30).date())

    @property
    def au_jul_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 11, 10, 30).date())

    @property
    def au_jul_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 12, 10, 30).date())

    @property
    def au_jul_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 13, 10, 30).date())

    @property
    def au_jul_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 14, 10, 30).date())

    @property
    def au_jul_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 15, 10, 30).date())

    @property
    def au_jul_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 16, 10, 30).date())

    @property
    def au_jul_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 17, 10, 30).date())

    @property
    def au_jul_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 18, 10, 30).date())

    @property
    def au_jul_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 19, 10, 30).date())

    @property
    def au_jul_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 20, 10, 30).date())

    @property
    def au_jul_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 21, 10, 30).date())

    @property
    def au_jul_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 22, 10, 30).date())

    @property
    def au_jul_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 23, 10, 30).date())

    @property
    def au_jul_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 24, 10, 30).date())

    @property
    def au_jul_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 25, 10, 30).date())

    @property
    def au_jul_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 26, 10, 30).date())

    @property
    def au_jul_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 27, 10, 30).date())

    @property
    def au_jul_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 28, 10, 30).date())

    @property
    def au_jul_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 29, 10, 30).date())

    @property
    def au_jul_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 30, 10, 30).date())

    @property
    def au_jul_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_jul_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 7, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 7, 31, 10, 30).date())

    @property
    def au_jul_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 7, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 1, 10, 30).date())

    @property
    def au_ago_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 2, 10, 30).date())

    @property
    def au_ago_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 3, 10, 30).date())

    @property
    def au_ago_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 4, 10, 30).date())

    @property
    def au_ago_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 5, 10, 30).date())

    @property
    def au_ago_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 6, 10, 30).date())

    @property
    def au_ago_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 7, 10, 30).date())

    @property
    def au_ago_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 8, 10, 30).date())

    @property
    def au_ago_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 9, 10, 30).date())

    @property
    def au_ago_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 10, 10, 30).date())

    @property
    def au_ago_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 11, 10, 30).date())

    @property
    def au_ago_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 12, 10, 30).date())

    @property
    def au_ago_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 13, 10, 30).date())

    @property
    def au_ago_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 14, 10, 30).date())

    @property
    def au_ago_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 15, 10, 30).date())

    @property
    def au_ago_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 16, 10, 30).date())

    @property
    def au_ago_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 17, 10, 30).date())

    @property
    def au_ago_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 18, 10, 30).date())

    @property
    def au_ago_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 19, 10, 30).date())

    @property
    def au_ago_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 20, 10, 30).date())

    @property
    def au_ago_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 21, 10, 30).date())

    @property
    def au_ago_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 22, 10, 30).date())

    @property
    def au_ago_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 23, 10, 30).date())

    @property
    def au_ago_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 24, 10, 30).date())

    @property
    def au_ago_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 25, 10, 30).date())

    @property
    def au_ago_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 26, 10, 30).date())

    @property
    def au_ago_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 27, 10, 30).date())

    @property
    def au_ago_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 28, 10, 30).date())

    @property
    def au_ago_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 29, 10, 30).date())

    @property
    def au_ago_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 30, 10, 30).date())

    @property
    def au_ago_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_ago_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 8, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 8, 31, 10, 30).date())

    @property
    def au_ago_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 8, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 1, 10, 30).date())

    @property
    def au_set_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 2, 10, 30).date())

    @property
    def au_set_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 3, 10, 30).date())

    @property
    def au_set_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 4, 10, 30).date())

    @property
    def au_set_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 5, 10, 30).date())

    @property
    def au_set_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 6, 10, 30).date())

    @property
    def au_set_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 7, 10, 30).date())

    @property
    def au_set_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 8, 10, 30).date())

    @property
    def au_set_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 9, 10, 30).date())

    @property
    def au_set_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 10, 10, 30).date())

    @property
    def au_set_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 11, 10, 30).date())

    @property
    def au_set_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 12, 10, 30).date())

    @property
    def au_set_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 13, 10, 30).date())

    @property
    def au_set_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 14, 10, 30).date())

    @property
    def au_set_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 15, 10, 30).date())

    @property
    def au_set_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 16, 10, 30).date())

    @property
    def au_set_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 17, 10, 30).date())

    @property
    def au_set_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 18, 10, 30).date())

    @property
    def au_set_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 19, 10, 30).date())

    @property
    def au_set_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 20, 10, 30).date())

    @property
    def au_set_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 21, 10, 30).date())

    @property
    def au_set_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 22, 10, 30).date())

    @property
    def au_set_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 23, 10, 30).date())

    @property
    def au_set_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 24, 10, 30).date())

    @property
    def au_set_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 25, 10, 30).date())

    @property
    def au_set_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 26, 10, 30).date())

    @property
    def au_set_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 27, 10, 30).date())

    @property
    def au_set_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 28, 10, 30).date())

    @property
    def au_set_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 29, 10, 30).date())

    @property
    def au_set_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 30, 10, 30).date())

    @property
    def au_set_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_set_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 9, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 9, 30, 10, 30).date())

    @property
    def au_set_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 9, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 1, 10, 30).date())

    @property
    def au_out_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 2, 10, 30).date())

    @property
    def au_out_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 3, 10, 30).date())

    @property
    def au_out_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 4, 10, 30).date())

    @property
    def au_out_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 5, 10, 30).date())

    @property
    def au_out_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 6, 10, 30).date())

    @property
    def au_out_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 7, 10, 30).date())

    @property
    def au_out_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 8, 10, 30).date())

    @property
    def au_out_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 9, 10, 30).date())

    @property
    def au_out_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 10, 10, 30).date())

    @property
    def au_out_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 11, 10, 30).date())

    @property
    def au_out_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 12, 10, 30).date())

    @property
    def au_out_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 13, 10, 30).date())

    @property
    def au_out_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 14, 10, 30).date())

    @property
    def au_out_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 15, 10, 30).date())

    @property
    def au_out_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 16, 10, 30).date())

    @property
    def au_out_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 17, 10, 30).date())

    @property
    def au_out_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 18, 10, 30).date())

    @property
    def au_out_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 19, 10, 30).date())

    @property
    def au_out_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 20, 10, 30).date())

    @property
    def au_out_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 21, 10, 30).date())

    @property
    def au_out_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 22, 10, 30).date())

    @property
    def au_out_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 23, 10, 30).date())

    @property
    def au_out_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 24, 10, 30).date())

    @property
    def au_out_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 25, 10, 30).date())

    @property
    def au_out_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 26, 10, 30).date())

    @property
    def au_out_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 27, 10, 30).date())

    @property
    def au_out_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 28, 10, 30).date())

    @property
    def au_out_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 29, 10, 30).date())

    @property
    def au_out_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 30, 10, 30).date())

    @property
    def au_out_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_out_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 10, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 10, 31, 10, 30).date())

    @property
    def au_out_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 10, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 1, 10, 30).date())

    @property
    def au_nov_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 2, 10, 30).date())

    @property
    def au_nov_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 3, 10, 30).date())

    @property
    def au_nov_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 4, 10, 30).date())

    @property
    def au_nov_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 5, 10, 30).date())

    @property
    def au_nov_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 6, 10, 30).date())

    @property
    def au_nov_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 7, 10, 30).date())

    @property
    def au_nov_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 8, 10, 30).date())

    @property
    def au_nov_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 9, 10, 30).date())

    @property
    def au_nov_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 10, 10, 30).date())

    @property
    def au_nov_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 11, 10, 30).date())

    @property
    def au_nov_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 12, 10, 30).date())

    @property
    def au_nov_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 13, 10, 30).date())

    @property
    def au_nov_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 14, 10, 30).date())

    @property
    def au_nov_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 15, 10, 30).date())

    @property
    def au_nov_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 16, 10, 30).date())

    @property
    def au_nov_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 17, 10, 30).date())

    @property
    def au_nov_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 18, 10, 30).date())

    @property
    def au_nov_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 19, 10, 30).date())

    @property
    def au_nov_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 20, 10, 30).date())

    @property
    def au_nov_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 21, 10, 30).date())

    @property
    def au_nov_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 22, 10, 30).date())

    @property
    def au_nov_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 23, 10, 30).date())

    @property
    def au_nov_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 24, 10, 30).date())

    @property
    def au_nov_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 25, 10, 30).date())

    @property
    def au_nov_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 26, 10, 30).date())

    @property
    def au_nov_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 27, 10, 30).date())

    @property
    def au_nov_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 28, 10, 30).date())

    @property
    def au_nov_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 29, 10, 30).date())

    @property
    def au_nov_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_nov_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 11, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 11, 30, 10, 30).date())

    @property
    def au_nov_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 11, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_1(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 1, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 1, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 1, 10, 30).date())

    @property
    def au_dec_d_1(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 1, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_2(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 2, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 2, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 2, 10, 30).date())

    @property
    def au_dec_d_2(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 2, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_3(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 3, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 3, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 3, 10, 30).date())

    @property
    def au_dec_d_3(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 3, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_4(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 4, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 4, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 4, 10, 30).date())

    @property
    def au_dec_d_4(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 4, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_5(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 5, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 5, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 5, 10, 30).date())

    @property
    def au_dec_d_5(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 5, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_6(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 6, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 6, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 6, 10, 30).date())

    @property
    def au_dec_d_6(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 6, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_7(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 7, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 7, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 7, 10, 30).date())

    @property
    def au_dec_d_7(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 7, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_8(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 8, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 8, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 8, 10, 30).date())

    @property
    def au_dec_d_8(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 8, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_9(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 9, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 9, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 9, 10, 30).date())

    @property
    def au_dec_d_9(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 9, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_10(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 10, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 10, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 10, 10, 30).date())

    @property
    def au_dec_d_10(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 10, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_11(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 11, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 11, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 11, 10, 30).date())

    @property
    def au_dec_d_11(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 11, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_12(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 12, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 12, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 12, 10, 30).date())

    @property
    def au_dec_d_12(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 12, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_13(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 13, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 13, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 13, 10, 30).date())

    @property
    def au_dec_d_13(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 13, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_14(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 14, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 14, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 14, 10, 30).date())

    @property
    def au_dec_d_14(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 14, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_15(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 15, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 15, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 15, 10, 30).date())

    @property
    def au_dec_d_15(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 15, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_16(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 16, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 16, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 16, 10, 30).date())

    @property
    def au_dec_d_16(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 16, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_17(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 17, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 17, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 17, 10, 30).date())

    @property
    def au_dec_d_17(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 17, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_18(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 18, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 18, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 18, 10, 30).date())

    @property
    def au_dec_d_18(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 18, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_19(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 19, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 19, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 19, 10, 30).date())

    @property
    def au_dec_d_19(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 19, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_20(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 20, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 20, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 20, 10, 30).date())

    @property
    def au_dec_d_20(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 20, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_21(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 21, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 21, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 21, 10, 30).date())

    @property
    def au_dec_d_21(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 21, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_22(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 22, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 22, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 22, 10, 30).date())

    @property
    def au_dec_d_22(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 22, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_23(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 23, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 23, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 23, 10, 30).date())

    @property
    def au_dec_d_23(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 23, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_24(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 24, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 24, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 24, 10, 30).date())

    @property
    def au_dec_d_24(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 24, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_25(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 25, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 25, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 25, 10, 30).date())

    @property
    def au_dec_d_25(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 25, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_26(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 26, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 26, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 26, 10, 30).date())

    @property
    def au_dec_d_26(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 26, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_27(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 27, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 27, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 27, 10, 30).date())

    @property
    def au_dec_d_27(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 27, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_28(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 28, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 28, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 28, 10, 30).date())

    @property
    def au_dec_d_28(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 28, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_29(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 29, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 29, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 29, 10, 30).date())

    @property
    def au_dec_d_29(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 29, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_30(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 30, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 30, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 30, 10, 30).date())

    @property
    def au_dec_d_30(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 30, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def pr_dec_d_31(self):
        if self.artigo.codigo_artigo == "FAAC" or self.artigo.codigo_artigo == "FACC" or self.artigo.codigo_artigo == "FTSC" or self.continuacao_licenca == True:
            return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 31, 10, 30).date())
        else:
            return ((self.data_hora_inicio.date() + timedelta(days=1)) <= datetime(timezone.now().year, 12, 31, 10, 30).date()) and (self.data_hora_fim.date() > datetime(timezone.now().year, 12, 31, 10, 30).date())

    @property
    def au_dec_d_31(self):
        return (self.data_hora_inicio.date() <= datetime(timezone.now().year, 12, 31, 10, 30).date() < self.data_hora_fim.date()) and self.situacao_diaria.presente == False

    @property
    def previsao_data_m4(self):
        data_m4 = timezone.now() - timedelta(days=4)
        return (self.data_hora_inicio <= data_m4) and (self.data_hora_fim > data_m4)

    @property
    def ausente_data_m4(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=4)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_m4(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=4)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_m3(self):
        data_m3 = timezone.now() - timedelta(days=3)
        return (self.data_hora_inicio <= data_m3) and (self.data_hora_fim > data_m3)

    @property
    def ausente_data_m3(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=3)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_m3(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=3)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_m2(self):
        data_m2 = timezone.now() - timedelta(days=2)
        return (self.data_hora_inicio <= data_m2) and (self.data_hora_fim > data_m2)

    @property
    def ausente_data_m2(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=2)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_m2(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=2)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_m1(self):
        data_m1 = timezone.now() - timedelta(days=1)
        return (self.data_hora_inicio <= data_m1) and (self.data_hora_fim > data_m1)

    @property
    def ausente_data_m1(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=1)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_m1(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() - timedelta(days=1)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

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
    def previsao_data_2(self):
        data_2 = timezone.now() + timedelta(days=1)
        return (self.data_hora_inicio <= data_2) and (self.data_hora_fim > data_2)

    @property
    def ausente_data_2(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=1)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_2(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=1)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_3(self):
        data_3 = timezone.now() + timedelta(days=2)
        return (self.data_hora_inicio <= data_3) and (self.data_hora_fim > data_3)

    @property
    def ausente_data_3(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=2)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_3(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=2)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_4(self):
        data_4 = timezone.now() + timedelta(days=3)
        return (self.data_hora_inicio <= data_4) and (self.data_hora_fim > data_4)

    @property
    def ausente_data_4(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=3)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_4(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=3)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_5(self):
        data_5 = timezone.now() + timedelta(days=4)
        return (self.data_hora_inicio <= data_5) and (self.data_hora_fim > data_5)

    @property
    def ausente_data_5(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=4)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_5(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=4)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_6(self):
        data_6 = timezone.now() + timedelta(days=5)
        return (self.data_hora_inicio <= data_6) and (self.data_hora_fim > data_6)

    @property
    def ausente_data_6(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=5)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_6(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=5)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_7(self):
        data_7 = timezone.now() + timedelta(days=6)
        return (self.data_hora_inicio <= data_7) and (self.data_hora_fim > data_7)

    @property
    def ausente_data_7(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=6)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_7(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=6)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_8(self):
        data_8 = timezone.now() + timedelta(days=7)
        return (self.data_hora_inicio <= data_8) and (self.data_hora_fim > data_8)

    @property
    def ausente_data_8(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=7)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_8(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=7)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_9(self):
        data_9 = timezone.now() + timedelta(days=8)
        return (self.data_hora_inicio <= data_9) and (self.data_hora_fim > data_9)

    @property
    def ausente_data_9(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=8)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_9(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=8)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_10(self):
        data_10 = timezone.now() + timedelta(days=9)
        return (self.data_hora_inicio <= data_10) and (self.data_hora_fim > data_10)

    @property
    def ausente_data_10(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=9)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_10(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=9)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_11(self):
        data_11 = timezone.now() + timedelta(days=10)
        return (self.data_hora_inicio <= data_11) and (self.data_hora_fim > data_11)

    @property
    def ausente_data_11(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=10)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_11(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=10)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_12(self):
        data_12 = timezone.now() + timedelta(days=11)
        return (self.data_hora_inicio <= data_12) and (self.data_hora_fim > data_12)

    @property
    def ausente_data_12(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=11)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_12(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=11)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_13(self):
        data_13 = timezone.now() + timedelta(days=12)
        return (self.data_hora_inicio <= data_13) and (self.data_hora_fim > data_13)

    @property
    def ausente_data_13(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=12)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_13(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=12)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_14(self):
        data_14 = timezone.now() + timedelta(days=13)
        return (self.data_hora_inicio <= data_14) and (self.data_hora_fim > data_14)

    @property
    def ausente_data_14(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=13)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_14(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=13)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_15(self):
        data_15 = timezone.now() + timedelta(days=14)
        return (self.data_hora_inicio <= data_15) and (self.data_hora_fim > data_15)

    @property
    def ausente_data_15(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=14)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_15(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=14)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_16(self):
        data_16 = timezone.now() + timedelta(days=15)
        return (self.data_hora_inicio <= data_16) and (self.data_hora_fim > data_16)

    @property
    def ausente_data_16(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=15)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_16(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=15)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_17(self):
        data_17 = timezone.now() + timedelta(days=16)
        return (self.data_hora_inicio <= data_17) and (self.data_hora_fim > data_17)

    @property
    def ausente_data_17(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=16)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_17(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=16)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_18(self):
        data_18 = timezone.now() + timedelta(days=17)
        return (self.data_hora_inicio <= data_18) and (self.data_hora_fim > data_18)

    @property
    def ausente_data_18(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=17)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_18(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=17)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_19(self):
        data_19 = timezone.now() + timedelta(days=18)
        return (self.data_hora_inicio <= data_19) and (self.data_hora_fim > data_19)

    @property
    def ausente_data_19(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=18)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_19(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=18)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_20(self):
        data_20 = timezone.now() + timedelta(days=19)
        return (self.data_hora_inicio <= data_20) and (self.data_hora_fim > data_20)

    @property
    def ausente_data_20(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=19)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_20(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=19)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_21(self):
        data_21 = timezone.now() + timedelta(days=20)
        return (self.data_hora_inicio <= data_21) and (self.data_hora_fim > data_21)

    @property
    def ausente_data_21(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=20)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_21(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=20)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_22(self):
        data_22 = timezone.now() + timedelta(days=21)
        return (self.data_hora_inicio <= data_22) and (self.data_hora_fim > data_22)

    @property
    def ausente_data_22(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=21)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_22(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=21)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_23(self):
        data_23 = timezone.now() + timedelta(days=22)
        return (self.data_hora_inicio <= data_23) and (self.data_hora_fim > data_23)

    @property
    def ausente_data_23(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=22)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_23(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=22)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_24(self):
        data_24 = timezone.now() + timedelta(days=23)
        return (self.data_hora_inicio <= data_24) and (self.data_hora_fim > data_24)

    @property
    def ausente_data_24(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=23)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_24(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=23)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_25(self):
        data_25 = timezone.now() + timedelta(days=24)
        return (self.data_hora_inicio <= data_25) and (self.data_hora_fim > data_25)

    @property
    def ausente_data_25(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=24)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_25(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=24)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_26(self):
        data_26 = timezone.now() + timedelta(days=25)
        return (self.data_hora_inicio <= data_26) and (self.data_hora_fim > data_26)

    @property
    def ausente_data_26(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=25)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_26(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=25)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_27(self):
        data_27 = timezone.now() + timedelta(days=26)
        return (self.data_hora_inicio <= data_27) and (self.data_hora_fim > data_27)

    @property
    def ausente_data_27(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=26)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_27(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=26)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_28(self):
        data_28 = timezone.now() + timedelta(days=27)
        return (self.data_hora_inicio <= data_28) and (self.data_hora_fim > data_28)

    @property
    def ausente_data_28(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=27)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_28(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=27)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_29(self):
        data_29 = timezone.now() + timedelta(days=28)
        return (self.data_hora_inicio <= data_29) and (self.data_hora_fim > data_29)

    @property
    def ausente_data_29(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=28)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_29(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=28)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def previsao_data_30(self):
        data_30 = timezone.now() + timedelta(days=29)
        return (self.data_hora_inicio <= data_30) and (self.data_hora_fim > data_30)

    @property
    def ausente_data_30(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=29)
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel_data_30(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now() + timedelta(days=29)
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def inicio_janeiro(self):
        return self.data_hora_inicio.month == 1

    @property
    def fim_janeiro(self):
        return self.data_hora_fim.month == 1

    @property
    def ausente(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now()
        nao_presente = self.situacao_diaria.presente == False
        return (inicio <= agora < fim) and nao_presente

    @property
    def presente_indisponivel(self):
        inicio = self.data_hora_inicio
        fim = self.data_hora_fim
        agora = timezone.now()
        presente = self.situacao_diaria.presente == True
        return (inicio <= agora < fim) and presente

    @property
    def total_dias_licenca(self):
        if self.numero_dias is not None:
            return self.numero_dias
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
    def teste(self):
        lic_ferias_militares = self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" and self.continuacao_licenca == False
        dt = self.data_hora_inicio.date()
        seg__normal = dt.isoweekday() == 1
        ter__normal = dt.isoweekday() == 2
        qua__normal = dt.isoweekday() == 3
        qui__normal = dt.isoweekday() == 4
        sex__normal = dt.isoweekday() == 5

        # Dias Normais (Começa a contar no dia seguinte)
        if seg__normal and lic_ferias_militares:
            return self.data_hora_inicio + timedelta(days=1)
        elif ter__normal and lic_ferias_militares:
            return self.data_hora_inicio + timedelta(days=1)
        elif qua__normal and lic_ferias_militares:
            return self.data_hora_inicio + timedelta(days=1)
        elif qui__normal and lic_ferias_militares:
            return self.data_hora_inicio + timedelta(days=1)
        # Sexta-Feira (Só começa a contar os dias apartir de Segunda-feira)
        elif sex__normal and lic_ferias_militares:
            return self.data_hora_inicio + timedelta(days=3)

    @property
    def data_hora_fim_sig(self):
        dt = self.data_hora_fim
        dtsig = dt - timedelta(days=1)
        return dtsig

    @property
    def ferias_militares_comeca_contar(self):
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
    def ferias_militares_dois_feriados_sex_qua_ou_qui_ter(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=5)
        else:
            return self.data_hora_inicio

    @property
    def ferias_militares_dois_feriados(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)
        else:
            return self.data_hora_inicio

    @property
    def normal_s_seg(self):
        if self.artigo.codigo_artigo == "FAAM" or self.artigo.codigo_artigo == "FACM" or self.artigo.codigo_artigo == "FTSM" or self.artigo.codigo_artigo == "ACTM" or self.artigo.codigo_artigo == "FRVM" and self.continuacao_licenca == False:
            return self.data_hora_inicio + timedelta(days=3)
        else:
            return self.data_hora_inicio

    @property
    def passou_data_hora_fim(self):
        return timezone.now() > self.data_hora_fim

    @property
    def ano_atual(self):
        return self.data_hora_inicio.year

    @property
    def ano_dh_inicio(self):
        return self.data_hora_inicio.year

    @property
    def ano_dh_fim(self):
        return self.data_hora_fim.year

    def dias_corridos_comeca_proprio_dia_extenso(self):
        if self.dias_corridos_comeca_proprio_dia == 0:
            return "zero"
        if self.dias_corridos_comeca_proprio_dia == 1:
            return "um"
        elif self.dias_corridos_comeca_proprio_dia == 2:
            return "dois"
        elif self.dias_corridos_comeca_proprio_dia == 3:
            return "três"
        elif self.dias_corridos_comeca_proprio_dia == 4:
            return "quatro"
        elif self.dias_corridos_comeca_proprio_dia == 5:
            return "cinco"
        elif self.dias_corridos_comeca_proprio_dia == 6:
            return "seis"
        elif self.dias_corridos_comeca_proprio_dia == 7:
            return "sete"
        elif self.dias_corridos_comeca_proprio_dia == 8:
            return "oito"
        elif self.dias_corridos_comeca_proprio_dia == 9:
            return "nove"
        elif self.dias_corridos_comeca_proprio_dia == 10:
            return "dez"
        elif self.dias_corridos_comeca_proprio_dia == 11:
            return "onze"
        elif self.dias_corridos_comeca_proprio_dia == 12:
            return "doze"
        elif self.dias_corridos_comeca_proprio_dia == 13:
            return "treze"
        elif self.dias_corridos_comeca_proprio_dia == 14:
            return "catorze"
        elif self.dias_corridos_comeca_proprio_dia == 15:
            return "quinze"
        elif self.dias_corridos_comeca_proprio_dia == 16:
            return "dezasseis"
        elif self.dias_corridos_comeca_proprio_dia == 17:
            return "dezassete"
        elif self.dias_corridos_comeca_proprio_dia == 18:
            return "dezoito"
        elif self.dias_corridos_comeca_proprio_dia == 19:
            return "dezanove"
        elif self.dias_corridos_comeca_proprio_dia == 20:
            return "vinte"
        elif self.dias_corridos_comeca_proprio_dia == 21:
            return "vinte e um"
        elif self.dias_corridos_comeca_proprio_dia == 22:
            return "vinte e dois"
        elif self.dias_corridos_comeca_proprio_dia == 23:
            return "vinte e três"
        elif self.dias_corridos_comeca_proprio_dia == 24:
            return "vinte e quatro"
        elif self.dias_corridos_comeca_proprio_dia == 25:
            return "vinte e cinco"
        elif self.dias_corridos_comeca_proprio_dia == 26:
            return "vinte e seis"
        elif self.dias_corridos_comeca_proprio_dia == 27:
            return "vinte e sete"
        elif self.dias_corridos_comeca_proprio_dia == 28:
            return "vinte e oito"
        elif self.dias_corridos_comeca_proprio_dia == 29:
            return "vinte e nove"
        elif self.dias_corridos_comeca_proprio_dia == 30:
            return "trinta"
        elif self.dias_corridos_comeca_proprio_dia == 31:
            return "trinta e um"
        elif self.dias_corridos_comeca_proprio_dia == 45:
            return "quarenta e cinco"
        elif self.dias_corridos_comeca_proprio_dia == 60:
            return "sessenta"
        elif self.dias_corridos_comeca_proprio_dia == 90:
            return "noventa"
        elif self.dias_corridos_comeca_proprio_dia == 120:
            return "cento e vinte"
        elif self.dias_corridos_comeca_proprio_dia == 150:
            return "cento e cinquenta"

    def dias_uteis_comeca_dia_anterior_extenso(self):
        if self.dias_uteis_comeca_dia_anterior == 0:
            return "zero"
        if self.dias_uteis_comeca_dia_anterior == 1:
            return "um"
        elif self.dias_uteis_comeca_dia_anterior == 2:
            return "dois"
        elif self.dias_uteis_comeca_dia_anterior == 3:
            return "três"
        elif self.dias_uteis_comeca_dia_anterior == 4:
            return "quatro"
        elif self.dias_uteis_comeca_dia_anterior == 5:
            return "cinco"
        elif self.dias_uteis_comeca_dia_anterior == 6:
            return "seis"
        elif self.dias_uteis_comeca_dia_anterior == 7:
            return "sete"
        elif self.dias_uteis_comeca_dia_anterior == 8:
            return "oito"
        elif self.dias_uteis_comeca_dia_anterior == 9:
            return "nove"
        elif self.dias_uteis_comeca_dia_anterior == 10:
            return "dez"
        elif self.dias_uteis_comeca_dia_anterior == 11:
            return "onze"
        elif self.dias_uteis_comeca_dia_anterior == 12:
            return "doze"
        elif self.dias_uteis_comeca_dia_anterior == 13:
            return "treze"
        elif self.dias_uteis_comeca_dia_anterior == 14:
            return "catorze"
        elif self.dias_uteis_comeca_dia_anterior == 15:
            return "quinze"
        elif self.dias_uteis_comeca_dia_anterior == 16:
            return "dezasseis"
        elif self.dias_uteis_comeca_dia_anterior == 17:
            return "dezassete"
        elif self.dias_uteis_comeca_dia_anterior == 18:
            return "dezoito"
        elif self.dias_uteis_comeca_dia_anterior == 19:
            return "dezanove"
        elif self.dias_uteis_comeca_dia_anterior == 20:
            return "vinte"
        elif self.dias_uteis_comeca_dia_anterior == 21:
            return "vinte e um"
        elif self.dias_uteis_comeca_dia_anterior == 22:
            return "vinte e dois"
        elif self.dias_uteis_comeca_dia_anterior == 23:
            return "vinte e três"
        elif self.dias_uteis_comeca_dia_anterior == 24:
            return "vinte e quatro"
        elif self.dias_uteis_comeca_dia_anterior == 25:
            return "vinte e cinco"
        elif self.dias_uteis_comeca_dia_anterior == 26:
            return "vinte e seis"
        elif self.dias_uteis_comeca_dia_anterior == 27:
            return "vinte e sete"
        elif self.dias_uteis_comeca_dia_anterior == 28:
            return "vinte e oito"
        elif self.dias_uteis_comeca_dia_anterior == 29:
            return "vinte e nove"
        elif self.dias_uteis_comeca_dia_anterior == 30:
            return "trinta"
        elif self.dias_uteis_comeca_dia_anterior == 31:
            return "trinta e um"
        elif self.dias_uteis_comeca_dia_anterior == 45:
            return "quarenta e cinco"
        elif self.dias_uteis_comeca_dia_anterior == 60:
            return "sessenta"
        elif self.dias_uteis_comeca_dia_anterior == 90:
            return "noventa"
        elif self.dias_uteis_comeca_dia_anterior == 120:
            return "cento e vinte"
        elif self.dias_uteis_comeca_dia_anterior == 150:
            return "cento e cinquenta"

    def dias_uteis_comeca_proprio_dia_extenso(self):
        if self.dias_uteis_comeca_proprio_dia == 0:
            return "zero"
        if self.dias_uteis_comeca_proprio_dia == 1:
            return "um"
        elif self.dias_uteis_comeca_proprio_dia == 2:
            return "dois"
        elif self.dias_uteis_comeca_proprio_dia == 3:
            return "três"
        elif self.dias_uteis_comeca_proprio_dia == 4:
            return "quatro"
        elif self.dias_uteis_comeca_proprio_dia == 5:
            return "cinco"
        elif self.dias_uteis_comeca_proprio_dia == 6:
            return "seis"
        elif self.dias_uteis_comeca_proprio_dia == 7:
            return "sete"
        elif self.dias_uteis_comeca_proprio_dia == 8:
            return "oito"
        elif self.dias_uteis_comeca_proprio_dia == 9:
            return "nove"
        elif self.dias_uteis_comeca_proprio_dia == 10:
            return "dez"
        elif self.dias_uteis_comeca_proprio_dia == 11:
            return "onze"
        elif self.dias_uteis_comeca_proprio_dia == 12:
            return "doze"
        elif self.dias_uteis_comeca_proprio_dia == 13:
            return "treze"
        elif self.dias_uteis_comeca_proprio_dia == 14:
            return "catorze"
        elif self.dias_uteis_comeca_proprio_dia == 15:
            return "quinze"
        elif self.dias_uteis_comeca_proprio_dia == 16:
            return "dezasseis"
        elif self.dias_uteis_comeca_proprio_dia == 17:
            return "dezassete"
        elif self.dias_uteis_comeca_proprio_dia == 18:
            return "dezoito"
        elif self.dias_uteis_comeca_proprio_dia == 19:
            return "dezanove"
        elif self.dias_uteis_comeca_proprio_dia == 20:
            return "vinte"
        elif self.dias_uteis_comeca_proprio_dia == 21:
            return "vinte e um"
        elif self.dias_uteis_comeca_proprio_dia == 22:
            return "vinte e dois"
        elif self.dias_uteis_comeca_proprio_dia == 23:
            return "vinte e três"
        elif self.dias_uteis_comeca_proprio_dia == 24:
            return "vinte e quatro"
        elif self.dias_uteis_comeca_proprio_dia == 25:
            return "vinte e cinco"
        elif self.dias_uteis_comeca_proprio_dia == 26:
            return "vinte e seis"
        elif self.dias_uteis_comeca_proprio_dia == 27:
            return "vinte e sete"
        elif self.dias_uteis_comeca_proprio_dia == 28:
            return "vinte e oito"
        elif self.dias_uteis_comeca_proprio_dia == 29:
            return "vinte e nove"
        elif self.dias_uteis_comeca_proprio_dia == 30:
            return "trinta"
        elif self.dias_uteis_comeca_proprio_dia == 31:
            return "trinta e um"
        elif self.dias_uteis_comeca_proprio_dia == 45:
            return "quarenta e cinco"
        elif self.dias_uteis_comeca_proprio_dia == 60:
            return "sessenta"
        elif self.dias_uteis_comeca_proprio_dia == 90:
            return "noventa"
        elif self.dias_uteis_comeca_proprio_dia == 120:
            return "cento e vinte"
        elif self.dias_uteis_comeca_proprio_dia == 150:
            return "cento e cinquenta"

    def numero_dias_extenso(self):
        if self.numero_dias == 0:
            return "zero"
        if self.numero_dias == 1:
            return "um"
        elif self.numero_dias == 2:
            return "dois"
        elif self.numero_dias == 3:
            return "três"
        elif self.numero_dias == 4:
            return "quatro"
        elif self.numero_dias == 5:
            return "cinco"
        elif self.numero_dias == 6:
            return "seis"
        elif self.numero_dias == 7:
            return "sete"
        elif self.numero_dias == 8:
            return "oito"
        elif self.numero_dias == 9:
            return "nove"
        elif self.numero_dias == 10:
            return "dez"
        elif self.numero_dias == 11:
            return "onze"
        elif self.numero_dias == 12:
            return "doze"
        elif self.numero_dias == 13:
            return "treze"
        elif self.numero_dias == 14:
            return "catorze"
        elif self.numero_dias == 15:
            return "quinze"
        elif self.numero_dias == 16:
            return "dezasseis"
        elif self.numero_dias == 17:
            return "dezassete"
        elif self.numero_dias == 18:
            return "dezoito"
        elif self.numero_dias == 19:
            return "dezanove"
        elif self.numero_dias == 20:
            return "vinte"
        elif self.numero_dias == 21:
            return "vinte e um"
        elif self.numero_dias == 22:
            return "vinte e dois"
        elif self.numero_dias == 23:
            return "vinte e três"
        elif self.numero_dias == 24:
            return "vinte e quatro"
        elif self.numero_dias == 25:
            return "vinte e cinco"
        elif self.numero_dias == 26:
            return "vinte e seis"
        elif self.numero_dias == 27:
            return "vinte e sete"
        elif self.numero_dias == 28:
            return "vinte e oito"
        elif self.numero_dias == 29:
            return "vinte e nove"
        elif self.numero_dias == 30:
            return "trinta"
        elif self.numero_dias == 31:
            return "trinta e um"
        elif self.numero_dias == 45:
            return "quarenta e cinco"
        elif self.numero_dias == 60:
            return "sessenta"
        elif self.numero_dias == 90:
            return "noventa"
        elif self.numero_dias == 120:
            return "cento e vinte"
        elif self.numero_dias == 150:
            return "cento e cinquenta"

    @property
    def data_hora_fim_dia_anterior(self):
        return self.data_hora_fim - timedelta(days=1)

    @property
    def inicio_e_fim_dentro_de_janeiro(self):
        return (self.data_hora_inicio.month == 1) and (self.data_hora_fim.month == 1)

    @property
    def inicio_fora_e_fim_dentro_janeiro(self):
        return (self.data_hora_inicio.month != 1) and (self.data_hora_fim.month == 1)

    @property
    def inicio_dentro_janeiro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 1) and (self.data_hora_fim.month != 1)

    @property
    def inicio_e_fim_fora_de_janeiro(self):
        return (self.data_hora_inicio.month != 1) and (self.data_hora_fim.month != 1)

    @property
    def nr_dias__janeiro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 1 and self.data_hora_fim.month == 1:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 1 and self.data_hora_fim.month != 1:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 1 and self.data_hora_fim.month == 1:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 1 and self.data_hora_fim.month != 1:
            total_dias = 31
            return total_dias

    @property
    def janeiro_lista_dias(self):
        if self.data_hora_inicio.month == 1 and self.data_hora_fim.month == 1:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 1 and self.data_hora_fim.month != 1:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 1 and self.data_hora_fim.month == 1:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 1 and self.data_hora_fim.month != 1:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_fevereiro(self):
        return (self.data_hora_inicio.month == 2) and (self.data_hora_fim.month == 2)

    @property
    def inicio_fora_e_fim_dentro_fevereiro(self):
        return (self.data_hora_inicio.month != 2) and (self.data_hora_fim.month == 2)

    @property
    def inicio_dentro_fevereiro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 2) and (self.data_hora_fim.month != 2)

    @property
    def inicio_e_fim_fora_de_fevereiro(self):
        return (self.data_hora_inicio.month != 2) and (self.data_hora_fim.month != 2)

    @property
    def nr_dias__fevereiro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 2 and self.data_hora_fim.month == 2:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 2 and self.data_hora_fim.month != 2:
            i = self.data_hora_inicio.day
            f = 28
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month == 2:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month != 2:
            total_dias = 28
            return total_dias

    @property
    def fevereiro_lista_dias(self):
        if self.data_hora_inicio.month == 2 and self.data_hora_fim.month == 2:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 2 and self.data_hora_fim.month != 2:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 29))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month == 2:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month != 2:
            ll = list(range(1, 29))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def nr_dias__fevereiro_bissexto(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 2 and self.data_hora_fim.month == 2:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 2 and self.data_hora_fim.month != 2:
            i = self.data_hora_inicio.day
            f = 29
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month == 2:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month != 2:
            total_dias = 29
            return total_dias

    @property
    def fevereiro_bissexto_lista_dias(self):
        if self.data_hora_inicio.month == 2 and self.data_hora_fim.month == 2:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 2 and self.data_hora_fim.month != 2:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 30))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month == 2:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 2 and self.data_hora_fim.month != 2:
            ll = list(range(1, 30))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_marco(self):
        return (self.data_hora_inicio.month == 3) and (self.data_hora_fim.month == 3)

    @property
    def inicio_fora_e_fim_dentro_marco(self):
        return (self.data_hora_inicio.month != 3) and (self.data_hora_fim.month == 3)

    @property
    def inicio_dentro_marco_e_fim_fora(self):
        return (self.data_hora_inicio.month == 3) and (self.data_hora_fim.month != 3)

    @property
    def inicio_e_fim_fora_de_marco(self):
        return (self.data_hora_inicio.month != 3) and (self.data_hora_fim.month != 3)

    @property
    def nr_dias__marco(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 3 and self.data_hora_fim.month == 3:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 3 and self.data_hora_fim.month != 3:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 3 and self.data_hora_fim.month == 3:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 3 and self.data_hora_fim.month != 3:
            total_dias = 31
            return total_dias

    @property
    def marco_lista_dias(self):
        if self.data_hora_inicio.month == 3 and self.data_hora_fim.month == 3:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 3 and self.data_hora_fim.month != 3:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 3 and self.data_hora_fim.month == 3:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 3 and self.data_hora_fim.month != 3:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_abril(self):
        return (self.data_hora_inicio.month == 4) and (self.data_hora_fim.month == 4)

    @property
    def inicio_fora_e_fim_dentro_abril(self):
        return (self.data_hora_inicio.month != 4) and (self.data_hora_fim.month == 4)

    @property
    def inicio_dentro_abril_e_fim_fora(self):
        return (self.data_hora_inicio.month == 4) and (self.data_hora_fim.month != 4)

    @property
    def inicio_e_fim_fora_de_abril(self):
        return (self.data_hora_inicio.month != 4) and (self.data_hora_fim.month != 4)

    @property
    def nr_dias__abril(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 4 and self.data_hora_fim.month == 4:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 4 and self.data_hora_fim.month != 4:
            i = self.data_hora_inicio.day
            f = 30
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 4 and self.data_hora_fim.month == 4:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 4 and self.data_hora_fim.month != 4:
            total_dias = 30
            return total_dias

    @property
    def abril_lista_dias(self):
        if self.data_hora_inicio.month == 4 and self.data_hora_fim.month == 4:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 4 and self.data_hora_fim.month != 4:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 4 and self.data_hora_fim.month == 4:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 4 and self.data_hora_fim.month != 4:
            ll = list(range(1, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_maio(self):
        return (self.data_hora_inicio.month == 5) and (self.data_hora_fim.month == 5)

    @property
    def inicio_fora_e_fim_dentro_maio(self):
        return (self.data_hora_inicio.month != 5) and (self.data_hora_fim.month == 5)

    @property
    def inicio_dentro_maio_e_fim_fora(self):
        return (self.data_hora_inicio.month == 5) and (self.data_hora_fim.month != 5)

    @property
    def inicio_e_fim_fora_de_maio(self):
        return (self.data_hora_inicio.month != 5) and (self.data_hora_fim.month != 5)

    @property
    def nr_dias__maio(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 5 and self.data_hora_fim.month == 5:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 5 and self.data_hora_fim.month != 5:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 5 and self.data_hora_fim.month == 5:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 5 and self.data_hora_fim.month != 5:
            total_dias = 31
            return total_dias

    @property
    def maio_lista_dias(self):
        if self.data_hora_inicio.month == 5 and self.data_hora_fim.month == 5:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 5 and self.data_hora_fim.month != 5:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 5 and self.data_hora_fim.month == 5:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 5 and self.data_hora_fim.month != 5:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_junho(self):
        return (self.data_hora_inicio.month == 6) and (self.data_hora_fim.month == 6)

    @property
    def inicio_fora_e_fim_dentro_junho(self):
        return (self.data_hora_inicio.month != 6) and (self.data_hora_fim.month == 6)

    @property
    def inicio_dentro_junho_e_fim_fora(self):
        return (self.data_hora_inicio.month == 6) and (self.data_hora_fim.month != 6)

    @property
    def inicio_e_fim_fora_de_junho(self):
        return (self.data_hora_inicio.month != 6) and (self.data_hora_fim.month != 6)

    @property
    def nr_dias__junho(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 6 and self.data_hora_fim.month == 6:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 6 and self.data_hora_fim.month != 6:
            i = self.data_hora_inicio.day
            f = 30
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 6 and self.data_hora_fim.month == 6:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 6 and self.data_hora_fim.month != 6:
            total_dias = 30
            return total_dias

    @property
    def junho_lista_dias(self):
        if self.data_hora_inicio.month == 6 and self.data_hora_fim.month == 6:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 6 and self.data_hora_fim.month != 6:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 6 and self.data_hora_fim.month == 6:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 6 and self.data_hora_fim.month != 6:
            ll = list(range(1, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_julho(self):
        return (self.data_hora_inicio.month == 7) and (self.data_hora_fim.month == 7)

    @property
    def inicio_fora_e_fim_dentro_julho(self):
        return (self.data_hora_inicio.month != 7) and (self.data_hora_fim.month == 7)

    @property
    def inicio_dentro_julho_e_fim_fora(self):
        return (self.data_hora_inicio.month == 7) and (self.data_hora_fim.month != 7)

    @property
    def inicio_e_fim_fora_de_julho(self):
        return (self.data_hora_inicio.month != 7) and (self.data_hora_fim.month != 7)

    @property
    def nr_dias__julho(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 7 and self.data_hora_fim.month == 7:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 7 and self.data_hora_fim.month != 7:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 7 and self.data_hora_fim.month == 7:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 7 and self.data_hora_fim.month != 7:
            total_dias = 31
            return total_dias

    @property
    def julho_lista_dias(self):
        if self.data_hora_inicio.month == 7 and self.data_hora_fim.month == 7:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 7 and self.data_hora_fim.month != 7:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 7 and self.data_hora_fim.month == 7:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 7 and self.data_hora_fim.month != 7:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_agosto(self):
        return (self.data_hora_inicio.month == 8) and (self.data_hora_fim.month == 8)

    @property
    def inicio_fora_e_fim_dentro_agosto(self):
        return (self.data_hora_inicio.month != 8) and (self.data_hora_fim.month == 8)

    @property
    def inicio_dentro_agosto_e_fim_fora(self):
        return (self.data_hora_inicio.month == 8) and (self.data_hora_fim.month != 8)

    @property
    def inicio_e_fim_fora_de_agosto(self):
        return (self.data_hora_inicio.month != 8) and (self.data_hora_fim.month != 8)

    @property
    def nr_dias__agosto(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 8 and self.data_hora_fim.month == 8:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 8 and self.data_hora_fim.month != 8:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 8 and self.data_hora_fim.month == 8:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 8 and self.data_hora_fim.month != 8:
            total_dias = 31
            return total_dias

    @property
    def agosto_lista_dias(self):
        if self.data_hora_inicio.month == 8 and self.data_hora_fim.month == 8:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 8 and self.data_hora_fim.month != 8:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 8 and self.data_hora_fim.month == 8:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 8 and self.data_hora_fim.month != 8:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_setembro(self):
        return (self.data_hora_inicio.month == 9) and (self.data_hora_fim.month == 9)

    @property
    def inicio_fora_e_fim_dentro_setembro(self):
        return (self.data_hora_inicio.month != 9) and (self.data_hora_fim.month == 9)

    @property
    def inicio_dentro_setembro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 9) and (self.data_hora_fim.month != 9)

    @property
    def inicio_e_fim_fora_de_setembro(self):
        return (self.data_hora_inicio.month != 9) and (self.data_hora_fim.month != 9)

    @property
    def nr_dias__setembro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 9 and self.data_hora_fim.month == 9:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 9 and self.data_hora_fim.month != 9:
            i = self.data_hora_inicio.day
            f = 30
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 9 and self.data_hora_fim.month == 9:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 9 and self.data_hora_fim.month != 9:
            total_dias = 30
            return total_dias

    @property
    def setembro_lista_dias(self):
        if self.data_hora_inicio.month == 9 and self.data_hora_fim.month == 9:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 9 and self.data_hora_fim.month != 9:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 9 and self.data_hora_fim.month == 9:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 9 and self.data_hora_fim.month != 9:
            ll = list(range(1, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_outubro(self):
        return (self.data_hora_inicio.month == 10) and (self.data_hora_fim.month == 10)

    @property
    def inicio_fora_e_fim_dentro_outubro(self):
        return (self.data_hora_inicio.month != 10) and (self.data_hora_fim.month == 10)

    @property
    def inicio_dentro_outubro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 10) and (self.data_hora_fim.month != 10)

    @property
    def inicio_e_fim_fora_de_outubro(self):
        return (self.data_hora_inicio.month != 10) and (self.data_hora_fim.month != 10)

    @property
    def nr_dias__outubro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 10 and self.data_hora_fim.month == 10:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 10 and self.data_hora_fim.month != 10:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 10 and self.data_hora_fim.month == 10:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 10 and self.data_hora_fim.month != 10:
            total_dias = 31
            return total_dias

    @property
    def outubro_lista_dias(self):
        if self.data_hora_inicio.month == 10 and self.data_hora_fim.month == 10:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 10 and self.data_hora_fim.month != 10:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 10 and self.data_hora_fim.month == 10:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 10 and self.data_hora_fim.month != 10:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_novembro(self):
        return (self.data_hora_inicio.month == 11) and (self.data_hora_fim.month == 11)

    @property
    def inicio_fora_e_fim_dentro_novembro(self):
        return (self.data_hora_inicio.month != 11) and (self.data_hora_fim.month == 11)

    @property
    def inicio_dentro_novembro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 11) and (self.data_hora_fim.month != 11)

    @property
    def inicio_e_fim_fora_de_novembro(self):
        return (self.data_hora_inicio.month != 11) and (self.data_hora_fim.month != 11)

    @property
    def nr_dias__novembro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 11 and self.data_hora_fim.month == 11:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 11 and self.data_hora_fim.month != 11:
            i = self.data_hora_inicio.day
            f = 30
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 11 and self.data_hora_fim.month == 11:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 11 and self.data_hora_fim.month != 11:
            total_dias = 30
            return total_dias

    @property
    def novembro_lista_dias(self):
        if self.data_hora_inicio.month == 11 and self.data_hora_fim.month == 11:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 11 and self.data_hora_fim.month != 11:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 11 and self.data_hora_fim.month == 11:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 11 and self.data_hora_fim.month != 11:
            ll = list(range(1, 31))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista

    @property
    def inicio_e_fim_dentro_de_dezembro(self):
        return (self.data_hora_inicio.month == 12) and (self.data_hora_fim.month == 12)

    @property
    def inicio_fora_e_fim_dentro_dezembro(self):
        return (self.data_hora_inicio.month != 12) and (self.data_hora_fim.month == 12)

    @property
    def inicio_dentro_dezembro_e_fim_fora(self):
        return (self.data_hora_inicio.month == 12) and (self.data_hora_fim.month != 12)

    @property
    def inicio_e_fim_fora_de_dezembro(self):
        return (self.data_hora_inicio.month != 12) and (self.data_hora_fim.month != 12)

    @property
    def nr_dias__dezembro(self):
        oneday = timedelta(days=1)
        if self.data_hora_inicio.month == 12 and self.data_hora_fim.month == 12:
            dt = self.data_hora_inicio.date()
            total_dias = 0
            while (dt < self.data_hora_fim.date()):
                total_dias += 1
                dt += oneday
            return total_dias
        elif self.data_hora_inicio.month == 12 and self.data_hora_fim.month != 12:
            i = self.data_hora_inicio.day
            f = 31
            total_dias = (f - i) + 1
            return total_dias
        elif self.data_hora_inicio.month != 12 and self.data_hora_fim.month == 12:
            i = 1
            f = self.data_hora_fim.day
            total_dias = (f - i)
            return total_dias
        elif self.data_hora_inicio.month != 12 and self.data_hora_fim.month != 12:
            total_dias = 31
            return total_dias

    @property
    def dezembro_lista_dias(self):
        if self.data_hora_inicio.month == 12 and self.data_hora_fim.month == 12:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(ini, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month == 12 and self.data_hora_fim.month != 12:
            ii = self.data_hora_inicio.day
            ini = int(ii)
            ll = list(range(ini, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 12 and self.data_hora_fim.month == 12:
            ff = self.data_hora_fim.day
            fim = int(ff)
            ll = list(range(1, fim))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista
        elif self.data_hora_inicio.month != 12 and self.data_hora_fim.month != 12:
            ll = list(range(1, 32))
            lista = str(ll).replace('[', '').replace(']', '')
            return lista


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
    return [(str(a), str(a)) for a in range(2019, timezone.localdate().year + 11)]


class PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais(models.Model):
    ANO = (
        ('2020', '2020'),
        ('2021', '2021'),
        ('2022', '2022'),
        ('2023', '2023'),
        ('2024', '2024'),
        ('2025', '2025'),
        ('2026', '2026'),
        ('2027', '2027'),
        ('2028', '2028'),
        ('2029', '2029'),
        ('2030', '2030'),
        ('2031', '2031'),
        ('2032', '2032'),
        ('2033', '2033'),
        ('2034', '2034'),
        ('2035', '2035'),
        ('2036', '2036'),
        ('2037', '2037'),
        ('2038', '2038'),
        ('2039', '2039'),
        ('2040', '2040'),
        ('2041', '2041'),
        ('2042', '2042'),
        ('2043', '2043'),
        ('2044', '2044'),
        ('2045', '2045'),
        ('2046', '2046'),
        ('2047', '2047'),
        ('2048', '2048'),
        ('2049', '2049'),
        ('2050', '2050'),
        ('2051', '2051'),
        ('2052', '2052'),
        ('2053', '2053'),
        ('2054', '2054'),
        ('2055', '2055'),
        ('2056', '2056'),
        ('2057', '2057'),
        ('2058', '2058'),
        ('2059', '2059'),
        ('2060', '2060'),
    )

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

    def total_dias_anual(self):
        total = self.dias_ferias_ano_anterior + self.dias_ferias_ano_corrente + self.dias_ferias_tempo_servico + self.dias_ferias_outros
        return total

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


# Pessoa Vinculada - Tema da Aplicação


class PessoaVinculadaTemaAplicacao(models.Model):
    TEMA = (
        ('Azul', 'Azul'),
        ('Verde', 'Verde'),
        ('Amarelo', 'Amarelo'),)

    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem']
        verbose_name = 'Pessoa Vinculada - Tema da Aplicação'
        verbose_name_plural = 'Pessoa Vinculada - Temas da Aplicação'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_tema_aplicacao',
                                on_delete=models.CASCADE)
    tema = models.CharField(choices=TEMA, max_length=10, null=True, verbose_name='Tema da Aplicação')

    def __str__(self):
        return '{}-{}'.format(self.user, self.tema)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaTemaAplicacao.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_tema_aplicacao.save()


auditlog.register(PessoaVinculadaTemaAplicacao)

from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Index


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


class PessoaVinculadaGestaoContratual(models.Model):
    REGIME_INICIAL = (
        ("RV", "RV"),
        ("RC", "RC"),
    )

    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Pessoa Vinculada - Gestão Contratual'
        verbose_name_plural = 'Pessoas Vinculadas - Gestão Contratual'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_gestao_contratual', on_delete=models.CASCADE)
    data_incorporacao = models.DateField(null=True, blank=True, verbose_name='Data de Incorporação')
    data_fim_instrucao_complementar = models.DateField(null=True, blank=True, verbose_name='Data de Fim - Instrução Complementar')
    regime_inicial = models.CharField(choices=REGIME_INICIAL, max_length=5, null=True, blank=True, verbose_name="Regime Inicial")
    total_dias_licenca_registada_primeiro_contrato = models.PositiveIntegerField(null=True, blank=False, default=0, verbose_name='Total de dias não contabilizados')
    total_dias_licenca_registada_segundo_contrato = models.PositiveIntegerField(null=True, blank=False, default=0, verbose_name='Total de dias não contabilizados')
    total_dias_licenca_registada_terceiro_contrato = models.PositiveIntegerField(null=True, blank=False, default=0, verbose_name='Total de dias não contabilizados')
    total_dias_licenca_registada_quarto_contrato = models.PositiveIntegerField(null=True, blank=False, default=0, verbose_name='Total de dias não contabilizados')
    total_dias_licenca_registada_quinto_contrato = models.PositiveIntegerField(null=True, blank=False, default=0, verbose_name='Total de dias não contabilizados')
    check_primeiro_contrato = models.BooleanField(default=False, null=False, verbose_name='Declaração')
    check_segundo_contrato = models.BooleanField(default=False, null=False, verbose_name='Declaração')
    check_terceiro_contrato = models.BooleanField(default=False, null=False, verbose_name='Declaração')
    check_quarto_contrato = models.BooleanField(default=False, null=False, verbose_name='Declaração')
    check_quinto_contrato = models.BooleanField(default=False, null=False, verbose_name='Declaração')
    check_fav_primeiro_contrato = models.BooleanField(default=False, null=False, verbose_name='FAv')
    check_fav_segundo_contrato = models.BooleanField(default=False, null=False, verbose_name='FAv')
    check_fav_terceiro_contrato = models.BooleanField(default=False, null=False, verbose_name='FAv')
    check_fav_quarto_contrato = models.BooleanField(default=False, null=False, verbose_name='FAv')
    check_fav_quinto_contrato = models.BooleanField(default=False, null=False, verbose_name='FAv')
    check_os_primeiro_contrato = models.BooleanField(default=False, null=False, verbose_name='Saiu em OS')
    os_primeiro_contrato = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nr.º OS")
    check_os_segundo_contrato = models.BooleanField(default=False, null=False, verbose_name='Saiu em OS')
    os_segundo_contrato = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nr.º OS")
    check_os_terceiro_contrato = models.BooleanField(default=False, null=False, verbose_name='Saiu em OS')
    os_terceiro_contrato = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nr.º OS")
    check_os_quarto_contrato = models.BooleanField(default=False, null=False, verbose_name='Saiu em OS')
    os_quarto_contrato = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nr.º OS")
    check_os_quinto_contrato = models.BooleanField(default=False, null=False, verbose_name='Saiu em OS')
    os_quinto_contrato = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nr.º OS")
    nao_vai_renovar = models.BooleanField(default=False, null=False, verbose_name='Não vai renovar contrato')
    data = models.DateField(null=True, blank=True, verbose_name='Data da indicação')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name="Observações")
    ultimo_contrato_nota = models.CharField(max_length=255, null=True, blank=True, verbose_name="Nota (Último contrato)")

    def __str__(self):
        return '{}'.format(self.user)

    @property
    def um_ano_servico(self):
        data = self.data_incorporacao + relativedelta(years=1, days=-1)
        return data

    @property
    def inicio_rv_alimentacao(self):
        hoje = timezone.now().date()
        inicio = self.data_incorporacao
        fim = self.um_ano_servico
        return inicio <= hoje <= fim

    @property
    def inicio_rv_inicio_rv(self):
        data = self.data_incorporacao
        return data

    @property
    def inicio_rv_fim_rv(self):
        data = self.data_incorporacao + relativedelta(years=1, days=-1)
        return data

    @property
    def inicio_rv_dias_para_fim_rv(self):
        inicio_contrato = self.inicio_rv_inicio_rv
        fim_contrato = self.inicio_rv_fim_rv
        hoje = timezone.now().date()
        total_dias_rv = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_rv
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_rv(self):
        inicio_contrato = self.inicio_rv_inicio_rv
        fim_contrato = self.inicio_rv_fim_rv
        hoje = timezone.now().date()
        total_dias_rv = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_rv) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_inicio_primeiro_contrato(self):
        data = self.inicio_rv_fim_rv + relativedelta(days=1)
        return data

    @property
    def inicio_rv_alerta_inicio_primeiro_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rv_inicio_primeiro_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_primeiro_contrato == False or self.check_fav_primeiro_contrato == False or self.check_os_primeiro_contrato == False)

    @property
    def inicio_rv_fim_primeiro_contrato(self):
        data_normal = self.inicio_rv_inicio_primeiro_contrato + relativedelta(years=2, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_primeiro_contrato)
        return data

    @property
    def inicio_rv_dias_para_fim_primeiro_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_primeiro_contrato
        fim_contrato = self.inicio_rv_fim_primeiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_primeiro_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_primeiro_contrato
        fim_contrato = self.inicio_rv_fim_primeiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_inicio_segundo_contrato(self):
        data = self.inicio_rv_fim_primeiro_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rv_alerta_inicio_segundo_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rv_inicio_segundo_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_segundo_contrato == False or self.check_fav_segundo_contrato == False or self.check_os_segundo_contrato == False)

    @property
    def inicio_rv_fim_segundo_contrato(self):
        data_normal = self.inicio_rv_inicio_segundo_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_segundo_contrato)
        return data

    @property
    def inicio_rv_dias_para_fim_segundo_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_segundo_contrato
        fim_contrato = self.inicio_rv_fim_segundo_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_segundo_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_segundo_contrato
        fim_contrato = self.inicio_rv_fim_segundo_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_inicio_terceiro_contrato(self):
        data = self.inicio_rv_fim_segundo_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rv_alerta_inicio_terceiro_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rv_inicio_terceiro_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_terceiro_contrato == False or self.check_fav_terceiro_contrato == False or self.check_os_terceiro_contrato == False)

    @property
    def inicio_rv_fim_terceiro_contrato(self):
        data_normal = self.inicio_rv_inicio_terceiro_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_terceiro_contrato)
        return data

    @property
    def inicio_rv_dias_para_fim_terceiro_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_terceiro_contrato
        fim_contrato = self.inicio_rv_fim_terceiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_terceiro_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_terceiro_contrato
        fim_contrato = self.inicio_rv_fim_terceiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_inicio_quarto_contrato(self):
        data = self.inicio_rv_fim_terceiro_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rv_alerta_inicio_quarto_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rv_inicio_quarto_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_quarto_contrato == False or self.check_fav_quarto_contrato == False or self.check_os_quarto_contrato == False)

    @property
    def inicio_rv_fim_quarto_contrato(self):
        data_normal = self.inicio_rv_inicio_quarto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quarto_contrato)
        return data

    @property
    def inicio_rv_dias_para_fim_quarto_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_quarto_contrato
        fim_contrato = self.inicio_rv_fim_quarto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_quarto_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_quarto_contrato
        fim_contrato = self.inicio_rv_fim_quarto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_inicio_quinto_contrato(self):
        data = self.inicio_rv_fim_quarto_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rv_alerta_inicio_quinto_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rv_inicio_quinto_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_quinto_contrato == False or self.check_fav_quinto_contrato == False or self.check_os_quinto_contrato == False)

    @property
    def inicio_rv_fim_quinto_contrato(self):
        data_normal = self.inicio_rv_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        return data

    @property
    def inicio_rv_dias_para_fim_quinto_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_quinto_contrato
        fim_contrato = self.inicio_rv_fim_quinto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rv_percentagem_concluida_quinto_contrato(self):
        inicio_contrato = self.inicio_rv_inicio_quinto_contrato
        fim_contrato = self.inicio_rv_fim_quinto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rv_disponibilidade(self):
        data_normal = self.inicio_rv_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = data - hoje
        return total_tempo.days

    @property
    def inicio_rv_disponibilidade_anos(self):
        data_normal = self.inicio_rv_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        anos = total_tempo.years
        return anos

    @property
    def inicio_rv_disponibilidade_meses(self):
        data_normal = self.inicio_rv_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        meses = total_tempo.months
        return meses

    @property
    def inicio_rv_disponibilidade_dias(self):
        data_normal = self.inicio_rv_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        dias = total_tempo.days
        return dias

    @property
    def inicio_rc_inicio_primeiro_contrato(self):
        data = self.data_fim_instrucao_complementar + relativedelta(days=1)
        return data

    @property
    def inicio_rc_alimentacao(self):
        hoje = timezone.now().date()
        inicio = self.data_incorporacao
        fim = self.um_ano_servico
        return inicio <= hoje <= fim

    @property
    def inicio_rc_alerta_inicio_primeiro_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rc_inicio_primeiro_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_primeiro_contrato == False or self.check_fav_primeiro_contrato == False or self.check_os_primeiro_contrato == False)

    @property
    def inicio_rc_fim_primeiro_contrato(self):
        data_normal = self.inicio_rc_inicio_primeiro_contrato + relativedelta(years=2, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_primeiro_contrato)
        return data

    @property
    def inicio_rc_dias_para_fim_primeiro_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_primeiro_contrato
        fim_contrato = self.inicio_rc_fim_primeiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rc_percentagem_concluida_primeiro_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_primeiro_contrato
        fim_contrato = self.inicio_rc_fim_primeiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rc_inicio_segundo_contrato(self):
        data = self.inicio_rc_fim_primeiro_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rc_alerta_inicio_segundo_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rc_inicio_segundo_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_segundo_contrato == False or self.check_fav_segundo_contrato == False or self.check_os_segundo_contrato == False)

    @property
    def inicio_rc_fim_segundo_contrato(self):
        data_normal = self.inicio_rc_inicio_segundo_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_segundo_contrato)
        return data

    @property
    def inicio_rc_dias_para_fim_segundo_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_segundo_contrato
        fim_contrato = self.inicio_rc_fim_segundo_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rc_percentagem_concluida_segundo_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_segundo_contrato
        fim_contrato = self.inicio_rc_fim_segundo_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rc_inicio_terceiro_contrato(self):
        data = self.inicio_rc_fim_segundo_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rc_alerta_inicio_terceiro_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rc_inicio_terceiro_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_terceiro_contrato == False or self.check_fav_terceiro_contrato == False or self.check_os_terceiro_contrato == False)

    @property
    def inicio_rc_fim_terceiro_contrato(self):
        data_normal = self.inicio_rc_inicio_terceiro_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_terceiro_contrato)
        return data

    @property
    def inicio_rc_dias_para_fim_terceiro_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_terceiro_contrato
        fim_contrato = self.inicio_rc_fim_terceiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rc_percentagem_concluida_terceiro_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_terceiro_contrato
        fim_contrato = self.inicio_rc_fim_terceiro_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rc_inicio_quarto_contrato(self):
        data = self.inicio_rc_fim_terceiro_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rc_alerta_inicio_quarto_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rc_inicio_quarto_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_quarto_contrato == False or self.check_fav_quarto_contrato == False or self.check_os_quarto_contrato == False)

    @property
    def inicio_rc_fim_quarto_contrato(self):
        data_normal = self.inicio_rc_inicio_quarto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quarto_contrato)
        return data

    @property
    def inicio_rc_dias_para_fim_quarto_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_quarto_contrato
        fim_contrato = self.inicio_rc_fim_quarto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rc_percentagem_concluida_quarto_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_quarto_contrato
        fim_contrato = self.inicio_rc_fim_quarto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rc_inicio_quinto_contrato(self):
        data = self.inicio_rc_fim_quarto_contrato + relativedelta(days=1)
        return data

    @property
    def inicio_rc_alerta_inicio_quinto_contrato(self):
        hoje = timezone.now().date()
        data_alerta = self.inicio_rc_inicio_quinto_contrato + relativedelta(days=-90)
        return hoje >= data_alerta and (
                self.check_quinto_contrato == False or self.check_fav_quinto_contrato == False or self.check_os_quinto_contrato == False)

    @property
    def inicio_rc_fim_quinto_contrato(self):
        data_normal = self.inicio_rc_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        return data

    @property
    def inicio_rc_dias_para_fim_quinto_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_quinto_contrato
        fim_contrato = self.inicio_rc_fim_quinto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            dias_para_fim = total_dias_contrato
        elif fim_contrato <= hoje:
            dias_para_fim = fim_contrato - fim_contrato
        else:
            dias_para_fim = fim_contrato - hoje

        return dias_para_fim.days

    @property
    def inicio_rc_percentagem_concluida_quinto_contrato(self):
        inicio_contrato = self.inicio_rc_inicio_quinto_contrato
        fim_contrato = self.inicio_rc_fim_quinto_contrato
        hoje = timezone.now().date()
        total_dias_contrato = fim_contrato - inicio_contrato

        if inicio_contrato >= hoje:
            percentagem_concluida = 0
        elif fim_contrato <= hoje:
            percentagem_concluida = 100
        else:
            dias_para_fim = fim_contrato - hoje
            percentagem_concluida = 100 - ((dias_para_fim / total_dias_contrato) * 100)

        return percentagem_concluida

    @property
    def inicio_rc_disponibilidade(self):
        data_normal = self.inicio_rc_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = data - hoje
        return total_tempo.days

    @property
    def inicio_rc_disponibilidade_anos(self):
        data_normal = self.inicio_rc_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        anos = total_tempo.years
        return anos

    @property
    def inicio_rc_disponibilidade_meses(self):
        data_normal = self.inicio_rc_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        meses = total_tempo.months
        return meses

    @property
    def inicio_rc_disponibilidade_dias(self):
        data_normal = self.inicio_rc_inicio_quinto_contrato + relativedelta(years=1, days=-1)
        data = data_normal + relativedelta(days=self.total_dias_licenca_registada_quinto_contrato)
        hoje = timezone.now().date()
        total_tempo = relativedelta(data, hoje)
        dias = total_tempo.days
        return dias

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaGestaoContratual.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_gestao_contratual.save()


auditlog.register(PessoaVinculadaGestaoContratual)


class PessoaVinculadaLembretes(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'Pessoa Vinculada - Lembrete'
        verbose_name_plural = 'Pessoa Vinculada - Lembretes'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_lembretes', on_delete=models.CASCADE)
    primeiro_lembrete = models.CharField(max_length=70, null=True, blank=True, verbose_name='1º Lembrete')
    segundo_lembrete = models.CharField(max_length=70, null=True, blank=True, verbose_name='2º Lembrete')
    terceiro_lembrete = models.CharField(max_length=70, null=True, blank=True, verbose_name='3º Lembrete')
    quarto_lembrete = models.CharField(max_length=70, null=True, blank=True, verbose_name='4º Lembrete')
    quinto_lembrete = models.CharField(max_length=70, null=True, blank=True, verbose_name='5º Lembrete')

    def __str__(self):
        return '{}'.format(self.user)

    @receiver(post_save, sender=User)
    def user_is_created(sender, instance, created, **kwargs):
        if created:
            PessoaVinculadaLembretes.objects.create(user=instance)
        else:
            instance.pessoa_vinculada_lembretes.save()


auditlog.register(PessoaVinculadaLembretes)


class PessoaVinculadaAlimentacaoDinheiro(models.Model):
    class Meta:
        ordering = ['user']
        verbose_name = 'PessoaVinculada - Alimentação em Dinheiro'
        verbose_name_plural = 'PessoaVinculada - Alimentação em Dinheiro'

    user = models.OneToOneField(User, unique=True, related_name='pessoa_vinculada_alimentacao_dinheiro',
                                on_delete=models.CASCADE)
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

    @property
    def total_dias_para_terminar_prazo(self):
        nr_dias = self.data_inicio - timezone.now().date()
        return nr_dias.days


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

    @property
    def tempo_mais_recente_louvor(self):
        recente = PessoaVinculadaCarreiraJDLouvores.objects.aggregate(recent_date=Max('data'))['recent_date']
        hoje = timezone.now().date()
        diferenca = hoje - recente
        int_diferenca = int(diferenca.days)
        c_duracao = timedelta(days=int_diferenca)
        c_anos = c_duracao.days // 365
        c_meses = (c_duracao.days % 365) // 30
        c_dias = (c_duracao.days % 365) % 30
        return '{}/{}/{}'.format(c_anos, c_meses, c_dias)

    @property
    def msd_verifica_lealdade(self):
        if 'Lealdade' in self.texto or 'lealdade' in self.texto:
            a = 1
        else:
            a = 0
        return a

    @property
    def msd_verifica_extraordinarios(self):
        if 'Extraordinários' in self.texto or 'Extraordinarios' in self.texto or 'extraordinários' in self.texto or 'extraordinarios' in self.texto:
            a = 1
        else:
            a = 0
        return a

    @property
    def msd_verifica_honra_e_lustre(self):
        if 'Honra e Lustre' in self.texto or 'honra e lustre' in self.texto or 'Honra e lustre' in self.texto or 'honra e Lustre' in self.texto:
            a = 1
        else:
            a = 0
        return a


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

    @property
    def data_mais_recente_condecoracao(self):
        recente = PessoaVinculadaCarreiraJDCondecoracoes.objects.aggregate(recent_date=Max('data'))['recent_date']
        return recente

    @property
    def tempo_mais_recente_condecoracao(self):
        recente = PessoaVinculadaCarreiraJDCondecoracoes.objects.aggregate(recent_date=Max('data'))['recent_date']
        hoje = timezone.now().date()
        diferenca = hoje - recente
        int_diferenca = int(diferenca.days)
        c_duracao = timedelta(days=int_diferenca)
        c_anos = c_duracao.days // 365
        c_meses = (c_duracao.days % 365) // 30
        c_dias = (c_duracao.days % 365) % 30
        return '{}/{}/{}'.format(c_anos, c_meses, c_dias)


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

    def _cursor_servico_final(self, anos_totais):
        return self.data_incorporacao + relativedelta(years=anos_totais)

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
    def contrato_destaque(self):
        """
        Para a grelha do index:
        - mostra o contrato atual
        - se não houver atual, mostra o próximo
        """
        return self.contrato_atual or self.proximo_contrato

    @property
    def contrato_destaque_estado(self):
        if self.contrato_atual:
            return 'Atual'
        if self.proximo_contrato:
            return 'Próximo'
        return 'Sem contrato'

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

    @property
    def dias_ate_inicio_proximo_contrato(self):
        """
        Número de dias entre hoje e o início do contrato seguinte ao atual.
        """
        proximo = self.contrato_seguinte_ao_atual
        hoje = timezone.localdate()

        if not proximo or not proximo.data_inicio:
            return None

        return (proximo.data_inicio - hoje).days

    @property
    def mostrar_processo_renovacao_proximo_contrato_index(self):
        """
        No index:
        mostrar o bloco do processo de renovação / efetivação
        quando faltam 90 dias ou menos para iniciar o contrato seguinte.

        Mostra apenas se:
        - existir contrato atual
        - existir contrato seguinte
        - o seguinte ainda não começou
        - faltarem entre 0 e 90 dias
        """
        proximo = self.contrato_seguinte_ao_atual
        dias = self.dias_ate_inicio_proximo_contrato

        if not proximo:
            return False

        if dias is None:
            return False

        return 0 <= dias <= 90

    @property
    def processo_renovacao_proximo_contrato_concluido(self):
        """
        Indica se o processo do próximo contrato está totalmente tratado.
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
    def destacar_linha_renovacao_index(self):
        """
        A linha só fica destacada a vermelho claro quando:
        - estamos na janela dos 90 dias antes do próximo contrato
        - e o processo desse próximo contrato ainda não está completo
        """
        return (
                self.mostrar_processo_renovacao_proximo_contrato_index
                and not self.processo_renovacao_proximo_contrato_concluido
        )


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

    @property
    def tempo_restante_extenso(self):
        """
        Versão extensa do tempo_restante.
        Regras:
        - terminado -> Terminado
        - a decorrer -> tempo desde hoje até ao fim do contrato
        - futuro -> duração do próprio contrato
        """
        hoje = timezone.localdate()
        fim = self.fim_visual

        if not self.data_inicio or not fim:
            return '-'

        if hoje > fim:
            return 'Terminado'

        if hoje < self.data_inicio:
            return f'{self.duracao_anos} ano(s) {self.duracao_meses} mês(es) {self.duracao_dias} dia(s)'

        rd = relativedelta(fim + timedelta(days=1), hoje)
        return f'{rd.years} ano(s) {rd.months} mês(es) {rd.days} dia(s)'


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
    def esta_atual(self):
        hoje = timezone.localdate()
        return self.data_inicio <= hoje <= self.data_fim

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
