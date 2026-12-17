from django.contrib import admin
from .models import *

admin.site.register(GastosMensaisImpressao)
admin.site.register(GastosLimitesImpressao)
admin.site.register(GastosContador)
admin.site.register(GastosContagem)
admin.site.register(GastosGasDeposito)
admin.site.register(GastosGasMovimento)

admin.site.register(NumeracaoCamas)
admin.site.register(AtribuicaoAlojamento)
admin.site.register(AtasReuniaoComando)

admin.site.register(LocaisAtribuicao)
admin.site.register(MaterialInformatico)
admin.site.register(DistribuicaoMaterialInformatico)


# ============================================================
#  EDIFÍCIOS
# ============================================================
@admin.register(GestaoAlojamentoEdificios)
class GestaoAlojamentoEdificiosAdmin(admin.ModelAdmin):
    list_display = ("id", "nome")
    search_fields = ("nome",)
    ordering = ("nome",)


# ============================================================
#  PISOS
# ============================================================
@admin.register(GestaoAlojamentoPiso)
class GestaoAlojamentoPisoAdmin(admin.ModelAdmin):
    list_display = ("id", "edificio", "nome")
    list_filter = ("edificio", "nome")
    search_fields = ("edificio__nome", "nome")
    ordering = ("edificio", "nome")


# ============================================================
#  DEPENDÊNCIAS
# ============================================================
@admin.register(GestaoAlojamentoDependencia)
class GestaoAlojamentoDependenciaAdmin(admin.ModelAdmin):
    list_display = ("id", "edificio_piso", "nome")
    list_filter = ("edificio_piso__edificio", "edificio_piso__nome")
    search_fields = ("nome", "edificio_piso__edificio__nome", "edificio_piso__nome")
    ordering = ("edificio_piso", "nome")


# ============================================================
#  RECURSOS
# ============================================================
@admin.register(GestaoAlojamentoRecursos)
class GestaoAlojamentoRecursosAdmin(admin.ModelAdmin):
    list_display = ("id", "edificio_piso_dependencia", "nome", "numero")
    list_filter = (
        "nome",
        "edificio_piso_dependencia__edificio_piso__edificio",
        "edificio_piso_dependencia__edificio_piso__nome",
    )
    search_fields = (
        "nome",
        "edificio_piso_dependencia__nome",
        "edificio_piso_dependencia__edificio_piso__edificio__nome",
    )
    ordering = ("edificio_piso_dependencia", "nome", "numero")


# ============================================================
#  ATRIBUIÇÕES (INLINE no recurso + admin próprio)
# ============================================================
class AtribuicaoInline(admin.TabularInline):
    model = GestaoAlojamentoAtribuicao
    extra = 1
    fields = ("pessoa_identificacao", "data_inicio", "data_fim", "observacoes")
    ordering = ("data_inicio",)


@admin.register(GestaoAlojamentoAtribuicao)
class GestaoAlojamentoAtribuicaoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "recurso",
        "pessoa_identificacao",
        "data_inicio",
        "data_fim",
        "ativo",
    )
    list_filter = (
        "recurso__nome",
        "recurso__edificio_piso_dependencia__edificio_piso__edificio",
    )
    search_fields = (
        "pessoa_identificacao",
        "recurso__nome",
        "recurso__edificio_piso_dependencia__nome",
    )
    ordering = ("-data_inicio",)
    readonly_fields = ("ativo",)


# Recurso com Inline das atribuições
class GestaoAlojamentoRecursosAdminInline(admin.ModelAdmin):
    inlines = [AtribuicaoInline]
