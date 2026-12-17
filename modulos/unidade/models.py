from django.contrib.auth.models import User
from modulos.administracao.models import *
from django.contrib.auth.models import User
from modulos.pessoas.vinculadas.models import PessoaVinculada
import os
from io import BytesIO
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, UnidentifiedImageError
import uuid
from datetime import date
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.conf import settings
from django.db import models
from django.utils import timezone
from modulos.pessoas.vinculadas.models import PessoaVinculada


# Gastos Mensais

# Impressões


class GastosRegistoVerificavel(models.Model):
    """Quem registou/alterou cada contagem e quando, e a verificação pela Secção Logística.

    Os registos só aparecem na visualização dos Gastos Mensais depois de verificados.
    """

    class Meta:
        abstract = True

    registado_por = models.ForeignKey(User, null=True, blank=True, related_name='+', on_delete=models.SET_NULL, verbose_name='Registado por')
    registado_em = models.DateTimeField(null=True, blank=True, verbose_name='Registado em')
    alterado_por = models.ForeignKey(User, null=True, blank=True, related_name='+', on_delete=models.SET_NULL, verbose_name='Alterado por')
    alterado_em = models.DateTimeField(null=True, blank=True, verbose_name='Alterado em')
    verificado_por = models.ForeignKey(User, null=True, blank=True, related_name='+', on_delete=models.SET_NULL, verbose_name='Verificado por (SecLog)')
    verificado_em = models.DateTimeField(null=True, blank=True, verbose_name='Verificado em (SecLog)')

    @property
    def verificado(self):
        return self.verificado_em is not None

    def marcar_registo(self, user):
        """Regista quem criou (primeira gravação) ou alterou o registo."""
        agora = timezone.now()
        if self.pk is None or self.registado_em is None:
            self.registado_por, self.registado_em = user, agora
        else:
            self.alterado_por, self.alterado_em = user, agora

    def marcar_verificado(self, user):
        self.verificado_por, self.verificado_em = user, timezone.now()


class GastosMensaisImpressao(GastosRegistoVerificavel):
    class Meta:
        ordering = ['data']
        verbose_name = 'Gasto Mensal - Impressão'
        verbose_name_plural = 'Gastos Mensais - Impressões'

    data = models.DateField(blank=False, null=True, verbose_name='Data')
    pb = models.PositiveIntegerField(null=True, blank=False, verbose_name='Preto/Branco')
    cores = models.PositiveIntegerField(null=True, blank=False, verbose_name='Cores')

    @property
    def total(self):
        return (self.pb or 0) + (self.cores or 0)

    def __str__(self):
        return '{} - {}/{}'.format(self.data, self.pb, self.cores)


auditlog.register(GastosMensaisImpressao)


class GastosLimitesImpressao(models.Model):
    """Limites mensais de impressões (registo único, gerido pela Secção Logística). Mostrados como linha no gráfico."""
    limite_pb = models.PositiveIntegerField(null=True, blank=True, verbose_name='Limite mensal — preto/branco',
                                            help_text='N.º de impressões por mês. Vazio: sem linha no gráfico.')
    limite_cores = models.PositiveIntegerField(null=True, blank=True, verbose_name='Limite mensal — cores',
                                               help_text='N.º de impressões por mês. Vazio: sem linha no gráfico.')
    alterado_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='+')
    alterado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Gastos Mensais - Limites de impressões'
        verbose_name_plural = 'Gastos Mensais - Limites de impressões'

    @classmethod
    def atual(cls):
        return cls.objects.order_by('pk').first() or cls(pk=1)

    def __str__(self):
        return f'P/B {self.limite_pb or "—"} · Cores {self.limite_cores or "—"}'


auditlog.register(GastosLimitesImpressao)


# Água e Eletricidade: contadores (geridos pela Secção Logística) e contagens diárias


class GastosContador(models.Model):
    AGUA = 'AGUA'
    LUZ = 'LUZ'
    TIPOS = (
        (AGUA, 'Água'),
        (LUZ, 'Eletricidade'),
    )

    class Meta:
        ordering = ['tipo', 'ordem', 'nome']
        verbose_name = 'Gasto Mensal - Contador (Água/Eletricidade)'
        verbose_name_plural = 'Gastos Mensais - Contadores (Água/Eletricidade)'

    tipo = models.CharField(max_length=4, choices=TIPOS, verbose_name='Tipo')
    nome = models.CharField(max_length=255, verbose_name='Nome')
    numero = models.CharField(max_length=255, blank=True, default='', verbose_name='N.º do contador')
    localizacao = models.CharField(max_length=255, blank=True, default='', verbose_name='Localização')
    ordem = models.PositiveIntegerField(default=1, verbose_name='Ordem')
    horas = models.JSONField(default=list, blank=True, verbose_name='Horas das contagens', help_text='Lista de horas (HH:MM) em que se faz a contagem, todos os dias.')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')
    # Água: alerta quando o gasto de um dia (1.ª contagem do dia seguinte − 1.ª contagem do dia) ultrapassa o limite
    limite_normal = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                        verbose_name='Limite diário — atividade normal',
                                        help_text='Dias úteis. Gasto entre a 1.ª contagem de um dia e a 1.ª do dia seguinte. Vazio: sem alerta.')
    limite_reduzido = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                          verbose_name='Limite diário — atividade reduzida',
                                          help_text='Fins de semana e feriados. Vazio: sem alerta.')
    # Água: alerta do período noturno (última contagem de um dia → 1.ª contagem do dia seguinte)
    limite_noite_normal = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                              verbose_name='Limite noturno — atividade normal',
                                              help_text='Noites de dias úteis. Gasto entre a última contagem de um dia e a 1.ª do dia seguinte. Vazio: sem alerta.')
    limite_noite_reduzido = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                                verbose_name='Limite noturno — atividade reduzida',
                                                help_text='Noites de fins de semana e feriados. Vazio: sem alerta.')

    @property
    def horas_ordenadas(self):
        return sorted({h for h in (self.horas or []) if h})

    @property
    def unidade_medida(self):
        return 'm³' if self.tipo == self.AGUA else 'kWh'

    def __str__(self):
        return '{} - {}'.format(self.get_tipo_display(), self.nome)


auditlog.register(GastosContador)


class GastosContagem(GastosRegistoVerificavel):
    class Meta:
        ordering = ['-data', '-hora', 'contador__ordem']
        verbose_name = 'Gasto Mensal - Contagem (Água/Eletricidade)'
        verbose_name_plural = 'Gastos Mensais - Contagens (Água/Eletricidade)'
        constraints = [
            models.UniqueConstraint(fields=['contador', 'data', 'hora'], name='unique_gastos_contagem_contador_dia_hora'),
        ]

    contador = models.ForeignKey(GastosContador, related_name='contagens', on_delete=models.PROTECT, verbose_name='Contador')
    data = models.DateField(verbose_name='Dia')
    hora = models.TimeField(verbose_name='Hora')
    leitura = models.DecimalField(max_digits=14, decimal_places=2, verbose_name='Leitura')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')

    def __str__(self):
        return '{} - {} {} - {}'.format(self.contador, self.data, self.hora, self.leitura)


auditlog.register(GastosContagem)


# Gás: depósitos (geridos pela Secção Logística) e movimentos (entradas/saídas)


class GastosGasDeposito(models.Model):
    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = 'Gasto Mensal - Depósito de Gás'
        verbose_name_plural = 'Gastos Mensais - Depósitos de Gás'

    nome = models.CharField(max_length=255, verbose_name='Nome')
    localizacao = models.CharField(max_length=255, blank=True, default='', verbose_name='Localização')
    capacidade = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='Capacidade (litros)')
    ordem = models.PositiveIntegerField(default=1, verbose_name='Ordem')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(GastosGasDeposito)


class GastosGasMovimento(GastosRegistoVerificavel):
    ENTRADA = 'ENTRADA'
    SAIDA = 'SAIDA'
    TIPOS = (
        (ENTRADA, 'Entrada'),
        (SAIDA, 'Saída'),
    )

    class Meta:
        ordering = ['-data', '-pk']
        verbose_name = 'Gasto Mensal - Movimento de Gás'
        verbose_name_plural = 'Gastos Mensais - Movimentos de Gás'

    deposito = models.ForeignKey(GastosGasDeposito, related_name='movimentos', on_delete=models.PROTECT, verbose_name='Depósito')
    data = models.DateField(verbose_name='Dia')
    tipo = models.CharField(max_length=7, choices=TIPOS, verbose_name='Tipo')
    documento = models.CharField(max_length=255, blank=True, default='', verbose_name='Documento')
    valor = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Valor (litros)')
    existencia = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Existência (litros)')
    observacoes = models.CharField(max_length=255, blank=True, default='', verbose_name='Observações')

    def __str__(self):
        return '{} - {} - {} {} L'.format(self.deposito, self.data, self.get_tipo_display(), self.valor)


auditlog.register(GastosGasMovimento)


# Gestão de Alojamento


class NumeracaoCamas(models.Model):
    LOCAL = (
        ('MOFI', 'Messe de Oficiais'),
        ('MSAR', 'Messe de Sargentos'),
        ('CCTM', 'Caserna da CTm'),
        ('CNR8', 'Caserna Nº8'),
        ('CCTMAP', 'Caserna da CTmAp'),
        ('CCCS', 'Caserna da CCS'),
    )
    ANDAR = (
        ('RC', 'Rés-do-Chão'),
        ('1A', '1º Andar'),
    )

    class Meta:
        ordering = ['local', 'quarto', 'cama']
        verbose_name = 'Gestão Alojamento - Numeração da Cama'
        verbose_name_plural = 'Gestão Alojamento - Numeração das Camas'

    local = models.CharField(max_length=255, null=True, blank=False, choices=LOCAL, verbose_name='Local')
    andar = models.CharField(max_length=255, null=True, blank=False, choices=ANDAR, verbose_name='Andar')
    quarto = models.CharField(max_length=255, null=True, blank=False, verbose_name='Quarto/Compartimento')
    cama = models.CharField(max_length=255, null=True, blank=False, verbose_name='Cama')

    def __str__(self):
        return 'Quarto: {} / Cama: {}'.format(self.quarto, self.cama)


auditlog.register(NumeracaoCamas)


class AtribuicaoAlojamento(models.Model):
    class Meta:
        ordering = ['user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa']
        verbose_name = 'Gestão Alojamento - Atribuição de alojamento'
        verbose_name_plural = 'Gestão Alojamento - Atribuições de alojamentos'

    user = models.ForeignKey(User, related_name='pessoa_vinculada_alojamento', on_delete=models.CASCADE)
    alojamento = models.ForeignKey(NumeracaoCamas, related_name='alojamento_cama', on_delete=models.CASCADE)
    data_inicio = models.DateField(null=True, blank=False, verbose_name='Data de início')
    data_fim = models.DateField(null=True, blank=False, verbose_name='Data de fim')
    isolamento = models.BooleanField(null=True, verbose_name='Isolamento')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - ({}) - de {} a {}'.format(self.user, self.alojamento, self.data_inicio, self.data_fim)

    def clean(self):
        data_inicio = self.data_inicio
        data_fim = self.data_fim

        if data_inicio > data_fim:
            raise ValidationError("Data de início não pode ser maior que a Data de fim!")
        else:
            if AtribuicaoAlojamento.objects.exclude(id=self.id).filter(alojamento_id=self.alojamento_id).filter(
                    Q(data_inicio__gte=self.data_inicio, data_fim__lte=self.data_fim) |
                    Q(data_fim__gte=self.data_inicio, data_fim__lte=self.data_fim) |
                    Q(data_inicio__lte=self.data_fim, data_fim__gte=self.data_fim) |
                    Q(data_inicio__lte=self.data_inicio, data_fim__gte=self.data_inicio)
            ).exists():
                raise ValidationError("Essa cama já está atribuída nessas datas!")

            # if AtribuicaoAlojamento.objects.exclude(id=self.id).filter(alojamento_id=self.alojamento_id).filter(
            #         (Q(data_inicio__gte=self.data_inicio, data_fim__lte=self.data_fim) |
            #          Q(data_fim__gte=self.data_inicio, data_fim__lte=self.data_fim) |
            #          Q(data_inicio__lte=self.data_fim, data_fim__gte=self.data_fim) |
            #          Q(data_inicio__lte=self.data_inicio, data_fim__gte=self.data_inicio)) &
            #         (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
            #          Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
            #          Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
            #          Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            # ).exists():
            #     raise ValidationError("Essa cama já está atribuída nessas datas!")


auditlog.register(AtribuicaoAlojamento)


# Atas

