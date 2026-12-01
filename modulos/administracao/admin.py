from django.contrib import admin
from .models import *

# Campos Gerais
admin.site.register(Generos)
admin.site.register(Paises)
admin.site.register(PostosConsulares)
admin.site.register(Distritos)
admin.site.register(Concelhos)
admin.site.register(Freguesias)
admin.site.register(CodigoPostal)
admin.site.register(TiposEstadosCivis)
admin.site.register(FeriadosGlobal)
admin.site.register(PronomesTratamento)

# Campos Militares
admin.site.register(SituacoesGerais)
admin.site.register(SituacoesAtuais)
admin.site.register(ArtigosPassaportes)
admin.site.register(ArtigosFaltasCivis)
admin.site.register(SituacoesDiarias)
admin.site.register(TiposPedidosAutorizacao)

admin.site.register(SeccaoGrupo)

admin.site.register(IndicacoesParaMarcarFerias)

admin.site.register(IntrevaloParaMarcarFerias)
from django.contrib import admin

from .models import PostosCategoriasCivis, PostosCategoriasCivisFiltros


@admin.register(PostosCategoriasCivis)
class PostosCategoriasCivisAdmin(admin.ModelAdmin):
    fieldsets = (
        (None, {'fields': ('situacao_geral', 'extenso', 'abreviatura', 'ordem', 'icone')}),
        ('Equivalência na Marinha', {
            'fields': ('equiv_marinha_extenso', 'equiv_marinha_abreviatura'),
            'description': 'Preenchimento opcional. Sem equivalente, é usada a designação geral do posto.',
        }),
    )

    list_display = (
        'abreviatura',
        'extenso',
        'equiv_marinha_abreviatura',
        'equiv_marinha_extenso',
        'situacao_geral',
        'ordem',
    )

    search_fields = (
        'abreviatura',
        'extenso',
        'equiv_marinha_abreviatura',
        'equiv_marinha_extenso',
    )

    list_filter = (
        'situacao_geral',
    )

    ordering = (
        'ordem',
    )


@admin.register(PostosCategoriasCivisFiltros)
class PostosCategoriasCivisFiltrosAdmin(admin.ModelAdmin):
    filter_horizontal = (
        'postos_categorias_civis',
    )

    def has_add_permission(self, request):
        """
        Permite adicionar apenas se ainda não existir nenhum registo.

        Ou seja:
        - 0 registos: aparece o botão Adicionar
        - 1 registo: deixa de aparecer o botão Adicionar
        """
        total_registos = PostosCategoriasCivisFiltros.objects.count()

        if total_registos >= 1:
            return False

        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        """
        Opcional:
        impede apagar o único registo de configuração.

        Assim garantimos que, depois de criado, este conjunto de postos
        fica sempre disponível para ser editado.
        """
        return False


admin.site.register(ExtensoesPosto)
admin.site.register(CategoriasMilitares)
admin.site.register(SubCategoriasMilitares)
admin.site.register(FormasPrestacaoServico)
admin.site.register(UnidadesEstabelecimentosOrgaos)
admin.site.register(SubunidadesSuperiores)
admin.site.register(SubunidadesInferiores)
admin.site.register(Subunidades)
admin.site.register(ArmasServicos)
admin.site.register(AreasFuncionais)
admin.site.register(QualificacoesOficiaisQP)
admin.site.register(QualificacoesSargentosQP)
admin.site.register(QualificacoesPracasQP)
admin.site.register(QualificacoesOficiaisRCRV)
admin.site.register(QualificacoesSargentosRCRV)
admin.site.register(QualificacoesPracasRCRV)

admin.site.register(CondecoracoesMedalha)
admin.site.register(CondecoracoesMedalhaClasses)

admin.site.register(DependenciasInternas)
admin.site.register(ImpedimentoFuncaoCargo)

admin.site.register(GMP)
admin.site.register(AGPS)

admin.site.register(Cursos)
admin.site.register(Certificacoes)

admin.site.register(EscalasServicoUnidade)
admin.site.register(EscalasServicoExterno)
admin.site.register(EscalaServicoExternoFuncoes)

admin.site.register(NomeEntidadeGuiasMarcha)
admin.site.register(ModeloPropostaRequerimento)
admin.site.register(AssinaturaRequerimento)
admin.site.register(ValorKmVAP)
admin.site.register(DestinoGuiasMarchaDistancias)
admin.site.register(DestinoGuiasMarcha)

admin.site.register(GrausCredenciacoes)
admin.site.register(SOISDadosCredenciacao)

admin.site.register(EntidadesLouvores)
admin.site.register(TiposCondecoracoes)

admin.site.register(Alertas)

admin.site.register(OrganizacaoGruposSeguranca)

admin.site.register(TiposServico)
admin.site.register(EscalasServico)
admin.site.register(EscalasServicoLivrosEscala)

admin.site.register(EscalasServicoRegistoEscala)
admin.site.register(EscalasServicoRegistoEscalaItem)
admin.site.register(EfetivoInopinadoControlo)
