from django.contrib import admin
from .models import *

admin.site.register(PessoaVinculada)
admin.site.register(PessoaVinculadaFoto)
admin.site.register(PessoaVinculadaFiliacao)
admin.site.register(PessoaVinculadaEstadoCivil)
admin.site.register(PessoaVinculadaDescendentes)
admin.site.register(PessoaVinculadaResidencia)
admin.site.register(PessoaVinculadaContactos)
admin.site.register(PessoaVinculadaFormacaoAcademica)
admin.site.register(PessoaVinculadaPedidosAutorizacao)

admin.site.register(PessoaVinculadaColocacaoGeral)
admin.site.register(PessoaVinculadaImpedimentoFuncaoCargo)

admin.site.register(PessoaVinculadaCarreiraGeral)
admin.site.register(PessoaVinculadaCarreiraQualificacao)
admin.site.register(PessoaVinculadaCarreiraCursos)

admin.site.register(PessoaVinculadaSituacaoDiariaIndividual)

admin.site.register(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais)

admin.site.register(PessoaVinculadaServicoInternoUnidade)

admin.site.register(PessoaVinculadaDispensaServico)

admin.site.register(PessoaVinculadaServicoExterno)

admin.site.register(PessoaVinculadaGestaoDiasMerito)

admin.site.register(PessoaVinculadaGestaoPAF)

admin.site.register(PessoaVinculadaGestaoContratual)

admin.site.register(PessoaVinculadaLembretes)

admin.site.register(PessoaVinculadaTemaAplicacao)

admin.site.register(PessoaVinculadaAlimentacaoDinheiro)

admin.site.register(GuiasMarcha)
admin.site.register(GuiasMarchaAutorizacaoVAP)

admin.site.register(GuiasMarchaRequisicaoTransporte)
admin.site.register(GuiasMarchaRequisicaoTransporteMotivos)

admin.site.register(PessoaVinculadaMaterialAtribuido)

admin.site.register(PessoaVinculadaFuncoes)

admin.site.register(PessoaVinculadaCarreiraJDLouvores)
admin.site.register(PessoaVinculadaCarreiraJDCondecoracoes)

# Secção de formação

admin.site.register(FeriasEscolares)
admin.site.register(OfertaFormativaTipo)
admin.site.register(OfertaFormativaGabinetes)
admin.site.register(OfertaFormativaPublicoAlvo)
admin.site.register(OfertaFormativa)
admin.site.register(Modulos)
admin.site.register(PFA)
admin.site.register(PFACursos)
admin.site.register(FormacaoEmCurso)
admin.site.register(FormacaoEmCursoFormadores)
admin.site.register(FormadoresInternos)
admin.site.register(FormadoresExternos)
admin.site.register(FormandosPerfil)
admin.site.register(FormandosFormacaoEmCurso)

# SOIS

admin.site.register(SOISRegistoCorrespondencia)
admin.site.register(SOISPedidoParqueamento)
admin.site.register(SOISEstadoAlerta)
admin.site.register(SOISEstadoPameex)
admin.site.register(SOISRequerimentos)
admin.site.register(SOISMaterial)
admin.site.register(SOISRequisicaoMaterial)
admin.site.register(SOISEntregaMaterial)
admin.site.register(SOISCartoesMagneticos)

# SECPESS

admin.site.register(PessoaVinculadaCondecoracoesDescontosTempoMCE)
admin.site.register(PessoaVinculadaCondecoracoesMCE)
admin.site.register(PessoaVinculadaCondecoracoesMedalhas)
admin.site.register(PessoaVinculadaOferecimentoCursosFormacoes)

# CADEIA COMANDO
admin.site.register(CadeiaComando)
admin.site.register(CadeiaComandoGestaoAusencias)

admin.site.register(GuiasMarchaPedidoVAP)

admin.site.register(GuiasMarchaExternas)

admin.site.register(GuiasMarchaExternasSinopses)
admin.site.register(GuiasMarchaInternasSinopses)
admin.site.register(SinopsesManuais)

admin.site.register(PessoaVinculadaEscalasServico)
admin.site.register(PessoaVinculadaEscalasServicoDispensas)

admin.site.register(PessoaVinculadaEscalasServicoLivrosEscala)

admin.site.register(PessoaVinculadaControloAtavioApresentacao)

admin.site.register(PessoaVinculadaAlteracoesIndividuais)

admin.site.register(PessoaVinculadaEscalasServicoPrevisao)