class AtasReuniaoComando(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Ata da reunião do Comando'
        verbose_name_plural = 'Atas das reuniões do Comando'

    data = models.DateField(null=True, blank=False, verbose_name='Data')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    datas = models.FileField(upload_to='files_unidade_datas_importantes/', null=True, blank=True, verbose_name='Datas Importantes (pdf)')
    agenda = models.FileField(upload_to='files_unidade_agenda_agenda/', null=True, blank=True, verbose_name='Agenda (pdf)')
    ai_evo = models.FileField(upload_to='files_unidade_atas/', null=True, blank=True, verbose_name='Action Items Evolução (pdf)')
    ata = models.FileField(upload_to='files_unidade_atas/', null=True, blank=True, verbose_name='Ata da Reunião do Comando (pdf)')

    def __str__(self):
        return 'Reunião do Comando de {}'.format(self.data)


auditlog.register(AtasReuniaoComando)


class GestaoAlojamentoEdificios(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Gestão Alojamento - Edifício'
        verbose_name_plural = 'Gestão Alojamento - Edifícios'

    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    inoperacional = models.BooleanField(default=False, verbose_name='Inop')
    data_inoperacional = models.DateField(null=True, blank=True, verbose_name="Data")

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(GestaoAlojamentoEdificios)


def upload_planta_piso(instance, filename):
    """
    Guarda sempre em: mediafiles/img_plantas_unidade/
    e força extensão .png (mesmo que o upload venha com .jpg, etc.)
    """
    base_name = os.path.splitext(filename)[0]
    safe_name = slugify(base_name) or "planta"
    return f"img_plantas_unidade/{safe_name}.png"


class GestaoAlojamentoPiso(models.Model):
    PISO = (
        ("CAVE", "CAVE"),
        ("R/C", "R/C"),
        ("1º ANDAR", "1º ANDAR"),
        ("2º ANDAR", "2º ANDAR"),
    )

    class Meta:
        ordering = ['edificio', 'nome']
        verbose_name = 'Gestão Alojamento - Edifício - Piso'
        verbose_name_plural = 'Gestão Alojamento - Edifícios - Pisos'

    edificio = models.ForeignKey(
        "GestaoAlojamentoEdificios",
        null=True,
        blank=False,
        verbose_name='Edifício',
        on_delete=models.SET_NULL
    )

    nome = models.CharField(
        max_length=255,
        choices=PISO,
        null=True,
        blank=False,
        verbose_name='Nome'
    )

    inoperacional = models.BooleanField(default=False, verbose_name='Inop')
    data_inoperacional = models.DateField(null=True, blank=True, verbose_name="Data")

    # ✅ NOVO CAMPO: Planta do piso (vai ficar sempre PNG e 1280px largura)
    planta = models.ImageField(
        upload_to=upload_planta_piso,
        null=True,
        blank=True,
        verbose_name="Planta (1280px, PNG)"
    )

    def __str__(self):
        return f"{self.edificio} - {self.nome}"

    def clean(self):
        """
        Validação: garante que é uma imagem válida.
        (Não bloqueia JPG etc., porque nós vamos converter para PNG no save.)
        """
        super().clean()

        if self.planta and hasattr(self.planta, "file"):
            try:
                self.planta.file.seek(0)
                Image.open(self.planta.file).verify()
                self.planta.file.seek(0)
            except (UnidentifiedImageError, OSError):
                raise ValidationError({"planta": "O ficheiro enviado não é uma imagem válida."})

    def save(self, *args, **kwargs):
        """
        1) Guarda normal
        2) Se existir planta: converte para PNG + redimensiona para 1280px largura
        3) Volta a guardar o ficheiro já tratado
        """
        super().save(*args, **kwargs)

        if not self.planta:
            return

        # Abre a imagem a partir do storage
        try:
            self.planta.open("rb")
            img = Image.open(self.planta)
        except (UnidentifiedImageError, OSError):
            return  # se por algum motivo falhar aqui, não rebenta a app

        # ✅ Converte para RGBA (mantém transparências se existirem) e garante PNG
        img = img.convert("RGBA")

        # ✅ Força largura 1280 mantendo proporção
        target_width = 1280
        if img.width != target_width:
            ratio = target_width / float(img.width)
            target_height = int(img.height * ratio)
            img = img.resize((target_width, target_height), Image.LANCZOS)

        # ✅ Exporta para PNG em memória
        buffer = BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)

        # ✅ Define nome final consistente (podes ajustar como quiseres)
        edificio_str = slugify(str(self.edificio)) if self.edificio else "edificio"
        piso_str = slugify(str(self.nome)) if self.nome else "piso"
        final_name = f"img_plantas_unidade/{edificio_str}-{piso_str}-planta.png"

        # Se já existia ficheiro com outro nome, opcionalmente apaga-o
        # (para não acumular ficheiros)
        old_name = self.planta.name
        if old_name and old_name != final_name:
            try:
                storage = self.planta.storage
                if storage.exists(old_name):
                    storage.delete(old_name)
            except Exception:
                pass

        # ✅ Guarda o ficheiro tratado SEM loop infinito
        self.planta.save(final_name, ContentFile(buffer.getvalue()), save=False)
        super().save(update_fields=["planta"])


auditlog.register(GestaoAlojamentoPiso)


class GestaoAlojamentoDependencia(models.Model):
    class Meta:
        ordering = ['edificio_piso', 'nome']
        verbose_name = 'Gestão Alojamento - Edifício - Piso - Dependência'
        verbose_name_plural = 'Gestão Alojamento - Edifícios - Pisos - Dependências'

    edificio_piso = models.ForeignKey(GestaoAlojamentoPiso, null=True, blank=False, verbose_name='Edifício/Piso', on_delete=models.SET_NULL)
    nome = models.CharField(max_length=255, null=True, blank=False, verbose_name='Nome')
    inoperacional = models.BooleanField(default=False, verbose_name='Inop')
    data_inoperacional = models.DateField(null=True, blank=True, verbose_name="Data")

    def __str__(self):
        return '{} - {}'.format(self.edificio_piso, self.nome)


auditlog.register(GestaoAlojamentoDependencia)


class GestaoAlojamentoRecursos(models.Model):
    class Meta:
        ordering = ['edificio_piso_dependencia', 'nome', 'numero']
        verbose_name = 'Gestão Alojamento - Edifício - Piso - Dependência - Recurso'
        verbose_name_plural = 'Gestão Alojamento - Edifícios - Pisos - Dependências - Recursos'

    RECURSO = (
        ("Cama", "Cama"),
        ("Armário", "Armário"),
        ("Outro", "Outro"),
    )

    edificio_piso_dependencia = models.ForeignKey(
        GestaoAlojamentoDependencia,
        null=True,
        blank=False,
        verbose_name='Dependência',
        on_delete=models.SET_NULL,
    )

    nome = models.CharField(
        max_length=255,
        choices=RECURSO,
        null=True,
        blank=False,
        verbose_name='Tipo'
    )

    inoperacional = models.BooleanField(default=False, verbose_name='Inop')
    data_inoperacional = models.DateField(null=True, blank=True, verbose_name="Data")

    numero = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.nome} {self.numero}"


auditlog.register(GestaoAlojamentoRecursos)


class GestaoAlojamentoAtribuicao(models.Model):
    GENERO = (
        ("", ""),
        ("M", "M"),
        ("F", "F"),
    )

    class Meta:
        ordering = ['recurso', 'data_inicio']
        verbose_name = 'Gestão do Alojamento - Atribuição'
        verbose_name_plural = 'Gestão do Alojamento - Atribuições'

    permanente = models.BooleanField(
        default=False,
        verbose_name="Atribuição Permanente"
    )

    recurso = models.ForeignKey(
        "GestaoAlojamentoRecursos",
        related_name="atribuicoes",
        on_delete=models.CASCADE,
        verbose_name="Recurso"
    )

    pessoa_identificacao = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name="Identificação da Pessoa"
    )

    genero = models.TextField(
        null=True,
        choices=GENERO,
        blank=False,
        default="",
        verbose_name="Género"
    )

    data_inicio = models.DateField(null=True, blank=False, verbose_name="Início da Ocupação")
    data_fim = models.DateField(null=True, blank=True, verbose_name="Fim da Ocupação")
    responsavel_dependencia = models.BooleanField(default=False, verbose_name='Responsável pela dependência')
    observacoes = models.TextField(null=True, blank=True, default="", verbose_name="Observações")

    def __str__(self):
        return f"{self.recurso} - {self.pessoa_identificacao}"

    @property
    def ativo(self):
        """Recurso ocupado se permanente OU se a data estiver dentro do intervalo."""
        hoje = date.today()
        if self.permanente:
            return True
        if not self.data_inicio:
            return False
        return self.data_inicio <= hoje <= (self.data_fim or hoje)

    # -----------------------------
    # Helpers (intervalos)
    # -----------------------------
    def _intervalo_self(self):
        """
        Devolve (inicio, fim) da atribuição.
        - Permanente: fim = date.max
        - Temporária: fim = data_fim (se não houver, assume data_inicio)
        """
        ini = self.data_inicio
        if not ini:
            return None, None

        if self.permanente:
            return ini, date.max

        fim = self.data_fim or ini
        return ini, fim

    def _intervalo_other(self, other):
        ini = other.data_inicio
        if not ini:
            return None, None
        if other.permanente:
            return ini, date.max
        fim = other.data_fim or ini
        return ini, fim

    def _fmt_periodo(self, ini, fim, permanente=False):
        if not ini:
            return "—"
        if permanente or fim == date.max:
            return f"{ini.strftime('%d/%m/%Y')} a -----"
        return f"{ini.strftime('%d/%m/%Y')} a {fim.strftime('%d/%m/%Y')}"

    def _overlap(self, a_ini, a_fim, b_ini, b_fim):
        if not all([a_ini, a_fim, b_ini, b_fim]):
            return False
        return a_ini <= b_fim and b_ini <= a_fim

    # 🔥🔥🔥 VALIDAÇÃO FINAL + REGRA DE OURO 🔥🔥🔥
    def clean(self):
        # Se ainda não tem recurso (form.save(commit=False)), não validar ainda
        if not self.recurso_id:
            return

        # Regras base
        if not self.data_inicio:
            raise ValidationError({"data_inicio": ["A data de início é obrigatória."]})

        genero = (self.genero or "").strip()
        if genero not in ("M", "F"):
            raise ValidationError({"genero": ["Tem de indicar o género (M ou F)."]})

        # Não permitir data_fim < data_inicio (quando não é permanente)
        if not self.permanente:
            if not self.data_fim:
                raise ValidationError({"data_fim": ["A data de fim é obrigatória se não for permanente."]})
            if self.data_fim < self.data_inicio:
                raise ValidationError({"data_fim": ["A data de fim não pode ser anterior ao início."]})
        else:
            # permanente -> data_fim deve ser None
            self.data_fim = None

        # -----------------------------
        # 1) Bloqueio normal de overlap no MESMO RECURSO (o que já tinhas)
        # -----------------------------
        outras_mesmo_recurso = self.recurso.atribuicoes.exclude(id=self.id)

        for a in outras_mesmo_recurso:
            if a.permanente:
                raise ValidationError({"__all__": ["Este recurso tem uma atribuição permanente ativa."]})

            if self.permanente and (a.data_fim is None or a.data_fim >= self.data_inicio):
                raise ValidationError({"__all__": ["Não pode definir como permanente, há ocupações existentes."]})

            # overlap simples no mesmo recurso
            a_ini, a_fim = self._intervalo_other(a)
            s_ini, s_fim = self._intervalo_self()
            if self._overlap(s_ini, s_fim, a_ini, a_fim):
                raise ValidationError({
                    "__all__": [
                        "Este recurso já está atribuído entre "
                        f"{a_ini.strftime('%d/%m/%Y')} e "
                        f"{(a_fim.strftime('%d/%m/%Y') if a_fim != date.max else '-----')}."
                    ]
                })

        # -----------------------------
        # 2) ✅ REGRA DE OURO (por DEPENDÊNCIA)
        #     Na mesma dependência não pode existir overlap M vs F
        # -----------------------------
        dep = getattr(self.recurso, "edificio_piso_dependencia", None)
        if not dep:
            return  # sem dependência associada, não dá para aplicar regra

        s_ini, s_fim = self._intervalo_self()
        if not s_ini or not s_fim:
            return

        # Buscar atribuições de TODOS os recursos da mesma dependência
        # Pré-filtro DB para reduzir resultados: (inicio <= s_fim) e (fim >= s_ini OU permanente)
        qs = (
            GestaoAlojamentoAtribuicao.objects
            .filter(recurso__edificio_piso_dependencia=dep)
            .exclude(id=self.id)
            .filter(
                data_inicio__isnull=False,
                data_inicio__lte=s_fim
            )
            .filter(
                Q(permanente=True) |
                Q(data_fim__isnull=True) |
                Q(data_fim__gte=s_ini)
            )
        )

        for other in qs.select_related("recurso"):
            other_genero = (other.genero or "").strip()
            if other_genero not in ("M", "F"):
                continue  # se houver lixo antigo, ignora para não bloquear tudo

            # Só interessa se for género diferente
            if other_genero == genero:
                continue

            o_ini, o_fim = self._intervalo_other(other)
            if not self._overlap(s_ini, s_fim, o_ini, o_fim):
                continue

            # CONFLITO!
            periodo_self = self._fmt_periodo(s_ini, s_fim, self.permanente)
            periodo_other = self._fmt_periodo(o_ini, o_fim, other.permanente)

            raise ValidationError({
                "genero": [
                    "REGRA DE OURO: Nesta dependência não pode existir ocupação M e F em simultâneo.\n"
                    f"Conflito detetado na dependência '{dep.nome}'.\n"
                    f"Já existe ocupação do género '{other_genero}' no período {periodo_other} "
                    f"(Recurso: {other.recurso}).\n"
                    f"A atribuição que está a tentar criar/editar é género '{genero}' no período {periodo_self}."
                ]
            })


auditlog.register(GestaoAlojamentoAtribuicao)


