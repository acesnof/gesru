from django.contrib.auth.models import User
from modulos.administracao.models import *
from auditlog.registry import auditlog
from modulos.administracao.models import Generos, Paises, PostosConsulares, Distritos, Concelhos, Freguesias, \
    TiposEstadosCivis, PronomesTratamento
from smart_selects.db_fields import ChainedForeignKey
from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError

SITUACAO_GERAL_ESCOLHAS = (
    ('Militar', 'Militar'),
    ('Civil', 'Civil')
)


class PessoaNaoVinculada(models.Model):
    class Meta:
        ordering = ['nome']
        verbose_name = 'Pessoa Não Vinculada á Unidade'
        verbose_name_plural = 'Pessoas Não Vinculadas á Unidade'

    nome = models.CharField(max_length=200, null=True, verbose_name='Nome completo')
    apelido_em_uso = models.CharField(max_length=20, null=True, verbose_name='Apelido em uso')
    genero = models.ForeignKey(Generos, null=True, verbose_name='Género', on_delete=models.CASCADE)
    situacao_geral_temp = models.CharField(max_length=10, choices=SITUACAO_GERAL_ESCOLHAS, null=True, blank=True, verbose_name='Situação Geral')
    situacao_geral = models.ForeignKey(SituacoesGerais, null=True, verbose_name='Situação Geral', on_delete=models.SET_NULL)
    nim = models.CharField(max_length=20, null=True, blank=True, verbose_name='NIM')
    funcao_cargo = models.CharField(max_length=100, null=True, blank=True, verbose_name='Função/Cargo')
    posto_categoria_civil = ChainedForeignKey(PostosCategoriasCivis,
                                              chained_field="situacao_geral",
                                              chained_model_field="situacao_geral",
                                              null=True,
                                              blank=True,
                                              show_all=False,
                                              auto_choose=True,
                                              sort=True,
                                              verbose_name='Posto/Categoria Civil',
                                              on_delete=models.SET_NULL)
    categoria_militar = ChainedForeignKey(CategoriasMilitares,
                                          chained_field="posto_categoria_civil",
                                          chained_model_field="postos_categorias_civis",
                                          null=True,
                                          blank=True,
                                          show_all=False,
                                          auto_choose=True,
                                          sort=True,
                                          verbose_name='Categoria',
                                          on_delete=models.SET_NULL)
    extensao_posto = models.ForeignKey(ExtensoesPosto, null=True, blank=True, verbose_name='Extensão Posto', on_delete=models.CASCADE)
    unidade_estabelecimento_orgao = models.ForeignKey(UnidadesEstabelecimentosOrgaos, null=True, blank=True, verbose_name='Unidade/Estabelecimento/Orgão', on_delete=models.CASCADE)
    pronome_tratamento = models.ForeignKey(PronomesTratamento, null=True, blank=True, related_name='pronome_tratamento', verbose_name='Pronome de Tratamento', on_delete=models.CASCADE)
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
                                 on_delete=models.CASCADE)
    freguesia = ChainedForeignKey(Freguesias,
                                  chained_field="concelho",
                                  chained_model_field="concelho",
                                  null=True,
                                  blank=True,
                                  show_all=False,
                                  auto_choose=True,
                                  sort=True,
                                  verbose_name='Freguesia',
                                  on_delete=models.CASCADE)
    morada = models.CharField(max_length=200, null=True, blank=True, verbose_name='Morada')
    codigo_postal = models.CharField(max_length=7, null=True, blank=True, verbose_name='Código Postal (formato: 7 dígitos)')
    localidade = models.ForeignKey(Freguesias, null=True, blank=True, related_name='pessoas_nao_vinculadas_localidade', verbose_name='Localidade', on_delete=models.CASCADE)
    numero_telemovel = models.CharField(max_length=200, null=True, blank=True, verbose_name='N.º Telemóvel')
    codigo_antiguidade = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True, verbose_name='Antiguidade Relativa')
    ativo = models.BooleanField(default=True)
    foto = models.FileField(upload_to='img_fotos_pessoas/', blank=True, null=True, verbose_name='Foto')
    chefe_da_bmp = models.BooleanField(default=False, verbose_name='Chefe da Banda Militar Porto')

    def __str__(self):
        return '{}'.format(self.nome)

    def nome_apelido_em_uso(self):
        if self.nome and self.apelido_em_uso:
            n = self.nome.split()
            return '{} {}'.format(n[0], self.apelido_em_uso)
        else:
            n = self.nome.split()
            return '{} {}'.format(n[0], n[-1])

    def morada_completa(self):
        if self.codigo_postal:
            return '{}, {}-{} {}, {}'.format(self.morada, self.codigo_postal[:4], self.codigo_postal[4:7],
                                             self.localidade,
                                             self.concelho)

    def clean(self):
        super().clean()
        if self.chefe_da_bmp:
            # Verificar se já existe algum registro com chefe_da_bmp=True
            if PessoaNaoVinculada.objects.filter(chefe_da_bmp=True).exclude(id=self.id).exists():
                raise ValidationError("Só pode haver um Chefe da Banda Militar do Porto")


auditlog.register(PessoaNaoVinculada)
