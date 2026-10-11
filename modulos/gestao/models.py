from django.contrib.auth.models import User
from modulos.administracao.models import *
from django.utils import timezone
from modulos.pessoas.naovinculadas.models import *
from modulos.administracao.models import FormandosUEOOrigem
from django.db import models
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.pessoas.vinculadas.models import *


class SeparadorLicencasSIG(models.Model):
    nome = models.CharField(max_length=50)
    indicacao = models.TextField(blank=True)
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

    tipo = models.CharField(max_length=100, null=True, choices=TIPO)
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

    pessoa = models.ForeignKey(PessoaVinculada, null=True, blank=False,  on_delete=models.CASCADE)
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


class NomeacaoPessoaTipo(models.Model):
    class Meta:
        ordering = ["tipo"]
        verbose_name = "Secção de Pessoal - Nomeação de Pessoal - Tipo"
        verbose_name_plural = "Secção de Pessoal - Nomeação de Pessoal - Tipos"

    tipo = models.TextField(null=False, blank=True, default="", verbose_name="Designação do Tipo")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")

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
    data = models.DateField(null=True, blank=False, verbose_name="Data")
    ordem_servico = models.TextField(null=True, blank=True, verbose_name="Ordem Serviço")
    pessoa = models.ForeignKey(PessoaVinculada, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Pessoa Nomeada")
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
    gesdoc_externa  = models.TextField(null=True, blank=True, verbose_name="GesDoc (Externo)")
    gesdoc_interno  = models.TextField(null=True, blank=True, verbose_name="GesDoc (Interno)")
    motivo = models.TextField(null=True, blank=True, verbose_name="Motivo")
    ordem_servico = models.TextField(null=True, blank=True, verbose_name="O.S.")
    referencias = models.TextField(null=True, blank=True, verbose_name="Referências")
    observacoes = models.TextField(null=True, blank=True, verbose_name="Observações")

auditlog.register(PessoasVinculadasAlteracoesIndividuais)


