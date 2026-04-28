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

admin.site.register(IndicacoesParaMarcarFerias)

admin.site.register(IntrevaloParaMarcarFerias)
admin.site.register(PostosCategoriasCivis)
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

admin.site.register(ControloSemanasSubunidades)

admin.site.register(NomeEntidadeGuiasMarcha)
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