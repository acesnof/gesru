from modulos.gestao.v_views import views_em_sois
from django.urls import path

urlpatterns = [

    # Início
    path('em/sois/', views_em_sois.em_sois, name='em_sois'),

    # Secção
    path('em/sois/seccao/', views_em_sois.em_sois_seccao, name='em_sois_seccao'),

    path('em/sois/seccao/credenciacoes/credenciados/', views_em_sois.em_sois_seccao_credenciacoes_credenciados, name='em_sois_seccao_credenciacoes_credenciados'),
    path('em/sois/seccao/credenciacoes/credenciados/imprimir/', views_em_sois.em_sois_seccao_credenciacoes_credenciados_imprimir, name='em_sois_seccao_credenciacoes_credenciados_imprimir'),
    path('em/sois/seccao/credenciacoes/em_processo/', views_em_sois.em_sois_seccao_credenciacoes_em_processo, name='em_sois_seccao_credenciacoes_em_processo'),
    path('em/sois/seccao/credenciacoes/em_processo/imprimir/', views_em_sois.em_sois_seccao_credenciacoes_em_processo_imprimir, name='em_sois_seccao_credenciacoes_em_processo_imprimir'),
    path('em/sois/seccao/credenciacoes/funcoes/', views_em_sois.em_sois_seccao_credenciacoes_funcoes, name='em_sois_seccao_credenciacoes_funcoes'),
    path('em/sois/seccao/credenciacoes/funcoes/global/', views_em_sois.em_sois_seccao_credenciacoes_funcoes_global, name='em_sois_seccao_credenciacoes_funcoes_global'),
    path('em/sois/seccao/credenciacoes/<int:pk>/funcoes/editar/', views_em_sois.em_sois_seccao_credenciacoes_credenciados_funcoes_editar, name='em_sois_seccao_credenciacoes_credenciados_funcoes_editar'),
    path('em/sois/seccao/credenciacoes/credenciados/global/', views_em_sois.em_sois_seccao_credenciacoes_credenciados_global, name='em_sois_seccao_credenciacoes_credenciados_global'),
    path('em/sois/seccao/credenciacoes/efetivo_atual/', views_em_sois.em_sois_seccao_credenciacoes_efetivo_atual, name='em_sois_seccao_credenciacoes_efetivo_atual'),
    path('em/sois/seccao/credenciacoes/efetivo_global/', views_em_sois.em_sois_seccao_credenciacoes_efetivo_global, name='em_sois_seccao_credenciacoes_efetivo_global'),
    path('em/sois/seccao/credenciacoes/<int:pk>/gerir/', views_em_sois.em_sois_seccao_credenciacoes_gerir, name='em_sois_seccao_credenciacoes_gerir'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/editar/', views_em_sois.em_sois_seccao_credenciacoes_editar, name='em_sois_seccao_credenciacoes_editar'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/drc/', views_em_sois.em_sois_seccao_credenciacoes_drc, name='em_sois_seccao_credenciacoes_drc'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/dch/', views_em_sois.em_sois_seccao_credenciacoes_dch, name='em_sois_seccao_credenciacoes_dch'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/ddc/', views_em_sois.em_sois_seccao_credenciacoes_ddc, name='em_sois_seccao_credenciacoes_ddc'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/decl_conhecimento_cp_cjm/', views_em_sois.em_sois_seccao_credenciacoes_decl_conhecimento_cp_cjm, name='em_sois_seccao_credenciacoes_decl_conhecimento_cp_cjm'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/decl_responsabilidade/', views_em_sois.em_sois_seccao_credenciacoes_decl_responsabilidade, name='em_sois_seccao_credenciacoes_decl_responsabilidade'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/info_rgpd/', views_em_sois.em_sois_seccao_credenciacoes_info_rgpd, name='em_sois_seccao_credenciacoes_info_rgpd'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/apagar/', views_em_sois.em_sois_seccao_credenciacoes_apagar, name='em_sois_seccao_credenciacoes_apagar'),
    path('em/sois/seccao/<int:pk>/credenciacoes/<int:pkk>/apagar2/', views_em_sois.em_sois_seccao_credenciacoes_apagar2, name='em_sois_seccao_credenciacoes_apagar2'),
    path('em/sois/seccao/credenciacoes/pesquisas/relacao/', views_em_sois.em_sois_seccao_credenciacoes_pesquisas_relacao, name='em_sois_seccao_credenciacoes_pesquisas_relacao'),
    path('em/sois/seccao/credenciacoes/pesquisas/lista/', views_em_sois.em_sois_seccao_credenciacoes_pesquisas_lista, name='em_sois_seccao_credenciacoes_pesquisas_lista'),

    path('em/sois/seccao/pedido_parqueamento/', views_em_sois.em_sois_seccao_pedido_parqueamento, name='em_sois_seccao_pedido_parqueamento'),
    path('em/sois/seccao/pedido_parqueamento/vinculados/', views_em_sois.em_sois_seccao_pedido_parqueamento_vinculados, name='em_sois_seccao_pedido_parqueamento_vinculados'),
    path('em/sois/seccao/pedido_parqueamento/nao_vinculados/', views_em_sois.em_sois_seccao_pedido_parqueamento_nao_vinculados, name='em_sois_seccao_pedido_parqueamento_nao_vinculados'),
    path('em/sois/seccao/pedido_parqueamento/seccao_formacao/', views_em_sois.em_sois_seccao_pedido_parqueamento_seccao_formacao, name='em_sois_seccao_pedido_parqueamento_seccao_formacao'),
    path('em/sois/seccao/pedido_parqueamento/vinculado/<int:pk>/adicionar/', views_em_sois.em_sois_seccao_pedido_parqueamento_vinculado_adicionar, name='em_sois_seccao_pedido_parqueamento_vinculado_adicionar'),
    path('em/sois/seccao/pedido_parqueamento/<int:pkk>/vinculado/<int:pk>/editar/', views_em_sois.em_sois_seccao_pedido_parqueamento_vinculado_editar, name='em_sois_seccao_pedido_parqueamento_vinculado_editar'),
    path('em/sois/seccao/pedido_parqueamento/vinculado/<int:pk>/apagar/', views_em_sois.em_sois_seccao_pedido_parqueamento_vinculado_apagar, name='em_sois_seccao_pedido_parqueamento_vinculado_apagar'),
    path('em/sois/seccao/pedido_parqueamento/nao_vinculado/<int:pk>/adicionar/', views_em_sois.em_sois_seccao_pedido_parqueamento_nao_vinculado_adicionar, name='em_sois_seccao_pedido_parqueamento_nao_vinculado_adicionar'),
    path('em/sois/seccao/pedido_parqueamento/<int:pkk>/nao_vinculado/<int:pk>/editar/', views_em_sois.em_sois_seccao_pedido_parqueamento_nao_vinculado_editar, name='em_sois_seccao_pedido_parqueamento_nao_vinculado_editar'),
    path('em/sois/seccao/pedido_parqueamento/nao_vinculado/<int:pk>/apagar/', views_em_sois.em_sois_seccao_pedido_parqueamento_nao_vinculado_apagar, name='em_sois_seccao_pedido_parqueamento_nao_vinculado_apagar'),
    path('em/sois/seccao/pedido_parqueamento/<int:pkk>/vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_seccao_pedido_parqueamento_vinculado_imprimir, name='em_sois_seccao_pedido_parqueamento_vinculado_imprimir'),
    path('em/sois/seccao/pedido_parqueamento/<int:pkk>/nao_vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_seccao_pedido_parqueamento_nao_vinculado_imprimir, name='em_sois_seccao_pedido_parqueamento_nao_vinculado_imprimir'),

    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico, name='em_sois_seccao_controlo_cartoes_acesso_magnetico'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/vinculados/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculados, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculados'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/nao_vinculados/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculados, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculados'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/seccao_formacao/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_seccao_formacao, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_seccao_formacao'),

    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/vinculado/<int:pk>/adicionar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_adicionar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_adicionar'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/<int:pkk>/vinculado/<int:pk>/editar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_editar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_editar'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/vinculado/<int:pk>/apagar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_apagar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_vinculado_apagar'),

    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/nao_vinculado/<int:pk>/adicionar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_adicionar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_adicionar'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/<int:pkk>/nao_vinculado/<int:pk>/editar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_editar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_editar'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/nao_vinculado/<int:pk>/apagar/', views_em_sois.em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_apagar, name='em_sois_seccao_controlo_cartoes_acesso_magnetico_nao_vinculado_apagar'),

    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/<int:pkk>/vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_seccao_pedido_cartoes_acesso_magnetico_vinculado_imprimir, name='em_sois_seccao_pedido_cartoes_acesso_magnetico_vinculado_imprimir'),
    path('em/sois/seccao/pedido_cartoes_acesso_magnetico/<int:pkk>/nao_vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_seccao_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir, name='em_sois_seccao_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir'),

    path('em/sois/seccao/correspondencia/', views_em_sois.em_sois_seccao_registo_correspondencia, name='em_sois_seccao_registo_correspondencia'),
    path('em/sois/seccao/correspondencia/adicionar/', views_em_sois.em_sois_seccao_registo_correspondencia_adicionar, name='em_sois_seccao_registo_correspondencia_adicionar'),
    path('em/sois/seccao/correspondencia/<int:pk>/editar/', views_em_sois.em_sois_seccao_registo_correspondencia_editar, name='em_sois_seccao_registo_correspondencia_editar'),
    path('em/sois/seccao/correspondencia/<int:pk>/apagar/', views_em_sois.em_sois_seccao_registo_correspondencia_apagar, name='em_sois_seccao_registo_correspondencia_apagar'),

    path('em/sois/seccao/requerimentos/', views_em_sois.em_sois_seccao_requerimentos, name='em_sois_seccao_requerimentos'),
    path('em/sois/seccao/requerimentos/<int:pk>/termo_responsabilidade/', views_em_sois.em_sois_seccao_requerimentos_termo_responsabilidade, name='em_sois_seccao_requerimentos_termo_responsabilidade'),
    path('em/sois/seccao/requerimentos/adicionar/', views_em_sois.em_sois_seccao_requerimentos_adicionar, name='em_sois_seccao_requerimentos_adicionar'),
    path('em/sois/seccao/requerimentos/<int:pk>/editar/', views_em_sois.em_sois_seccao_requerimentos_editar, name='em_sois_seccao_requerimentos_editar'),
    path('em/sois/seccao/requerimentos/<int:pk>/apagar/', views_em_sois.em_sois_seccao_requerimentos_apagar, name='em_sois_seccao_requerimentos_apagar'),

    path('em/sois/seccao/controlo_material/', views_em_sois.em_sois_seccao_controlo_material, name='em_sois_seccao_controlo_material'),
    path('em/sois/seccao/controlo_material/adicionar_material/', views_em_sois.em_sois_seccao_material_adicionar, name='em_sois_seccao_material_adicionar'),
    path('em/sois/seccao/controlo_material/<int:pk>/editar_material/', views_em_sois.em_sois_seccao_material_editar, name='em_sois_seccao_material_editar'),
    path('em/sois/seccao/controlo_material/<int:pk>/apagar_material/', views_em_sois.em_sois_seccao_material_apagar, name='em_sois_seccao_material_apagar'),

    path('em/sois/seccao/controlo_material/adicionar_requisicao/', views_em_sois.em_sois_seccao_requisicoes_adicionar, name='em_sois_seccao_requisicoes_adicionar'),
    path('em/sois/seccao/controlo_material/<int:pk>/editar_requisicao/', views_em_sois.em_sois_seccao_requisicoes_editar, name='em_sois_seccao_requisicoes_editar'),
    path('em/sois/seccao/controlo_material/<int:pk>/apagar_requisicao/', views_em_sois.em_sois_seccao_requisicoes_apagar, name='em_sois_seccao_requisicoes_apagar'),

    path('em/sois/seccao/controlo_material/requisicoes/global/', views_em_sois.em_sois_seccao_material_requisicoes_global, name='em_sois_seccao_material_requisicoes_global'),

    path('em/sois/seccao/controlo_material/entregas/', views_em_sois.em_sois_seccao_controlo_material_entregas, name='em_sois_seccao_controlo_material_entregas'),
    path('em/sois/seccao/controlo_material/adicionar_entrega/', views_em_sois.em_sois_seccao_controlo_material_entregas_adicionar, name='em_sois_seccao_controlo_material_entregas_adicionar'),
    path('em/sois/seccao/controlo_material/<int:pk>/editar_entrega/', views_em_sois.em_sois_seccao_controlo_material_entregas_editar, name='em_sois_seccao_controlo_material_entregas_editar'),
    path('em/sois/seccao/controlo_material/<int:pk>/apagar_entrega/', views_em_sois.em_sois_seccao_controlo_material_entregas_apagar, name='em_sois_seccao_controlo_material_entregas_apagar'),

    # EFM
    path('em/sois/efm/', views_em_sois.em_sois_efm, name='em_sois_efm'),

    # COLETIVO

    # Lista
    path('em/sois/efm/paf/', views_em_sois.em_sois_efm_paf, name='em_sois_efm_paf'),

    # Modal criar
    path('em/sois/efm/paf/modal/criar/', views_em_sois.em_sois_efm_paf_modal_criar, name='em_sois_efm_paf_modal_criar'),
    path('em/sois/efm/paf/modal/criar/post/', views_em_sois.em_sois_efm_paf_modal_criar_post, name='em_sois_efm_paf_modal_criar_post'),

    # Modal editar
    path('em/sois/efm/paf/<int:pk>/modal/editar/', views_em_sois.em_sois_efm_paf_modal_editar, name='em_sois_efm_paf_modal_editar'),
    path('em/sois/efm/paf/<int:pk>/modal/editar/post/', views_em_sois.em_sois_efm_paf_modal_editar_post, name='em_sois_efm_paf_modal_editar_post'),

    path('em/sois/efm/paf/modal/verificacao/', views_em_sois.em_sois_efm_paf_modal_verificacao, name='em_sois_efm_paf_modal_verificacao'),

    # EFM - PAFs - Imprimir
    path('em/sois/efm/paf/imprimir/', views_em_sois.em_sois_efm_paf_imprimir, name='em_sois_efm_paf_imprimir'),

    # SOIS - Datas Relevantes
    path('em/sois/seccao/datas_relevantes/', views_em_sois.em_sois_seccao_datas_relevantes, name='em_sois_seccao_datas_relevantes'),

    path(
        'em/sois/seccao/datas_relevantes/modal/',
        views_em_sois.em_sois_datas_relevantes_modal,
        name='em_sois_datas_relevantes_modal'
    ),

    path(
        'em/sois/seccao/datas_relevantes/gravar/',
        views_em_sois.em_sois_datas_relevantes_gravar,
        name='em_sois_datas_relevantes_gravar'
    ),

    path(
        'em/sois/seccao/datas_relevantes/apagar/<int:id>/',
        views_em_sois.em_sois_datas_relevantes_apagar,
        name='em_sois_datas_relevantes_apagar'
    ),

    # Multimédia - Pessoas/Fotos

    path(
        'em/sois/multimedia/pessoas_fotos/',
        views_em_sois.em_sois_multimedia_pessoas_fotos,
        name='em_sois_multimedia_pessoas_fotos'
    ),

    path(
        'em/sois/multimedia/pessoas_fotos/<int:pessoa_id>/modal/',
        views_em_sois.em_sois_multimedia_pessoas_fotos_modal,
        name='em_sois_multimedia_pessoas_fotos_modal'
    ),

    path(
        'em/sois/multimedia/pessoas_fotos/<int:pessoa_id>/guardar/',
        views_em_sois.em_sois_multimedia_pessoas_fotos_guardar,
        name='em_sois_multimedia_pessoas_fotos_guardar'
    ),

]
