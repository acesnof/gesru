from django.contrib import admin
from modulos.gestao.models import *

admin.site.register(EntidadeRequisitante)
admin.site.register(AcessosRequisitante)

admin.site.register(MaterialRequisicao)
admin.site.register(Requisicao)
admin.site.register(ElementosRequisicao)

admin.site.register(Material)
admin.site.register(Entradas)
admin.site.register(Saidas)
admin.site.register(Deposito)

admin.site.register(DepositosEntidadesRequisitantesSaidas)
admin.site.register(DepositosEntidadesRequisitantesEntradas)

admin.site.register(SecretariaComandoRelacaoGuiasMarcha)