class GestaoAlojamentoPrivilegio(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Privilégio de Atribuição'
        verbose_name_plural = 'Privilégios de Atribuição'

    nome = models.CharField(max_length=255, verbose_name="Nome do Grupo")
    edificios = models.ManyToManyField(
        GestaoAlojamentoEdificios,
        blank=True,  # para poderes gravar sem nenhum edifício (se quiseres)
        verbose_name="Edifícios Associados"
    )

    def __str__(self):
        return self.nome


auditlog.register(GestaoAlojamentoPrivilegio)


class GestaoAlojamentoPrivilegioPessoas(models.Model):
    class Meta:
        ordering = ['privilegio', 'id']
        verbose_name = 'Gestão do Alojamento - Atribuição de Pessoas ao Privilégio'
        verbose_name_plural = 'Gestão do Alojamento - Atribuições de Pessoas aos Privilégios'

    privilegio = models.ForeignKey(
        GestaoAlojamentoPrivilegio,
        null=True,
        on_delete=models.CASCADE,
        verbose_name="Grupo de Privilégio"
    )

    pessoas = models.ManyToManyField(
        PessoaVinculada,
        blank=True,  # para permitir zero pessoas (e depois ires adicionando)
        verbose_name="Pessoas com Acesso"
    )

    def __str__(self):
        return f"{self.privilegio} — {self.pessoas.count()} pessoas"


auditlog.register(GestaoAlojamentoPrivilegioPessoas)


class GestaoAlojamentoDependenciaOrdemTrabalho(models.Model):
    class Meta:
        ordering = ['dependencia', 'data_abertura']
        verbose_name = 'Gestão do Alojamento - Informação / Ordem de Trabalho'
        verbose_name_plural = 'Gestão do Alojamento - Informações / Ordens de Trabalho'

    dependencia = models.ForeignKey(GestaoAlojamentoDependencia, null=True, on_delete=models.SET_NULL, verbose_name="Dependência")
    data_abertura = models.DateField(null=True, blank=False, verbose_name="Data da abertura")
    descricao = models.TextField(null=True, blank=True, default="", verbose_name="Descrição")
    nr_ordem_trabalho = models.TextField(null=True, blank=True, default="", verbose_name="N.º Ordem de Trabalho (se aplicável)")
    nr_gesdoc = models.TextField(null=True, blank=True, default="", verbose_name="N.º GesDoc (se aplicável)")
    data_gesdoc = models.DateField(null=True, blank=True, verbose_name="Data GesDoc")
    fechado = models.BooleanField(default=False, verbose_name='Fechado')
    data_fecho = models.DateField(null=True, blank=True, verbose_name="Data de fecho")
    observacoes = models.TextField(null=True, blank=True, default="", verbose_name="Observações")

    def __str__(self):
        return '{} [{}] - {}'.format(self.dependencia, self.data_abertura, self.descricao)


auditlog.register(GestaoAlojamentoDependenciaOrdemTrabalho)


class GestaoAlojamentoPlantaMarcacao(models.Model):
    """
    Guarda a posição (x,y) de um item (Dependência ou Recurso) em cima da planta do Piso.
    x/y são percentagens (0..100) relativas ao container da imagem.
    """

    TIPO_ITEM = (
        ("DEP", "Dependência"),
        ("REC", "Recurso"),
    )

    class Meta:
        ordering = ["tipo_item", "id"]
        verbose_name = "Gestão Alojamento - Planta - Marcação"
        verbose_name_plural = "Gestão Alojamento - Planta - Marcações"
        unique_together = ("piso", "tipo_item", "dependencia", "recurso")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    piso = models.ForeignKey(
        "GestaoAlojamentoPiso",
        on_delete=models.CASCADE,
        related_name="marcacoes_planta",
        verbose_name="Piso"
    )

    tipo_item = models.CharField(max_length=3, choices=TIPO_ITEM)

    dependencia = models.ForeignKey(
        "GestaoAlojamentoDependencia",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="marcacoes_planta",
        verbose_name="Dependência"
    )

    recurso = models.ForeignKey(
        "GestaoAlojamentoRecursos",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="marcacoes_planta",
        verbose_name="Recurso"
    )

    # percentagens (0..100)
    x = models.FloatField(default=0)  # left %
    y = models.FloatField(default=0)  # top %

    # opcional: para sobreposições (camadas)
    z = models.PositiveIntegerField(default=10)

    def clean(self):
        # coerência item
        if self.tipo_item == "DEP":
            if not self.dependencia_id or self.recurso_id:
                raise ValidationError("Marcação DEP tem de ter dependencia e não pode ter recurso.")
            # garantir que a dependencia pertence ao piso
            if self.dependencia and self.dependencia.edificio_piso_id != self.piso_id:
                raise ValidationError("A dependência não pertence a este piso.")
        elif self.tipo_item == "REC":
            if not self.recurso_id or self.dependencia_id:
                raise ValidationError("Marcação REC tem de ter recurso e não pode ter dependencia.")
            # garantir que o recurso pertence ao piso (via dependencia)
            if self.recurso and self.recurso.edificio_piso_dependencia:
                dep = self.recurso.edificio_piso_dependencia
                if dep.edificio_piso_id != self.piso_id:
                    raise ValidationError("O recurso não pertence a este piso.")
        else:
            raise ValidationError("Tipo inválido.")

        # limites
        if not (0 <= self.x <= 100) or not (0 <= self.y <= 100):
            raise ValidationError("Coordenadas fora dos limites (0..100).")

    def __str__(self):
        if self.tipo_item == "DEP" and self.dependencia:
            return f"{self.piso} - DEP - {self.dependencia.nome}"
        if self.tipo_item == "REC" and self.recurso:
            return f"{self.piso} - REC - {self.recurso}"
        return f"{self.piso} - Marcação"


# Gestão do Parque Informático


class LocaisAtribuicao(models.Model):
    class Meta:
        ordering = ['local']
        verbose_name = 'Material Informático - Local'
        verbose_name_plural = 'Material Informático - Local'
        constraints = [
            models.UniqueConstraint(
                models.functions.Lower('local'),
                name='unique_local_atribuicao_lower'
            )
        ]

    local = models.CharField(
        max_length=255,
        verbose_name='Local',
        unique=False,  # ⚠️ deixamos False porque usamos constraint
        null=True,
        blank=False
    )

    def __str__(self):
        return self.local


auditlog.register(LocaisAtribuicao)


class MaterialInformatico(models.Model):
    TIPO_PI = (
        ("DESKTOP", "DESKTOP"),
        ("SERVIDOR", "SERVIDOR"),
        ("PORTÁTIL", "PORTÁTIL"),
        ("MONITOR", "MONITOR"),
        ("PROJETOR", "PROJETOR"),
        ("IMPRESSORA", "IMPRESSORA"),
        ("SCAN", "SCAN"),
        ("UPS", "UPS"),
        ("SWITCH", "SWITCH"),
        ("ROUTER", "ROUTER"),
        ("ACCESS POINT", "ACCESS POINT"),
        ("OUTRO", "OUTRO"),
    )

    ESTADO_PI = (
        ("OP", "OP"),
        ("INOP", "INOP"),
    )

    SITUACAO_ATUAL_PI = (
        ("EM USO", "EM USO"),
        ("EM RESERVA", "EM RESERVA"),
        ("EM REPARAÇÃO", "EM REPARAÇÃO"),
        ("PARA ABATE", "PARA ABATE"),
        ("COM PROPOSTA DE ABATE", "COM PROPOSTA DE ABATE"),
        ("ABATIDO", "ABATIDO"),
        ("DESTRUÍDO", "DESTRUÍDO"),
        ("OUTRO", "OUTRO"),
    )

    class Meta:
        ordering = ['tipo']
        verbose_name = 'Material Informático'
        verbose_name_plural = 'Material Informático'

    tipo = models.CharField(max_length=255, choices=TIPO_PI, null=True, blank=True, verbose_name='Tipo')
    estado = models.CharField(max_length=255, choices=ESTADO_PI, null=True, blank=True, verbose_name='Estado')
    situacao_atual = models.CharField(max_length=255, choices=SITUACAO_ATUAL_PI, null=True, blank=True, verbose_name='Situação Atual')
    quantidade = models.PositiveIntegerField(null=True, blank=True, verbose_name='Quantidade')
    marca = models.CharField(max_length=255, null=True, blank=True, verbose_name='Marca')
    modelo = models.CharField(max_length=255, null=True, blank=True, verbose_name='Modelo')
    sn = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º de Série')
    ram = models.CharField(max_length=255, null=True, blank=True, verbose_name='RAM')
    processador = models.CharField(max_length=255, null=True, blank=True, verbose_name='Processador')
    disco_1 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Disco 1')
    disco_2 = models.CharField(max_length=255, null=True, blank=True, verbose_name='Disco 2')
    carga = models.BooleanField(default=False, verbose_name='À Carga')
    data_aumento = models.DateField(null=True, blank=True, verbose_name='Data de Aumento')
    nr_proposta_abate = models.CharField(max_length=255, null=True, blank=True, verbose_name='N.º da Proposta de Abate')
    data_proposta_abate = models.DateField(null=True, blank=True, verbose_name='Data da Proposta de Abate')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {}/{} - S/N: {}'.format(self.tipo, self.marca, self.modelo, self.sn)


auditlog.register(MaterialInformatico)


class DistribuicaoMaterialInformatico(models.Model):
    class Meta:
        ordering = ['local_atribuicao']
        verbose_name = 'Material Informático - Distribuição'
        verbose_name_plural = 'Material Informático - Distribuição'

    material = models.ForeignKey(MaterialInformatico, null=True, blank=True, verbose_name='Material', on_delete=models.CASCADE)
    local_atribuicao = models.ForeignKey(LocaisAtribuicao, null=True, blank=True, verbose_name='Local/Função - Atribuição', on_delete=models.SET_NULL)
    pessoa_atribuicao = models.ForeignKey(PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Pessoa - Atribuição")
    data_atribuicao = models.DateField(null=True, blank=True, verbose_name='Data da Atribuição')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')
    em_falta = models.BooleanField(default=False, verbose_name='Em falta')

    def __str__(self):
        return '{} [{}] {} - {}'.format(self.material, self.data_atribuicao, self.local_atribuicao, self.pessoa_atribuicao)


auditlog.register(DistribuicaoMaterialInformatico)


class GuiaEntrega(models.Model):
    class Meta:
        verbose_name = "Guia de Entrega"
        verbose_name_plural = "Guias de Entrega"
        ordering = ["-ano", "-numero_seq", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["ano", "numero_seq"], name="uniq_guia_entrega_numero_por_ano"),
        ]

    ano = models.PositiveIntegerField(verbose_name="Ano", default=timezone.now().year)
    numero_seq = models.PositiveIntegerField(verbose_name="Número (sequencial do ano)")
    arquivado = models.BooleanField(default=False, verbose_name="Arquivado")

    pessoa = models.ForeignKey(
        PessoaVinculada,  # ✅ agora é o model real
        on_delete=models.PROTECT,
        related_name="guias_entrega",
        verbose_name="Pessoa"
    )

    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="guias_entrega_criadas",
        verbose_name="Criado por"
    )

    criado_em = models.DateTimeField(default=timezone.now, verbose_name="Criado em")
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name="Observações")

    @property
    def numero_formatado(self) -> str:
        return f"{self.numero_seq:02d}/{self.ano}"

    def __str__(self):
        return self.numero_formatado
        return base or "Item"


auditlog.register(GuiaEntrega)


class GuiaEntregaItem(models.Model):
    class Meta:
        verbose_name = "Guia de Entrega - Item"
        verbose_name_plural = "Guias de Entrega - Itens"
        ordering = ["id"]

    guia = models.ForeignKey(
        GuiaEntrega,
        on_delete=models.CASCADE,
        related_name="itens",
        verbose_name="Guia"
    )

    distribuicao = models.OneToOneField(
        "unidade.DistribuicaoMaterialInformatico",
        on_delete=models.PROTECT,
        related_name="guia_item",
        verbose_name="Distribuição"
    )

    def __str__(self):
        return f"{self.guia.numero_formatado} - {self.distribuicao_id}"
        return base or "Item"


auditlog.register(GuiaEntregaItem)


class GuiaEntregaArquivo(models.Model):
    class Meta:
        verbose_name = "Guia de Entrega - Arquivo"
        verbose_name_plural = "Guias de Entrega - Arquivo"
        ordering = ["-arquivado_em", "-id"]

    guia = models.OneToOneField(
        "unidade.GuiaEntrega",
        on_delete=models.PROTECT,
        related_name="arquivo",
        verbose_name="Guia"
    )

    arquivado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="guias_entrega_arquivadas",
        verbose_name="Arquivado por"
    )
    arquivado_em = models.DateTimeField(default=timezone.now, verbose_name="Arquivado em")

    numero_formatado = models.CharField(max_length=20, verbose_name="Número (texto)")
    data_guia = models.CharField(max_length=20, verbose_name="Data (texto)")
    pessoa_texto = models.CharField(max_length=255, verbose_name="Pessoa (texto)")
    local_texto = models.CharField(max_length=255, null=True, blank=True, verbose_name="Local (texto)")

    # Observação geral da guia (não das linhas)
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name="Observações (texto)")

    def __str__(self):
        return f"{self.numero_formatado} (Arquivo)"
        return base or "Item"


auditlog.register(GuiaEntregaArquivo)


