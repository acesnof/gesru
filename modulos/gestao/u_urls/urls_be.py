from modulos.gestao.v_views import views_be
from django.urls import path

urlpatterns = [

    # Início
    path('be/', views_be.be, name='be'),

    # Secretaria
    path('be/secretaria/', views_be.be_secretaria, name='be_secretaria'),

    # Secretaria - Pessoas Vinculadas - Lista
    path('be/secretaria/pessoas_vinculadas/lista/', views_be.be_pessoas_vinculadas_ativas,
         name='be_pessoas_vinculadas_ativas'),

    # Secretaria - Pessoas Vinculadas - Adidos - Lista
    path('be/secretaria/pessoas_vinculadas/adidos/lista/', views_be.be_pessoas_vinculadas_adidos,
         name='be_pessoas_vinculadas_adidos'),

    # Secretaria - Pessoas Vinculadas - Alterar Password
    path('be/secretaria/pessoas_vinculadas/<int:pk>/alterar_password/',
         views_be.be_pessoas_vinculadas_alterar_password,
         name='be_pessoas_vinculadas_alterar_password'),

    # DADOS INDIVIDUAIS DAS PESSOAS DA SUBUNIDADE

    # Secretaria - Pessoas Vinculadas - Detalhe
    path('be/secretaria/pessoas_vinculadas/<int:pk>/detalhe/', views_be.be_pessoas_vinculadas_detalhe,
         name='be_pessoas_vinculadas_detalhe'),

    # Pessoas Vinculadas - Dados Biográficos - Geral
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/',
         views_be.be_dados_biograficos_geral, name='be_dados_biograficos_geral'),
    # Pessoas Vinculadas - Dados Biográficos - Geral - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/',
         views_be.be_dados_biograficos_geral_editar, name='be_dados_biograficos_geral_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Identificação
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/',
         views_be.be_dados_biograficos_identificacao, name='be_dados_biograficos_identificacao'),
    # Pessoas Vinculadas - Dados Biográficos - Identificação - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/',
         views_be.be_dados_biograficos_identificacao_editar, name='be_dados_biograficos_identificacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Foto
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/',
         views_be.be_dados_biograficos_foto, name='be_dados_biograficos_foto'),
    # Pessoas Vinculadas - Dados Biográficos - Foto - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/editar/',
         views_be.be_dados_biograficos_foto_editar, name='be_dados_biograficos_foto_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Filiação
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/',
         views_be.be_dados_biograficos_filiacao, name='be_dados_biograficos_filiacao'),
    # Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/editar/',
         views_be.be_dados_biograficos_filiacao_editar, name='be_dados_biograficos_filiacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Naturalidade
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/',
         views_be.be_dados_biograficos_naturalidade, name='be_dados_biograficos_naturalidade'),
    # Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/editar/',
         views_be.be_dados_biograficos_naturalidade_editar, name='be_dados_biograficos_naturalidade_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Estado Civil
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/',
         views_be.be_dados_biograficos_estado_civil, name='be_dados_biograficos_estado_civil'),
    # Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/editar/',
         views_be.be_dados_biograficos_estado_civil_editar, name='be_dados_biograficos_estado_civil_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Descendentes
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/',
         views_be.be_dados_biograficos_descendentes, name='be_dados_biograficos_descendentes'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/adicionar/',
         views_be.be_dados_biograficos_descendentes_adicionar, name='be_dados_biograficos_descendentes_adicionar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
    path(
        'be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/editar/',
        views_be.be_dados_biograficos_descendentes_editar, name='be_dados_biograficos_descendentes_editar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
    path(
        'be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/apagar/',
        views_be.be_dados_biograficos_descendentes_apagar, name='be_dados_biograficos_descendentes_apagar'),

    # Pessoas Vinculadas - Dados Biográficos - Residência
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/',
         views_be.be_dados_biograficos_residencia, name='be_dados_biograficos_residencia'),
    # Pessoas Vinculadas - Dados Biográficos - Residência - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/editar/',
         views_be.be_dados_biograficos_residencia_editar, name='be_dados_biograficos_residencia_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Contactos
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/',
         views_be.be_dados_biograficos_contactos, name='be_dados_biograficos_contactos'),
    # Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/editar/',
         views_be.be_dados_biograficos_contactos_editar, name='be_dados_biograficos_contactos_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Outros Dados
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/',
         views_be.be_dados_biograficos_outros_dados, name='be_dados_biograficos_outros_dados'),
    # Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/editar/',
         views_be.be_dados_biograficos_outros_dados_editar, name='be_dados_biograficos_outros_dados_editar'),

    # Pessoas Vinculadas - Colocacao - Geral
    path('be/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/',
         views_be.be_colocacao_geral, name='be_colocacao_geral'),
    # Pessoas Vinculadas - Colocacao - Geral - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/editar/',
         views_be.be_colocacao_geral_editar, name='be_colocacao_geral_editar'),

    # Pessoas Vinculadas - Colocacao - Funções
    path('be/secretaria/pessoas_vinculadas/<int:pk>/colocacao/funcoes/',
         views_be.be_colocacao_funcoes, name='be_colocacao_funcoes'),
    # Pessoas Vinculadas - Colocacao - Funções - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/colocacao/funcoes/editar/',
         views_be.be_colocacao_funcoes_editar, name='be_colocacao_funcoes_editar'),

    # Pessoas Vinculadas - Carreira - Geral
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/',
         views_be.be_carreira_geral, name='be_carreira_geral'),
    # Pessoas Vinculadas - Carreira - Geral - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/editar/',
         views_be.be_carreira_geral_editar, name='be_carreira_geral_editar'),

    # Pessoas Vinculadas - Carreira - Qualificação
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/',
         views_be.be_carreira_qualificacao, name='be_carreira_qualificacao'),
    # Pessoas Vinculadas - Carreira - Qualificação - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/editar/',
         views_be.be_carreira_qualificacao_editar, name='be_carreira_qualificacao_editar'),

    # Pessoas Vinculadas - Carreira - Cursos
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/',
         views_be.be_carreira_cursos, name='be_carreira_cursos'),
    # Pessoas Vinculadas - Carreira - Cursos - Adicionar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/adicionar/',
         views_be.be_carreira_cursos_adicionar, name='be_carreira_cursos_adicionar'),
    # Pessoas Vinculadas - Carreira - Cursos - Editar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/editar/',
         views_be.be_carreira_cursos_editar, name='be_carreira_cursos_editar'),
    # Pessoas Vinculadas - Carreira - Cursos - Apagar
    path('be/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/apagar/',
         views_be.be_carreira_cursos_apagar, name='be_carreira_cursos_apagar'),

    # ALIMENTAÇÃO  DA SUBUNIDADE

    # Alimentação
    path('be/secretaria/alimentacao/',
         views_be.be_secretaria_alimentacao,
         name='be_secretaria_alimentacao'),

    # Alimentação - Controlo de Marcações - Semanas - Lista
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas,
         name='be_secretaria_controlo_marcacoes_semanas'),

    # Alimentação - Controlo de Marcações - Semanas - Lista Global
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/lista/global/',
         views_be.be_secretaria_controlo_marcacoes_semanas_global,
         name='be_secretaria_controlo_marcacoes_semanas_global'),

    # Alimentação - Marcações Semanais - Dia 1
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_um,
         name='be_secretaria_controlo_marcacoes_semanas_dia_um'),

    # Alimentação - Marcações Semanais - Dia 2
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_dois,
         name='be_secretaria_controlo_marcacoes_semanas_dia_dois'),

    # Alimentação - Marcações Semanais - Dia 3
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_tres,
         name='be_secretaria_controlo_marcacoes_semanas_dia_tres'),

    # Alimentação - Marcações Semanais - Dia 4
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_quatro,
         name='be_secretaria_controlo_marcacoes_semanas_dia_quatro'),

    # Alimentação - Marcações Semanais - Dia 2
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_cinco,
         name='be_secretaria_controlo_marcacoes_semanas_dia_cinco'),

    # Alimentação - Marcações Semanais - Dia 2
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_seis,
         name='be_secretaria_controlo_marcacoes_semanas_dia_seis'),

    # Alimentação - Marcações Semanais - Dia 2
    path('be/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/',
         views_be.be_secretaria_controlo_marcacoes_semanas_dia_sete,
         name='be_secretaria_controlo_marcacoes_semanas_dia_sete'),

    # ALIMENTAÇÃO INDIVIDUAL - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/', views_be.be_alimentacao_controlo_semanal,
         name='be_alimentacao_controlo_semanal'),

    # Alimentação - Controlo Semanal - Global
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/global/',
         views_be.be_alimentacao_controlo_semanal_global,
         name='be_alimentacao_controlo_semanal_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/',
         views_be.be_alimentacao_controlo_semanal_marcacao,
         name='be_alimentacao_controlo_semanal_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/<int:pkk>/editar/',
         views_be.be_alimentacao_controlo_semanal_marcacao_editar,
         name='be_alimentacao_controlo_semanal_marcacao_editar'),

    # ALIMENTAÇÃO COLETIVO - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/',
         views_be.be_alimentacao_controlo_semanal_coletivo,
         name='be_alimentacao_controlo_semanal_coletivo'),

    # Alimentação - Controlo Semanal - Global
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/global/',
         views_be.be_alimentacao_controlo_semanal_coletivo_global,
         name='be_alimentacao_controlo_semanal_coletivo_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/',
         views_be.be_alimentacao_controlo_semanal_coletivo_marcacao,
         name='be_alimentacao_controlo_semanal_coletivo_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('be/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/<int:pkk>/editar/',
         views_be.be_alimentacao_controlo_semanal_coletivo_marcacao_editar,
         name='be_alimentacao_controlo_semanal_coletivo_marcacao_editar'),

]
