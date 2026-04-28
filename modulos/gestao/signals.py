from django.db.models import Sum
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Entradas, Saidas, Deposito
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Saidas, DepositosEntidadesRequisitantesEntradas
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Requisicao, DepositosEntidadesRequisitantesEntradas


@receiver(post_save, sender=Entradas)
@receiver(post_save, sender=Saidas)
@receiver(post_delete, sender=Entradas)
@receiver(post_delete, sender=Saidas)
def atualizar_existencias_deposito(sender, instance, **kwargs):
    material = instance.material
    deposito, created = Deposito.objects.get_or_create(material=material)
    deposito.total_entradas = Entradas.objects.filter(material=material).aggregate(Sum('quantidade_entrada'))['quantidade_entrada__sum'] or 0
    deposito.total_saidas = Saidas.objects.filter(material=material).aggregate(Sum('quantidade_saida'))['quantidade_saida__sum'] or 0
    deposito.existencias_finais = deposito.total_entradas - deposito.total_saidas
    deposito.save()


from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Saidas, DepositosEntidadesRequisitantesEntradas, Requisicao


@receiver(post_save, sender=Saidas)
def criar_entrada_deposito(sender, instance, created, **kwargs):
    """
    Função para criar uma nova entrada no depósito da entidade requisitante sempre que uma saída for registrada.
    Inclui o campo 'requisicao' na entrada criada.
    """
    if created:
        requisicao = instance.requisicao
        entidade_requisitante = requisicao.entidade_requisitante if requisicao else None

        # Criando a nova entrada no depósito da entidade requisitante
        DepositosEntidadesRequisitantesEntradas.objects.create(
            entidade_requisitante=entidade_requisitante,
            material=instance.material,
            quantidade_entrada=instance.quantidade_saida,
            recebida=requisicao.recebida if requisicao else False,  # Copiando o campo recebida da requisição
            requisicao=requisicao  # Associando a entrada à requisição específica
        )


@receiver(post_delete, sender=Saidas)
def deletar_entrada_ao_deletar_saida(sender, instance, **kwargs):
    """
    Função para deletar a entrada no depósito da entidade requisitante quando uma saída for deletada.
    """
    requisicao = instance.requisicao
    entidade_requisitante = requisicao.entidade_requisitante if requisicao else None

    # Procurar a entrada correspondente no modelo DepositosEntidadesRequisitantesEntradas
    entrada = DepositosEntidadesRequisitantesEntradas.objects.filter(
        entidade_requisitante=entidade_requisitante,
        material=instance.material
    ).first()

    # Se a entrada existir, deletamos a entrada
    if entrada:
        entrada.delete()


@receiver(post_save, sender=Requisicao)
def atualizar_recebida_entradas(sender, instance, **kwargs):
    """
    Função para atualizar o campo 'recebida' nas entradas do depósito sempre que o campo 'recebida' da requisição mudar.
    """
    entradas = DepositosEntidadesRequisitantesEntradas.objects.filter(entidade_requisitante=instance.entidade_requisitante)

    for entrada in entradas:
        entrada.recebida = instance.recebida
        entrada.save()


from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import DepositosEntidadesRequisitantesEntradas, Requisicao


@receiver(post_save, sender=Requisicao)
def atualizar_recebida_entradas(sender, instance, **kwargs):
    """
    Atualiza o campo 'recebida' e 'data_entrada' nas entradas do depósito ao atualizar 'recebida' na requisição.
    - Se 'recebida' for True e 'data_recebida' estiver preenchida, usa essa data em 'data_entrada'.
    - Se 'recebida' for True e 'data_recebida' estiver vazia, preenche 'data_entrada' com a data atual.
    """
    if instance.recebida:
        # Determinar a data a ser usada para 'data_entrada'
        data_entrada = instance.data_recebida if instance.data_recebida else timezone.now().date()

        # Atualizar todas as entradas relacionadas para essa entidade requisitante
        entradas = DepositosEntidadesRequisitantesEntradas.objects.filter(entidade_requisitante=instance.entidade_requisitante)
        for entrada in entradas:
            entrada.recebida = True
            entrada.data_entrada = data_entrada
            entrada.save()