class GuiaEntregaArquivoItem(models.Model):
    class Meta:
        verbose_name = "Guia de Entrega - Arquivo - Item"
        verbose_name_plural = "Guias de Entrega - Arquivo - Itens"
        ordering = ["id"]

    arquivo = models.ForeignKey(
        GuiaEntregaArquivo,
        on_delete=models.CASCADE,
        related_name="itens",
        verbose_name="Arquivo"
    )

    tipo = models.CharField(max_length=120, blank=True, default="", verbose_name="Tipo")
    marca = models.CharField(max_length=120, blank=True, default="", verbose_name="Marca")
    modelo = models.CharField(max_length=120, blank=True, default="", verbose_name="Modelo")
    sn = models.CharField(max_length=120, blank=True, default="", verbose_name="S/N")

    qtd = models.PositiveIntegerField(default=1, verbose_name="Qtd.")
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name="Observações (item)")

    def __str__(self):
        mm = " / ".join([x for x in [self.marca, self.modelo] if x]).strip()
        base = (self.tipo or "").strip()
        if mm:
            base = f"{base} — {mm}" if base else mm
        if self.sn:
            base = f"{base} (S/N: {self.sn})" if base else f"S/N: {self.sn}"
        return base or "Item"


auditlog.register(GuiaEntregaArquivoItem)


TIPOS_MANUTENCAO_PI = (
    ("PREVENTIVA", "Preventiva"),
    ("LIMPEZA", "Limpeza"),
    ("SUBSTITUICAO", "Substituição de peça"),
    ("SOFTWARE", "Software / Atualizações"),
    ("REINSTALACAO", "Formatação / Reinstalação"),
    ("UPGRADE", "Upgrade de hardware"),
    ("CORRETIVA", "Corretiva / Reparação"),
    ("DIAGNOSTICO", "Diagnóstico"),
    ("GARANTIA", "Garantia / Reparação externa"),
    ("OUTRA", "Outra"),
)


class PlanoManutencaoMaterialInformatico(models.Model):
    """Plano de manutenção de um material: repete-se a cada N meses (ou uma só vez).

    A próxima data é sempre a da última execução + periodicidade (ou a data da 1.ª manutenção, se ainda não houve
    nenhuma). Passada essa data sem execução, o plano fica em atraso. Um material pode ter vários planos.
    """
    DIAS_A_VENCER = 30

    class Meta:
        verbose_name = "Material Informático - Plano de manutenção"
        verbose_name_plural = "Material Informático - Planos de manutenção"
        ordering = ["data_proxima", "material__tipo", "designacao"]

    material = models.ForeignKey(MaterialInformatico, on_delete=models.CASCADE, related_name="planos_manutencao", verbose_name="Material")
    designacao = models.CharField(max_length=150, verbose_name="Designação")
    tipo = models.CharField(max_length=20, choices=TIPOS_MANUTENCAO_PI, default="PREVENTIVA", verbose_name="Tipo")
    periodicidade_meses = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Repetir a cada (meses)",
        help_text="Deixe vazio para uma manutenção única.",
    )
    data_primeira = models.DateField(verbose_name="Data da 1.ª manutenção")
    tecnico = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="planos_manutencao_pi", verbose_name="Técnico responsável",
    )
    observacoes = models.TextField(blank=True, default="", verbose_name="Observações")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_ultima = models.DateField(null=True, blank=True, editable=False, verbose_name="Última execução")
    data_proxima = models.DateField(null=True, blank=True, editable=False, verbose_name="Próxima manutenção")
    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="planos_manutencao_pi_criados", verbose_name="Criado por",
    )
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    def calcular_datas(self):
        from dateutil.relativedelta import relativedelta
        self.data_ultima = self.execucoes.aggregate(m=models.Max("data"))["m"] if self.pk else None
        if self.data_ultima is None:
            self.data_proxima = self.data_primeira
        elif self.periodicidade_meses:
            self.data_proxima = self.data_ultima + relativedelta(months=self.periodicidade_meses)
        else:
            self.data_proxima = None  # manutenção única já feita

    def save(self, *args, **kwargs):
        self.calcular_datas()
        super().save(*args, **kwargs)

    def atualizar_datas(self):
        self.calcular_datas()
        super().save(update_fields=["data_ultima", "data_proxima"])

    @property
    def situacao(self):
        """inativo | concluido | atraso | a_vencer | em_dia"""
        if not self.ativo:
            return "inativo"
        if self.data_proxima is None:
            return "concluido"
        hoje = timezone.localdate()
        if self.data_proxima < hoje:
            return "atraso"
        if (self.data_proxima - hoje).days <= self.DIAS_A_VENCER:
            return "a_vencer"
        return "em_dia"

    @property
    def dias_para_proxima(self):
        return (self.data_proxima - timezone.localdate()).days if self.data_proxima else None

    @property
    def dias_em_atraso(self):
        d = self.dias_para_proxima
        return -d if d is not None and d < 0 else 0

    @property
    def periodicidade_texto(self):
        p = self.periodicidade_meses
        if not p:
            return "Única"
        if p % 12 == 0:
            anos = p // 12
            return "Anual" if anos == 1 else f"A cada {anos} anos"
        return "Mensal" if p == 1 else f"A cada {p} meses"

    def __str__(self):
        return f"{self.designacao} ({self.periodicidade_texto}) - {self.material}"


auditlog.register(PlanoManutencaoMaterialInformatico)


class IntervencaoMaterialInformatico(models.Model):
    """Intervenção feita num material: execução de um plano de manutenção ou intervenção inopinada (sem plano)."""

    class Meta:
        verbose_name = "Material Informático - Intervenção"
        verbose_name_plural = "Material Informático - Intervenções"
        ordering = ["-data", "-id"]

    material = models.ForeignKey(MaterialInformatico, on_delete=models.CASCADE, related_name="intervencoes", verbose_name="Material")
    plano = models.ForeignKey(
        PlanoManutencaoMaterialInformatico, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="execucoes", verbose_name="Plano de manutenção",
    )
    tipo = models.CharField(max_length=20, choices=TIPOS_MANUTENCAO_PI, default="CORRETIVA", verbose_name="Tipo")
    titulo = models.CharField(max_length=200, verbose_name="Assunto")
    data = models.DateField(verbose_name="Data")
    descricao = models.TextField(blank=True, default="", verbose_name="Trabalho realizado")
    tecnico = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="intervencoes_pi", verbose_name="Técnico",
    )
    entidade_externa = models.CharField(max_length=255, blank=True, default="", verbose_name="Entidade externa")
    ticket = models.ForeignKey(
        "TicketInformatica", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="intervencoes", verbose_name="Ticket",
    )
    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="intervencoes_pi_criadas", verbose_name="Criado por",
    )
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    @property
    def inopinada(self):
        return self.plano_id is None

    def _atualizar_planos(self, *planos_ids):
        for plano in PlanoManutencaoMaterialInformatico.objects.filter(pk__in=[p for p in planos_ids if p]):
            plano.atualizar_datas()

    def save(self, *args, **kwargs):
        anterior = type(self).objects.filter(pk=self.pk).values_list("plano_id", flat=True).first() if self.pk else None
        super().save(*args, **kwargs)
        self._atualizar_planos(self.plano_id, anterior)

    def delete(self, *args, **kwargs):
        plano_id = self.plano_id
        resultado = super().delete(*args, **kwargs)
        self._atualizar_planos(plano_id)
        return resultado

    def __str__(self):
        return f"{self.data:%d/%m/%Y} - {self.titulo} - {self.material}"


auditlog.register(IntervencaoMaterialInformatico)


# Reunião do Comando - NOVO 2026

class ReuniaoComandoGrupos(models.Model):
    class Meta:
        ordering = ['ordem']
        verbose_name = 'Reunião do Comando - Grupo'
        verbose_name_plural = 'Reunião do Comando - Grupos'

    nome = models.CharField(max_length=50, null=True, blank=False, verbose_name="Nome")
    abreviatura = models.CharField(max_length=20, null=True, blank=False, verbose_name="Abreviatura")
    ordem = models.PositiveIntegerField(null=True, blank=False, unique=True, verbose_name='Ordenação')
    cmdt_consideracoes_finais = models.BooleanField(default=False, verbose_name='Comandante / Considerações Finais')
    consideracoes_finais = models.BooleanField(default=False, verbose_name='Considerações Finais')

    def __str__(self):
        return '[{}] {}'.format(self.ordem, self.nome)


auditlog.register(ReuniaoComandoGrupos)


class ReuniaoComandoGruposPessoas(models.Model):
    grupo = models.ForeignKey(
        ReuniaoComandoGrupos,
        on_delete=models.SET_NULL,
        null=True,
        related_name="pessoas_grupo"
    )

    pessoas = models.ManyToManyField(
        PessoaVinculada,
        related_name="grupos_reuniao"
    )

    def __str__(self):
        return f"{self.grupo} — {self.pessoas.count()} pessoas"


auditlog.register(ReuniaoComandoGruposPessoas)


