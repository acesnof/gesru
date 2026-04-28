from django.urls import path
from modulos.gestao.v_views.pesquisas import views_pesquisas
from modulos.gestao.v_views.pesquisas.geral import views_geral
from modulos.gestao.v_views.pesquisas.pessoas_vinculadas import views_pessoas_vinculadas
from modulos.gestao.v_views.pesquisas.lista_antiguidades import views_lista_antiguidades
from modulos.gestao.v_views.pesquisas.previsao_efetivo.geral import views_previsao_efetivo_geral
from modulos.gestao.v_views.pesquisas.previsao_efetivo.ferias import views_previsao_efetivo_ferias_geral, views_previsao_efetivo_ferias_servico_interno, views_previsao_efetivo_ferias_servico_externo
from modulos.gestao.v_views.pesquisas.previsao_efetivo.ferias import views_previsao_efetivo_ferias_geral_ccs, views_previsao_efetivo_ferias_geral_compge, views_previsao_efetivo_ferias_geral_btm, views_previsao_efetivo_ferias_geral_btm_ccs, views_previsao_efetivo_ferias_geral_btm_ctm, views_previsao_efetivo_ferias_geral_btm_ctmap, views_previsao_efetivo_ferias_geral_secform
from modulos.gestao.v_views.pesquisas.previsao_efetivo.ferias import views_previsao_efetivo_ferias_geral_nominal, views_previsao_efetivo_ferias_servico_interno_nominal, views_previsao_efetivo_ferias_servico_externo_nominal, views_previsao_efetivo_ferias_geral_secform_nominal
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_nominal
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_of_sup_ass
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_of_dia
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_grad_dia
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_cmdt_guarda_sarg_dia
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_cmdt_guarda
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_sarg_dia
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_cb_guarda
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_cb_dia
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_pl_guarda
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_ref_pl_guarda
from modulos.gestao.v_views.pesquisas.previsao_efetivo.escalas_servico import views_previsao_efetivo_escalas_servico_quantitativo_cond_dia
from modulos.gestao.v_views.pesquisas.contactos import views_contactos
from modulos.gestao.v_views.pesquisas.alimentacao import views_alimentacao
from modulos.gestao.v_views.pesquisas.pameex import views_pameex

from modulos.gestao.v_views.pesquisas.previsao_efetivo.ferias import views_previsao_efetivo_nominal
from modulos.gestao.v_views.pesquisas.documentacao import views_pesquisas_documentacao


