from django.contrib.auth.models import User
from modulos.administracao.models import *
from django.utils import timezone
from modulos.pessoas.naovinculadas.models import *
from modulos.administracao.models import FormandosUEOOrigem
from django.db import models
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.pessoas.vinculadas.models import *


class LouvorImpressao(models.Model):
    criado_por = models.ForeignKey(User, on_delete=models.CASCADE, related_name='louvores_impressao')
    # Secretaria dona do rascunho (ver views_impressao_louvores.AREAS): cada uma só vê os seus
    area = models.CharField('Área', max_length=20, default='secpes', db_index=True)
    titulo = models.CharField('Título do rascunho', max_length=150, blank=True)
    cabecalho_instituicao = models.CharField('Instituição', max_length=100, blank=True, default='Exército Português')
    cabecalho_unidade = models.CharField('Unidade', max_length=100, blank=True, default='Regimento de Transmissões')
    cabecalho_titulo = models.CharField('Título do diploma', max_length=100, blank=True, default='Diploma de Louvor')
    texto = models.TextField('Texto do louvor')
    data_louvor = models.DateField('Data do louvor', default=timezone.localdate)
    nome_signatario = models.CharField('Nome de quem assina', max_length=150)
    posto_signatario = models.CharField('Posto', max_length=80)
    funcao_signatario = models.CharField('Função de quem assina', max_length=100, default='O Comandante', blank=True)
    tamanho_assinatura = models.PositiveSmallIntegerField('Letra (pt)', default=15)
    ordem_servico = models.CharField('Publicação em Ordem de Serviço', max_length=150, blank=True)
    tamanho_ordem_servico = models.PositiveSmallIntegerField('Letra (pt)', default=15)
    fonte = models.CharField('Tipo de letra', max_length=120, default='Monotype Corsiva')
    italico = models.BooleanField('Itálico', default=True)
    tamanho_letra = models.DecimalField('Letra (pt)', max_digits=4, decimal_places=1, default=12)
    espacamento = models.DecimalField('Espaçamento', max_digits=3, decimal_places=2, default=1.5)
    avanco = models.DecimalField('Avanço (cm)', max_digits=3, decimal_places=1, default=1.5)
    paginas = models.PositiveSmallIntegerField('Páginas', default=1)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-atualizado_em', '-pk']

    def __str__(self):
        if self.titulo:
            return self.titulo
        return f'Louvor sem título #{self.pk}' if self.pk else 'Louvor sem título'


class GACCategoriaEvento(models.Model):
    nome = models.CharField('Nome', max_length=80, unique=True)
    cor = models.CharField('Cor', max_length=7, default='#2eb395')
    cerimonia_externa_comandante = models.BooleanField('Cerimónia Externa Comandante', default=False)
    comandante = models.ForeignKey(PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='gac_categorias_comandante', verbose_name='Comandante')

    class Meta:
        ordering = ['nome']
        verbose_name = 'GAC — Categoria de eventos'
        verbose_name_plural = 'GAC — Categorias de eventos'

    def __str__(self):
        return self.nome