class ReuniaoComando(models.Model):
    class Meta:
        ordering = ['-data_hora_inicio']
        verbose_name = 'Reunião do Comando'
        verbose_name_plural = 'Reuniões do Comando'

    numero = models.PositiveIntegerField(
        null=True,
        blank=False,
        verbose_name='Número da Ata'
    )

    data_hora_inicio = models.DateTimeField(
        null=True,
        blank=False,
        verbose_name="Data/Hora início"
    )

    data_hora_fim = models.DateTimeField(
        null=True,
        blank=False,
        verbose_name="Data/Hora fim"
    )

    ata = models.FileField(
        upload_to='files_atas_reunioes_comando/',
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Ata {self.numero} - {self.data_hora_inicio}"


auditlog.register(ReuniaoComando)


class ReuniaoComandoParticipante(models.Model):
    class Meta:
        verbose_name = 'Reunião do Comando - Participante'
        verbose_name_plural = 'Reuniões do Comando - Participantes'

    reuniao = models.ForeignKey('ReuniaoComando', on_delete=models.CASCADE)
    grupo = models.ForeignKey(ReuniaoComandoGrupos, on_delete=models.CASCADE)
    pessoa = models.ForeignKey(PessoaVinculada, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.reuniao.numero} - {self.grupo.abreviatura} - {self.pessoa.nim_posto_forma_arma_nome_completo}"


auditlog.register(ReuniaoComandoParticipante)


class ReuniaoComandoAgenda(models.Model):
    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Reunião do Comando - Ata - Agenda'
        verbose_name_plural = 'Reuniões do Comando - Ata - Agenda'

    reuniao_comando = models.ForeignKey(ReuniaoComando, null=True, on_delete=models.SET_NULL, verbose_name="Reunião do Comando")
    item = models.CharField(max_length=255, verbose_name="Item")
    ordem = models.PositiveIntegerField(default=0, verbose_name="Ordem")


auditlog.register(ReuniaoComandoAgenda)


class ReuniaoComandoAtaItem(models.Model):
    TIPO_CHOICES = [
        ("grupo", "Grupo"),
        ("cf", "Considerações Finais"),
        ("cmdt_cf", "Cmdt Considerações Finais"),
    ]

    class Meta:
        ordering = ["id"]
        verbose_name = "Reunião do Comando - Ata - Item"
        verbose_name_plural = "Reuniões do Comando - Ata - Itens"

    reuniao_comando = models.ForeignKey(
        ReuniaoComando,
        on_delete=models.CASCADE
    )

    grupo = models.ForeignKey(
        ReuniaoComandoGrupos,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    tipo = models.CharField(
        max_length=10,
        choices=TIPO_CHOICES,
        default="grupo"
    )

    item = models.CharField(
        max_length=1000
    )

    def __str__(self):
        return self.item


auditlog.register(ReuniaoComandoAtaItem)


class ReuniaoComandoAtaSubitem(models.Model):
    class Meta:
        ordering = ["id"]
        verbose_name = "Reunião do Comando - Ata - Subitem"
        verbose_name_plural = "Reuniões do Comando - Ata - Subitens"

    item = models.ForeignKey(
        ReuniaoComandoAtaItem,
        on_delete=models.CASCADE,
        related_name="subitens"
    )

    subitem = models.CharField(
        max_length=2000
    )

    def __str__(self):
        return self.subitem


# Datas Relevantes (Gestão SOIS)

class DatasRelevantes(models.Model):
    class Meta:
        ordering = ['data']
        verbose_name = 'SOIS - Data Relevante'
        verbose_name_plural = 'SOIS - Datas Relevantes'

    data = models.DateField(null=True, blank=False, verbose_name='Data')
    evento = models.CharField(max_length=255, null=True, blank=False, verbose_name="Evento")
    descricao = models.CharField(max_length=255, null=True, blank=False, verbose_name="Descrição (se necessário)")

    def __str__(self):
        return '{} - {} - {}'.format(self.data, self.evento, self.descricao)


auditlog.register(DatasRelevantes)


class AtividadesPendentes(models.Model):
    ORIGEM_CHOICES = (
        ('Reunião Comando', 'Reunião Comando'),
        ('Revista Unidade', 'Revista Unidade'),
        ('Outras situações', 'Outras situações'),
    )

    PRIORIDADE_CHOICES = (
        (1, '1'),
        (2, '2'),
        (3, '3'),
    )

    class Meta:
        ordering = ['-data', '-numero']
        verbose_name = 'Unidade - Atividade Pendente'
        verbose_name_plural = 'Unidade - Atividades Pendentes'

    numero = models.PositiveIntegerField(null=True, blank=False, verbose_name='Número')
    origem = models.CharField(max_length=255, choices=ORIGEM_CHOICES, null=True, blank=False, verbose_name="Origem")
    data = models.DateField(null=True, blank=False, verbose_name='Data')
    data_limite = models.DateField(null=True, blank=True, verbose_name='Data limite execução')
    designacao = models.CharField(max_length=255, null=True, blank=False, verbose_name="Designação")
    prioridade = models.PositiveSmallIntegerField(
        choices=PRIORIDADE_CHOICES,
        default=3,
        null=False,
        blank=False,
        verbose_name='Prioridade'
    )
    intensao_do_cmdt = models.TextField(null=True, blank=True, default="", verbose_name="Intenção do Comandante")
    grupo_atribuicao = models.ManyToManyField(ReuniaoComandoGrupos, blank=False, verbose_name="Grupo(s) - Atribuição")
    pessoa_atribuicao = models.ForeignKey(PessoaVinculada, null=True, blank=False, on_delete=models.SET_NULL, verbose_name="Pessoa - Atribuição")
    concluido = models.BooleanField(default=False, verbose_name='Fechado/Concluído')
    data_fechado = models.DateField(null=True, blank=True, verbose_name='Data de fecho/conclusão')
    observacoes = models.CharField(max_length=255, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {} - {}'.format(self.numero, self.data, self.designacao)


auditlog.register(AtividadesPendentes)


class AtividadesPendentesAtualizacoes(models.Model):
    class Meta:
        ordering = ['-data', '-id']
        verbose_name = 'Unidade - Atividades Pendentes - Atualização'
        verbose_name_plural = 'Unidade - Atividades Pendentes - Atualizações'

    atividade_pendente = models.ForeignKey(
        AtividadesPendentes,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='atualizacoes',
        verbose_name="Atividade Pendente"
    )

    data = models.DateField(null=True, blank=False, verbose_name='Data')
    atualizacao = models.CharField(max_length=255, null=True, blank=False, verbose_name="Atualização")

    efetuado_por_user = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='atividades_pendentes_atualizacoes',
        verbose_name='Efetuado por (user)'
    )

    date_stamp = models.DateTimeField(
        auto_now=True,
        verbose_name='Data/Hora registo'
    )

    def __str__(self):
        return '[{}] {} - {}'.format(self.atividade_pendente, self.data, self.atualizacao)


auditlog.register(AtividadesPendentesAtualizacoes)


class ReuniaoComandoAtividadePendente(models.Model):
    class Meta:
        ordering = ['atividade_pendente__numero', 'atividade_pendente__data']
        verbose_name = 'Reunião do Comando - Atividade Pendente'
        verbose_name_plural = 'Reunião do Comando - Atividades Pendentes'
        unique_together = ('reuniao', 'atividade_pendente')

    reuniao = models.ForeignKey(
        ReuniaoComando,
        on_delete=models.CASCADE,
        related_name='atividades_pendentes_reuniao'
    )

    atividade_pendente = models.ForeignKey(
        AtividadesPendentes,
        on_delete=models.CASCADE,
        related_name='reunioes_comando'
    )

    def __str__(self):
        if self.atividade_pendente and self.atividade_pendente.data:
            return f"Ata {self.reuniao.numero} - AP {self.atividade_pendente.numero:02d}/{str(self.atividade_pendente.data.year)[-2:]}"
        return f"Ata {self.reuniao.numero} - AP"


auditlog.register(ReuniaoComandoAtividadePendente)


class ReuniaoComandoPlanoManutencao(models.Model):
    class Meta:
        ordering = ['plano_manutencao__data_inicio', 'plano_manutencao__plano__designacao']
        verbose_name = 'Reunião do Comando - Plano de Manutenção'
        verbose_name_plural = 'Reunião do Comando - Planos de Manutenção'
        unique_together = ('reuniao', 'plano_manutencao')

    reuniao = models.ForeignKey(
        ReuniaoComando,
        on_delete=models.CASCADE,
        related_name='planos_manutencao_reuniao'
    )

    plano_manutencao = models.ForeignKey(
        'PlanoGeralManutencaoUnidadePlaneamento',
        on_delete=models.CASCADE,
        related_name='reunioes_comando'
    )

    def __str__(self):
        return f"Ata {self.reuniao.numero} - PGMUn {self.plano_manutencao.id}"


auditlog.register(ReuniaoComandoPlanoManutencao)


# =========================================================
# Gestão de Eventos e Tarefas
# =========================================================

class GestaoEventosTarefasGrupos(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Gestão Eventos e Tarefas - Secção/Grupo'
        verbose_name_plural = 'Gestão Eventos e Tarefas - Secções/Grupos'

    nome = models.CharField(
        max_length=150,
        null=True,
        blank=False,
        verbose_name="Nome do Grupo"
    )

    def __str__(self):
        return f"{self.nome}"


auditlog.register(GestaoEventosTarefasGrupos)


class GestaoEventosTarefasGruposPessoas(models.Model):
    class Meta:
        ordering = ['grupo__nome', 'id']
        verbose_name = 'Gestão Eventos e Tarefas - Grupo - Pessoas'
        verbose_name_plural = 'Gestão Eventos e Tarefas - Grupos - Pessoas'

    grupo = models.ForeignKey(
        GestaoEventosTarefasGrupos,
        on_delete=models.SET_NULL,
        null=True,
        related_name="pessoas_grupo",
        verbose_name="Secção/Grupo"
    )

    pessoas = models.ManyToManyField(
        PessoaVinculada,
        related_name="grupos_gestao_eventos_tarefas",
        verbose_name="Pessoas"
    )

    def __str__(self):
        return f"{self.grupo} — {self.pessoas.count()} pessoas"


auditlog.register(GestaoEventosTarefasGruposPessoas)


class GestaoEventosTarefas(models.Model):
    TIPO_CHOICES = (
        ("Interno", "Interno"),
        ("Externo", "Externo"),
    )

    ESTADO_CHOICES = (
        ("Concluído", "Concluído"),
        ("Em curso", "Em curso"),
        ("Não concluído", "Não concluído"),
    )

    PUBLICACAO_CHOICES = (
        ("Não", "Não"),
        ("Sim", "Sim"),
    )

    class Meta:
        ordering = ['-data_hora_inicio', '-numero']
        verbose_name = 'Gestão Eventos e Tarefas - Evento/Tarefa'
        verbose_name_plural = 'Gestão Eventos e Tarefas - Eventos/Tarefas'
        constraints = [
            models.UniqueConstraint(
                fields=['numero', 'data_hora_inicio'],
                name='unique_gestao_eventos_tarefas_numero_datahora_inicio'
            )
        ]

    numero = models.PositiveIntegerField(
        null=True,
        blank=False,
        verbose_name='Número'
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        null=True,
        blank=False,
        verbose_name='Tipo'
    )

    grupo = models.ForeignKey(
        GestaoEventosTarefasGrupos,
        null=True,
        blank=False,
        on_delete=models.SET_NULL,
        verbose_name='Secção/Grupo'
    )

    criado_por = models.ForeignKey(
        PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='+', verbose_name='Criado por',
    )

    designacao = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Designação'
    )

    local = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Local'
    )

    data_hora_inicio = models.DateTimeField(
        null=True,
        blank=False,
        verbose_name='Data/Hora Início'
    )

    efetivo_oficiais = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Oficiais'
    )

    efetivo_sargentos = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Sargentos'
    )

    efetivo_pracas = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Praças'
    )

    efetivo_civis = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Civis'
    )

    meios_empregues = models.TextField(
        null=True,
        blank=True,
        default="",
        verbose_name='Meios Empregues'
    )

    previsao_fim = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Previsão de Fim'
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='Não concluído',
        verbose_name='Estado'
    )

    data_hora_fim = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Data/Hora Fim'
    )

    entidade_apoiada = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Entidade Apoiada'
    )

    referencias = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Referência(s)'
    )

    referencia_externa = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Referência Externa'
    )

    link_fotos = models.TextField(
        null=True,
        blank=True,
        verbose_name='Link para fotos'
    )

    publicacao_interna = models.CharField(
        max_length=5,
        choices=PUBLICACAO_CHOICES,
        default='Não',
        verbose_name='Publicação Interna'
    )

    link_publicacao_interna = models.TextField(
        null=True,
        blank=True,
        verbose_name='Link para Publicação Interna'
    )

    publicacao_externa = models.CharField(
        max_length=5,
        choices=PUBLICACAO_CHOICES,
        default='Não',
        verbose_name='Publicação Externa'
    )

    link_publicacao_externa = models.TextField(
        null=True,
        blank=True,
        verbose_name='Link para Publicação Externa'
    )

    observacoes = models.TextField(
        null=True,
        blank=True,
        default="",
        verbose_name='Observações'
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )

    atualizado_em = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )

    @property
    def numero_formatado(self):
        if not self.numero or not self.data_hora_inicio:
            return ""
        return f"{self.numero:02d}/{str(self.data_hora_inicio.year)[-2:]}"

    @property
    def efetivo_total(self):
        return (
                (self.efetivo_oficiais or 0) +
                (self.efetivo_sargentos or 0) +
                (self.efetivo_pracas or 0) +
                (self.efetivo_civis or 0)
        )

    def __str__(self):
        return f"{self.numero_formatado} - {self.designacao} - {self.local}"

    def clean(self):
        erros = {}

        if self.data_hora_inicio and self.previsao_fim:
            if self.previsao_fim < self.data_hora_inicio:
                erros["previsao_fim"] = "A previsão de fim não pode ser anterior à data/hora de início."

        if self.data_hora_inicio and self.data_hora_fim:
            if self.data_hora_fim < self.data_hora_inicio:
                erros["data_hora_fim"] = "A data/hora de fim não pode ser anterior à data/hora de início."

        if self.estado == "Concluído" and not self.data_hora_fim:
            erros["data_hora_fim"] = "Se o estado for Concluído, tem de indicar a Data/Hora Fim."

        if self.estado != "Concluído" and self.data_hora_fim:
            # permitido, mas normalmente não faz sentido; mantemos sem erro
            pass

        if self.publicacao_interna == "Sim" and not (self.link_publicacao_interna or "").strip():
            erros["link_publicacao_interna"] = "Se a Publicação Interna for 'Sim', tem de indicar o respetivo link."

        if self.publicacao_externa == "Sim" and not (self.link_publicacao_externa or "").strip():
            erros["link_publicacao_externa"] = "Se a Publicação Externa for 'Sim', tem de indicar o respetivo link."

        if erros:
            raise ValidationError(erros)

    def save(self, *args, **kwargs):
        if self.numero is None and self.data_hora_inicio:
            ano = self.data_hora_inicio.year
            ultimo = GestaoEventosTarefas.objects.filter(
                data_hora_inicio__year=ano
            ).order_by('-numero').first()

            self.numero = (ultimo.numero + 1) if ultimo and ultimo.numero else 1

        super().save(*args, **kwargs)


auditlog.register(GestaoEventosTarefas)


class MatrizGUT(models.Model):
    class Meta:
        ordering = ['-pontuacao_gut', 'gravidade', 'urgencia', 'tendencia']
        verbose_name = 'Matriz GUT'
        verbose_name_plural = 'Matriz GUT'
        constraints = [
            models.UniqueConstraint(
                fields=['gravidade', 'urgencia', 'tendencia'],
                name='unique_matriz_gut_gravidade_urgencia_tendencia'
            )
        ]

    gravidade = models.PositiveSmallIntegerField(
        choices=[
            (1, '1 - Sem gravidade'),
            (2, '2 - Pouco grave'),
            (3, '3 - Grave'),
            (4, '4 - Muito grave'),
            (5, '5 - Extremamente grave'),
        ],
        verbose_name='Gravidade'
    )

    urgencia = models.PositiveSmallIntegerField(
        choices=[
            (1, '1 - Pode esperar'),
            (2, '2 - Pouco urgente'),
            (3, '3 - Urgente'),
            (4, '4 - Muito urgente'),
            (5, '5 - Necessita ação imediata'),
        ],
        verbose_name='Urgência'
    )

    tendencia = models.PositiveSmallIntegerField(
        choices=[
            (1, '1 - Não irá piorar'),
            (2, '2 - Irá piorar a longo prazo'),
            (3, '3 - Irá piorar a médio prazo'),
            (4, '4 - Irá piorar a curto prazo'),
            (5, '5 - Irá piorar rapidamente'),
        ],
        verbose_name='Tendência'
    )

    pontuacao_gut = models.PositiveSmallIntegerField(
        verbose_name='Pontuação GUT',
        editable=False
    )

    observacoes = models.TextField(
        verbose_name='Observações',
        blank=True,
        null=True
    )

    date_stamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data de criação'
    )

    update_stamp = models.DateTimeField(
        auto_now=True,
        verbose_name='Data de atualização'
    )

    def save(self, *args, **kwargs):
        self.pontuacao_gut = self.gravidade * self.urgencia * self.tendencia
        super().save(*args, **kwargs)

    @property
    def gravidade_nome(self):
        texto = self.get_gravidade_display() or ''
        if ' - ' in texto:
            return texto.split(' - ', 1)[1]
        return texto

    @property
    def urgencia_nome(self):
        texto = self.get_urgencia_display() or ''
        if ' - ' in texto:
            return texto.split(' - ', 1)[1]
        return texto

    @property
    def tendencia_nome(self):
        texto = self.get_tendencia_display() or ''
        if ' - ' in texto:
            return texto.split(' - ', 1)[1]
        return texto

    @property
    def texto_curto(self):
        return f'{self.gravidade} x {self.urgencia} x {self.tendencia} = {self.pontuacao_gut}'

    @property
    def texto_extenso(self):
        return (
            f'{self.gravidade_nome} | '
            f'{self.urgencia_nome} | '
            f'{self.tendencia_nome}'
        )

    def __str__(self):
        return f'GUT: {self.pontuacao_gut} | G:{self.gravidade} U:{self.urgencia} T:{self.tendencia}'


