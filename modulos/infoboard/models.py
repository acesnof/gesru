import os
from django.utils import timezone
from modulos.administracao.models import *
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.db import models
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from PIL import Image, ImageOps
from io import BytesIO

# Informação Importante

class InformacaoImportante(models.Model):
    class Meta:
        ordering = ['-id']
        verbose_name = 'Administração - Informação Importante'
        verbose_name_plural = 'Administração - Informações Importantes'

    titulo = models.CharField(max_length=60, null=True, blank=True, verbose_name='Título')
    descricao = models.CharField(max_length=190, null=True, blank=True, verbose_name='Informação')
    data_inicio = models.DateField(blank=False, null=True, verbose_name='Data de início')
    data_fim = models.DateField(blank=False, null=True, verbose_name='Data de fim')

    def __str__(self):
        return '{}'.format(self.titulo)

    def clean(self):
        data_inicio = self.data_inicio
        data_fim = self.data_fim
        if data_inicio > data_fim:
            raise ValidationError("A data de início não pode ser maior que a data de fim!")


auditlog.register(InformacaoImportante)



# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------

def _resize_image_to_max_width(uploaded_file, max_width=840, jpeg_quality=85):
    """
    Recebe um ficheiro (UploadedFile / FieldFile) e devolve um ContentFile redimensionado,
    mantendo proporção. Resistente a imagens grandes e a EXIF rotation.
    - PNG mantém PNG
    - JPEG/WEBP/etc converte para JPEG (RGB) para garantir compatibilidade e tamanho
    """
    if not uploaded_file:
        return None, None

    # Lê bytes do ficheiro
    try:
        uploaded_file.seek(0)
        raw = uploaded_file.read()
    except Exception:
        # Alguns FieldFile podem não suportar seek/read como esperado
        raw = uploaded_file.file.read()

    try:
        img = Image.open(BytesIO(raw))
        img = ImageOps.exif_transpose(img)  # corrige rotação de telemóveis (EXIF)
    except Exception:
        raise ValidationError("O ficheiro enviado não é uma imagem válida.")

    # Se já cabe, ainda assim vamos normalizar/otimizar (opcional)
    width, height = img.size
    if width > max_width:
        ratio = max_width / float(width)
        new_height = int(height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

    # Decide formato de saída
    original_format = (img.format or "").upper()
    # Se vier sem format (normal em uploads), tentamos pelo nome
    name_lower = (getattr(uploaded_file, "name", "") or "").lower()

    is_png = original_format == "PNG" or name_lower.endswith(".png")

    out = BytesIO()

    if is_png:
        # Mantém PNG (preserva transparência)
        img.save(out, format="PNG", optimize=True)
        new_ext = ".png"
        content_type = "image/png"
    else:
        # Converte para JPEG (compatível e geralmente mais leve)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(out, format="JPEG", quality=jpeg_quality, optimize=True, progressive=True)
        new_ext = ".jpg"
        content_type = "image/jpeg"

    out.seek(0)

    # Mantém nome base, troca extensão
    base = os.path.splitext(os.path.basename(getattr(uploaded_file, "name", "imagem")))[0]
    new_name = f"{base}{new_ext}"

    return ContentFile(out.read(), name=new_name), content_type


# -------------------------------------------------------------------
# Models
# -------------------------------------------------------------------

class Noticias(models.Model):
    ESCOLHAS = (
        ("1", "Sim"),
        ("0", "Não"),
    )

    class Meta:
        ordering = ["-id"]
        verbose_name = "Administração - Notícia"
        verbose_name_plural = "Administração - Notícias"

    noticia_titulo = models.CharField(max_length=70, null=True, blank=True, verbose_name="Título")
    noticia_texto = models.TextField(max_length=1000, null=True, blank=True, verbose_name="Texto")

    # ✅ Recomendado: ImageField em vez de FileField
    foto1 = models.ImageField(upload_to="img_noticias/", blank=True, null=True, verbose_name="Foto 1")
    foto2 = models.ImageField(upload_to="img_noticias/", blank=True, null=True, verbose_name="Foto 2")
    foto3 = models.ImageField(upload_to="img_noticias/", blank=True, null=True, verbose_name="Foto 3")

    atividade = models.CharField(max_length=255, choices=ESCOLHAS, default="1", verbose_name="Notícia ativa?")
    data = models.DateField(auto_now_add=True, null=True, verbose_name="Data")

    @property
    def ativa(self):
        return self.atividade == "1"

    def __str__(self):
        return f"{self.noticia_titulo}"

    def _processar_foto(self, field_name: str, max_width=840):
        """
        Redimensiona o ficheiro do campo `field_name` (foto1/foto2/foto3) antes de gravar.
        """
        field_file = getattr(self, field_name)
        if not field_file:
            return

        # Se já for um FieldFile (edit) ou UploadedFile (create), funciona igual
        content, _ct = _resize_image_to_max_width(field_file, max_width=max_width)

        if content is None:
            return

        # ⚠️ Importantíssimo: gravar no field com save=False para não fazer save recursivo
        getattr(self, field_name).save(content.name, content, save=False)

    def save(self, *args, **kwargs):
        # Processa antes de gravar (assim não dependemos de .path nem do storage)
        # Só tenta processar se houver ficheiro no campo
        if self.foto1:
            self._processar_foto("foto1", max_width=840)
        if self.foto2:
            self._processar_foto("foto2", max_width=840)
        if self.foto3:
            self._processar_foto("foto3", max_width=840)

        super().save(*args, **kwargs)


# auditlog.register(Noticias)  # mantém como tens no teu projeto


class Fotos(models.Model):
    class Meta:
        ordering = ["-data"]
        verbose_name = "Administração - Foto"
        verbose_name_plural = "Administração - Fotos"

    foto = models.ImageField(upload_to="fotos/", null=True, verbose_name="")
    data = models.DateTimeField(auto_now_add=True, null=True, verbose_name="Data")


class ControloVisualizacaoFotos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Administração - Foto - Controlo de Visualização'
        verbose_name_plural = 'Administração - Fotos - Controlo de Visualização'

    controlo = models.BooleanField(default=False, verbose_name='Visualização Ativa')


auditlog.register(ControloVisualizacaoFotos)


# Gravar um ficheiro com o mesmo nome por cima do existente.

class OverwriteStorage(FileSystemStorage):
    def get_available_name(self, name, *args, **kwargs):
        if self.exists(name):
            os.remove(os.path.join(settings.MEDIA_ROOT, name))
        return name


# Serviços

class Servicos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Administração - Serviço'
        verbose_name_plural = 'Administração - Serviços'

    escalas_servico = models.FileField(upload_to='excel_files', storage=OverwriteStorage(), null=True, verbose_name='Escalas')

    def clean(self):
        nome = os.path.split(self.escalas_servico.name)[1]
        valid_nome = ['previsao_escalas_servico_trocas_destrocas.xlsx']
        if not nome.lower() in valid_nome:
            raise ValidationError("O ficheiro tem que se chamar: previsao_escalas_servico_trocas_destrocas.xlsx")


auditlog.register(Servicos)


# Serviços

class ServicosAtivos(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name = 'Administração - Serviço Ativo?'
        verbose_name_plural = 'Administração - Serviços Ativos?'

    of_sup_ass = models.BooleanField(default=False, verbose_name='Oficial Superior Assistência')
    of_dia = models.BooleanField(default=False, verbose_name='Oficial Dia')
    grad_dia = models.BooleanField(default=False, verbose_name='Graduado Dia')
    cmdt_guarda = models.BooleanField(default=False, verbose_name='Comandante da Guarda')
    sarg_dia = models.BooleanField(default=False, verbose_name='Sargento Dia')
    cb_guarda = models.BooleanField(default=False, verbose_name='Cabo da Guarda')
    praca1_guarda = models.BooleanField(default=False, verbose_name='Praça 1 da Guarda')
    praca2_guarda = models.BooleanField(default=False, verbose_name='Praça 2 da Guarda')
    reforco1_guarda = models.BooleanField(default=False, verbose_name='Reforço 1 da Guarda')
    reforco2_guarda = models.BooleanField(default=False, verbose_name='Reforço 2 da Guarda')
    reforco3_guarda = models.BooleanField(default=False, verbose_name='Reforço 3 da Guarda')
    cb_dia = models.BooleanField(default=False, verbose_name='Cabo Dia')
    condutor_dia = models.BooleanField(default=False, verbose_name='Condutor Dia')


auditlog.register(ServicosAtivos)


# Aniverários

class AniversariosModo(models.Model):
    MODO = (
        ('1', 'Automático'),
        ('0', 'Manual'),
    )

    class Meta:
        ordering = ['modo']
        verbose_name = 'Administração - Aniversário Modo'
        verbose_name_plural = 'Administração - Aniversários Modo'

    modo = models.CharField(max_length=255, choices=MODO, default="0", verbose_name='Modo')

    def __str__(self):
        if self.modo == "1":
            return 'Modo Automático'.format(self.modo)
        else:
            return 'Modo Manual'.format(self.modo)


class Aniversarios(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Administração - Aniversário'
        verbose_name_plural = 'Administração - Aniversários'

    aniversariante1 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 1')
    aniversariante2 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 2')
    aniversariante3 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 3')
    aniversariante4 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 4')
    aniversariante5 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 5')
    aniversariante6 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 6')
    aniversariante7 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 7')
    aniversariante8 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 8')
    aniversariante9 = models.CharField(max_length=30, null=True, blank=True,
                                       verbose_name='Aniversariante 9')
    aniversariante10 = models.CharField(max_length=30, null=True, blank=True,
                                        verbose_name='Aniversariante 10')
    data = models.DateField(unique=True, null=True, verbose_name='Data')

    @property
    def hoje(self):
        return date.today() == self.data

    @property
    def nulo(self):
        return self.data is None


auditlog.register(Aniversarios)


# Ementa

class Ementa(models.Model):
    class Meta:
        ordering = ['-id']
        verbose_name = 'Administração - Ementa'
        verbose_name_plural = 'Administração - Ementas'

    data = models.DateField(unique=True, null=True, verbose_name='Data')
    pequeno_almoco = models.CharField(max_length=50, null=True, blank=True, verbose_name='Pequeno Almoço')
    sopa_almoco = models.CharField(max_length=50, null=True, blank=True, verbose_name='Sopa - Almoço')
    prato_almoco = models.CharField(max_length=50, null=True, blank=True, verbose_name='Prato - Almoço')
    vegetariano_almoco = models.CharField(max_length=50, null=True, blank=True, verbose_name='Vegetariano - Almoço')
    sobremesa_almoco = models.CharField(max_length=50, null=True, blank=True, verbose_name='Sobremesa - Almoço')
    sopa_jantar = models.CharField(max_length=50, null=True, blank=True, verbose_name='Sopa - Jantar')
    prato_jantar = models.CharField(max_length=50, null=True, blank=True, verbose_name='Prato - Jantar')
    vegetariano_jantar = models.CharField(max_length=50, null=True, blank=True, verbose_name='Vegetariano - Jantar')
    sobremesa_jantar = models.CharField(max_length=50, null=True, blank=True, verbose_name='Sobremesa - Jantar')

    def __str__(self):
        return '{}'.format(self.data)

    @property
    def hoje(self):
        hoje = timezone.now().date()
        ementa_data = self.data
        return hoje == ementa_data

    @property
    def atividade_reduzida(self):
        feriados = FeriadosGlobal.objects.values_list('data', flat=True)
        data_hoje = self.data
        return data_hoje.isoweekday() in (6, 7) or data_hoje in feriados


auditlog.register(Ementa)