class GACEvento(models.Model):
    CONVITE_ETAPAS = (
        ('convite_recebido', 'Convite recebido no gabinete'),
        ('convite_encaminhado', 'Encaminhado ao Comandante'),
        ('convite_resposta_recebida', 'Resposta do Comandante recebida'),
        ('convite_entidade_respondida', 'Resposta enviada à entidade'),
    )
    convite_entidade = models.CharField('Entidade que convida', max_length=240, blank=True)
    convite_gesdoc = models.CharField('N.º GesDoc do convite', max_length=100, blank=True)
    convite_via_rececao = models.CharField('Via de receção', max_length=10, blank=True,
                                           choices=[('email', 'E-mail'), ('gesdoc', 'GesDoc'), ('verbal', 'Verbal'), ('outro', 'Outro')])
    convite_rececao_observacoes = models.CharField('Observações da receção', max_length=240, blank=True)
    convite_limite_resposta = models.DateField('Data limite de resposta', null=True, blank=True)
    convite_recebido = models.BooleanField(default=False)
    convite_recebido_em = models.DateTimeField(null=True, blank=True)
    convite_encaminhado = models.BooleanField(default=False)
    convite_encaminhado_em = models.DateTimeField(null=True, blank=True)
    convite_resposta_recebida = models.BooleanField(default=False)
    convite_resposta_recebida_em = models.DateTimeField(null=True, blank=True)
    convite_entidade_respondida = models.BooleanField(default=False)
    convite_entidade_respondida_em = models.DateTimeField(null=True, blank=True)
    convite_data_envio_resposta = models.DateField('Data de envio da resposta', null=True, blank=True)
    convite_decisao = models.CharField('Decisão do Comandante', max_length=20, blank=True,
                                       choices=[('participa', 'Participa'), ('nao_participa', 'Não participa'),
                                                ('representante', 'Aceita e envia representante')])
    convite_representante = models.CharField('Identificação do representante', max_length=240, blank=True)
    titulo = models.CharField('Título', max_length=180)
    descricao = models.TextField('Descrição', blank=True)
    local = models.CharField('Local', max_length=240, blank=True)
    inicio = models.DateTimeField('Início', db_index=True)
    fim = models.DateTimeField('Fim', db_index=True)
    dia_inteiro = models.BooleanField('Dia inteiro', default=False)
    participantes = models.ManyToManyField(PessoaVinculada, blank=True, related_name='gac_eventos')
    participantes_externos = models.TextField('Identificação dos participantes externos', blank=True)
    tem_guia_marcha = models.BooleanField('Tem Guia de Marcha associada', default=False)
    guia_marcha_pedida = models.BooleanField('Guia de Marcha já pedida', default=False)
    guia_marcha_data_pedido = models.DateField('Data do pedido', null=True, blank=True)
    guia_marcha_gesdoc = models.CharField('N.º GesDoc', max_length=100, blank=True)
    observacoes = models.TextField('Observações', blank=True)
    cancelado = models.BooleanField('Cancelado', default=False)
    cancelado_em = models.DateTimeField(null=True, blank=True)
    categoria = models.ForeignKey(GACCategoriaEvento, blank=True, null=True,
                                  on_delete=models.SET_NULL, related_name='eventos')
    criado_por = models.ForeignKey(User, null=True, on_delete=models.SET_NULL,
                                   related_name='gac_eventos_criados')
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['inicio', 'titulo']
        verbose_name = 'GAC — Evento'
        verbose_name_plural = 'GAC — Eventos'
        constraints = [models.CheckConstraint(condition=models.Q(fim__gt=models.F('inicio')),
                                              name='gac_evento_fim_apos_inicio')]

    def __str__(self):
        return self.titulo

    @property
    def convite_estado(self):
        if not self.categoria or not self.categoria.cerimonia_externa_comandante:
            return ''
        for field, label in self.CONVITE_ETAPAS:
            if not getattr(self, field):
                return {
                    'convite_recebido': 'Aguardar receção do convite',
                    'convite_encaminhado': 'Encaminhar ao Comandante',
                    'convite_resposta_recebida': 'Aguardar decisão do Comandante',
                    'convite_entidade_respondida': 'Responder à entidade',
                }[field]
        return 'Tratamento concluído'


auditlog.register(GACCategoriaEvento)
auditlog.register(GACEvento)


class SeparadorLicencasSIG(models.Model):
    nome = models.CharField(max_length=50)
    indicacao = models.TextField(blank=True)
    codigo_sig = models.CharField('Cód. SIG', max_length=20, blank=True)
    artigos = models.ManyToManyField(ArtigosPassaportes, related_name='separadores_sig')

    class Meta:
        ordering = ['id']
        verbose_name = 'Separador de licenças SIG'
        verbose_name_plural = 'Separadores de licenças SIG'

    def __str__(self):
        return self.nome


class EntidadeRequisitante(models.Model):
    class Meta:
        ordering = ['abreviatura']
        verbose_name = 'Reabastecimento - Entidade Requisitante'
        verbose_name_plural = 'Reabastecimento - Entidades Requisitantes'

    nome = models.CharField(max_length=100, null=True)
    abreviatura = models.CharField(max_length=100, null=True)
    dependencia = models.ForeignKey("self", related_name='dependencia_entidade_requisitante', on_delete=models.CASCADE, null=True, blank=True)
    niveis_aprovacao = models.PositiveIntegerField(default=0, null=True)
    ativa = models.BooleanField(default=True)

    def __str__(self):
        return '{}'.format(self.abreviatura)