auditlog.register(MatrizGUT)


class PGMUnEquipamentos(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'PGMUn - Equipamento'
        verbose_name_plural = 'PGMUn - Equipamentos'

    nome = models.CharField(max_length=50, null=True, blank=False, verbose_name='Nome')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PGMUnEquipamentos)


class PGMUnPeriodicidades(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'PGMUn - Periodicidade'
        verbose_name_plural = 'PGMUn - Periodicidades'

    nome = models.CharField(max_length=50, null=True, blank=False, verbose_name='Nome')
    repeticoes_por_ano = models.PositiveIntegerField(null=True, blank=False, verbose_name='Total de repetições anuais')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PGMUnPeriodicidades)


class PGMUnAtribuicoes(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'PGMUn - Atribuição'
        verbose_name_plural = 'PGMUn - Atribuições'

    nome = models.CharField(max_length=50, null=True, blank=False, verbose_name='Nome')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PGMUnAtribuicoes)


class PGMUnEstados(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'PGMUn - Estado'
        verbose_name_plural = 'PGMUn - Estados'

    nome = models.CharField(max_length=50, null=True, blank=False, verbose_name='Nome')

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PGMUnEstados)


class PGMUnNiveisComprometimento(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'PGMUn - Nível de comprometimento'
        verbose_name_plural = 'PGMUn - Níveis de comprometimento'

    nome = models.CharField(
        max_length=50,
        null=True,
        blank=False,
        verbose_name='Nome'
    )

    observacoes = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Observações'
    )

    def __str__(self):
        return '{}'.format(self.nome)


auditlog.register(PGMUnNiveisComprometimento)


class PGMUnAtribuicoesPessoas(models.Model):
    class Meta:
        ordering = ['atribuicao__nome', 'id']
        verbose_name = 'PGMUn - Atribuição - Pessoas'
        verbose_name_plural = 'PGMUn - Atribuições - Pessoas'
        constraints = [
            models.UniqueConstraint(
                fields=['atribuicao'],
                name='unique_pgmun_atribuicao_pessoas'
            )
        ]

    atribuicao = models.ForeignKey(
        PGMUnAtribuicoes,
        related_name='pgmun_pessoas_atribuicao',
        null=True,
        blank=False,
        verbose_name='Atribuição',
        on_delete=models.CASCADE
    )

    pessoas = models.ManyToManyField(
        PessoaVinculada,
        related_name='pgmun_atribuicoes',
        blank=True,
        verbose_name='Pessoas'
    )

    def __str__(self):
        return f'{self.atribuicao} — {self.pessoas.count()} pessoa(s)'


auditlog.register(PGMUnAtribuicoesPessoas)


class PlanoGeralManutencaoUnidade(models.Model):
    class Meta:
        ordering = ['equipamento', 'designacao']
        verbose_name = 'Plano de Manutenção da Unidade'
        verbose_name_plural = 'Planos de Manutenção da Unidade'

    equipamento = models.ForeignKey(
        PGMUnEquipamentos,
        related_name='pgmun_equipamento',
        null=True,
        blank=False,
        verbose_name='Equipamento',
        on_delete=models.PROTECT
    )

    designacao = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Designação'
    )

    imagem = models.FileField(
        upload_to='img_pgmun_imagens/',
        blank=True,
        null=True,
        verbose_name='Imagem'
    )

    periodicidade = models.ForeignKey(
        PGMUnPeriodicidades,
        related_name='pgmun_periodicidade',
        null=True,
        blank=False,
        verbose_name='Periodicidade',
        on_delete=models.PROTECT
    )

    criticidade = models.ForeignKey(
        MatrizGUT,
        related_name='planos_manutencao_unidade',
        null=True,
        blank=False,
        verbose_name='Criticidade',
        on_delete=models.PROTECT
    )

    nivel_comprometimento = models.ForeignKey(
        PGMUnNiveisComprometimento,
        related_name='pgmun_nivel_comprometimento',
        null=True,
        blank=False,
        verbose_name='Nível de comprometimento',
        on_delete=models.PROTECT
    )

    atribuicao = models.ForeignKey(
        PGMUnAtribuicoes,
        related_name='pgmun_atribuicao',
        null=True,
        blank=False,
        verbose_name='Atribuição',
        on_delete=models.PROTECT
    )

    inativo = models.BooleanField(
        default=False,
        verbose_name='Inativo'
    )

    data_inativo = models.DateField(
        null=True,
        blank=True,
        verbose_name='Data inativo'
    )

    def clean(self):
        super().clean()

        if self.inativo and not self.data_inativo:
            raise ValidationError({
                'data_inativo': 'Se marcar o plano como inativo, tem de indicar a data de inativação.'
            })

        if not self.inativo:
            self.data_inativo = None

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def criticidade_texto(self):
        if not self.criticidade:
            return ''
        return self.criticidade.texto_curto

    @property
    def criticidade_total(self):
        if not self.criticidade:
            return 0
        return self.criticidade.pontuacao_gut

    @property
    def criticidade_cor(self):
        total = self.criticidade_total or 1

        if total <= 10:
            return '#d9f7be'
        elif total <= 25:
            return '#fff1b8'
        elif total <= 50:
            return '#ffd591'
        elif total <= 80:
            return '#ffa39e'
        else:
            return '#ff4d4f'

    def __str__(self):
        return '{} - {} [{}]'.format(
            self.equipamento,
            self.designacao,
            self.periodicidade
        )


auditlog.register(PlanoGeralManutencaoUnidade)


class PlanoGeralManutencaoUnidadePlaneamento(models.Model):
    class Meta:
        ordering = [
            'ano',
            'plano__designacao',
            'plano__atribuicao__nome',
            'plano__periodicidade__nome',
            'data_inicio',
            'ordem_repeticao',
        ]
        verbose_name = 'Planos de Manutenção da Unidade - Planeamento'
        verbose_name_plural = 'Planos de Manutenção da Unidade - Planeamentos'
        constraints = [
            models.UniqueConstraint(
                fields=['ano', 'plano', 'ordem_repeticao'],
                name='unique_pgmun_planeamento_ano_plano_ordem'
            )
        ]

    ano = models.PositiveIntegerField(
        null=True,
        blank=False,
        verbose_name='Ano'
    )

    plano = models.ForeignKey(
        PlanoGeralManutencaoUnidade,
        related_name='planeamentos',
        null=True,
        blank=False,
        verbose_name='Plano',
        on_delete=models.PROTECT
    )

    ordem_repeticao = models.PositiveIntegerField(
        default=1,
        verbose_name='Ordem/Repetição'
    )

    efetivo_oficiais = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Oficiais'
    )

    efetivo_sargentos = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Sargentos'
    )

    efetivo_pracas = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Praças'
    )

    efetivo_civis = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Civis'
    )

    cursos_especificos = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Cursos/Formações específica(s)'
    )

    material_necessario = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Material/Equipamento necessário'
    )

    data_inicio = models.DateField(
        null=True,
        blank=True,
        verbose_name='Data Início'
    )

    data_fim = models.DateField(
        null=True,
        blank=True,
        verbose_name='Data Fim'
    )

    execucao_entidade_externa = models.BooleanField(
        null=True,
        default=False,
        verbose_name='Execução Entidade Externa'
    )

    nome_entidade_externa = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Nome Entidade Externa'
    )

    cancelado = models.BooleanField(
        null=True,
        default=False,
        verbose_name='Cancelado'
    )

    motivo_cancelamento = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Motivo cancelamento'
    )

    observacoes = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Observações'
    )

    date_stamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data de criação'
    )

    update_stamp = models.DateTimeField(
        auto_now=True,
        verbose_name='Data de atualização'
    )

    @property
    def efetivo_total(self):
        return (
                (self.efetivo_oficiais or 0) +
                (self.efetivo_sargentos or 0) +
                (self.efetivo_pracas or 0) +
                (self.efetivo_civis or 0)
        )

    @property
    def efetivo_resumo(self):
        oficiais = self.efetivo_oficiais or 0
        sargentos = self.efetivo_sargentos or 0
        pracas = self.efetivo_pracas or 0
        civis = self.efetivo_civis or 0

        if civis > 0:
            return f'{oficiais}/{sargentos}/{pracas}/{civis}'

        return f'{oficiais}/{sargentos}/{pracas}'

    @property
    def atribuicao_nome(self):
        if self.plano and self.plano.atribuicao:
            return self.plano.atribuicao.nome
        return ''

    @property
    def periodicidade_nome(self):
        if self.plano and self.plano.periodicidade:
            return self.plano.periodicidade.nome
        return ''

    @property
    def equipamento_nome(self):
        if self.plano and self.plano.equipamento:
            return self.plano.equipamento.nome
        return ''

    @property
    def cancelado_title(self):
        if self.cancelado:
            if self.motivo_cancelamento:
                return f'Cancelado - {self.motivo_cancelamento}'
            return 'Cancelado'

        return ''

    @property
    def entidade_externa_title(self):
        if self.execucao_entidade_externa and self.nome_entidade_externa:
            return self.nome_entidade_externa

        if self.execucao_entidade_externa:
            return 'Execução por entidade externa'

        return ''

    def clean(self):
        super().clean()

        if self.ano and self.ano < 2026:
            raise ValidationError({
                'ano': 'O ano não pode ser inferior a 2026.'
            })

        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError({
                'data_fim': 'A data de fim não pode ser anterior à data de início.'
            })

        if self.plano and self.plano.inativo:
            raise ValidationError({
                'plano': 'Não pode planear um plano que está inativo.'
            })

        if not self.execucao_entidade_externa:
            self.nome_entidade_externa = None

        if not self.cancelado:
            self.motivo_cancelamento = None

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return '{} - {} - {}'.format(
            self.ano,
            self.plano,
            self.data_inicio
        )


auditlog.register(PlanoGeralManutencaoUnidadePlaneamento)


class PlanoGeralManutencaoUnidadeExecucao(models.Model):
    class Meta:
        ordering = [
            'planeamento__ano',
            'planeamento__plano__designacao',
            'planeamento__ordem_repeticao',
        ]
        verbose_name = 'PGMUn - Execução'
        verbose_name_plural = 'PGMUn - Execuções'
        constraints = [
            models.UniqueConstraint(
                fields=['planeamento'],
                name='unique_pgmun_execucao_planeamento'
            )
        ]

    planeamento = models.ForeignKey(
        PlanoGeralManutencaoUnidadePlaneamento,
        related_name='execucao_planeamento',
        null=True,
        blank=False,
        verbose_name='Planeamento',
        on_delete=models.PROTECT
    )

    efetivo_oficiais = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Oficiais'
    )

    efetivo_sargentos = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Sargentos'
    )

    efetivo_pracas = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Praças'
    )

    efetivo_civis = models.PositiveIntegerField(
        default=0,
        verbose_name='Efetivo Civis'
    )

    cursos_especificos = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Cursos/Formações específica(s)'
    )

    material_necessario = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Material/Equipamento necessário'
    )

    data_inicio = models.DateField(
        null=True,
        blank=True,
        verbose_name='Data Início'
    )

    data_fim = models.DateField(
        null=True,
        blank=True,
        verbose_name='Data Fim'
    )

    iniciado = models.BooleanField(
        null=True,
        default=False,
        verbose_name='Iniciado'
    )

    percentagem_concluida = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Percentagem Concluída'
    )

    executado = models.BooleanField(
        null=True,
        default=False,
        verbose_name='Executado'
    )

    observacoes = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Observações'
    )

    relatorio = models.FileField(
        upload_to='files_relatorios_pgmun/',
        null=True,
        blank=True,
        verbose_name='Relatório'
    )

    date_stamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data de criação'
    )

    update_stamp = models.DateTimeField(
        auto_now=True,
        verbose_name='Data de atualização'
    )

    @property
    def efetivo_total(self):
        return (
                (self.efetivo_oficiais or 0) +
                (self.efetivo_sargentos or 0) +
                (self.efetivo_pracas or 0) +
                (self.efetivo_civis or 0)
        )

    @property
    def efetivo_resumo(self):
        oficiais = self.efetivo_oficiais or 0
        sargentos = self.efetivo_sargentos or 0
        pracas = self.efetivo_pracas or 0
        civis = self.efetivo_civis or 0

        if civis > 0:
            return f'{oficiais}/{sargentos}/{pracas}/{civis}'

        return f'{oficiais}/{sargentos}/{pracas}'

    @property
    def planeamento_texto(self):
        if not self.planeamento:
            return ''

        texto = f'{self.planeamento.ordem_repeticao}/{self.planeamento.ano}'

        if self.planeamento.plano:
            texto += f' - {self.planeamento.plano.designacao}'

        if self.planeamento.data_inicio:
            texto += f' - Início: {self.planeamento.data_inicio.strftime("%d/%m/%Y")}'

        if self.planeamento.data_fim:
            texto += f' Fim: {self.planeamento.data_fim.strftime("%d/%m/%Y")}'

        if self.planeamento.execucao_entidade_externa:
            texto += ' - Entidade Externa'

            if self.planeamento.nome_entidade_externa:
                texto += f': {self.planeamento.nome_entidade_externa}'

        return texto

    @property
    def efetivo_total(self):
        return (
                (self.efetivo_oficiais or 0) +
                (self.efetivo_sargentos or 0) +
                (self.efetivo_pracas or 0) +
                (self.efetivo_civis or 0)
        )

    @property
    def efetivo_resumo(self):
        oficiais = self.efetivo_oficiais or 0
        sargentos = self.efetivo_sargentos or 0
        pracas = self.efetivo_pracas or 0
        civis = self.efetivo_civis or 0

        if civis > 0:
            return f'{oficiais}/{sargentos}/{pracas}/{civis}'

        return f'{oficiais}/{sargentos}/{pracas}'

    def clean(self):
        super().clean()

        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError({
                'data_fim': 'A data de fim não pode ser anterior à data de início.'
            })

        if self.iniciado and not self.data_inicio:
            raise ValidationError({
                'data_inicio': 'Para iniciar a execução tem de indicar a data de início.'
            })

        if self.executado and not self.data_fim:
            raise ValidationError({
                'data_fim': 'Para marcar a execução como executada tem de indicar a data de fim.'
            })

        if self.percentagem_concluida is not None:
            if self.percentagem_concluida < 0 or self.percentagem_concluida > 100:
                raise ValidationError({
                    'percentagem_concluida': 'A percentagem concluída tem de estar entre 0 e 100.'
                })

        if self.executado:
            self.iniciado = True

            if self.percentagem_concluida is None:
                self.percentagem_concluida = 100

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()

        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError({
                'data_fim': 'A data de fim não pode ser anterior à data de início.'
            })

        if self.iniciado and not self.data_inicio:
            raise ValidationError({
                'data_inicio': 'Para iniciar a execução tem de indicar a data de início.'
            })

        if self.percentagem_concluida is not None:
            if self.percentagem_concluida < 0 or self.percentagem_concluida > 100:
                raise ValidationError({
                    'percentagem_concluida': 'A percentagem concluída tem de estar entre 0 e 100.'
                })

        if self.executado:
            self.iniciado = True

            if self.percentagem_concluida is None:
                self.percentagem_concluida = 100

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return '{}'.format(self.planeamento)


