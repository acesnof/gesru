from django.urls import path

from modulos.unidade.v_views import views_unidade, views_unidade_gestao_alojamentos, views_unidade_gestao_alojamentos_messe_sargentos, \
    views_unidade_gestao_alojamentos_messe_oficiais, views_unidade_gestao_alojamentos_caserna_ctm, views_unidade_gestao_alojamentos_caserna_n8, \
    views_unidade_gestao_alojamentos_caserna_ccs, views_unidade_gestao_alojamentos_caserna_ctmap, views_unidade_reuniao_comando, views_unidade_cadeia_comando, views_unidade_requisicoes, views_unidade_atividades_pendentes, views_unidade_pgmun, views_unidade_passar_limpezas, views_unidade_servico_diario, views_unidade_passar, views_unidade_passar_gastos, views_unidade_passar_expediente
from modulos.unidade.v_views import views_unidade_gestao_parque_informatico as v
from modulos.unidade.v_views import views_unidade_gestao_eventos_tarefas

urlpatterns = [

    path('', views_unidade.unidade, name='unidade'),

    path('cadeia_comando/', views_unidade_cadeia_comando.unidade_cadeia_comando, name='unidade_cadeia_comando'),
    path('cadeia_comando/imprimir/', views_unidade_cadeia_comando.unidade_cadeia_comando_imprimir, name='unidade_cadeia_comando_imprimir'),

    path('passar/gastos_mensais/', views_unidade_passar_gastos.unidade_passar_gastos, name='unidade_passar_gastos'),

    path('reuniao_comando/', views_unidade_reuniao_comando.unidade_reuniao_comando, name='unidade_reuniao_comando'),
    path('reuniao_comando/administracao/', views_unidade_reuniao_comando.unidade_reuniao_comando_administracao, name='unidade_reuniao_comando_administracao'),
    path(
        'reuniao_comando/administracao/modal_grupo/',
        views_unidade_reuniao_comando.modal_grupo
    ),

    path(
        'reuniao_comando/administracao/modal_grupo/<int:grupo_id>/',
        views_unidade_reuniao_comando.modal_grupo
    ),

    path(
        'reuniao_comando/administracao/guardar_grupo/',
        views_unidade_reuniao_comando.guardar_grupo
    ),

    path(
        'reuniao_comando/administracao/apagar_grupo/<int:grupo_id>/',
        views_unidade_reuniao_comando.apagar_grupo
    ),

    path(
        'reuniao_comando/administracao/modal_grupo_pessoas/<int:grupo_id>/',
        views_unidade_reuniao_comando.modal_grupo_pessoas
    ),

    path(
        'reuniao_comando/administracao/adicionar_pessoa_grupo/',
        views_unidade_reuniao_comando.adicionar_pessoa_grupo
    ),

    path(
        'reuniao_comando/administracao/remover_pessoa_grupo/',
        views_unidade_reuniao_comando.remover_pessoa_grupo
    ),

    path('reuniao_comando/adicionar/',
         views_unidade_reuniao_comando.unidade_reuniao_comando_adicionar,
         name='unidade_reuniao_comando_adicionar'),

    path(
        'reuniao_comando/editar/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_editar,
        name='unidade_reuniao_comando_editar'
    ),

    path(
        'reuniao_comando/apagar/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_apagar,
        name='unidade_reuniao_comando_apagar'
    ),

    path(
        'reuniao_comando/agenda/modal/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_agenda_modal,
        name='unidade_reuniao_comando_agenda_modal'
    ),

    path(
        'reuniao_comando/agenda/guardar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_agenda_guardar,
        name='unidade_reuniao_comando_agenda_guardar'
    ),

    path(
        'reuniao_comando/agenda/editar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_agenda_editar,
        name='unidade_reuniao_comando_agenda_editar'
    ),

    path(
        'reuniao_comando/agenda/apagar/<int:item_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_agenda_apagar,
        name='unidade_reuniao_comando_agenda_apagar'
    ),

    path(
        'reuniao_comando/atividades_pendentes/modal/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_atividades_pendentes_modal,
        name='unidade_reuniao_comando_atividades_pendentes_modal'
    ),

    path(
        'reuniao_comando/atividades_pendentes/adicionar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_atividade_pendente_adicionar,
        name='unidade_reuniao_comando_atividade_pendente_adicionar'
    ),

    path(
        'reuniao_comando/atividades_pendentes/remover/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_atividade_pendente_remover,
        name='unidade_reuniao_comando_atividade_pendente_remover'
    ),

    path(
        'reuniao_comando/plano_manutencao/adicionar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_plano_manutencao_adicionar,
        name='unidade_reuniao_comando_plano_manutencao_adicionar'
    ),

    path(
        'reuniao_comando/plano_manutencao/remover/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_plano_manutencao_remover,
        name='unidade_reuniao_comando_plano_manutencao_remover'
    ),

    path(
        'reuniao_comando/ata/itens/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_itens,
        name='unidade_reuniao_comando_ata_itens'
    ),

    path(
        'reuniao_comando/ata/item/modal/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_item_modal,
        name='unidade_reuniao_comando_ata_item_modal'
    ),

    path(
        'reuniao_comando/ata/item/guardar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_item_guardar,
        name='unidade_reuniao_comando_ata_item_guardar'
    ),

    path(
        'reuniao_comando/ata/item/editar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_item_editar,
        name='unidade_reuniao_comando_ata_item_editar'
    ),

    path(
        'reuniao_comando/ata/item/apagar/<int:item_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_item_apagar,
        name='unidade_reuniao_comando_ata_item_apagar'
    ),

    path(
        'reuniao_comando/ata/subitem/modal/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_subitem_modal,
        name='unidade_reuniao_comando_ata_subitem_modal'
    ),

    path(
        'reuniao_comando/ata/subitem/guardar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_subitem_guardar,
        name='unidade_reuniao_comando_ata_subitem_guardar'
    ),

    path(
        'reuniao_comando/ata/subitem/editar/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_subitem_editar,
        name='unidade_reuniao_comando_ata_subitem_editar'
    ),

    path(
        'reuniao_comando/ata/subitem/apagar/<int:subitem_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_subitem_apagar,
        name='unidade_reuniao_comando_ata_subitem_apagar'
    ),

    path(
        'reuniao_comando/ata/upload_modal/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_upload_modal,
        name='unidade_reuniao_comando_ata_upload_modal'
    ),

    path(
        'reuniao_comando/ata/upload/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_upload,
        name='unidade_reuniao_comando_ata_upload'
    ),

    path(
        "reuniao_comando/ata/impressao/<int:reuniao_id>/",
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_impressao,
        name="unidade_reuniao_comando_ata_impressao",
    ),

    path(
        'reuniao_comando/ata/exportar_word/<int:reuniao_id>/',
        views_unidade_reuniao_comando.unidade_reuniao_comando_ata_exportar_word,
        name='unidade_reuniao_comando_ata_exportar_word'
    ),

    # ATIVIDADES PENDENTES
    path(
        'atividades_pendentes/',
        views_unidade_atividades_pendentes.unidade_atividades_pendentes,
        name='unidade_atividades_pendentes'
    ),

    path(
        'atividades_pendentes/relatorio/word/',
        views_unidade_atividades_pendentes.unidade_atividades_pendentes_relatorio_word,
        name='unidade_atividades_pendentes_relatorio_word'
    ),

    path(
        'atividades_pendentes/modal/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_modal,
        name='unidade_atividade_pendente_modal'
    ),

    path(
        'atividades_pendentes/modal/<int:atividade_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_modal,
        name='unidade_atividade_pendente_editar_modal'
    ),

    path(
        'atividades_pendentes/guardar/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_guardar,
        name='unidade_atividade_pendente_guardar'
    ),

    path(
        'atividades_pendentes/apagar/modal/<int:atividade_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_apagar_modal,
        name='unidade_atividade_pendente_apagar_modal'
    ),

    path(
        'atividades_pendentes/apagar/<int:atividade_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_apagar,
        name='unidade_atividade_pendente_apagar'
    ),

    path(
        'atividades_pendentes/<int:atividade_id>/atualizacao/modal/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_atualizacao_modal,
        name='unidade_atividade_pendente_atualizacao_modal'
    ),

    path(
        'atividades_pendentes/<int:atividade_id>/atualizacao/modal/<int:atualizacao_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_atualizacao_modal,
        name='unidade_atividade_pendente_atualizacao_editar_modal'
    ),

    path(
        'atividades_pendentes/<int:atividade_id>/atualizacao/guardar/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_atualizacao_guardar,
        name='unidade_atividade_pendente_atualizacao_guardar'
    ),

    path(
        'atividades_pendentes/<int:atividade_id>/atualizacao/apagar/modal/<int:atualizacao_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_atualizacao_apagar_modal,
        name='unidade_atividade_pendente_atualizacao_apagar_modal'
    ),

    path(
        'atividades_pendentes/<int:atividade_id>/atualizacao/apagar/<int:atualizacao_id>/',
        views_unidade_atividades_pendentes.unidade_atividade_pendente_atualizacao_apagar,
        name='unidade_atividade_pendente_atualizacao_apagar'
    ),

    # GESTÃO ALOJAMENTOS
    path('gestao_alojamento/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos, name='unidade_gestao_alojamentos'),
    path('gestao_alojamento/ocupacao/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos_lista_alojamento, name='unidade_gestao_alojamentos_lista_alojamento'),
    path('gestao_alojamento/ocupacao/global/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos_lista_alojamento_global, name='unidade_gestao_alojamentos_lista_alojamento_global'),
    path('gestao_alojamento/ocupacao/imprimir/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos_lista_alojamento_imprimir, name='unidade_gestao_alojamentos_lista_alojamento_imprimir'),
    path('gestao_alojamento/messes/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos_messes, name='unidade_gestao_alojamentos_messes'),

    # MESSE SARGENTOS
    path('gestao_alojamento/messes/sargentos/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos, name='unidade_gestao_alojamentos_messes_sargentos'),
    path('gestao_alojamento/messes/sargentos/lista/<int:pk>/rc/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_apagar, name='unidade_gestao_alojamentos_messes_sargentos_apagar'),
    path('gestao_alojamento/messes/sargentos/lista/<int:pk>/1a/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_apagar, name='unidade_gestao_alojamentos_messes_sargentos_apagar'),
    path('gestao_alojamento/messes/sargentos/imprimir/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_imprimir, name='unidade_gestao_alojamentos_messes_sargentos_imprimir'),
    path('gestao_alojamento/messes/sargentos/global/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_global, name='unidade_gestao_alojamentos_messes_sargentos_global'),
    path('gestao_alojamento/messes/sargentos/rc/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_rc, name='unidade_gestao_alojamentos_messes_sargentos_rc'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/rc/adicionar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_rc_adicionar, name='unidade_gestao_alojamentos_messes_sargentos_rc_adicionar'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/rc/<int:pkk>/editar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_rc_editar, name='unidade_gestao_alojamentos_messes_sargentos_rc_editar'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/rc/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_rc_apagar, name='unidade_gestao_alojamentos_messes_sargentos_rc_apagar'),
    path('gestao_alojamento/messes/sargentos/1a/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_1a, name='unidade_gestao_alojamentos_messes_sargentos_1a'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/1a/adicionar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_1a_adicionar, name='unidade_gestao_alojamentos_messes_sargentos_1a_adicionar'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/1a/<int:pkk>/editar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_1a_editar, name='unidade_gestao_alojamentos_messes_sargentos_1a_editar'),
    path('gestao_alojamento/messes/sargentos/<int:pk>/1a/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_sargentos.unidade_gestao_alojamentos_messes_sargentos_1a_apagar, name='unidade_gestao_alojamentos_messes_sargentos_1a_apagar'),

    # MESSE OFICIAIS
    path('gestao_alojamento/messes/oficiais/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais, name='unidade_gestao_alojamentos_messes_oficiais'),
    path('gestao_alojamento/messes/oficiais/lista/<int:pk>/rc/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_apagar, name='unidade_gestao_alojamentos_messes_oficiais_apagar'),
    path('gestao_alojamento/messes/oficiais/lista/<int:pk>/1a/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_apagar, name='unidade_gestao_alojamentos_messes_oficiais_apagar'),
    path('gestao_alojamento/messes/oficiais/imprimir/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_imprimir, name='unidade_gestao_alojamentos_messes_oficiais_imprimir'),
    path('gestao_alojamento/messes/oficiais/global/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_global, name='unidade_gestao_alojamentos_messes_oficiais_global'),
    path('gestao_alojamento/messes/oficiais/rc/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_rc, name='unidade_gestao_alojamentos_messes_oficiais_rc'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/rc/adicionar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_rc_adicionar, name='unidade_gestao_alojamentos_messes_oficiais_rc_adicionar'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/rc/<int:pkk>/editar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_rc_editar, name='unidade_gestao_alojamentos_messes_oficiais_rc_editar'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/rc/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_rc_apagar, name='unidade_gestao_alojamentos_messes_oficiais_rc_apagar'),
    path('gestao_alojamento/messes/oficiais/1a/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_1a, name='unidade_gestao_alojamentos_messes_oficiais_1a'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/1a/adicionar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_1a_adicionar, name='unidade_gestao_alojamentos_messes_oficiais_1a_adicionar'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/1a/<int:pkk>/editar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_1a_editar, name='unidade_gestao_alojamentos_messes_oficiais_1a_editar'),
    path('gestao_alojamento/messes/oficiais/<int:pk>/1a/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_messe_oficiais.unidade_gestao_alojamentos_messes_oficiais_1a_apagar, name='unidade_gestao_alojamentos_messes_oficiais_1a_apagar'),

    # CASERNAS
    path('gestao_alojamento/casernas/', views_unidade_gestao_alojamentos.unidade_gestao_alojamentos_casernas, name='unidade_gestao_alojamentos_casernas'),

    # CASERNA CTM
    path('gestao_alojamento/casernas/ctm/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm, name='unidade_gestao_alojamentos_casernas_ctm'),
    path('gestao_alojamento/casernas/ctm/<int:pk>/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_apagar, name='unidade_gestao_alojamentos_casernas_ctm_apagar'),
    path('gestao_alojamento/casernas/ctm/imprimir/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_imprimir, name='unidade_gestao_alojamentos_casernas_ctm_imprimir'),
    path('gestao_alojamento/casernas/ctm/global/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_global, name='unidade_gestao_alojamentos_casernas_ctm_global'),
    path('gestao_alojamento/casernas/ctm/ocupacao/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_ocupacao, name='unidade_gestao_alojamentos_casernas_ctm_ocupacao'),
    path('gestao_alojamento/casernas/ctm/<int:pk>/ocupacao/adicionar/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_ocupacao_adicionar, name='unidade_gestao_alojamentos_casernas_ctm_ocupacao_adicionar'),
    path('gestao_alojamento/casernas/ctm/<int:pk>/ocupacao/<int:pkk>/editar/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_ocupacao_editar, name='unidade_gestao_alojamentos_casernas_ctm_ocupacao_editar'),
    path('gestao_alojamento/casernas/ctm/<int:pk>/ocupacao/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ctm.unidade_gestao_alojamentos_casernas_ctm_ocupacao_apagar, name='unidade_gestao_alojamentos_casernas_ctm_ocupacao_apagar'),

    # CASERNA N.º8
    path('gestao_alojamento/casernas/n8/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8, name='unidade_gestao_alojamentos_casernas_n8'),
    path('gestao_alojamento/casernas/n8/<int:pk>/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_apagar, name='unidade_gestao_alojamentos_casernas_n8_apagar'),
    path('gestao_alojamento/casernas/n8/imprimir/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_imprimir, name='unidade_gestao_alojamentos_casernas_n8_imprimir'),
    path('gestao_alojamento/casernas/n8/global/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_global, name='unidade_gestao_alojamentos_casernas_n8_global'),
    path('gestao_alojamento/casernas/n8/ocupacao/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_ocupacao, name='unidade_gestao_alojamentos_casernas_n8_ocupacao'),
    path('gestao_alojamento/casernas/n8/<int:pk>/ocupacao/adicionar/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_ocupacao_adicionar, name='unidade_gestao_alojamentos_casernas_n8_ocupacao_adicionar'),
    path('gestao_alojamento/casernas/n8/<int:pk>/ocupacao/<int:pkk>/editar/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_ocupacao_editar, name='unidade_gestao_alojamentos_casernas_n8_ocupacao_editar'),
    path('gestao_alojamento/casernas/n8/<int:pk>/ocupacao/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_n8.unidade_gestao_alojamentos_casernas_n8_ocupacao_apagar, name='unidade_gestao_alojamentos_casernas_n8_ocupacao_apagar'),

    # CASERNA CCS
    path('gestao_alojamento/casernas/ccs/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs, name='unidade_gestao_alojamentos_casernas_ccs'),
    path('gestao_alojamento/casernas/ccs/<int:pk>/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_apagar, name='unidade_gestao_alojamentos_casernas_ccs_apagar'),
    path('gestao_alojamento/casernas/ccs/imprimir/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_imprimir, name='unidade_gestao_alojamentos_casernas_ccs_imprimir'),
    path('gestao_alojamento/casernas/ccs/global/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_global, name='unidade_gestao_alojamentos_casernas_ccs_global'),
    path('gestao_alojamento/casernas/ccs/ocupacao/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_ocupacao, name='unidade_gestao_alojamentos_casernas_ccs_ocupacao'),
    path('gestao_alojamento/casernas/ccs/<int:pk>/ocupacao/adicionar/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_ocupacao_adicionar, name='unidade_gestao_alojamentos_casernas_ccs_ocupacao_adicionar'),
    path('gestao_alojamento/casernas/ccs/<int:pk>/ocupacao/<int:pkk>/editar/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_ocupacao_editar, name='unidade_gestao_alojamentos_casernas_ccs_ocupacao_editar'),
    path('gestao_alojamento/casernas/ccs/<int:pk>/ocupacao/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ccs.unidade_gestao_alojamentos_casernas_ccs_ocupacao_apagar, name='unidade_gestao_alojamentos_casernas_ccs_ocupacao_apagar'),

    # CASERNA CCS
    path('gestao_alojamento/casernas/ctmap/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap, name='unidade_gestao_alojamentos_casernas_ctmap'),
    path('gestao_alojamento/casernas/ctmap/<int:pk>/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_apagar, name='unidade_gestao_alojamentos_casernas_ctmap_apagar'),
    path('gestao_alojamento/casernas/ctmap/imprimir/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_imprimir, name='unidade_gestao_alojamentos_casernas_ctmap_imprimir'),
    path('gestao_alojamento/casernas/ctmap/global/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_global, name='unidade_gestao_alojamentos_casernas_ctmap_global'),
    path('gestao_alojamento/casernas/ctmap/ocupacao/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_ocupacao, name='unidade_gestao_alojamentos_casernas_ctmap_ocupacao'),
    path('gestao_alojamento/casernas/ctmap/<int:pk>/ocupacao/adicionar/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_ocupacao_adicionar, name='unidade_gestao_alojamentos_casernas_ctmap_ocupacao_adicionar'),
    path('gestao_alojamento/casernas/ctmap/<int:pk>/ocupacao/<int:pkk>/editar/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_ocupacao_editar, name='unidade_gestao_alojamentos_casernas_ctmap_ocupacao_editar'),
    path('gestao_alojamento/casernas/ctmap/<int:pk>/ocupacao/<int:pkk>/apagar/', views_unidade_gestao_alojamentos_caserna_ctmap.unidade_gestao_alojamentos_casernas_ctmap_ocupacao_apagar, name='unidade_gestao_alojamentos_casernas_ctmap_ocupacao_apagar'),

    # REQUISIÇÕES

    path('requisicoes/', views_unidade_requisicoes.unidade_requisicoes, name='unidade_requisicoes'),
    path('requisicoes/<int:pk>/imprimir/', views_unidade_requisicoes.unidade_requisicoes_imprimir, name='unidade_requisicoes_imprimir'),

    path('requisicoes/adicionar/', views_unidade_requisicoes.unidade_requisicoes_adicionar, name='unidade_requisicoes_adicionar'),
    path('requisicoes/<int:pk>/editar/', views_unidade_requisicoes.unidade_requisicoes_editar, name='unidade_requisicoes_editar'),
    path('requisicoes/<int:pk>/apagar/', views_unidade_requisicoes.unidade_requisicoes_apagar, name='unidade_requisicoes_apagar'),

    path('requisicoes/<int:pk>/elementos/adicionar/', views_unidade_requisicoes.unidade_requisicoes_elementos_adicionar, name='unidade_requisicoes_elementos_adicionar'),
    path('requisicoes/<int:pk>/elementos/<int:pkk>/editar/', views_unidade_requisicoes.unidade_requisicoes_elementos_editar, name='unidade_requisicoes_elementos_editar'),
    path('requisicoes/<int:pk>/elementos/<int:pkk>/apagar/', views_unidade_requisicoes.unidade_requisicoes_elementos_apagar, name='unidade_requisicoes_elementos_apagar'),

    path('requisicoes/entidades_requisitantes/depositos/', views_unidade_requisicoes.unidade_requisicoes_entidades_requisitantes_depositos, name='unidade_requisicoes_entidades_requisitantes_depositos'),

    path('requisicoes/entidades_requisitantes/depositos/saidas/', views_unidade_requisicoes.unidade_requisicoes_depositos_saidas, name='unidade_requisicoes_depositos_saidas'),

    path('requisicoes/entidades_requisitantes/depositos/entradas/', views_unidade_requisicoes.unidade_requisicoes_depositos_entradas, name='unidade_requisicoes_depositos_entradas'),

    path('unidade/requisicoes/entidades_requisitantes/<int:entidade_requisitante_id>/depositos/saidas/material/<int:material_id>/adicionar/', views_unidade_requisicoes.unidade_requisicoes_depositos_saidas_material_adicionar, name='unidade_requisicoes_depositos_saidas_material_adicionar'),

    path('unidade/requisicoes/entidades_requisitantes/depositos/saidas/material/<int:saida_id>/editar/', views_unidade_requisicoes.unidade_requisicoes_depositos_saidas_material_editar, name='unidade_requisicoes_depositos_saidas_material_editar'),
    path('unidade/requisicoes/entidades_requisitantes/depositos/saidas/material/<int:saida_id>/apagar/', views_unidade_requisicoes.unidade_requisicoes_depositos_saidas_material_apagar, name='unidade_requisicoes_depositos_saidas_material_apagar'),

    # NOVA GESTÃO ALOJAMENTO #

    # PÁGINA PRINCIPAL
    path(
        "gestao_alojamento/administracao/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_administracao,
        name="unidade_gestao_alojamento_administracao",
    ),

    # EDIFÍCIO
    path(
        "gestao_alojamento/ajax/edificio/form/",
        views_unidade_gestao_alojamentos.ajax_edificio_form,
        name="ajax_edificio_form",
    ),
    path(
        "gestao_alojamento/ajax/edificio/form/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_edificio_form,
        name="ajax_edificio_edit",
    ),
    path(
        "gestao_alojamento/ajax/edificio/delete/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_edificio_delete,
        name="ajax_edificio_delete",
    ),

    # PISO
    path(
        "gestao_alojamento/ajax/piso/form/",
        views_unidade_gestao_alojamentos.ajax_piso_form,
        name="ajax_piso_form",
    ),
    path(
        "gestao_alojamento/ajax/piso/form/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_piso_form,
        name="ajax_piso_edit",
    ),
    path(
        "gestao_alojamento/ajax/piso/delete/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_piso_delete,
        name="ajax_piso_delete",
    ),

    # DEPENDÊNCIA
    path(
        "gestao_alojamento/ajax/dependencia/form/",
        views_unidade_gestao_alojamentos.ajax_dependencia_form,
        name="ajax_dependencia_form",
    ),
    path(
        "gestao_alojamento/ajax/dependencia/form/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_dependencia_form,
        name="ajax_dependencia_edit",
    ),
    path(
        "gestao_alojamento/ajax/dependencia/delete/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_dependencia_delete,
        name="ajax_dependencia_delete",
    ),

    # RECURSO
    path(
        "gestao_alojamento/ajax/recurso/form/",
        views_unidade_gestao_alojamentos.ajax_recurso_form,
        name="ajax_recurso_form",
    ),
    path(
        "gestao_alojamento/ajax/recurso/form/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_recurso_form,
        name="ajax_recurso_edit",
    ),
    path(
        "gestao_alojamento/ajax/recurso/delete/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_recurso_delete,
        name="ajax_recurso_delete",
    ),

    path(
        "gestao_alojamento/atribuicao/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_atribuicao,
        name="unidade_gestao_alojamento_atribuicao",
    ),

    path(
        "gestao_alojamento/atribuicao/form/<int:recurso_id>/",
        views_unidade_gestao_alojamentos.ajax_atribuicao_form,
        name="ajax_atribuicao_form",
    ),

    path(
        "gestao_alojamento/atribuicao/form/<int:recurso_id>/<int:atrib_id>/",
        views_unidade_gestao_alojamentos.ajax_atribuicao_form,
        name="ajax_atribuicao_edit",
    ),

    path(
        "gestao_alojamento/atribuicao/delete/<int:atrib_id>/",
        views_unidade_gestao_alojamentos.ajax_atribuicao_delete,
        name="ajax_atribuicao_delete",
    ),

    path(
        "gestao_alojamento/administracao/privilegios_atribuicao/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_privilegios_atribuicao,
        name="unidade_gestao_alojamento_privilegios_atribuicao",
    ),

    # Página principal
    path(
        "gestao_alojamento/administracao/privilegios_atribuicao/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_privilegios_atribuicao,
        name="aloj_privilegios",
    ),

    # AJAX - criar grupo
    path(
        "gestao_alojamento/administracao/privilegios/create/",
        views_unidade_gestao_alojamentos.ajax_privilegio_create,
        name="ajax_privilegio_create",
    ),

    # AJAX - editar grupo
    path(
        "gestao_alojamento/administracao/privilegios/form/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_privilegio_form,
        name="ajax_privilegio_form",
    ),

    # AJAX - apagar grupo
    path(
        "gestao_alojamento/administracao/privilegios/delete/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_privilegio_delete,
        name="ajax_privilegio_delete",
    ),

    # AJAX - gerir pessoas
    path(
        "gestao_alojamento/administracao/privilegios/pessoas/<int:id>/",
        views_unidade_gestao_alojamentos.ajax_privilegio_pessoas,
        name="ajax_privilegio_pessoas",
    ),

    path(
        "gestao_alojamento/administracao/privilegios/remove_pessoa/<int:grupo_id>/<int:pessoa_id>/",
        views_unidade_gestao_alojamentos.ajax_privilegio_remove_pessoa,
        name="ajax_privilegio_remove_pessoa",
    ),

    path(
        "gestao_alojamento/relatorio/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_relatorio,
        name="unidade_gestao_alojamento_relatorio",
    ),

    path("gestao_alojamento/informacoes_ordens_trabalho/", views_unidade_gestao_alojamentos.unidade_gestao_alojamento_informacoes_ordens_trabalho, name="unidade_gestao_alojamento_informacoes_ordens_trabalho"),
    path("ajax/ot/<int:dependencia_id>/", views_unidade_gestao_alojamentos.ajax_ordem_trabalho_form, name="ajax_ordem_trabalho_form"),
    path("ajax/ot/<int:dependencia_id>/<int:ot_id>/", views_unidade_gestao_alojamentos.ajax_ordem_trabalho_edit, name="ajax_ordem_trabalho_edit"),
    path("ajax/ot/delete/<int:ot_id>/", views_unidade_gestao_alojamentos.ajax_ordem_trabalho_delete, name="ajax_ordem_trabalho_delete"),

    path("gestao_alojamento/consulta/", views_unidade_gestao_alojamentos.unidade_gestao_alojamento_consulta, name="unidade_gestao_alojamento_consulta"),

    path("unidade/gestao_alojamento/planta/piso/<int:piso_id>/", views_unidade_gestao_alojamentos.unidade_gestao_alojamento_planta_piso, name="alojamento_planta_piso"),

    path("unidade/gestao_alojamento/planta/piso/<int:piso_id>/data/", views_unidade_gestao_alojamentos.ajax_planta_get_data, name="ajax_planta_get_data"),
    path("unidade/gestao_alojamento/planta/piso/<int:piso_id>/save/", views_unidade_gestao_alojamentos.ajax_planta_save_marker, name="ajax_planta_save_marker"),
    path("unidade/gestao_alojamento/planta/piso/<int:piso_id>/remove/", views_unidade_gestao_alojamentos.ajax_planta_remove_marker, name="ajax_planta_remove_marker"),

    # ---------------- PLANTA (CONSULTA / ATRIBUIÇÃO) ----------------
    path(
        "unidade/gestao_alojamento/atribuicao/planta/piso/<int:piso_id>/",
        views_unidade_gestao_alojamentos.unidade_gestao_alojamento_planta_piso_consulta,
        name="alojamento_planta_piso_consulta",
    ),
    path(
        "unidade/gestao_alojamento/atribuicao/planta/piso/<int:piso_id>/data/",
        views_unidade_gestao_alojamentos.ajax_planta_get_data_consulta,
        name="ajax_planta_get_data_consulta",
    ),

    # GESTÃO PARQUE INFORMÁTICO
    path(
        "gestao_parque_informatico/",
        v.unidade_gestao_parque_informatico,
        name="unidade_gestao_parque_informatico",
    ),

    # Tabela (HTML por AJAX)
    path(
        "gestao_parque_informatico/material/tabela/",
        v.parque_informatico_material_tabela,
        name="parque_informatico_material_tabela",
    ),

    # Criar
    path(
        "gestao_parque_informatico/material/criar/modal/",
        v.parque_informatico_material_criar_modal,
        name="parque_informatico_material_criar_modal",
    ),
    path(
        "gestao_parque_informatico/material/criar/",
        v.parque_informatico_material_criar,
        name="parque_informatico_material_criar",
    ),

    # Editar
    path(
        "gestao_parque_informatico/material/<int:pk>/editar/modal/",
        v.parque_informatico_material_editar_modal,
        name="parque_informatico_material_editar_modal",
    ),
    path(
        "gestao_parque_informatico/material/<int:pk>/editar/",
        v.parque_informatico_material_editar,
        name="parque_informatico_material_editar",
    ),

    # Apagar
    path(
        "gestao_parque_informatico/material/<int:pk>/apagar/modal/",
        v.parque_informatico_material_apagar_modal,
        name="parque_informatico_material_apagar_modal",
    ),
    path(
        "gestao_parque_informatico/material/<int:pk>/apagar/",
        v.parque_informatico_material_apagar,
        name="parque_informatico_material_apagar",
    ),

    path(
        "gestao_parque_informatico/material/exportar/excel/",
        v.parque_informatico_material_exportar_excel,
        name="parque_informatico_material_exportar_excel",
    ),

    path(
        "gestao_parque_informatico/distribuicao/",
        v.unidade_gestao_parque_informatico_distribuicao,
        name="unidade_gestao_parque_informatico_distribuicao",
    ),

    path(
        "gestao_parque_informatico/distribuicao/tabela/",
        v.parque_informatico_distribuicao_tabela,
        name="parque_informatico_distribuicao_tabela",
    ),

    # Atribuir 1
    path(
        "gestao_parque_informatico/distribuicao/<int:material_id>/atribuir/modal/",
        v.parque_informatico_atribuir_modal,
        name="parque_informatico_atribuir_modal",
    ),
    path(
        "gestao_parque_informatico/distribuicao/<int:material_id>/atribuir/",
        v.parque_informatico_atribuir,
        name="parque_informatico_atribuir",
    ),

    # Atribuir vários
    path(
        "gestao_parque_informatico/distribuicao/atribuir_varios/modal/",
        v.parque_informatico_atribuir_varios_modal,
        name="parque_informatico_atribuir_varios_modal",
    ),
    path(
        "gestao_parque_informatico/distribuicao/atribuir_varios/",
        v.parque_informatico_atribuir_varios,
        name="parque_informatico_atribuir_varios",
    ),

    path(
        "gestao_parque_informatico/distribuicao/tabela/",
        v.parque_informatico_distribuicao_tabela,
        name="parque_informatico_distribuicao_tabela",
    ),

    # Editar Distribuição
    path(
        "gestao_parque_informatico/distribuicao/<int:dist_id>/editar/modal/",
        v.parque_informatico_distribuicao_editar_modal,
        name="parque_informatico_distribuicao_editar_modal",
    ),
    path(
        "gestao_parque_informatico/distribuicao/<int:dist_id>/editar/",
        v.parque_informatico_distribuicao_editar,
        name="parque_informatico_distribuicao_editar",
    ),

    # Apagar Distribuição
    path(
        "gestao_parque_informatico/distribuicao/<int:dist_id>/apagar/modal/",
        v.parque_informatico_distribuicao_apagar_modal,
        name="parque_informatico_distribuicao_apagar_modal",
    ),
    path(
        "gestao_parque_informatico/distribuicao/<int:dist_id>/apagar/",
        v.parque_informatico_distribuicao_apagar,
        name="parque_informatico_distribuicao_apagar",
    ),

    # Modal Guia Entrega (abre popup)
    path(
        "gestao_parque_informatico/guia_entrega/modal/<int:dist_id>/",
        v.parque_informatico_guia_entrega_modal,
        name="parque_informatico_guia_entrega_modal",
    ),

    # Gerar Guia Entrega (POST, abre página de impressão)
    path(
        "gestao_parque_informatico/guia_entrega/gerar/",
        v.parque_informatico_guia_entrega_gerar,
        name="parque_informatico_guia_entrega_gerar",
    ),

    path(
        "gestao_parque_informatico/guia_entrega/<int:guia_id>/imprimir/",
        v.parque_informatico_guia_entrega_imprimir,
        name="parque_informatico_guia_entrega_imprimir",
    ),
    # Página de gestão
    path("unidade/gestao_parque_informatico/locais/", v.parque_informatico_locais_index, name="parque_informatico_locais_index"),

    # Tabela (partial)
    path("unidade/gestao_parque_informatico/locais/tabela/", v.parque_informatico_locais_tabela, name="parque_informatico_locais_tabela"),

    # Modais (GET)
    path("unidade/gestao_parque_informatico/locais/adicionar/modal/", v.parque_informatico_local_adicionar_modal, name="parque_informatico_local_adicionar_modal"),
    path("unidade/gestao_parque_informatico/locais/<int:pk>/editar/modal/", v.parque_informatico_local_editar_modal, name="parque_informatico_local_editar_modal"),
    path("unidade/gestao_parque_informatico/locais/<int:pk>/apagar/modal/", v.parque_informatico_local_apagar_modal, name="parque_informatico_local_apagar_modal"),

    # Ações (POST)
    path("unidade/gestao_parque_informatico/locais/adicionar/", v.parque_informatico_local_adicionar, name="parque_informatico_local_adicionar"),
    path("unidade/gestao_parque_informatico/locais/<int:pk>/editar/", v.parque_informatico_local_editar, name="parque_informatico_local_editar"),
    path("unidade/gestao_parque_informatico/locais/<int:pk>/apagar/", v.parque_informatico_local_apagar, name="parque_informatico_local_apagar"),

    # GUIAS DE ENTREGA (página)
    path(
        "gestao_parque_informatico/guias_entrega/",
        v.unidade_gestao_parque_informatico_guias_entrega,
        name="unidade_gestao_parque_informatico_guias_entrega",
    ),

    # Tabela (AJAX)
    path(
        "gestao_parque_informatico/guias_entrega/tabela/",
        v.parque_informatico_guias_entrega_tabela,
        name="parque_informatico_guias_entrega_tabela",
    ),

    # Editar guia (modal + POST)
    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/editar/modal/",
        v.parque_informatico_guia_editar_modal,
        name="parque_informatico_guia_editar_modal",
    ),
    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/editar/",
        v.parque_informatico_guia_editar,
        name="parque_informatico_guia_editar",
    ),

    # Apagar guia (modal + POST)
    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/apagar/modal/",
        v.parque_informatico_guia_apagar_modal,
        name="parque_informatico_guia_apagar_modal",
    ),
    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/apagar/",
        v.parque_informatico_guia_apagar,
        name="parque_informatico_guia_apagar",
    ),
    # Imprimir guia (abre nova aba com a página de impressão)
    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/imprimir/",
        v.parque_informatico_guia_imprimir,
        name="parque_informatico_guia_imprimir",
    ),

    path(
        "gestao_parque_informatico/guias_entrega/<int:guia_id>/imprimir_arquivo/",
        v.parque_informatico_guia_entrega_imprimir_arquivo,
        name="parque_informatico_guia_entrega_imprimir_arquivo",
    ),

    # GESTÃO EVENTOS E TAREFAS

    path(
        "gestao_eventos_tarefas/administracao/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_administracao,
        name="unidade_gestao_eventos_tarefas_administracao",
    ),

    path(
        "gestao_eventos_tarefas/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas,
        name="unidade_gestao_eventos_tarefas",
    ),

    path(
        "gestao_eventos_tarefas/administracao/modal_grupo/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_modal_grupo,
        name="unidade_gestao_eventos_tarefas_modal_grupo",
    ),

    path(
        "gestao_eventos_tarefas/administracao/modal_grupo/<int:grupo_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_modal_grupo,
        name="unidade_gestao_eventos_tarefas_modal_grupo_editar",
    ),

    path(
        "gestao_eventos_tarefas/administracao/guardar_grupo/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_guardar_grupo,
        name="unidade_gestao_eventos_tarefas_guardar_grupo",
    ),

    path(
        "gestao_eventos_tarefas/administracao/apagar_grupo/<int:grupo_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_apagar_grupo,
        name="unidade_gestao_eventos_tarefas_apagar_grupo",
    ),

    path(
        "gestao_eventos_tarefas/administracao/modal_grupo_pessoas/<int:grupo_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_modal_grupo_pessoas,
        name="unidade_gestao_eventos_tarefas_modal_grupo_pessoas",
    ),

    path(
        "gestao_eventos_tarefas/administracao/adicionar_pessoa_grupo/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_adicionar_pessoa_grupo,
        name="unidade_gestao_eventos_tarefas_adicionar_pessoa_grupo",
    ),

    path(
        "gestao_eventos_tarefas/administracao/remover_pessoa_grupo/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_remover_pessoa_grupo,
        name="unidade_gestao_eventos_tarefas_remover_pessoa_grupo",
    ),

    path(
        "gestao_eventos_tarefas/modal_evento/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_modal_evento,
        name="unidade_gestao_eventos_tarefas_modal_evento",
    ),

    path(
        "gestao_eventos_tarefas/modal_evento/<int:evento_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_modal_evento,
        name="unidade_gestao_eventos_tarefas_modal_evento_editar",
    ),

    path(
        "gestao_eventos_tarefas/guardar_evento/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_guardar_evento,
        name="unidade_gestao_eventos_tarefas_guardar_evento",
    ),

    path(
        "gestao_eventos_tarefas/apagar_evento/modal/<int:evento_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_apagar_evento_modal,
        name="unidade_gestao_eventos_tarefas_apagar_evento_modal",
    ),

    path(
        "gestao_eventos_tarefas/apagar_evento/<int:evento_id>/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_apagar_evento,
        name="unidade_gestao_eventos_tarefas_apagar_evento",
    ),

    path(
        "gestao_eventos_tarefas/preview/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_preview,
        name="unidade_gestao_eventos_tarefas_preview",
    ),

    path(
        "gestao_eventos_tarefas/exportar_word/",
        views_unidade_gestao_eventos_tarefas.unidade_gestao_eventos_tarefas_exportar_word,
        name="unidade_gestao_eventos_tarefas_exportar_word",
    ),

    path("pgmun/", views_unidade_pgmun.unidade_pgmun_dashboard, name="unidade_pgmun_dashboard"),
    path("pgmun/administracao/", views_unidade_pgmun.unidade_pgmun_administracao, name="unidade_pgmun_administracao"),
    path("pgmun/planeamento/", views_unidade_pgmun.unidade_pgmun_planeamento, name="unidade_pgmun_planeamento"),

    # PGMUn - Administração - Planos
    path(
        "pgmun/administracao/tabela/",
        views_unidade_pgmun.unidade_pgmun_administracao_tabela,
        name="unidade_pgmun_administracao_tabela"
    ),

    path(
        "pgmun/administracao/plano/modal/",
        views_unidade_pgmun.unidade_pgmun_plano_modal,
        name="unidade_pgmun_plano_modal"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/modal/",
        views_unidade_pgmun.unidade_pgmun_plano_modal,
        name="unidade_pgmun_plano_editar_modal"
    ),

    path(
        "pgmun/administracao/plano/guardar/",
        views_unidade_pgmun.unidade_pgmun_plano_guardar,
        name="unidade_pgmun_plano_guardar"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/guardar/",
        views_unidade_pgmun.unidade_pgmun_plano_guardar,
        name="unidade_pgmun_plano_editar_guardar"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/apagar/modal/",
        views_unidade_pgmun.unidade_pgmun_plano_apagar_modal,
        name="unidade_pgmun_plano_apagar_modal"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/apagar/",
        views_unidade_pgmun.unidade_pgmun_plano_apagar,
        name="unidade_pgmun_plano_apagar"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/imagem/modal/",
        views_unidade_pgmun.unidade_pgmun_plano_imagem_modal,
        name="unidade_pgmun_plano_imagem_modal"
    ),

    # PGMUn - Administração - Componentes
    path(
        "pgmun/administracao/componentes/tabela/",
        views_unidade_pgmun.unidade_pgmun_componentes_tabela,
        name="unidade_pgmun_componentes_tabela"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/modal/",
        views_unidade_pgmun.unidade_pgmun_componente_modal,
        name="unidade_pgmun_componente_modal"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/<int:pk>/modal/",
        views_unidade_pgmun.unidade_pgmun_componente_modal,
        name="unidade_pgmun_componente_editar_modal"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/guardar/",
        views_unidade_pgmun.unidade_pgmun_componente_guardar,
        name="unidade_pgmun_componente_guardar"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/<int:pk>/guardar/",
        views_unidade_pgmun.unidade_pgmun_componente_guardar,
        name="unidade_pgmun_componente_editar_guardar"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/<int:pk>/apagar/modal/",
        views_unidade_pgmun.unidade_pgmun_componente_apagar_modal,
        name="unidade_pgmun_componente_apagar_modal"
    ),

    path(
        "pgmun/administracao/componentes/<str:tipo>/<int:pk>/apagar/",
        views_unidade_pgmun.unidade_pgmun_componente_apagar,
        name="unidade_pgmun_componente_apagar"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/duplicar/modal/",
        views_unidade_pgmun.unidade_pgmun_plano_duplicar_modal,
        name="unidade_pgmun_plano_duplicar_modal"
    ),

    path(
        "pgmun/administracao/plano/<int:pk>/duplicar/",
        views_unidade_pgmun.unidade_pgmun_plano_duplicar,
        name="unidade_pgmun_plano_duplicar"
    ),

    path(
        "pgmun/administracao/utilizadores/",
        views_unidade_pgmun.unidade_pgmun_administracao_utilizadores,
        name="unidade_pgmun_administracao_utilizadores"
    ),

    # PGMUn - Administração - Utilizadores
    path(
        "pgmun/administracao/utilizadores/tabela/",
        views_unidade_pgmun.unidade_pgmun_utilizadores_tabela,
        name="unidade_pgmun_utilizadores_tabela"
    ),

    path(
        "pgmun/administracao/utilizadores/atribuicao/<int:atribuicao_id>/modal/",
        views_unidade_pgmun.unidade_pgmun_utilizadores_atribuicao_modal,
        name="unidade_pgmun_utilizadores_atribuicao_modal"
    ),

    path(
        "pgmun/administracao/utilizadores/atribuicao/<int:atribuicao_id>/guardar/",
        views_unidade_pgmun.unidade_pgmun_utilizadores_atribuicao_guardar,
        name="unidade_pgmun_utilizadores_atribuicao_guardar"
    ),

    path(
        "pgmun/administracao/utilizadores/atribuicao/<int:atribuicao_id>/pessoa/<int:pessoa_id>/remover/modal/",
        views_unidade_pgmun.unidade_pgmun_utilizadores_remover_pessoa_modal,
        name="unidade_pgmun_utilizadores_remover_pessoa_modal"
    ),

    path(
        "pgmun/administracao/utilizadores/atribuicao/<int:atribuicao_id>/pessoa/<int:pessoa_id>/remover/",
        views_unidade_pgmun.unidade_pgmun_utilizadores_remover_pessoa,
        name="unidade_pgmun_utilizadores_remover_pessoa"
    ),

    # PGMUn - Planeamento
    path(
        "pgmun/planeamento/tabela/",
        views_unidade_pgmun.unidade_pgmun_planeamento_tabela,
        name="unidade_pgmun_planeamento_tabela"
    ),

    path(
        "pgmun/planeamento/gerar/modal/",
        views_unidade_pgmun.unidade_pgmun_planeamento_gerar_modal,
        name="unidade_pgmun_planeamento_gerar_modal"
    ),

    path(
        "pgmun/planeamento/gerar/",
        views_unidade_pgmun.unidade_pgmun_planeamento_gerar,
        name="unidade_pgmun_planeamento_gerar"
    ),

    path(
        "pgmun/planeamento/adicionar/modal/",
        views_unidade_pgmun.unidade_pgmun_planeamento_modal,
        name="unidade_pgmun_planeamento_modal"
    ),

    path(
        "pgmun/planeamento/<int:pk>/editar/modal/",
        views_unidade_pgmun.unidade_pgmun_planeamento_modal,
        name="unidade_pgmun_planeamento_editar_modal"
    ),

    path(
        "pgmun/planeamento/guardar/",
        views_unidade_pgmun.unidade_pgmun_planeamento_guardar,
        name="unidade_pgmun_planeamento_guardar"
    ),

    path(
        "pgmun/planeamento/<int:pk>/guardar/",
        views_unidade_pgmun.unidade_pgmun_planeamento_guardar,
        name="unidade_pgmun_planeamento_editar_guardar"
    ),

    path(
        "pgmun/planeamento/<int:pk>/apagar/modal/",
        views_unidade_pgmun.unidade_pgmun_planeamento_apagar_modal,
        name="unidade_pgmun_planeamento_apagar_modal"
    ),

    path(
        "pgmun/planeamento/<int:pk>/apagar/",
        views_unidade_pgmun.unidade_pgmun_planeamento_apagar,
        name="unidade_pgmun_planeamento_apagar"
    ),

    path(
        "pgmun/planeamento/apagar_ano/modal/",
        views_unidade_pgmun.unidade_pgmun_planeamento_apagar_ano_modal,
        name="unidade_pgmun_planeamento_apagar_ano_modal"
    ),

    path(
        "pgmun/planeamento/apagar_ano/",
        views_unidade_pgmun.unidade_pgmun_planeamento_apagar_ano,
        name="unidade_pgmun_planeamento_apagar_ano"
    ),

    path("pgmun/execucao/",
         views_unidade_pgmun.unidade_pgmun_execucao,
         name="unidade_pgmun_execucao"),

    path(
        "pgmun/execucao/tabela/",
        views_unidade_pgmun.unidade_pgmun_execucao_tabela,
        name="unidade_pgmun_execucao_tabela"
    ),

    path(
        "pgmun/execucao/planeamento/<int:planeamento_id>/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_modal,
        name="unidade_pgmun_execucao_modal"
    ),

    path(
        "pgmun/execucao/planeamento/<int:planeamento_id>/guardar/",
        views_unidade_pgmun.unidade_pgmun_execucao_guardar,
        name="unidade_pgmun_execucao_guardar"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/apagar/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_apagar_modal,
        name="unidade_pgmun_execucao_apagar_modal"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/apagar/",
        views_unidade_pgmun.unidade_pgmun_execucao_apagar,
        name="unidade_pgmun_execucao_apagar"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/atualizacao/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_modal,
        name="unidade_pgmun_execucao_atualizacao_modal"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/atualizacao/<int:atualizacao_id>/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_modal,
        name="unidade_pgmun_execucao_atualizacao_editar_modal"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/atualizacao/guardar/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_guardar,
        name="unidade_pgmun_execucao_atualizacao_guardar"
    ),

    path(
        "pgmun/execucao/<int:execucao_id>/atualizacao/<int:atualizacao_id>/guardar/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_guardar,
        name="unidade_pgmun_execucao_atualizacao_editar_guardar"
    ),

    path(
        "pgmun/execucao/atualizacao/<int:atualizacao_id>/apagar/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_apagar_modal,
        name="unidade_pgmun_execucao_atualizacao_apagar_modal"
    ),

    path(
        "pgmun/execucao/atualizacao/<int:atualizacao_id>/apagar/",
        views_unidade_pgmun.unidade_pgmun_execucao_atualizacao_apagar,
        name="unidade_pgmun_execucao_atualizacao_apagar"
    ),

    path(
        "pgmun/execucao/planeamento/<int:planeamento_id>/relatorio/modal/",
        views_unidade_pgmun.unidade_pgmun_execucao_relatorio_modal,
        name="unidade_pgmun_execucao_relatorio_modal"
    ),

    path(
        "pgmun/execucao/planeamento/<int:planeamento_id>/relatorio/guardar/",
        views_unidade_pgmun.unidade_pgmun_execucao_relatorio_guardar,
        name="unidade_pgmun_execucao_relatorio_guardar"
    ),

    path("passar/situacao/escalas_servico/", views_unidade_passar.unidade_passar_situacao_escalas_servico, name="unidade_passar_situacao_escalas_servico"),

    path("passar/limpezas/", views_unidade_passar_limpezas.unidade_passar_limpezas, name="unidade_passar_limpezas"),

    path("passar/limpezas/importar/", views_unidade_passar_limpezas.importar_json_limpezas, name="importar_json_limpezas"),
    path("passar/limpezas/api/calendario/", views_unidade_passar_limpezas.api_calendario_dados, name="api_calendario_dados"),
    path("passar/limpezas/api/dia/", views_unidade_passar_limpezas.api_limpezas_por_dia, name="api_limpezas_por_dia"),
    path("passar/limpezas/api/compartimentos/", views_unidade_passar_limpezas.api_compartimentos_dados, name="api_compartimentos_dados"),
    path("passar/limpezas/api/funcionarios/", views_unidade_passar_limpezas.api_funcionarios_dados, name="api_funcionarios_dados"),
    path("passar/limpezas/exportar/", views_unidade_passar_limpezas.exportar_limpezas_excel, name="exportar_limpezas_excel"),

    path(
        "passar/",
        views_unidade_passar.unidade_passar,
        name="unidade_passar"
    ),

    path(
        "passar/expediente/",
        views_unidade_passar_expediente.unidade_passar_expediente,
        name="unidade_passar_expediente"
    ),

    path(
        "passar/expediente/tabela/",
        views_unidade_passar_expediente.unidade_passar_expediente_tabela,
        name="unidade_passar_expediente_tabela"
    ),

    path(
        "passar/expediente/modal/",
        views_unidade_passar_expediente.unidade_passar_expediente_modal,
        name="unidade_passar_expediente_modal"
    ),

    path(
        "passar/expediente/<int:passar_id>/modal/",
        views_unidade_passar_expediente.unidade_passar_expediente_modal,
        name="unidade_passar_expediente_editar_modal"
    ),

    path(
        "passar/expediente/guardar/",
        views_unidade_passar_expediente.unidade_passar_expediente_guardar,
        name="unidade_passar_expediente_guardar"
    ),

    path(
        "passar/expediente/<int:passar_id>/guardar/",
        views_unidade_passar_expediente.unidade_passar_expediente_guardar,
        name="unidade_passar_expediente_editar_guardar"
    ),

    path(
        "passar/expediente/<int:passar_id>/apagar/modal/",
        views_unidade_passar_expediente.unidade_passar_expediente_apagar_modal,
        name="unidade_passar_expediente_apagar_modal"
    ),

    path(
        "passar/expediente/<int:passar_id>/apagar/",
        views_unidade_passar_expediente.unidade_passar_expediente_apagar,
        name="unidade_passar_expediente_apagar"
    ),

    path(
        "passar/expediente/anexo/<int:anexo_id>/apagar/",
        views_unidade_passar_expediente.unidade_passar_expediente_anexo_apagar,
        name="unidade_passar_expediente_anexo_apagar"
    ),

    # SERVIÇO DIÁRIO
    path(
        "servico_diario/",
        views_unidade_servico_diario.unidade_servico_diario_dashboard,
        name="unidade_servico_diario_dashboard"
    ),
    path(
        "servico_diario/autorizacoes_saida/exportar_excel/",
        views_unidade_servico_diario.unidade_servico_diario_autorizacoes_saida_excel,
        name="unidade_servico_diario_autorizacoes_saida_excel"
    ),

]