auditlog.register(EntidadeRequisitante)


class AcessosRequisitante(models.Model):
    class Meta:
        ordering = ['entidade_requisitante']
        verbose_name = 'Reabastecimento - Permissãodo Requisitante'
        verbose_name_plural = 'Reabastecimento - Permissões dos Requisitantes'

    entidade_requisitante = models.ForeignKey(EntidadeRequisitante, related_name='permissao_entidade_requisitante', on_delete=models.CASCADE, null=True, blank=True)
    pessoa = models.ForeignKey(PessoaVinculada, related_name='pessoa_permissao_requisitante', on_delete=models.CASCADE, null=True, blank=True)
    aprova_1 = models.BooleanField(default=False)
    aprova_2 = models.BooleanField(default=False)
    aprova_3 = models.BooleanField(default=False)

    def __str__(self):
        return '{} - {}'.format(self.entidade_requisitante, self.pessoa)


auditlog.register(AcessosRequisitante)


class TipoMaterialRequisicao(models.Model):
    """Tipos de material do Reabastecimento (Escritório, Cave, ...), geridos na Administração."""
    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = 'Reabastecimento - Tipo de material'
        verbose_name_plural = 'Reabastecimento - Tipos de material'

    nome = models.CharField(max_length=100, unique=True, verbose_name='Nome')
    ordem = models.PositiveIntegerField(default=0, verbose_name='Ordem')

    def __str__(self):
        return self.nome

    @classmethod
    def nomes(cls):
        return list(cls.objects.values_list('nome', flat=True))


auditlog.register(TipoMaterialRequisicao)