auditlog.register(PlanoGeralManutencaoUnidadeExecucao)


class PlanoGeralManutencaoUnidadeExecucaoAtualizacao(models.Model):
    class Meta:
        ordering = ['execucao', '-data', '-id']
        verbose_name = 'PGMUn - Execução - Atualização'
        verbose_name_plural = 'PGMUn - Execuções - Atualizações'

    execucao = models.ForeignKey(
        PlanoGeralManutencaoUnidadeExecucao,
        related_name='execucao_atualizacoes',
        null=True,
        blank=False,
        verbose_name='Execução',
        on_delete=models.CASCADE
    )

    data = models.DateField(
        null=True,
        blank=False,
        verbose_name='Data'
    )

    atualizacao = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Atualização'
    )

    date_stamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data de criação'
    )

    update_stamp = models.DateTimeField(
        auto_now=True,
        verbose_name='Data de atualização'
    )

    def __str__(self):
        return '{} - {} - {}'.format(
            self.execucao,
            self.data,
            self.atualizacao
        )


auditlog.register(PlanoGeralManutencaoUnidadeExecucaoAtualizacao)

from django.db import models


class ImportLog(models.Model):
    export_date = models.DateTimeField()
    imported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        get_latest_by = 'imported_at'


class AppUser(models.Model):
    id = models.UUIDField(primary_key=True)
    username = models.CharField(max_length=150)
    pin = models.CharField(max_length=10, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    full_name = models.CharField(max_length=255, blank=True, null=True)
    photo_url = models.URLField(max_length=500, blank=True, null=True)
    role = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.full_name or self.username


class AppGroup(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField()

    def __str__(self):
        return self.name


class AppCompartment(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    group = models.ForeignKey(AppGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='compartments')
    description = models.TextField(blank=True, null=True)
    qr_code_key = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField()

    def __str__(self):
        return self.name


class AppTask(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    def __str__(self):
        return self.name


class AppIndication(models.Model):
    id = models.UUIDField(primary_key=True)
    compartment = models.ForeignKey(AppCompartment, on_delete=models.CASCADE, related_name='indications')
    urgency = models.CharField(max_length=50)
    instructions = models.TextField(blank=True, null=True)
    scheduled_date = models.DateField()
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField()
    users = models.ManyToManyField(AppUser, related_name='indications')
    tasks = models.ManyToManyField(AppTask, related_name='indications')


class AppCleaning(models.Model):
    id = models.UUIDField(primary_key=True)
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='cleanings')
    compartment = models.ForeignKey(AppCompartment, on_delete=models.CASCADE, related_name='cleanings')
    indication = models.ForeignKey(AppIndication, on_delete=models.SET_NULL, null=True, blank=True, related_name='cleanings')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    pause_duration_seconds = models.IntegerField(default=0)
    observations = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    performed_tasks = models.ManyToManyField(AppTask, related_name='performed_cleanings')

    @property
    def duration_minutes(self):
        total_seconds = (self.end_time - self.start_time).total_seconds()
        effective_seconds = max(0, total_seconds - self.pause_duration_seconds)
        return round(effective_seconds / 60, 1)


class ListaTelefonicaEditavel(models.Model):
    """Guarda uma revis?o do documento e a sua disposi??o de impress?o."""

    chave = models.CharField(max_length=24, primary_key=True)
    conteudo = models.JSONField(default=dict)
    revisao = models.PositiveIntegerField(default=0)


class ListaTelefonica(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Ata da reunião do Comando'
        verbose_name_plural = 'Atas das reuniões do Comando'

    lista = models.FileField(upload_to='files_unidade_lista_telefonica/', null=True, blank=False, verbose_name='Lista Telefónica')

    data = models.DateField(
        null=True,
        blank=False,
        verbose_name='Data'
    )

    def __str__(self):
        return 'Lista Telefónica da Unidade em {}'.format(self.data)


auditlog.register(ListaTelefonica)


class LinkAcesso(models.Model):
    """Link editável de um botão da secção «Acessos» da página inicial."""

    # chave: (nome, link predefinido, é URL?) — as partilhas são caminhos de rede, não URL.
    PREDEFINIDOS = {
        'ordem_servico': (
            'Ordem Serviço',
            'https://intranet.exercito.local/Exercito/CFT/RTm/Colaboracao/Ordens%20de%20Servio/OSDIARIA.pdf',
            True,
        ),
        'marcacao_refeicoes': ('Marcação Refeições', 'https://apps01.exercito.local/REF_DCSI/', True),
        'gesdoc': ('Gestão Documental', 'https://webapps.exercito.local/gesdoc', True),
        'area_colaborativa': (
            'Área Colaborativa do RTm',
            'https://intranet.exercito.local/Exercito/CFT/RTm/Colaboracao/Paginas/default.aspx',
            True,
        ),
        'partilha_1': ('Partilha 1', '\\\\rtm-fs\\rtm\\', False),
        'partilha_2': ('Partilha 2', '\\\\rt-server02\\partilha_unidade\\', False),
        'partilha_secr_cmd': ('Partilha Secr Cmd', '\\\\rt-server02\\09_partilha_secrcomando\\', False),
    }

    chave = models.CharField(max_length=40, primary_key=True)
    url = models.CharField(max_length=500, verbose_name='Link')

    class Meta:
        verbose_name = 'Link de acesso'
        verbose_name_plural = 'Links de acesso'

    def __str__(self):
        return self.PREDEFINIDOS.get(self.chave, (self.chave,))[0]

    @classmethod
    def links(cls):
        """Devolve {chave: url}, usando o link predefinido quando não há registo."""
        guardados = dict(cls.objects.values_list('chave', 'url'))
        return {chave: guardados.get(chave) or url for chave, (_, url, _) in cls.PREDEFINIDOS.items()}


auditlog.register(LinkAcesso)


# =========================================================
# Serviço Diário - Plataforma de Apoio ao Serviço, Situação, Atividades e Registos
# =========================================================

class PASSARExpediente(models.Model):
    class Meta:
        ordering = ['-data_hora_inicio', '-id']
        verbose_name = 'Serviço Diário - Plataforma de Apoio ao Serviço, Situação, Atividades e Registos'
        verbose_name_plural = 'Serviço Diário - Plataforma de Apoio ao Serviço, Situação, Atividades e Registos'

    entidade = models.ForeignKey(
        PessoaVinculada,
        null=True,
        blank=True,
        related_name='servico_diario_passars_registados',
        verbose_name='Entidade',
        on_delete=models.SET_NULL
    )

    seccao_grupo = models.ForeignKey(
        SeccaoGrupo,
        null=True,
        blank=False,
        related_name='servico_diario_passars',
        verbose_name='Secção/Grupo',
        on_delete=models.SET_NULL
    )

    assunto = models.CharField(
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Assunto'
    )

    acoes = models.ManyToManyField(
        EscalasServico,
        blank=False,
        related_name='servico_diario_passars',
        verbose_name='Ação/Escala de Serviço'
    )

    descricao = models.TextField(
        null=True,
        blank=True,
        verbose_name='Descrição'
    )

    data_hora_inicio = models.DateTimeField(
        null=True,
        blank=False,
        verbose_name='Início'
    )

    data_hora_fim = models.DateTimeField(
        null=True,
        blank=False,
        verbose_name='Fim'
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )

    atualizado_em = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )

    def __str__(self):
        return '{} - {}'.format(self.assunto, self.data_hora_inicio)

    @property
    def em_vigor(self):
        if not self.data_hora_fim:
            return False
        return timezone.now() <= self.data_hora_fim

    @property
    def entidade_identificacao(self):
        if self.entidade:
            return self.entidade.nim_posto_forma_arma_primeiro_e_ultimo_nome
        return '—'

    @property
    def acoes_texto(self):
        return '; '.join([acao.nome for acao in self.acoes.all()])


auditlog.register(PASSARExpediente)


class PASSARExpedienteAnexo(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Serviço Diário - PASSAR - Anexo'
        verbose_name_plural = 'Serviço Diário - PASSAR - Anexos'

    passar = models.ForeignKey(
        PASSARExpediente,
        related_name='anexos',
        verbose_name='PASSAR',
        on_delete=models.CASCADE
    )

    ficheiro = models.FileField(
        upload_to='files_unidade_servico_diario_passar/',
        max_length=255,
        null=True,
        blank=False,
        verbose_name='Anexo'
    )

    nome_original = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Nome original'
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )

    def __str__(self):
        return self.nome_original or str(self.ficheiro)


auditlog.register(PASSARExpedienteAnexo)


# Gestão de Viaturas (Parque Auto da Unidade) — responsabilidade da Secção Logística


def _upload_imagem(pasta, prefixo, filename):
    """Nome único e legível: <pasta>/<prefixo>-<8 hex>.<ext>."""
    extensao = os.path.splitext(filename)[1].lower() or '.jpg'
    return f"{pasta}/{slugify(prefixo) or 'imagem'}-{uuid.uuid4().hex[:8]}{extensao}"


def upload_foto_viatura(instance, filename):
    return _upload_imagem('img_fotos_viaturas', instance.matricula or 'viatura', filename)


def upload_planta_parque_auto(instance, filename):
    return _upload_imagem('img_plantas_parques_auto', instance.abreviatura or instance.nome or 'parque', filename)


def reduzir_imagem(campo, largura_maxima):
    """Reduz uma imagem acabada de carregar (fotos de telemóvel com vários MB) mantendo o formato."""
    # sem imagem (campo vazio) ou imagem já guardada: nada a fazer
    if not campo or getattr(campo, '_committed', True):
        return
    ficheiro = campo.file
    try:
        ficheiro.seek(0)
        imagem = Image.open(ficheiro)
        imagem.load()
    except (UnidentifiedImageError, OSError):
        return
    try:
        from PIL import ImageOps
        imagem = ImageOps.exif_transpose(imagem)
    except Exception:
        pass
    if imagem.width <= largura_maxima:
        ficheiro.seek(0)
        return
    altura = int(imagem.height * largura_maxima / imagem.width)
    imagem = imagem.resize((largura_maxima, altura), Image.LANCZOS)
    formato = 'PNG' if campo.name.lower().endswith('.png') else 'JPEG'
    if formato == 'JPEG' and imagem.mode not in ('RGB', 'L'):
        imagem = imagem.convert('RGB')
    buffer = BytesIO()
    imagem.save(buffer, format=formato, **({'quality': 85, 'optimize': True} if formato == 'JPEG' else {'optimize': True}))
    nome = os.path.splitext(os.path.basename(campo.name))[0] + ('.png' if formato == 'PNG' else '.jpg')
    campo.save(nome, ContentFile(buffer.getvalue()), save=False)


def apagar_ficheiro_antigo(instancia, nome_campo):
    """Apaga do disco o ficheiro anterior quando é substituído ou removido."""
    if not instancia.pk:
        return
    antigo = type(instancia).objects.filter(pk=instancia.pk).values_list(nome_campo, flat=True).first()
    atual = getattr(instancia, nome_campo)
    if antigo and antigo != (atual.name if atual else None):
        try:
            atual.storage.delete(antigo)
        except Exception:
            pass


class ViaturaCategoria(models.Model):
    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = 'Gestão Viaturas - Categoria'
        verbose_name_plural = 'Gestão Viaturas - Categorias'

    nome = models.CharField(max_length=100, unique=True, verbose_name='Categoria')
    ordem = models.PositiveSmallIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return self.nome


auditlog.register(ViaturaCategoria)


class ViaturaSubcategoria(models.Model):
    class Meta:
        ordering = ['categoria__ordem', 'categoria__nome', 'ordem', 'nome']
        verbose_name = 'Gestão Viaturas - Subcategoria'
        verbose_name_plural = 'Gestão Viaturas - Subcategorias'
        constraints = [
            models.UniqueConstraint(fields=['categoria', 'nome'], name='unidade_viatura_subcategoria_unica'),
        ]

    categoria = models.ForeignKey(ViaturaCategoria, related_name='subcategorias', on_delete=models.PROTECT, verbose_name='Categoria')
    nome = models.CharField(max_length=100, verbose_name='Subcategoria')
    ordem = models.PositiveSmallIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return f'{self.categoria} - {self.nome}'


auditlog.register(ViaturaSubcategoria)


class ViaturaParqueAuto(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Gestão Viaturas - Parque Auto'
        verbose_name_plural = 'Gestão Viaturas - Parques Auto'

    nome = models.CharField(max_length=150, unique=True, verbose_name='Nome')
    abreviatura = models.CharField(max_length=30, unique=True, verbose_name='Abreviatura')
    planta = models.ImageField(upload_to=upload_planta_parque_auto, max_length=255, null=True, blank=True, verbose_name='Planta')
    chefe = models.ForeignKey(PessoaVinculada, related_name='viaturas_parques_auto_chefe', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='Chefe')
    pessoal = models.ManyToManyField(PessoaVinculada, related_name='viaturas_parques_auto_pessoal', blank=True, verbose_name='Pessoal')

    def __str__(self):
        return f'{self.abreviatura} - {self.nome}'

    @staticmethod
    def gere_todos(user):
        """Secção Logística e administradores veem e gerem todos os parques."""
        return user.is_authenticated and user.groups.filter(name__in=['ADMIN Administradores', 'EM Secção Logística', 'EM SecLog Logística']).exists()

    @classmethod
    def visiveis_para(cls, user):
        """Parques que o utilizador pode ver: todos (SecLog/administradores) ou aqueles de que é chefe ou funcionário."""
        if not user.is_authenticated:
            return cls.objects.none()
        if cls.gere_todos(user):
            return cls.objects.all()
        return cls.objects.filter(Q(chefe__user=user) | Q(pessoal__user=user)).distinct()

    def save(self, *args, **kwargs):
        apagar_ficheiro_antigo(self, 'planta')
        reduzir_imagem(self.planta, 2400)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        planta = self.planta
        resultado = super().delete(*args, **kwargs)
        if planta:
            planta.storage.delete(planta.name)
        return resultado


auditlog.register(ViaturaParqueAuto, m2m_fields={'pessoal'})


class Viatura(models.Model):
    ECOSF = 'ECOSF'
    CF = 'CF'
    ATRIBUICOES = (
        (ECOSF, 'ECOSF'),
        (CF, 'CF'),
    )
    COMBUSTIVEIS = (
        ('Gasóleo', 'Gasóleo'),
        ('Gasolina', 'Gasolina'),
        ('Elétrico', 'Elétrico'),
        ('Híbrido', 'Híbrido'),
        ('GPL', 'GPL'),
        ('Sem motor', 'Sem motor'),
    )

    class Meta:
        ordering = ['subcategoria__categoria__ordem', 'subcategoria__ordem', 'nna', 'matricula']
        verbose_name = 'Gestão Viaturas - Viatura'
        verbose_name_plural = 'Gestão Viaturas - Viaturas'

    subcategoria = models.ForeignKey(ViaturaSubcategoria, related_name='viaturas', on_delete=models.PROTECT, verbose_name='Categoria / Subcategoria')
    nna = models.CharField(max_length=30, null=True, blank=True, verbose_name='NNA')
    nomenclatura = models.CharField(max_length=255, verbose_name='Nomenclatura')
    matricula = models.CharField(max_length=30, unique=True, verbose_name='Matrícula')
    atribuicao = models.CharField(max_length=5, choices=ATRIBUICOES, null=True, blank=True, verbose_name='Atribuição')
    marca = models.CharField(max_length=60, null=True, blank=True, verbose_name='Marca')
    modelo = models.CharField(max_length=100, null=True, blank=True, verbose_name='Modelo')
    combustivel = models.CharField(max_length=20, choices=COMBUSTIVEIS, null=True, blank=True, verbose_name='Combustível')
    lugares = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Lugares')
    foto = models.ImageField(upload_to=upload_foto_viatura, max_length=255, null=True, blank=True, verbose_name='Foto')
    parque = models.ForeignKey(ViaturaParqueAuto, related_name='viaturas', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='Parque Auto')
    observacoes = models.TextField(null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return f'{self.matricula} - {self.nomenclatura}'

    def save(self, *args, **kwargs):
        if self.matricula:
            self.matricula = self.matricula.strip().upper()
        apagar_ficheiro_antigo(self, 'foto')
        reduzir_imagem(self.foto, 1600)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        foto = self.foto
        resultado = super().delete(*args, **kwargs)
        if foto:
            foto.storage.delete(foto.name)
        return resultado


auditlog.register(Viatura)


class TicketInformatica(models.Model):
    """Pedido de apoio informático feito por um utilizador e tratado pela SCSI (CCS Secção de Comunicações e Sistemas de Informação)."""

    CATEGORIAS = (
        ("HARDWARE", "Equipamento (computador, monitor, periféricos)"),
        ("IMPRESSORA", "Impressora / digitalização"),
        ("REDE", "Rede / internet"),
        ("SOFTWARE", "Software / aplicações"),
        ("CONTAS", "Contas, acessos e palavras-passe"),
        ("EMAIL", "Correio eletrónico"),
        ("TELEFONE", "Telefone"),
        ("OUTRO", "Outro"),
    )
    PRIORIDADES = (("BAIXA", "Baixa"), ("NORMAL", "Normal"), ("ALTA", "Alta"), ("URGENTE", "Urgente"))
    ESTADOS = (
        ("NOVO", "Submetido"),
        ("ATRIBUIDO", "Atribuído"),
        ("EM_CURSO", "Em curso"),
        ("PENDENTE", "A aguardar"),
        ("RESOLVIDO", "Resolvido"),
        ("FECHADO", "Fechado"),
        ("CANCELADO", "Cancelado"),
    )
    ESTADOS_ABERTOS = ("NOVO", "ATRIBUIDO", "EM_CURSO", "PENDENTE")
    PASSOS = (("NOVO", "Submetido"), ("ATRIBUIDO", "Atribuído"), ("EM_CURSO", "Em curso"), ("RESOLVIDO", "Resolvido"), ("FECHADO", "Fechado"))

    class Meta:
        verbose_name = "Ticket Informática"
        verbose_name_plural = "Tickets Informática"
        ordering = ["-ano", "-numero_seq", "-id"]
        constraints = [models.UniqueConstraint(fields=["ano", "numero_seq"], name="uniq_ticket_informatica_numero_por_ano")]

    ano = models.PositiveIntegerField(editable=False, verbose_name="Ano")
    numero_seq = models.PositiveIntegerField(editable=False, verbose_name="Número")
    requerente = models.ForeignKey(PessoaVinculada, on_delete=models.PROTECT, related_name="tickets_informatica", verbose_name="Requerente")
    assunto = models.CharField(max_length=150, verbose_name="Assunto")
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, default="HARDWARE", verbose_name="Categoria")
    descricao = models.TextField(verbose_name="Descrição do problema")
    prioridade = models.CharField(max_length=10, choices=PRIORIDADES, default="NORMAL", verbose_name="Prioridade")
    material = models.ForeignKey(MaterialInformatico, null=True, blank=True, on_delete=models.SET_NULL, related_name="tickets", verbose_name="Equipamento")
    local = models.CharField(max_length=150, blank=True, default="", verbose_name="Local")
    contacto = models.CharField(max_length=60, blank=True, default="", verbose_name="Contacto (telefone / extensão)")
    estado = models.CharField(max_length=12, choices=ESTADOS, default="NOVO", verbose_name="Estado")
    tecnico = models.ForeignKey(PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL, related_name="tickets_informatica_atribuidos", verbose_name="Técnico")
    resolucao = models.TextField(blank=True, default="", verbose_name="Resolução")
    avaliacao = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Avaliação (1 a 5)")
    avaliacao_comentario = models.CharField(max_length=255, blank=True, default="", verbose_name="Comentário da avaliação")
    criado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="tickets_informatica_criados", verbose_name="Criado por")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    atribuido_em = models.DateTimeField(null=True, blank=True, verbose_name="Atribuído em")
    resolvido_em = models.DateTimeField(null=True, blank=True, verbose_name="Resolvido em")
    fechado_em = models.DateTimeField(null=True, blank=True, verbose_name="Fechado em")

    def save(self, *args, **kwargs):
        if not self.pk and not self.numero_seq:
            self.ano = self.ano or timezone.localdate().year
            maior = TicketInformatica.objects.filter(ano=self.ano).aggregate(m=models.Max("numero_seq"))["m"] or 0
            self.numero_seq = maior + 1
        super().save(*args, **kwargs)

    @property
    def referencia(self):
        return f"TI {self.numero_seq:03d}/{self.ano}"

    @property
    def aberto(self):
        return self.estado in self.ESTADOS_ABERTOS

    @property
    def passo_atual(self):
        """Índice do passo no percurso (A aguardar conta como «Em curso»)."""
        estado = "EM_CURSO" if self.estado == "PENDENTE" else self.estado
        chaves = [p[0] for p in self.PASSOS]
        return chaves.index(estado) if estado in chaves else -1

    def __str__(self):
        return f"{self.referencia} - {self.assunto}"


auditlog.register(TicketInformatica)


class TicketInformaticaEvento(models.Model):
    """Linha temporal do ticket. Os eventos internos (notas da SCSI) não são vistos pelo requerente."""
    TIPOS = (
        ("CRIACAO", "Criação"),
        ("ESTADO", "Mudança de estado"),
        ("ATRIBUICAO", "Atribuição"),
        ("MENSAGEM", "Mensagem"),
        ("NOTA", "Nota interna"),
        ("INTERVENCAO", "Intervenção"),
        ("AVALIACAO", "Avaliação"),
    )

    class Meta:
        verbose_name = "Ticket Informática - Evento"
        verbose_name_plural = "Tickets Informática - Eventos"
        ordering = ["criado_em", "id"]

    ticket = models.ForeignKey(TicketInformatica, on_delete=models.CASCADE, related_name="eventos", verbose_name="Ticket")
    tipo = models.CharField(max_length=12, choices=TIPOS, verbose_name="Tipo")
    texto = models.TextField(blank=True, default="", verbose_name="Texto")
    estado_novo = models.CharField(max_length=12, blank=True, default="", verbose_name="Estado")
    interno = models.BooleanField(default=False, verbose_name="Só para a SCSI")
    da_scsi = models.BooleanField(default=False, verbose_name="Escrito pela SCSI")
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="tickets_informatica_eventos", verbose_name="Autor")
    intervencao = models.ForeignKey("IntervencaoMaterialInformatico", null=True, blank=True, on_delete=models.SET_NULL, related_name="eventos_ticket", verbose_name="Intervenção")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")

    @property
    def estado_novo_display(self):
        return dict(TicketInformatica.ESTADOS).get(self.estado_novo, self.estado_novo)

    def __str__(self):
        return f"{self.ticket.referencia} - {self.get_tipo_display()}"


auditlog.register(TicketInformaticaEvento)


class TecnicoSCSI(models.Model):
    """Técnicos da SCSI: quem pode ser atribuído aos tickets e às manutenções do parque informático.

    Cada registo é um período de funções (início e, quando deixa de o ser, fim). Uma pessoa pode ter vários períodos.
    """

    class Meta:
        verbose_name = "Técnico da SCSI"
        verbose_name_plural = "Técnicos da SCSI"
        ordering = ["-data_inicio", "-id"]

    pessoa = models.ForeignKey(PessoaVinculada, on_delete=models.PROTECT, related_name="periodos_tecnico_scsi", verbose_name="Técnico")
    data_inicio = models.DateField(verbose_name="Início de funções")
    data_fim = models.DateField(null=True, blank=True, verbose_name="Fim de funções")
    observacoes = models.CharField(max_length=255, blank=True, default="", verbose_name="Observações")
    criado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="tecnicos_scsi_criados", verbose_name="Criado por")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    @staticmethod
    def filtro_em_funcoes(data=None, prefixo=""):
        """Q dos períodos em funções na data (hoje, por omissão). prefixo: ex. 'periodos_tecnico_scsi__'."""
        data = data or timezone.localdate()
        return models.Q(**{f"{prefixo}data_inicio__lte": data}) & (
            models.Q(**{f"{prefixo}data_fim__isnull": True}) | models.Q(**{f"{prefixo}data_fim__gte": data})
        )

    @property
    def situacao(self):
        """'em_funcoes' | 'a_iniciar' | 'terminado'."""
        hoje = timezone.localdate()
        if self.data_inicio > hoje:
            return "a_iniciar"
        if self.data_fim and self.data_fim < hoje:
            return "terminado"
        return "em_funcoes"

    def __str__(self):
        return f"{self.pessoa} ({self.data_inicio:%d/%m/%Y} - {self.data_fim:%d/%m/%Y})" if self.data_fim else f"{self.pessoa} (desde {self.data_inicio:%d/%m/%Y})"


auditlog.register(TecnicoSCSI)