urlpatterns = [

    # Pesquisas
    path('pesquisas/', views_pesquisas.pesquisas, name='pesquisas'),




    # Pesquisas - Geral
    path('pesquisas/geral/imprimir/', views_geral.pesquisas_geral_imprimir, name='pesquisas_geral_imprimir'),

    # Pesquisas - Geral - CCS
    path('pesquisas/geral/ccs/imprimir/', views_geral.pesquisas_geral_ccs_imprimir,
         name='pesquisas_geral_ccs_imprimir'),

    # Pesquisas - Geral - CompGE
    path('pesquisas/geral/compge/imprimir/', views_geral.pesquisas_geral_compge_imprimir,
         name='pesquisas_geral_compge_imprimir'),

    # Pesquisas - Geral - BTm
    path('pesquisas/geral/btm/imprimir/', views_geral.pesquisas_geral_btm_imprimir,
         name='pesquisas_geral_btm_imprimir'),

    # Pesquisas - Geral - CCS/BTm
    path('pesquisas/geral/btm/ccs/imprimir/', views_geral.pesquisas_geral_btm_ccs_imprimir,
         name='pesquisas_geral_btm_ccs_imprimir'),

    # Pesquisas - Geral - CTm
    path('pesquisas/geral/btm/ctm/imprimir/', views_geral.pesquisas_geral_btm_ctm_imprimir,
         name='pesquisas_geral_btm_ctm_imprimir'),

    # Pesquisas - Geral - CTmap
    path('pesquisas/geral/btm/ctmap/imprimir/', views_geral.pesquisas_geral_btm_ctmap_imprimir,
         name='pesquisas_geral_btm_ctmap_imprimir'),




    # Pesquisas - Pessoas Vinculadas
    path('pesquisas/pessoas_vinculadas/geral/', views_pessoas_vinculadas.pesquisas_pessoas_geral, name='pesquisas_pessoas_geral'),

    path('pesquisas/pessoas_vinculadas/lista/', views_pessoas_vinculadas.pesquisas_pessoas_vinculadas_ativas, name='pesquisas_pessoas_vinculadas_ativas'),

    # Pesquisas - Lista de Antiguidades
    path('pesquisas/antiguidades/lista/', views_lista_antiguidades.pesquisas_lista_antiguidades, name='pesquisas_lista_antiguidades'),




    # Pesquisas - Previsão do Efetivo
    path('pesquisas/previsao_efetivo/', views_pesquisas.pesquisas_previsao_efetivo, name='pesquisas_previsao_efetivo'),

    # Pesquisas - Previsão do Efetivo - Geral
    path('pesquisas/previsao_efetivo/geral/', views_previsao_efetivo_geral.previsao_efetivo_geral, name='previsao_efetivo_geral'),
    path('pesquisas/previsao_efetivo/geral/imprimir/', views_previsao_efetivo_geral.previsao_efetivo_geral_imprimir, name='previsao_efetivo_geral_imprimir'),

    # Pesquisas - Previsão do Efetivo - Férias - Geral
    path('pesquisas/previsao_efetivo/ferias/geral/', views_previsao_efetivo_ferias_geral.pesquisas_previsao_ferias_geral, name='pesquisas_previsao_ferias_geral'),
    path('pesquisas/previsao_efetivo/ccs/ferias/geral/', views_previsao_efetivo_ferias_geral_ccs.pesquisas_previsao_ferias_geral_ccs, name='pesquisas_previsao_ferias_geral_ccs'),
    path('pesquisas/previsao_efetivo/compge/ferias/geral/', views_previsao_efetivo_ferias_geral_compge.pesquisas_previsao_ferias_geral_compge, name='pesquisas_previsao_ferias_geral_compge'),
    path('pesquisas/previsao_efetivo/btm/ferias/geral/', views_previsao_efetivo_ferias_geral_btm.pesquisas_previsao_ferias_geral_btm, name='pesquisas_previsao_ferias_geral_btm'),
    path('pesquisas/previsao_efetivo/btm/ccs/ferias/geral/', views_previsao_efetivo_ferias_geral_btm_ccs.pesquisas_previsao_ferias_geral_btm_ccs, name='pesquisas_previsao_ferias_geral_btm_ccs'),
    path('pesquisas/previsao_efetivo/btm/ctm/ferias/geral/', views_previsao_efetivo_ferias_geral_btm_ctm.pesquisas_previsao_ferias_geral_btm_ctm, name='pesquisas_previsao_ferias_geral_btm_ctm'),
    path('pesquisas/previsao_efetivo/btm/ctmap/ferias/geral/', views_previsao_efetivo_ferias_geral_btm_ctmap.pesquisas_previsao_ferias_geral_btm_ctmap, name='pesquisas_previsao_ferias_geral_btm_ctmap'),
    path('pesquisas/previsao_efetivo/secform/ferias/geral/', views_previsao_efetivo_ferias_geral_secform.pesquisas_previsao_ferias_geral_secform, name='pesquisas_previsao_ferias_geral_secform'),
    path('pesquisas/previsao_efetivo/secform/ferias/geral/nominal/', views_previsao_efetivo_ferias_geral_secform_nominal.pesquisas_previsao_ferias_geral_secform_nominal, name='pesquisas_previsao_ferias_geral_secform_nominal'),

    # Pesquisas - Previsão do Efetivo - Escalas Serviço
    path('pesquisas/previsao_efetivo/escalas_servico/', views_previsao_efetivo_escalas_servico_quantitativo.previsao_efetivo_escalas_servico, name='previsao_efetivo_escalas_servico'),

    path('pesquisas/previsao_efetivo/escalas_servico/nominal/', views_previsao_efetivo_escalas_servico_nominal.previsao_efetivo_escalas_servico_nominal, name='previsao_efetivo_escalas_servico_nominal'),

    path('pesquisas/previsao_efetivo/escalas_servico/of_sup_ass/', views_previsao_efetivo_escalas_servico_quantitativo_of_sup_ass.previsao_efetivo_escalas_servico_of_sup_ass, name='previsao_efetivo_escalas_servico_of_sup_ass'),
    path('pesquisas/previsao_efetivo/escalas_servico/of_dia/', views_previsao_efetivo_escalas_servico_quantitativo_of_dia.previsao_efetivo_escalas_servico_of_dia, name='previsao_efetivo_escalas_servico_of_dia'),
    path('pesquisas/previsao_efetivo/escalas_servico/grad_dia/', views_previsao_efetivo_escalas_servico_quantitativo_grad_dia.previsao_efetivo_escalas_servico_grad_dia, name='previsao_efetivo_escalas_servico_grad_dia'),
    path('pesquisas/previsao_efetivo/escalas_servico/cmdt_guarda_sarg_dia/', views_previsao_efetivo_escalas_servico_quantitativo_cmdt_guarda_sarg_dia.previsao_efetivo_escalas_servico_cmdt_guarda_sarg_dia, name='previsao_efetivo_escalas_servico_cmdt_guarda_sarg_dia'),
    path('pesquisas/previsao_efetivo/escalas_servico/cmdt_guarda/', views_previsao_efetivo_escalas_servico_quantitativo_cmdt_guarda.previsao_efetivo_escalas_servico_cmdt_guarda, name='previsao_efetivo_escalas_servico_cmdt_guarda'),
    path('pesquisas/previsao_efetivo/escalas_servico/sarg_dia/', views_previsao_efetivo_escalas_servico_quantitativo_sarg_dia.previsao_efetivo_escalas_servico_sarg_dia, name='previsao_efetivo_escalas_servico_sarg_dia'),
    path('pesquisas/previsao_efetivo/escalas_servico/cb_guarda/', views_previsao_efetivo_escalas_servico_quantitativo_cb_guarda.previsao_efetivo_escalas_servico_cb_guarda, name='previsao_efetivo_escalas_servico_cb_guarda'),
    path('pesquisas/previsao_efetivo/escalas_servico/cb_dia/', views_previsao_efetivo_escalas_servico_quantitativo_cb_dia.previsao_efetivo_escalas_servico_cb_dia, name='previsao_efetivo_escalas_servico_cb_dia'),
    path('pesquisas/previsao_efetivo/escalas_servico/pl_guarda/', views_previsao_efetivo_escalas_servico_quantitativo_pl_guarda.previsao_efetivo_escalas_servico_pl_guarda, name='previsao_efetivo_escalas_servico_pl_guarda'),
    path('pesquisas/previsao_efetivo/escalas_servico/ref_pl_guarda/', views_previsao_efetivo_escalas_servico_quantitativo_ref_pl_guarda.previsao_efetivo_escalas_servico_ref_pl_guarda, name='previsao_efetivo_escalas_servico_ref_pl_guarda'),
    path('pesquisas/previsao_efetivo/escalas_servico/cond_dia/', views_previsao_efetivo_escalas_servico_quantitativo_cond_dia.previsao_efetivo_escalas_servico_cond_dia, name='previsao_efetivo_escalas_servico_cond_dia'),





    # Pesquisas - Previsão do Efetivo - Férias - Serviço Interno
    path('pesquisas/previsao_efetivo/ferias/servico_interno/', views_previsao_efetivo_ferias_servico_interno.pesquisas_previsao_ferias_servico_interno, name='pesquisas_previsao_ferias_servico_interno'),

    # Pesquisas - Previsão do Efetivo - Férias - Serviço Externo
    path('pesquisas/previsao_efetivo/ferias/servico_externo/', views_previsao_efetivo_ferias_servico_externo.pesquisas_previsao_ferias_servico_externo, name='pesquisas_previsao_ferias_servico_externo'),

    # Pesquisas - Previsão do Efetivo - Férias - Nominal
    path('pesquisas/previsao_efetivo/ferias/geral/nominal/', views_previsao_efetivo_ferias_geral_nominal.pesquisas_previsao_ferias_geral_nominal, name='pesquisas_previsao_ferias_geral_nominal'),
    path('pesquisas/previsao_efetivo/ferias/servico_interno/nominal/', views_previsao_efetivo_ferias_servico_interno_nominal.pesquisas_previsao_ferias_servico_interno_nominal, name='pesquisas_previsao_ferias_servico_interno_nominal'),
    path('pesquisas/previsao_efetivo/ferias/servico_externo/nominal/', views_previsao_efetivo_ferias_servico_externo_nominal.pesquisas_previsao_ferias_servico_externo_nominal, name='pesquisas_previsao_ferias_servico_externo_nominal'),




    # Pesquisas - Contactos
    path('pesquisas/contactos/', views_contactos.pesquisas_contactos, name='pesquisas_contactos'),

    # Pesquisas - Contactos - imprimir
    path('pesquisas/contactos/imprimir/', views_contactos.pesquisas_contactos_imprimir, name='pesquisas_contactos_imprimir'),




    # Pesquisas - Alimentação
    path('pesquisas/alimentacao/', views_pesquisas.pesquisas_alimentacao, name='pesquisas_alimentacao'),

    # Pesquisas - Alimentação - Controlo de Marcações - Semanas - Lista
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas, name='pesquisas_alimentacao_controlo_marcacoes_semanas'),

    # Pesquisas - Controlo de Marcações - Semanas - Lista Global
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/lista/global/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_global, name='pesquisas_alimentacao_controlo_marcacoes_semanas_global'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 1
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_um, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_um'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 2
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_dois, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_dois'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 3
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_tres, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_tres'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 4
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_quatro, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_quatro'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 5
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_cinco, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_cinco'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 6
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_seis, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_seis'),

    # Pesquisas - Controlo de Marcações - Marcações Semanais - Dia 7
    path('pesquisas/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/', views_alimentacao.pesquisas_alimentacao_controlo_marcacoes_semanas_dia_sete, name='pesquisas_alimentacao_controlo_marcacoes_semanas_dia_sete'),




    # PAMEEx
    path('pesquisas/pameex/', views_pameex.pesquisas_pameex, name='pesquisas_pameex'),
    path('pesquisas/pameex/empenhamento_diario/', views_pameex.pesquisas_pameex_empenhamento_diario, name='pesquisas_pameex_empenhamento_diario'),
    path('pesquisas/pameex/cursos/global/', views_pameex.pesquisas_pameex_cursos_global, name='pesquisas_pameex_cursos_global'),
    path('pesquisas/pameex/cursos/com_curso/', views_pameex.pesquisas_pameex_cursos_com_curso, name='pesquisas_pameex_cursos_com_curso'),
    path('pesquisas/pameex/cursos/sem_curso/', views_pameex.pesquisas_pameex_cursos_sem_curso, name='pesquisas_pameex_cursos_sem_curso'),


    # PAMEEx / FAUNOS

    path('pesquisas/pameex/empenhamento_diario/imprimir/global/', views_pameex.pesquisas_pameex_empenhamento_diario_imprimir_global, name='pesquisas_pameex_empenhamento_diario_imprimir_global'),
    path('pesquisas/pameex/empenhamento_diario/imprimir/pameex/', views_pameex.pesquisas_pameex_empenhamento_diario_imprimir_pameex, name='pesquisas_pameex_empenhamento_diario_imprimir_pameex'),
    path('pesquisas/pameex/empenhamento_diario/imprimir/faunos/', views_pameex.pesquisas_pameex_empenhamento_diario_imprimir_faunos, name='pesquisas_pameex_empenhamento_diario_imprimir_faunos'),



    # PESQUISA NOMINAL

    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/geral/imprimir/', views_previsao_efetivo_nominal.planeamento_ferias_anual_geral_imprimir, name='planeamento_ferias_anual_geral_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/impedimentos/imprimir/', views_previsao_efetivo_nominal.planeamento_ferias_anual_impedimentos_imprimir, name='planeamento_ferias_anual_impedimentos_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/servico_interno/imprimir/', views_previsao_efetivo_nominal.planeamento_ferias_anual_servico_interno_imprimir, name='planeamento_ferias_anual_servico_interno_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/servico_externo/imprimir/', views_previsao_efetivo_nominal.planeamento_ferias_anual_servico_externo_imprimir, name='planeamento_ferias_anual_servico_externo_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/consultar/', views_previsao_efetivo_nominal.planeamento_ferias_anual_consultar, name='planeamento_ferias_anual_consultar'),

    path('pesquisas/documentacao/artigos/', views_pesquisas_documentacao.pesquisas_documentacao_artigos, name='pesquisas_documentacao_artigos'),
    path('pesquisas/documentacao/artigos/global/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_global, name='pesquisas_documentacao_artigos_global'),
    path('pesquisas/documentacao/artigos/adicionar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_adicionar, name='pesquisas_documentacao_artigos_adicionar'),
    path('pesquisas/documentacao/artigos/<int:pk>/editar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_editar, name='pesquisas_documentacao_artigos_editar'),
    path('pesquisas/documentacao/artigos/<int:pk>/apagar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_apagar, name='pesquisas_documentacao_artigos_apagar'),

]
