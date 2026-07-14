from django.urls import path
from modulos.gestao.v_views import (
    views_em_sois)

urlpatterns = [

    path('em/sois/', views_em_sois.em_sois, name='em_sois'),
    path('em/sois/efm/', views_em_sois.em_sois_efm, name='em_sois_efm'),
    path('em/sois/efm/paf/', views_em_sois.em_sois_efm_paf, name='em_sois_efm_paf'),
    path('em/sois/efm/paf/<int:pk>/modal/editar/', views_em_sois.em_sois_efm_paf_modal_editar, name='em_sois_efm_paf_modal_editar'),
    path('em/sois/efm/paf/<int:pk>/modal/editar/post/', views_em_sois.em_sois_efm_paf_modal_editar_post, name='em_sois_efm_paf_modal_editar_post'),
    path('em/sois/efm/paf/imprimir/', views_em_sois.em_sois_efm_paf_imprimir, name='em_sois_efm_paf_imprimir'),
    path('em/sois/efm/paf/modal/criar/', views_em_sois.em_sois_efm_paf_modal_criar, name='em_sois_efm_paf_modal_criar'),
    path('em/sois/efm/paf/modal/criar/post/', views_em_sois.em_sois_efm_paf_modal_criar_post, name='em_sois_efm_paf_modal_criar_post'),
    path('em/sois/efm/paf/modal/verificacao/', views_em_sois.em_sois_efm_paf_modal_verificacao, name='em_sois_efm_paf_modal_verificacao'),
    path('em/sois/multimedia/pessoas_fotos/', views_em_sois.em_sois_multimedia_pessoas_fotos, name='em_sois_multimedia_pessoas_fotos'),
    path('em/sois/multimedia/pessoas_fotos/<int:pessoa_id>/guardar/', views_em_sois.em_sois_multimedia_pessoas_fotos_guardar, name='em_sois_multimedia_pessoas_fotos_guardar'),
    path('em/sois/multimedia/pessoas_fotos/<int:pessoa_id>/modal/', views_em_sois.em_sois_multimedia_pessoas_fotos_modal, name='em_sois_multimedia_pessoas_fotos_modal'),




path(
    "em/sois/credenciacoes/credenciados/",
    views_em_sois.em_sois_credenciacoes_credenciados,
    name="em_sois_credenciacoes_credenciados",
),
path(
    "em/sois/credenciacoes/tabela/",
    views_em_sois.em_sois_credenciacoes_tabela,
    name="em_sois_credenciacoes_tabela",
),
path(
    "em/sois/credenciacoes/<int:pk>/modal/gerir/",
    views_em_sois.em_sois_credenciacoes_modal_gerir,
    name="em_sois_credenciacoes_modal_gerir",
),
path(
    "em/sois/credenciacoes/<int:pk>/modal/funcao/",
    views_em_sois.em_sois_credenciacoes_modal_funcao,
    name="em_sois_credenciacoes_modal_funcao",
),
path(
    "em/sois/credenciacoes/<int:pk>/<int:pkk>/modal/documentos/",
    views_em_sois.em_sois_credenciacoes_modal_documentos,
    name="em_sois_credenciacoes_modal_documentos",
),
path(
    "em/sois/credenciacoes/<int:pk>/<int:pkk>/modal/apagar/",
    views_em_sois.em_sois_credenciacoes_modal_apagar,
    name="em_sois_credenciacoes_modal_apagar",
),




    path('em/sois/credenciacoes/credenciados/global/', views_em_sois.em_sois_credenciacoes_credenciados_global, name='em_sois_credenciacoes_credenciados_global'),
    path('em/sois/credenciacoes/efetivo_atual/', views_em_sois.em_sois_credenciacoes_efetivo_atual, name='em_sois_credenciacoes_efetivo_atual'),
    path('em/sois/credenciacoes/efetivo_global/', views_em_sois.em_sois_credenciacoes_efetivo_global, name='em_sois_credenciacoes_efetivo_global'),
    path('em/sois/credenciacoes/em_processo/', views_em_sois.em_sois_credenciacoes_em_processo, name='em_sois_credenciacoes_em_processo'),
    path('em/sois/credenciacoes/funcoes/', views_em_sois.em_sois_credenciacoes_funcoes, name='em_sois_credenciacoes_funcoes'),
    path('em/sois/credenciacoes/funcoes/global/', views_em_sois.em_sois_credenciacoes_funcoes_global, name='em_sois_credenciacoes_funcoes_global'),






    path('em/sois/credenciacoes/credenciados/imprimir/', views_em_sois.em_sois_credenciacoes_credenciados_imprimir, name='em_sois_credenciacoes_credenciados_imprimir'),
    path('em/sois/credenciacoes/em_processo/imprimir/', views_em_sois.em_sois_credenciacoes_em_processo_imprimir, name='em_sois_credenciacoes_em_processo_imprimir'),
    path('em/sois/credenciacoes/pesquisas/relacao/', views_em_sois.em_sois_credenciacoes_pesquisas_relacao, name='em_sois_credenciacoes_pesquisas_relacao'),
    path('em/sois/credenciacoes/pesquisas/lista/', views_em_sois.em_sois_credenciacoes_pesquisas_lista, name='em_sois_credenciacoes_pesquisas_lista'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/info_rgpd/', views_em_sois.em_sois_credenciacoes_info_rgpd, name='em_sois_credenciacoes_info_rgpd'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/dch/', views_em_sois.em_sois_credenciacoes_dch, name='em_sois_credenciacoes_dch'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/ddc/', views_em_sois.em_sois_credenciacoes_ddc, name='em_sois_credenciacoes_ddc'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/drc/', views_em_sois.em_sois_credenciacoes_drc, name='em_sois_credenciacoes_drc'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/decl_conhecimento_cp_cjm/', views_em_sois.em_sois_credenciacoes_decl_conhecimento_cp_cjm, name='em_sois_credenciacoes_decl_conhecimento_cp_cjm'),
    path('em/sois/<int:pk>/credenciacoes/<int:pkk>/decl_responsabilidade/', views_em_sois.em_sois_credenciacoes_decl_responsabilidade, name='em_sois_credenciacoes_decl_responsabilidade'),

    path(
        "em/sois/controlo_material/",
        views_em_sois.em_sois_controlo_material,
        name="em_sois_controlo_material",
    ),
    path(
        "em/sois/controlo_material/tabela/",
        views_em_sois.em_sois_controlo_material_tabela,
        name="em_sois_controlo_material_tabela",
    ),
    path(
        "em/sois/controlo_material/material/adicionar/",
        views_em_sois.em_sois_material_adicionar,
        name="em_sois_material_adicionar",
    ),
    path(
        "em/sois/controlo_material/material/<int:pk>/editar/",
        views_em_sois.em_sois_material_editar,
        name="em_sois_material_editar",
    ),
    path(
        "em/sois/controlo_material/material/<int:pk>/apagar/",
        views_em_sois.em_sois_material_apagar,
        name="em_sois_material_apagar",
    ),
    path(
        "em/sois/controlo_material/requisicao/adicionar/",
        views_em_sois.em_sois_requisicoes_adicionar,
        name="em_sois_requisicoes_adicionar",
    ),
    path(
        "em/sois/controlo_material/requisicao/<int:pk>/editar/",
        views_em_sois.em_sois_requisicoes_editar,
        name="em_sois_requisicoes_editar",
    ),
    path(
        "em/sois/controlo_material/requisicao/<int:pk>/apagar/",
        views_em_sois.em_sois_requisicoes_apagar,
        name="em_sois_requisicoes_apagar",
    ),
    path(
        "em/sois/controlo_material/entrega/adicionar/",
        views_em_sois.em_sois_controlo_material_entregas_adicionar,
        name="em_sois_controlo_material_entregas_adicionar",
    ),
    path(
        "em/sois/controlo_material/entrega/<int:pk>/editar/",
        views_em_sois.em_sois_controlo_material_entregas_editar,
        name="em_sois_controlo_material_entregas_editar",
    ),
    path(
        "em/sois/controlo_material/entrega/<int:pk>/apagar/",
        views_em_sois.em_sois_controlo_material_entregas_apagar,
        name="em_sois_controlo_material_entregas_apagar",
    ),
    path(
        "em/sois/controlo_material/entregas/",
        views_em_sois.em_sois_controlo_material_entregas,
        name="em_sois_controlo_material_entregas",
    ),
    path(
        "em/sois/controlo_material/requisicoes/global/",
        views_em_sois.em_sois_material_requisicoes_global,
        name="em_sois_material_requisicoes_global",
    ),
    path(
        "em/sois/controlo_material/global/",
        views_em_sois.em_sois_controlo_material_global,
        name="em_sois_controlo_material_global",
    ),
    path(
        "em/sois/controlo_material/exportar_excel/",
        views_em_sois.em_sois_controlo_material_exportar_excel,
        name="em_sois_controlo_material_exportar_excel",
    ),

    path(
        'em/sois/correspondencia/',
        views_em_sois.em_sois_registo_correspondencia,
        name='em_sois_registo_correspondencia'
    ),
    path(
        'em/sois/correspondencia/exportar_excel/',
        views_em_sois.em_sois_registo_correspondencia_exportar_excel,
        name='em_sois_registo_correspondencia_exportar_excel'
    ),
    path(
        'em/sois/correspondencia/tabelas/',
        views_em_sois.em_sois_registo_correspondencia_tabelas,
        name='em_sois_registo_correspondencia_tabelas'
    ),
    path(
        'em/sois/correspondencia/adicionar/',
        views_em_sois.em_sois_registo_correspondencia_adicionar,
        name='em_sois_registo_correspondencia_adicionar'
    ),
    path(
        'em/sois/correspondencia/<int:pk>/editar/',
        views_em_sois.em_sois_registo_correspondencia_editar,
        name='em_sois_registo_correspondencia_editar'
    ),
    path(
        'em/sois/correspondencia/<int:pk>/apagar/',
        views_em_sois.em_sois_registo_correspondencia_apagar,
        name='em_sois_registo_correspondencia_apagar'
    ),


    path(
        "em/sois/datas_relevantes/",
        views_em_sois.em_sois_datas_relevantes,
        name="em_sois_datas_relevantes",
    ),

    path(
        "em/sois/datas_relevantes/tabela/",
        views_em_sois.em_sois_datas_relevantes_tabela,
        name="em_sois_datas_relevantes_tabela",
    ),

    path(
        "em/sois/datas_relevantes/modal/",
        views_em_sois.em_sois_datas_relevantes_modal,
        name="em_sois_datas_relevantes_modal",
    ),

    path(
        "em/sois/datas_relevantes/gravar/",
        views_em_sois.em_sois_datas_relevantes_gravar,
        name="em_sois_datas_relevantes_gravar",
    ),

    path(
        "em/sois/datas_relevantes/<int:pk>/apagar/",
        views_em_sois.em_sois_datas_relevantes_apagar,
        name="em_sois_datas_relevantes_apagar",
    ),

    path(
        "em/sois/datas_relevantes/exportar_excel/",
        views_em_sois.em_sois_datas_relevantes_exportar_excel,
        name="em_sois_datas_relevantes_exportar_excel",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/",
        views_em_sois.em_sois_controlo_cartoes_acesso_magnetico,
        name="em_sois_controlo_cartoes_acesso_magnetico",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/tabela/",
        views_em_sois.em_sois_cartoes_tabela,
        name="em_sois_cartoes_tabela",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "modal/escolher_pessoa/",
        views_em_sois.em_sois_cartoes_modal_escolher_pessoa,
        name="em_sois_cartoes_modal_escolher_pessoa",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "modal/adicionar/<str:tipo>/<int:pessoa_id>/",
        views_em_sois.em_sois_cartoes_modal_formulario,
        name="em_sois_cartoes_modal_adicionar",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "modal/editar/<int:pk>/",
        views_em_sois.em_sois_cartoes_modal_formulario,
        name="em_sois_cartoes_modal_editar",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "modal/apagar/<int:pk>/",
        views_em_sois.em_sois_cartoes_apagar,
        name="em_sois_cartoes_apagar",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "modal/numeros_atribuidos/",
        views_em_sois.em_sois_cartoes_numeros_modal,
        name="em_sois_cartoes_numeros_modal",
    ),

    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "exportar_excel/",
        views_em_sois.em_sois_cartoes_exportar_excel,
        name="em_sois_cartoes_exportar_excel",
    ),

    # Impressão vinculados
    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "<int:pkk>/vinculado/<int:pk>/imprimir/",
        views_em_sois
        .em_sois_pedido_cartoes_acesso_magnetico_vinculado_imprimir,
        name=(
            "em_sois_pedido_cartoes_acesso_magnetico_"
            "vinculado_imprimir"
        ),
    ),

    # Impressão não vinculados
    path(
        "em/sois/pedido_cartoes_acesso_magnetico/"
        "<int:pkk>/nao_vinculado/<int:pk>/imprimir/",
        views_em_sois
        .em_sois_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir,
        name=(
            "em_sois_pedido_cartoes_acesso_magnetico_"
            "nao_vinculado_imprimir"
        ),
    ),

    path('em/sois/pedido_cartoes_acesso_magnetico/<int:pkk>/nao_vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir, name='em_sois_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir'),
    path('em/sois/pedido_cartoes_acesso_magnetico/<int:pkk>/vinculado/<int:pk>/imprimir/', views_em_sois.em_sois_pedido_cartoes_acesso_magnetico_vinculado_imprimir, name='em_sois_pedido_cartoes_acesso_magnetico_vinculado_imprimir'),

    # ============================================================
    # PEDIDOS DE PARQUEAMENTO
    # ============================================================

    path(
        "em/sois/pedido_parqueamento/",
        views_em_sois.em_sois_pedido_parqueamento,
        name="em_sois_pedido_parqueamento",
    ),

    path(
        "em/sois/pedido_parqueamento/tabela/",
        views_em_sois.em_sois_parqueamento_tabela,
        name="em_sois_parqueamento_tabela",
    ),

    path(
        "em/sois/pedido_parqueamento/modal/escolher_pessoa/",
        views_em_sois.em_sois_parqueamento_modal_escolher_pessoa,
        name="em_sois_parqueamento_modal_escolher_pessoa",
    ),

    path(
        "em/sois/pedido_parqueamento/modal/adicionar/"
        "<str:tipo>/<int:pessoa_id>/",
        views_em_sois.em_sois_parqueamento_modal_formulario,
        name="em_sois_parqueamento_modal_adicionar",
    ),

    path(
        "em/sois/pedido_parqueamento/modal/editar/<int:pk>/",
        views_em_sois.em_sois_parqueamento_modal_formulario,
        name="em_sois_parqueamento_modal_editar",
    ),

    path(
        "em/sois/pedido_parqueamento/modal/apagar/<int:pk>/",
        views_em_sois.em_sois_parqueamento_apagar,
        name="em_sois_parqueamento_apagar",
    ),

    path(
        "em/sois/pedido_parqueamento/modal/numeros_atribuidos/",
        views_em_sois.em_sois_parqueamento_numeros_modal,
        name="em_sois_parqueamento_numeros_modal",
    ),

    path(
        "em/sois/pedido_parqueamento/exportar_excel/",
        views_em_sois.em_sois_parqueamento_exportar_excel,
        name="em_sois_parqueamento_exportar_excel",
    ),

    path(
        "em/sois/pedido_parqueamento/"
        "<int:pkk>/vinculado/<int:pk>/imprimir/",
        views_em_sois.em_sois_pedido_parqueamento_vinculado_imprimir,
        name="em_sois_pedido_parqueamento_vinculado_imprimir",
    ),

    path(
        "em/sois/pedido_parqueamento/"
        "<int:pkk>/nao_vinculado/<int:pk>/imprimir/",
        views_em_sois.em_sois_pedido_parqueamento_nao_vinculado_imprimir,
        name="em_sois_pedido_parqueamento_nao_vinculado_imprimir",
    ),

    path(
        "em/sois/requerimentos/",
        views_em_sois.em_sois_requerimentos,
        name="em_sois_requerimentos",
    ),

    path(
        "em/sois/requerimentos/tabela/",
        views_em_sois.em_sois_requerimentos_tabela,
        name="em_sois_requerimentos_tabela",
    ),

    path(
        "em/sois/requerimentos/adicionar/",
        views_em_sois.em_sois_requerimentos_adicionar,
        name="em_sois_requerimentos_adicionar",
    ),

    path(
        "em/sois/requerimentos/<int:pk>/editar/",
        views_em_sois.em_sois_requerimentos_editar,
        name="em_sois_requerimentos_editar",
    ),

    path(
        "em/sois/requerimentos/<int:pk>/apagar/",
        views_em_sois.em_sois_requerimentos_apagar,
        name="em_sois_requerimentos_apagar",
    ),

    path(
        "em/sois/requerimentos/"
        "<int:pk>/termo_responsabilidade/",
        views_em_sois
        .em_sois_requerimentos_termo_responsabilidade,
        name="em_sois_requerimentos_termo_responsabilidade",
    ),

    path(
        "em/sois/requerimentos/exportar_excel/",
        views_em_sois.em_sois_requerimentos_exportar_excel,
        name="em_sois_requerimentos_exportar_excel",
    ),

]