class MaterialRequisicao(models.Model):
    TIPO = (
        ("Escritório", "Escritório"),
        ("Cave", "Cave"),
        ("Limpeza", "Limpeza"),
        ("Diversos", "Diversos"),
    )

    class Meta:
        ordering = ['tipo', 'designacao']
        verbose_name = 'Reabastecimento - Requisição - Material a requisitar'
        verbose_name_plural = 'Reabastecimento - Requisições - Material a requisitar'

    tipo = models.CharField(max_length=100, null=True)  # nome de um TipoMaterialRequisicao
    designacao = models.CharField(max_length=100, null=True)
    aviso_minimo = models.PositiveIntegerField(null=True)
    vpo = models.PositiveIntegerField(null=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return '[{}] {}'.format(self.tipo, self.designacao)


auditlog.register(MaterialRequisicao)


class Requisicao(models.Model):
    class Meta:
        ordering = ['-data']
        verbose_name = 'Reabastecimento - Requisição'
        verbose_name_plural = 'Reabastecimento - Requisições'

    data = models.DateField(null=True, blank=True)
    numero_interno = models.CharField(max_length=100, null=True, blank=True)
    entidade_requisitante = models.ForeignKey(EntidadeRequisitante, on_delete=models.CASCADE)
    nr_gesdoc = models.CharField(max_length=100, null=True, blank=True)
    observacoes = models.CharField(max_length=100, null=True, blank=True)

    aprovada_1 = models.BooleanField(default=False)
    pessoa_aprovada_1 = models.ForeignKey(User, related_name='aprovada_1_por', on_delete=models.CASCADE, null=True, blank=True)
    data_aprovada_1 = models.DateTimeField(null=True, blank=True)

    aprovada_2 = models.BooleanField(default=False)
    pessoa_aprovada_2 = models.ForeignKey(User, related_name='aprovada_2_por', on_delete=models.CASCADE, null=True, blank=True)
    data_aprovada_2 = models.DateTimeField(null=True, blank=True)

    aprovada_3 = models.BooleanField(default=False)
    pessoa_aprovada_3 = models.ForeignKey(User, related_name='aprovada_3_por', on_delete=models.CASCADE, null=True, blank=True)
    data_aprovada_3 = models.DateTimeField(null=True, blank=True)

    para_levantamento = models.BooleanField(default=False)
    data_para_levantamento = models.DateField(null=True, blank=True)
    levantamento_observacoes = models.CharField(max_length=100, null=True, blank=True)

    recebida = models.BooleanField(default=False)
    data_recebida = models.DateField(null=True, blank=True)
    recebida_observacoes = models.CharField(max_length=100, null=True, blank=True)
    pessoa_recebida = models.ForeignKey(User, related_name='recebida_por', on_delete=models.CASCADE, null=True, blank=True)

    concluida = models.BooleanField(default=False)
    data_concluida = models.DateField(null=True, blank=True)
    concluida_observacoes = models.CharField(max_length=100, null=True, blank=True)
    pessoa_concluida = models.ForeignKey(User, related_name='concluida_por', on_delete=models.CASCADE, null=True, blank=True)

    cancelada = models.BooleanField(default=False)
    data_cancelada = models.DateField(null=True, blank=True)
    cancelada_observacoes = models.CharField(max_length=100, null=True, blank=True)
    pessoa_cancelada = models.ForeignKey(User, related_name='cancelada_por', on_delete=models.CASCADE, null=True, blank=True)

    criado_por = models.ForeignKey(User, related_name='requisicao_criada_por', on_delete=models.CASCADE, null=True, blank=True)
    atualizado_por = models.ForeignKey(User, related_name='requisicao_atualizada_por', on_delete=models.CASCADE, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    atualizado_em = models.DateTimeField(auto_now=True, null=True, blank=True)

    pronta_para_aprovacao = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Obtenha o usuário logado a partir dos kwargs
        user = kwargs.pop('user', None)

        # Verifique se a requisição já existe no banco de dados (edição)
        if self.pk:
            requisicao_atual = Requisicao.objects.get(pk=self.pk)

            # Verificar se o campo `recebida` mudou para `True`
            if self.recebida and not requisicao_atual.recebida:
                if user:  # Se o usuário estiver disponível, registre quem marcou como recebida
                    self.pessoa_recebida = user

            # Verificar se o campo `concluida` mudou para `True`
            if self.concluida and not requisicao_atual.concluida:
                if user:  # Se o usuário estiver disponível, registre quem marcou como concluida
                    self.pessoa_concluida = user

            if self.cancelada and not requisicao_atual.cancelada:
                if user:  # Se o usuário estiver disponível, registre quem marcou como cancelada
                    self.pessoa_cancelada = user

        # Lógica existente para salvar e gerar o `numero_interno`
        super().save(*args, **kwargs)

        if not self.numero_interno:
            ano_atual = timezone.now().year
            ano_atual_abreviado = str(ano_atual)[-2:]
            self.numero_interno = f'{self.id}/{self.entidade_requisitante.abreviatura}/{ano_atual_abreviado}'
            super().save(*args, **kwargs)

    def __str__(self):
        return '[{}] Req. n.º: {} | {}'.format(self.data, self.numero_interno, self.entidade_requisitante)


auditlog.register(Requisicao)


class ElementosRequisicao(models.Model):
    class Meta:
        ordering = ['requisicao']
        verbose_name = 'Reabastecimento - Requisição - Elemento'
        verbose_name_plural = 'Reabastecimento - Requisições - Elementos'

    requisicao = models.ForeignKey(Requisicao, on_delete=models.CASCADE)
    material = models.ForeignKey(MaterialRequisicao, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(null=True)
    observacoes = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return '{} | Material: {} | Qtd.: {}'.format(self.requisicao, self.material, self.quantidade)


auditlog.register(ElementosRequisicao)


class Material(models.Model):
    class Meta:
        ordering = ['designacao', 'data_adicao']
        verbose_name = 'Reabastecimento - Material'
        verbose_name_plural = 'Reabastecimento - Materiais'

    codigo = models.CharField(max_length=100, null=True)
    designacao = models.CharField(max_length=100, null=True)
    material_requisicao = models.ForeignKey(MaterialRequisicao, related_name='material_material_requisicao', null=True, blank=True, on_delete=models.CASCADE)
    valor_com_iva = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    data_adicao = models.DateField(null=True)
    data_fim_uso = models.DateField(null=True, blank=True)

    def __str__(self):
        return '{} ({}€)'.format(self.designacao, self.valor_com_iva)


auditlog.register(Material)


class Entradas(models.Model):
    class Meta:
        ordering = ['material', 'data_entrada']
        verbose_name = 'Reabastecimento - Entrada'
        verbose_name_plural = 'Reabastecimento - Entradas'

    codigo = models.CharField(max_length=100)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantidade_entrada = models.PositiveIntegerField(default=0)
    data_entrada = models.DateField()
    fornecedor = models.CharField(max_length=100)

    criado_por = models.ForeignKey(User, related_name='entrada_criado_por', on_delete=models.CASCADE, null=True, blank=True)
    atualizado_por = models.ForeignKey(User, related_name='entrada_atualizado_por', on_delete=models.CASCADE, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return '[{}] {} | Qtd: {}'.format(self.data_entrada, self.material, self.quantidade_entrada)


auditlog.register(Entradas)


class Deposito(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'Reabastecimento - Depósito'
        verbose_name_plural = 'Reabastecimento - Depósitos'

    material = models.OneToOneField(Material, on_delete=models.CASCADE)
    existencias_finais = models.IntegerField(default=0)
    total_entradas = models.IntegerField(default=0)
    total_saidas = models.IntegerField(default=0)

    def __str__(self):
        return '{} | Val. Unitário: {} | Qtd em Depósito: {}'.format(self.material, self.material.valor_com_iva, self.existencias_finais)


auditlog.register(Deposito)


class Saidas(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'Reabastecimento - Saída'
        verbose_name_plural = 'Reabastecimento - Saídas'

    requisicao = models.ForeignKey(Requisicao, null=True, blank=True, on_delete=models.CASCADE)
    elemento_requisicao = models.ForeignKey(ElementosRequisicao, null=True, blank=True, on_delete=models.CASCADE)
    ajuste = models.BooleanField(default=False)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantidade_saida = models.PositiveIntegerField(default=0)
    data_saida = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    criado_por = models.ForeignKey(User, related_name='saida_criado_por', on_delete=models.CASCADE, null=True, blank=True)
    atualizado_por = models.ForeignKey(User, related_name='saida_atualizado_por', on_delete=models.CASCADE, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return '[{}] {} | Qtd: {}'.format(self.requisicao, self.material, self.quantidade_saida)


auditlog.register(Saidas)


class DepositosEntidadesRequisitantesEntradas(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'Reabastecimento - Entrada no Depósito da Entidade Requisitante'
        verbose_name_plural = 'Reabastecimento - Entradas nos Depósitos das Entidades Requisitantes'

    entidade_requisitante = models.ForeignKey(EntidadeRequisitante, related_name='entradas_deposito_entidade_requisitante', on_delete=models.CASCADE, null=True, blank=True)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantidade_entrada = models.PositiveIntegerField(default=0)
    data_entrada = models.DateField(null=True, blank=True)
    recebida = models.BooleanField(default=False)
    requisicao = models.ForeignKey(Requisicao, null=True, blank=True, on_delete=models.CASCADE)

    def __str__(self):
        return '[{}] [{}] | Qtd. Entrada: {} | Recebida? {} | Data: {} | Requisição: {}'.format(self.entidade_requisitante, self.material, self.quantidade_entrada, self.recebida, self.data_entrada, self.requisicao.numero_interno)


class DepositosEntidadesRequisitantesSaidas(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'Reabastecimento - Saída do Depósito da Entidade Requisitante'
        verbose_name_plural = 'Reabastecimento - Saídas dos Depósitos das Entidades Requisitantes'

    entidade_requisitante = models.ForeignKey(EntidadeRequisitante, related_name='saidas_deposito_entidade_requisitante', on_delete=models.CASCADE, null=True, blank=True)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantidade_saida = models.PositiveIntegerField(default=0)
    data_saida = models.DateField(null=True, blank=True)
    observacoes = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return '[{}] [{}] | Saída: {} | Data Saída: {}'.format(self.entidade_requisitante, self.material, self.quantidade_saida, self.data_saida)


auditlog.register(DepositosEntidadesRequisitantesSaidas)

# SECRETARIA DO COMANDO

from datetime import datetime
from django.db import models


class SecretariaComandoRelacaoGuiasMarcha(models.Model):
    class Meta:
        ordering = ['pk']
        verbose_name = 'Secretaria Comando - Relação de Guias de Marcha'
        verbose_name_plural = 'Secretaria Comando - Relações de Guias de Marcha'

    guias_marcha = models.ManyToManyField(GuiasMarcha, related_name='secretaria_comando_relacao_guias_marha', blank=False)
    numero = models.PositiveIntegerField(blank=True, null=True, verbose_name="Número")
    ano = models.PositiveIntegerField(blank=True, verbose_name="Ano")
    destino = models.CharField(max_length=100, null=True, blank=True, verbose_name="Destino")
    criado_em = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.ano:
            self.ano = datetime.now().year

        if not self.numero:
            ultimo_registro = SecretariaComandoRelacaoGuiasMarcha.objects.filter(ano=self.ano).order_by('-numero').first()

            if ultimo_registro:
                self.numero = ultimo_registro.numero + 1
            else:
                self.numero = 1

        super().save(*args, **kwargs)

    def __str__(self):
        return '{} - {}'.format(self.numero, self.destino)


auditlog.register(SecretariaComandoRelacaoGuiasMarcha)


class EstatutoTrabalhadorEstudante(models.Model):
    class Meta:
        ordering = ['pessoa']
        verbose_name = 'Secção Pessoal - Estatuto Trabalhador/Estudante'
        verbose_name_plural = 'Secção Pessoal - Estatutos Trabalhador/Estudante'

    pessoa = models.ForeignKey(PessoaVinculada, null=True, blank=False, on_delete=models.CASCADE)
    disciplina = models.CharField(max_length=300, null=True, blank=False, verbose_name='Disciplina')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {}'.format(self.pessoa, self.disciplina)


auditlog.register(EstatutoTrabalhadorEstudante)


class EstatutoTrabalhadorEstudanteAtribuicaoDias(models.Model):
    class Meta:
        ordering = ['disciplina']
        verbose_name = 'Secção Pessoal - Estatuto Trabalhador/Estudante - Gestão Dias/Disciplina'
        verbose_name_plural = 'Secção Pessoal - Estatutos Trabalhador/Estudante'

    disciplina = models.ForeignKey(EstatutoTrabalhadorEstudante, null=True, blank=False, on_delete=models.CASCADE)
    data = models.DateField(null=True, blank=False, verbose_name='Data')
    observacoes = models.CharField(max_length=300, null=True, blank=True, verbose_name='Observações')

    def __str__(self):
        return '{} - {}'.format(self.disciplina, self.data)


auditlog.register(EstatutoTrabalhadorEstudanteAtribuicaoDias)


from modulos.administracao.paises import PAISES, bandeira_pais  # noqa: E402


class NomeacaoPessoaTipo(models.Model):
    class Meta:
        ordering = ["tipo"]
        verbose_name = "Secção de Pessoal - Nomeação de Pessoal - Tipo"
        verbose_name_plural = "Secção de Pessoal - Nomeação de Pessoal - Tipos"

    tipo = models.TextField(null=False, blank=True, default="", verbose_name="Designação do Tipo")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")
    fnd_end_cargos_estrangeiro = models.BooleanField(default=False, verbose_name="FND/END/Cargos Estrangeiro")
    desativado = models.BooleanField(
        default=False, verbose_name="Desativado",
        help_text="Um tipo desativado deixa de aparecer na lista, tal como todas as suas designações.",
    )

    def __str__(self):
        return f"{self.tipo}"


auditlog.register(NomeacaoPessoaTipo)


class NomeacaoPessoaDesignacao(models.Model):
    class Meta:
        ordering = ["tipo__tipo", "designacao"]
        verbose_name = "Secção de Pessoal - Nomeação de Pessoal - Designação"
        verbose_name_plural = "Secção de Pessoal - Nomeação de Pessoal - Designações"

    tipo = models.ForeignKey(
        NomeacaoPessoaTipo,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="designacoes",
        verbose_name="Tipo",
    )
    designacao = models.TextField(null=True, blank=True, verbose_name="Designação do Grupo/Comissão/OB")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")
    nr_elementos = models.PositiveIntegerField(null=True, blank=True, verbose_name="Total Elementos (se aplicável)")
    pais = models.CharField(
        max_length=2, blank=True, default="", choices=PAISES, verbose_name="País",
        help_text="Só para tipos FND/END/Cargos no Estrangeiro.",
    )
    CATEGORIA_FND = "FND"
    CATEGORIA_END = "END"
    CATEGORIA_CARGO = "CARGO"
    CATEGORIAS_ESTRANGEIRO = [
        (CATEGORIA_FND, "FND"),
        (CATEGORIA_END, "END"),
        (CATEGORIA_CARGO, "Cargo Internacional"),
    ]
    categoria_estrangeiro = models.CharField(
        max_length=5, blank=True, default="", choices=CATEGORIAS_ESTRANGEIRO, verbose_name="FND / END / Cargo Internacional",
        help_text="Só para tipos FND/END/Cargos no Estrangeiro.",
    )
    data_chegada_to = models.DateField(
        null=True, blank=True, verbose_name="Data de chegada ao TO",
        help_text="FND, END e Cargos Internacionais.",
    )
    unidade_aprontadora = models.ForeignKey(
        "administracao.FormandosUEOOrigem", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="nomeacao_designacoes_aprontadas", verbose_name="Unidade aprontadora",
        help_text="Só para FND.",
    )
    desativado = models.BooleanField(default=False, verbose_name="Desativado")
    data_termino = models.DateField(
        null=True, blank=True, verbose_name="Data de término",
        help_text="A partir desta data a designação passa para o Histórico e as nomeações terminam nessa data.",
    )

    @property
    def bandeira(self):
        return bandeira_pais(self.pais)

    def terminada(self, dia):
        """Terminada a partir da data de término (inclusive)."""
        return bool(self.data_termino and self.data_termino <= dia)

    def __str__(self):
        tipo_txt = self.tipo.tipo if self.tipo else "Sem Tipo"
        return f"[{tipo_txt}] {self.designacao or ''}"


auditlog.register(NomeacaoPessoaDesignacao)


class NomeacaoPessoaAtribuicao(models.Model):
    class Meta:
        ordering = ["-data", "-id"]
        verbose_name = "Secção de Pessoal - Nomeação de Pessoal - Atribuição"
        verbose_name_plural = "Secção de Pessoal - Nomeação de Pessoal - Atribuições"

    designacao = models.ForeignKey(
        NomeacaoPessoaDesignacao,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="atribuicoes",
        verbose_name="Designação",
    )
    data = models.DateField(null=True, blank=False, verbose_name="Data de início")
    data_fim = models.DateField(
        null=True, blank=True, verbose_name="Data de fim",
        help_text="A pessoa só deixa a posição quando tiver data de fim.",
    )
    ordem_servico = models.TextField(null=True, blank=True, verbose_name="Ordem Serviço")
    pessoa = models.ForeignKey(PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Pessoa Nomeada")
    data_chegada_pais = models.DateField(
        null=True, blank=True, verbose_name="Data de chegada ao País",
        help_text="Só para END e Cargos Internacionais.",
    )
    ignorar_situacao_atual = models.BooleanField(
        default=False, verbose_name="Ignorar Situação Atual",
        help_text="Caso a pessoa não seja um elemento Ativo da Unidade, mas tem nomeação válida.",
    )
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")

    def __str__(self):
        desig = self.designacao.designacao if self.designacao else "Sem Designação"
        pessoa = self.pessoa.nome if self.pessoa else "Sem Pessoa"
        return f"[{desig}] {pessoa}"


auditlog.register(NomeacaoPessoaAtribuicao)


class PessoasVinculadasAlteracoesIndividuais(models.Model):
    class Meta:
        ordering = ["tipo", "data", "identificacao"]
        verbose_name = "Secção de Pessoal - Alteração Individual"
        verbose_name_plural = "Secção de Pessoal - Alterações Individuais"

    tipo = models.ForeignKey(TiposAlteracaoIndividual, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Tipo")
    data = models.DateField(null=True, blank=False, verbose_name="Data")
    identificacao = models.TextField(null=True, blank=False, verbose_name="Identificacao")
    subunidade = models.TextField(null=True, blank=False, verbose_name="Subunidade")
    gesdoc_externa = models.TextField(null=True, blank=True, verbose_name="GesDoc (Externo)")
    gesdoc_interno = models.TextField(null=True, blank=True, verbose_name="GesDoc (Interno)")
    motivo = models.TextField(null=True, blank=True, verbose_name="Motivo")
    ordem_servico = models.TextField(null=True, blank=True, verbose_name="O.S.")
    referencias = models.TextField(null=True, blank=True, verbose_name="Referências")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")


auditlog.register(PessoasVinculadasAlteracoesIndividuais)
