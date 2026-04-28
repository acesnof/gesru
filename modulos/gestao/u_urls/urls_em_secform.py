from modulos.gestao.v_views import views_em_secform
from django.urls import path

urlpatterns = [

    path('em/secform/', views_em_secform.em_secform, name='em_secform'),

    path('em/secform/relatorio_semanal/', views_em_secform.em_secform_relatorio_semanal, name='em_secform_relatorio_semanal'),

    path('em/secform/formacao/', views_em_secform.em_secform_formacao, name='em_secform_formacao'),

    path('em/secform/formacao/oferta_formativa/', views_em_secform.em_secform_formacao_oferta_formativa, name='em_secform_formacao_oferta_formativa'),
    path('em/secform/formacao/oferta_formativa_global/', views_em_secform.em_secform_formacao_oferta_formativa_global, name='em_secform_formacao_oferta_formativa_global'),
    path('em/secform/formacao/oferta_formativa/adicionar/', views_em_secform.em_secform_formacao_oferta_formativa_adicionar, name='em_secform_formacao_oferta_formativa_adicionar'),
    path('em/secform/formacao/oferta_formativa/<int:pk>/editar/', views_em_secform.em_secform_formacao_oferta_formativa_editar, name='em_secform_formacao_oferta_formativa_editar'),
    path('em/secform/formacao/oferta_formativa/<int:pk>/apagar/', views_em_secform.em_secform_formacao_oferta_formativa_apagar, name='em_secform_formacao_oferta_formativa_apagar'),
    path('em/secform/formacao/oferta_formativa/<int:pk>/modulos/', views_em_secform.em_secform_formacao_oferta_formativa_modulos, name='em_secform_formacao_oferta_formativa_modulos'),
    path('em/secform/formacao/oferta_formativa/<int:pk>/modulos/<int:pkk>/apagar/', views_em_secform.em_secform_formacao_oferta_formativa_modulos_apagar, name='em_secform_formacao_oferta_formativa_modulos_apagar'),
    path('em/secform/formacao/oferta_formativa/<int:pk>/detalhe/', views_em_secform.em_secform_formacao_oferta_formativa_detalhe, name='em_secform_formacao_oferta_formativa_detalhe'),

    path('em/secform/formacao/formacao_em_curso/', views_em_secform.em_secform_formacao_formacao_em_curso, name='em_secform_formacao_formacao_em_curso'),
    path('em/secform/formacao/formacao_em_curso/futuros/', views_em_secform.em_secform_formacao_formacao_em_curso_futuros, name='em_secform_formacao_formacao_em_curso_futuros'),
    path('em/secform/formacao/formacao_em_curso/global/', views_em_secform.em_secform_formacao_formacao_em_curso_global, name='em_secform_formacao_formacao_em_curso_global'),
    path('em/secform/formacao/formacao_em_curso/pfa/adicionar/', views_em_secform.em_secform_formacao_formacao_em_curso_pfa_adicionar, name='em_secform_formacao_formacao_em_curso_pfa_adicionar'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/editar/', views_em_secform.em_secform_formacao_formacao_em_curso_editar, name='em_secform_formacao_formacao_em_curso_editar'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/formadores/', views_em_secform.em_secform_formacao_formacao_em_curso_formadores, name='em_secform_formacao_formacao_em_curso_formadores'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/formadores/<int:pkk>/editar/', views_em_secform.em_secform_formacao_formacao_em_curso_formadores_editar, name='em_secform_formacao_formacao_em_curso_formadores_editar'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/formadores/<int:pkk>/apagar/', views_em_secform.em_secform_formacao_formacao_em_curso_formadores_apagar, name='em_secform_formacao_formacao_em_curso_formadores_apagar'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/imprimir/', views_em_secform.em_secform_formacao_formacao_em_curso_imprimir, name='em_secform_formacao_formacao_em_curso_imprimir'),
    path('em/secform/formacao/formacao_em_curso/<int:pk>/apagar/', views_em_secform.em_secform_formacao_formacao_em_curso_apagar, name='em_secform_formacao_formacao_em_curso_apagar'),
    path('em/secform/formacao/formacao_em_curso/mapas_ci_1/lista/', views_em_secform.em_secform_formacao_formacao_em_curso_mapas_ci_1_lista, name='em_secform_formacao_formacao_em_curso_mapas_ci_1_lista'),
    path('em/secform/formacao/formacao_em_curso/mapas_ci_1/lista_global/', views_em_secform.em_secform_formacao_formacao_em_curso_mapas_ci_1_lista_global, name='em_secform_formacao_formacao_em_curso_mapas_ci_1_lista_global'),

    path('em/secform/formacao/formacao_em_curso/relatorios_finais/lista/', views_em_secform.em_secform_formacao_formacao_em_curso_relatorios_finais_lista, name='em_secform_formacao_formacao_em_curso_relatorios_finais_lista'),

    path('em/secform/formacao/estagios_inopinados/', views_em_secform.em_secform_formacao_estagios_e_inopinados, name='em_secform_formacao_estagios_e_inopinados'),

    path('em/secform/formacao/pfa/', views_em_secform.em_secform_formacao_pfa, name='em_secform_formacao_pfa'),
    path('em/secform/formacao/pfa/adicionar/', views_em_secform.em_secform_formacao_pfa_adicionar, name='em_secform_formacao_pfa_adicionar'),
    path('em/secform/formacao/pfa/<int:pk>/editar/', views_em_secform.em_secform_formacao_pfa_editar, name='em_secform_formacao_pfa_editar'),
    path('em/secform/formacao/pfa/<int:pk>/apagar/', views_em_secform.em_secform_formacao_pfa_apagar, name='em_secform_formacao_pfa_apagar'),
    path('em/secform/formacao/pfa/<int:pk>/cursos/', views_em_secform.em_secform_formacao_pfa_cursos, name='em_secform_formacao_pfa_cursos'),
    path('em/secform/formacao/pfa/<int:pk>/cursos/<int:pkk>/editar/', views_em_secform.em_secform_formacao_pfa_cursos_editar, name='em_secform_formacao_pfa_cursos_editar'),
    path('em/secform/formacao/pfa/<int:pk>/cursos/<int:pkk>/apagar/', views_em_secform.em_secform_formacao_pfa_cursos_apagar, name='em_secform_formacao_pfa_cursos_apagar'),
    path('em/secform/formacao/pfa/<int:pk>/imprimir/', views_em_secform.em_secform_formacao_pfa_imprimir, name='em_secform_formacao_pfa_imprimir'),

    path('em/secform/formandos/', views_em_secform.em_secform_formandos, name='em_secform_formandos'),
    path('em/secform/formandos/guias_marcha/', views_em_secform.em_secform_formandos_guias_marcha, name='em_secform_formandos_guias_marcha'),
    path('em/secform/formandos/lista_pessoas/', views_em_secform.em_secform_formandos_lista_pessoas, name='em_secform_formandos_lista_pessoas'),

    path('em/secform/formandos/lista_pessoas/adicionar/', views_em_secform.em_secform_formandos_lista_pessoas_adicionar, name='em_secform_formandos_lista_pessoas_adicionar'),
    path('em/secform/formandos/lista_pessoas/<int:pk>/dados_biograficos/geral/editar/', views_em_secform.em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar, name='em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar'),
    path('em/secform/formandos/lista_pessoas/<int:pk>/dados_biograficos/identificacao/editar/', views_em_secform.em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar, name='em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar'),
    path('em/secform/formandos/lista_pessoas/<int:pk>/dados_biograficos/colocacao/editar/', views_em_secform.em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar, name='em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar'),

    path('em/secform/formandos/relacao/', views_em_secform.em_secform_formandos_relacao, name='em_secform_formandos_relacao'),
    path('em/secform/formandos/pauta_classificacao_final/', views_em_secform.em_secform_formandos_pauta_classificacao_final, name='em_secform_formandos_pauta_classificacao_final'),
    path('em/secform/formandos/relacao/refeicoes/', views_em_secform.em_secform_formandos_relacao_refeicoes, name='em_secform_formandos_relacao_refeicoes'),
    path('em/secform/formandos/formando/<int:pk>/perfil/', views_em_secform.em_secform_formandos_formando_perfil, name='em_secform_formandos_formando_perfil'),
    path('em/secform/formandos/formando/<int:pk>/perfil/adicionar/', views_em_secform.em_secform_formandos_formando_perfil_adicionar, name='em_secform_formandos_formando_perfil_adicionar'),
    path('em/secform/formandos/formando/<int:pk>/perfil/<int:pkk>/editar/', views_em_secform.em_secform_formandos_formando_perfil_editar, name='em_secform_formandos_formando_perfil_editar'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/editar/', views_em_secform.em_secform_formandos_formando_perfil_formacao_editar, name='em_secform_formandos_formando_perfil_formacao_editar'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/apagar/', views_em_secform.em_secform_formandos_formando_perfil_formacao_apagar, name='em_secform_formandos_formando_perfil_formacao_apagar'),
    path('em/secform/formandos/formando/<int:pk>/requisicao/imprimir/', views_em_secform.em_secform_formandos_formando_requisicao, name='em_secform_formandos_formando_requisicao'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/imprimir/', views_em_secform.em_secform_formandos_formando_diploma_certificado, name='em_secform_formandos_formando_diploma_certificado'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/melhor_classificado_geral/imprimir/', views_em_secform.em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral, name='em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/melhor_classificado_ic/imprimir/', views_em_secform.em_secform_formandos_formando_diploma_certificado_melhor_classificado_complementar, name='em_secform_formandos_formando_diploma_certificado_melhor_classificado_complementar'),
    path('em/secform/formandos/formando/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/melhor_classificado_ib/imprimir/', views_em_secform.em_secform_formandos_formando_diploma_certificado_melhor_classificado_basica, name='em_secform_formandos_formando_diploma_certificado_melhor_classificado_basica'),

    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/perfil/adicionar/', views_em_secform.em_secform_formandos_formando_nao_vinculado_perfil_adicionar, name='em_secform_formandos_formando_nao_vinculado_perfil_adicionar'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/editar/', views_em_secform.em_secform_formandos_lista_pessoas_pessoas_nao_vinculadas_editar, name='em_secform_formandos_lista_pessoas_pessoas_nao_vinculadas_editar'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/perfil/', views_em_secform.em_secform_formandos_formando_nao_vinculado_perfil, name='em_secform_formandos_formando_nao_vinculado_perfil'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/perfil/<int:pkk>/editar/', views_em_secform.em_secform_formandos_formando_nao_vinculado_perfil_editar, name='em_secform_formandos_formando_nao_vinculado_perfil_editar'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/formacao/<int:pkk>/editar/', views_em_secform.em_secform_formandos_formando_nao_vinculado_perfil_formacao_editar, name='em_secform_formandos_formando_nao_vinculado_perfil_formacao_editar'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/formacao/<int:pkk>/apagar/', views_em_secform.em_secform_formandos_formando_nao_vinculado_perfil_formacao_apagar, name='em_secform_formandos_formando_nao_vinculado_perfil_formacao_apagar'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/requisicao/imprimir/', views_em_secform.em_secform_formandos_formando_nao_vinculado_requisicao, name='em_secform_formandos_formando_nao_vinculado_requisicao'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/imprimir/', views_em_secform.em_secform_formandos_formando_nao_vinculado_diploma_certificado, name='em_secform_formandos_formando_nao_vinculado_diploma_certificado'),
    path('em/secform/formandos/formando_nao_vinculado/<int:pk>/formacao/<int:pkk>/diploma_certificado/<int:pkkk>/melhor_classificado/imprimir/', views_em_secform.em_secform_formandos_formando_nao_vinculado_diploma_certificado_melhor_classificado, name='em_secform_formandos_formando_nao_vinculado_diploma_certificado_melhor_classificado'),

    path('em/secform/formandos/formacao/mapa_ci1/inicial/', views_em_secform.em_secform_formandos_formacao_mapa_ci1_inicial, name='em_secform_formandos_formacao_mapa_ci1_inicial'),
    path('em/secform/formandos/formacao/mapa_ci1/final/', views_em_secform.em_secform_formandos_formacao_mapa_ci1_final, name='em_secform_formandos_formacao_mapa_ci1_final'),
    path('em/secform/formandos/formacao/mapa_ci1/conjunto/', views_em_secform.em_secform_formandos_formacao_mapa_ci1_conjunto, name='em_secform_formandos_formacao_mapa_ci1_conjunto'),

    path('em/secform/formandos/formacao/comunicacao_servico/aproveitamento/', views_em_secform.em_secform_formandos_comunicacao_servico_aproveitamento, name='em_secform_formandos_comunicacao_servico_aproveitamento'),
    path('em/secform/formandos/formacao/comunicacao_servico/nota_classificativa/', views_em_secform.em_secform_formandos_comunicacao_servico_nota_classificativa, name='em_secform_formandos_comunicacao_servico_nota_classificativa'),
    path('em/secform/formandos/formacao/comunicacao_servico/tpo_cfs/', views_em_secform.em_secform_formandos_comunicacao_servico_tpo_cfs, name='em_secform_formandos_comunicacao_servico_tpo_cfs'),
    path('em/secform/formandos/formacao/comunicacao_servico/nota_classificativa/ib/', views_em_secform.em_secform_formandos_comunicacao_servico_nota_classificativa_ib, name='em_secform_formandos_comunicacao_servico_nota_classificativa_ib'),
    path('em/secform/formandos/formacao/comunicacao_servico/nota_classificativa/final/', views_em_secform.em_secform_formandos_comunicacao_servico_nota_classificativa_final, name='em_secform_formandos_comunicacao_servico_nota_classificativa_final'),

    path('em/secform/formadores/', views_em_secform.em_secform_formadores, name='em_secform_formadores'),

    path('em/secform/formadores/bolsa_formadores/', views_em_secform.em_secform_formadores_bolsa_formadores, name='em_secform_formadores_bolsa_formadores'),
    path('em/secform/formadores/bolsa_formadores/internos/adicionar/', views_em_secform.em_secform_formadores_bolsa_formadores_internos_adicionar, name='em_secform_formadores_bolsa_formadores_internos_adicionar'),
    path('em/secform/formadores/bolsa_formadores/internos/<int:pk>/editar/', views_em_secform.em_secform_formadores_bolsa_formadores_internos_editar, name='em_secform_formadores_bolsa_formadores_internos_editar'),
    path('em/secform/formadores/bolsa_formadores/internos/<int:pk>/apagar/', views_em_secform.em_secform_formadores_bolsa_formadores_internos_apagar, name='em_secform_formadores_bolsa_formadores_internos_apagar'),

    path('em/secform/formadores/bolsa_formadores/externos/adicionar/', views_em_secform.em_secform_formadores_bolsa_formadores_externos_adicionar, name='em_secform_formadores_bolsa_formadores_externos_adicionar'),
    path('em/secform/formadores/bolsa_formadores/externos/<int:pk>/editar/', views_em_secform.em_secform_formadores_bolsa_formadores_externos_editar, name='em_secform_formadores_bolsa_formadores_externos_editar'),
    path('em/secform/formadores/bolsa_formadores/externos/<int:pk>/apagar/', views_em_secform.em_secform_formadores_bolsa_formadores_externos_apagar, name='em_secform_formadores_bolsa_formadores_externos_apagar'),

    path('em/secform/formadores/gabinetes/', views_em_secform.em_secform_formadores_gabinetes, name='em_secform_formadores_gabinetes'),

    path('em/secform/formadores/certificacoes/', views_em_secform.em_secform_formadores_certificacoes, name='em_secform_formadores_certificacoes'),
    path('em/secform/formadores/<int:pk>/certificacoes/adicionar/', views_em_secform.em_secform_formadores_certificacoes_adicionar, name='em_secform_formadores_certificacoes_adicionar'),
    path('em/secform/formadores/<int:pk>/certificacoes/<int:pkk>/editar/', views_em_secform.em_secform_formadores_certificacoes_editar, name='em_secform_formadores_certificacoes_editar'),
    path('em/secform/formadores/<int:pk>/certificacoes/<int:pkk>/apagar/', views_em_secform.em_secform_formadores_certificacoes_apagar, name='em_secform_formadores_certificacoes_apagar'),

    path('em/secform/formadores/certificacoes/gestao/', views_em_secform.em_secform_gestao_certificacoes, name='em_secform_gestao_certificacoes'),
    path('em/secform/formadores/certificacoes/gestao/<int:pk>/editar/', views_em_secform.em_secform_gestao_certificacoes_editar, name='em_secform_gestao_certificacoes_editar'),



    path('em/secform/instalacoes/', views_em_secform.em_secform_instalacoes, name='em_secform_instalacoes'),

    path('em/secform/instalacoes/salas_aulas/', views_em_secform.em_secform_instalacoes_salas_aulas, name='em_secform_instalacoes_salas_aulas'),


    path('em/secform/formandos/ueo_origem/', views_em_secform.em_secform_ueo_origem, name='em_secform_ueo_origem'),
    path('em/secform/formandos/ueo_origem/<int:pk>/editar/', views_em_secform.em_secform_ueo_origem_editar, name='em_secform_ueo_origem_editar'),
    path('em/secform/formandos/ueo_origem/<int:pk>/apagar/', views_em_secform.em_secform_ueo_origem_apagar, name='em_secform_ueo_origem_apagar'),

    path('em/secform/formandos/entidades_assinam_certificados/editar/', views_em_secform.em_secform_entidade_assina_certificados_editar, name='em_secform_entidade_assina_certificados_editar'),


    path('em/secform/formandos/cartoes_acesso_parqueamento/', views_em_secform.em_secform_formandos_cartoes_acesso_parqueamento, name='em_secform_formandos_cartoes_acesso_parqueamento'),


    path('em/secform/ferias_escolares/', views_em_secform.em_secform_ferias_escolares, name='em_secform_ferias_escolares'),
    path('em/secform/ferias_escolares/<int:pk>/editar/', views_em_secform.em_secform_ferias_escolares_editar, name='em_secform_ferias_escolares_editar'),
    path('em/secform/ferias_escolares/<int:pk>/apagar/', views_em_secform.em_secform_ferias_escolares_apagar, name='em_secform_ferias_escolares_apagar'),

    path('em/secform/formacao/horas_de_formacao/', views_em_secform.em_secform_formacao_horas_de_formacao, name='em_secform_formacao_horas_de_formacao'),
    path('em/secform/formacao/horas_de_formacao/com_horas/', views_em_secform.em_secform_formacao_horas_de_formacao_formadores_com_horas, name='em_secform_formacao_horas_de_formacao_formadores_com_horas'),

    path('em/secform/formandos/formacao/relatorio_final/', views_em_secform.em_secform_formandos_formacao_relatorio_final, name='em_secform_formandos_formacao_relatorio_final'),

]
