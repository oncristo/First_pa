from django.urls import path
from . import views

app_name = 'paroquia'

urlpatterns = [
    # URLs principais
    path('admin-area/', views.admin_area, name='admin_area'),
    path('diocese/', views.diocese_detail, name='diocese_detail'),
    path('paroquia/', views.paroquia_detail_view, name='paroquia_detail_view'),
    
    # URLs para WhatsApp
    path('whatsapp/', views.whatsapp_list, name='whatsapp_list'),
    path('whatsapp/enviar/', views.whatsapp_enviar_mensagem, name='whatsapp_enviar_mensagem'),
    path('whatsapp/<int:pk>/', views.whatsapp_detail, name='whatsapp_detail'),
    path('whatsapp/testar-conexao/', views.whatsapp_testar_conexao, name='whatsapp_testar_conexao'),
    path('whatsapp/debug/', views.whatsapp_debug, name='whatsapp_debug'),
    path('whatsapp/teste-form/', views.whatsapp_test_form, name='whatsapp_test_form'),
    
    # URLs para Paróquias
    path('paroquias/', views.paroquia_list, name='paroquia_list'),
    path('paroquias/nova/', views.paroquia_create, name='paroquia_create'),
    path('paroquias/<int:pk>/', views.paroquia_detail, name='paroquia_detail'),
    path('paroquias/<int:pk>/editar/', views.paroquia_update, name='paroquia_update'),
    path('paroquias/<int:pk>/excluir/', views.paroquia_delete, name='paroquia_delete'),
    path('paroquias/dashboard/', views.paroquia_dashboard, name='paroquia_dashboard'),
    
    # URLs para Grupos
    path('grupos/', views.grupos_list, name='grupos_list'),
    path('grupos/novo/', views.grupos_create, name='grupos_create'),
    path('grupos/<int:pk>/', views.grupos_detail, name='grupos_detail'),
    path('grupos/<int:pk>/editar/', views.grupos_update, name='grupos_update'),
    path('grupos/<int:pk>/excluir/', views.grupos_delete, name='grupos_delete'),
    
    # URLs para Funções
    path('funcoes/', views.funcoes_list, name='funcoes_list'),
    path('funcoes/novo/', views.funcoes_create, name='funcoes_create'),
    path('funcoes/<int:pk>/', views.funcoes_detail, name='funcoes_detail'),
    path('funcoes/<int:pk>/editar/', views.funcoes_update, name='funcoes_update'),
    path('funcoes/<int:pk>/excluir/', views.funcoes_delete, name='funcoes_delete'),
    
    # URLs para Membros
    path('membros/', views.membros_list, name='membros_list'),
    path('membros/<int:pk>/', views.membros_detail, name='membros_detail'),
    path('membros/<int:pk>/editar/', views.membros_update, name='membros_update'),
    path('membros/<int:pk>/ativar/', views.membros_ativar, name='membros_ativar'),
    path('membros/<int:pk>/desativar/', views.membros_desativar, name='membros_desativar'),
    path('membros/dashboard/', views.membros_dashboard, name='membros_dashboard'),
    
    # URLs para Celebrantes
    path('celebrantes/', views.celebrantes_list, name='celebrantes_list'),
    path('celebrantes/novo/', views.celebrantes_create, name='celebrantes_create'),
    path('celebrantes/<int:pk>/', views.celebrantes_detail, name='celebrantes_detail'),
    path('celebrantes/<int:pk>/editar/', views.celebrantes_update, name='celebrantes_update'),
    path('celebrantes/<int:pk>/excluir/', views.celebrantes_delete, name='celebrantes_delete'),
    
    # URLs para Dizimistas
    path('dizimistas/', views.dizimistas_list, name='dizimistas_list'),
    path('dizimistas/novo/', views.dizimistas_create, name='dizimistas_create'),
    path('dizimistas/<int:pk>/', views.dizimistas_detail, name='dizimistas_detail'),
    path('dizimistas/<int:pk>/editar/', views.dizimistas_update, name='dizimistas_update'),
    path('dizimistas/<int:pk>/excluir/', views.dizimistas_delete, name='dizimistas_delete'),
    path('dizimistas/dashboard/', views.dizimistas_dashboard, name='dizimistas_dashboard'),
    
    # URLs para Eventos
    path('eventos/', views.eventos_list, name='eventos_list'),
    path('eventos/novo/', views.eventos_create, name='eventos_create'),
    path('eventos/<int:pk>/', views.eventos_detail, name='eventos_detail'),
    path('eventos/<int:pk>/editar/', views.eventos_update, name='eventos_update'),
    path('eventos/<int:pk>/excluir/', views.eventos_delete, name='eventos_delete'),
    path('eventos/dashboard/', views.eventos_dashboard, name='eventos_dashboard'),
    
    # URLs para Avisos
    path('avisos/', views.aviso_list, name='aviso_list'),
    path('avisos/novo/', views.aviso_create, name='aviso_create'),
    path('avisos/<int:pk>/editar/', views.aviso_update, name='aviso_update'),
    path('avisos/<int:pk>/excluir/', views.aviso_delete, name='aviso_delete'),
    
    # URLs para Mural
    path('mural/', views.mural_list, name='mural_list'),
    path('mural/novo/', views.mural_create, name='mural_create'),
    path('mural/<int:pk>/editar/', views.mural_update, name='mural_update'),
    path('mural/<int:pk>/excluir/', views.mural_delete, name='mural_delete'),
    path('mural/<int:pk>/detalhes/', views.mural_detail, name='mural_detail'),
    
    # URLs para Celebrações
    path('celebracao/', views.celebracao_list, name='celebracao_list'),
    path('celebracao/novo/', views.celebracao_create, name='celebracao_create'),
    path('celebracao/<int:pk>/', views.celebracao_detail, name='celebracao_detail'),
    path('celebracao/<int:pk>/editar/', views.celebracao_update, name='celebracao_update'),
    path('celebracao/<int:pk>/excluir/', views.celebracao_delete, name='celebracao_delete'),
    path('celebracao/dashboard/', views.celebracao_dashboard, name='celebracao_dashboard'),
    
    # URLs para Planos de Ação
    path('cad-plano/', views.cad_plano_list, name='cad_plano_list'),
    path('cad-plano/novo/', views.cad_plano_create, name='cad_plano_create'),
    path('cad-plano/<int:pk>/', views.cad_plano_detail, name='cad_plano_detail'),
    path('cad-plano/<int:pk>/editar/', views.cad_plano_update, name='cad_plano_update'),
    path('cad-plano/<int:pk>/excluir/', views.cad_plano_delete, name='cad_plano_delete'),
    path('cad-plano/<int:plano_pk>/adicionar-item/', views.cad_item_plano_add, name='cad_item_plano_add'),
    path('cad-item-plano/<int:pk>/editar/', views.cad_item_plano_update, name='cad_item_plano_update'),
    path('cad-item-plano/<int:pk>/excluir/', views.cad_item_plano_delete, name='cad_item_plano_delete'),
    
    # URLs para Gestão de Doações
    path('gestao-doacoes/dashboard/', views.gestao_doacoes_dashboard, name='gestao_doacoes_dashboard'),
    path('gestao-doacoes/', views.gestao_doacoes_list, name='gestao_doacoes_list'),
    path('gestao-doacoes/nova/', views.gestao_doacoes_create, name='gestao_doacoes_create'),
    path('gestao-doacoes/<int:pk>/editar/', views.gestao_doacoes_update, name='gestao_doacoes_update'),
    path('gestao-doacoes/<int:pk>/excluir/', views.gestao_doacoes_delete, name='gestao_doacoes_delete'),
    path('gestao-doacoes/<int:pk>/receber/', views.gestao_doacoes_receber, name='gestao_doacoes_receber'),
    path('gestao-doacoes/gerar-pendencias/', views.gerar_pendencias_mensais, name='gerar_pendencias_mensais'),
    
    # URLs para Configurações
    path('configuracao-visual/', views.configuracao_visual, name='configuracao_visual'),
    path('paroquia/editar-horarios/', views.paroquia_editar_horarios, name='paroquia_editar_horarios'),
    
    # URLs para Agenda e Escalas
    path('agenda-mensal/', views.agenda_mensal_missas, name='agenda_mensal_missas'),
    path('agenda-mensal/<int:mes>/<int:ano>/', views.agenda_mensal_visualizar, name='agenda_mensal_visualizar'),
    path('agenda-mensal/editar/<int:missa_id>/', views.agenda_mensal_editar_descricao, name='agenda_mensal_editar_descricao'),
    
    path('escala-mensal/', views.escala_mensal_celebracao, name='escala_mensal_celebracao'),
    path('escala-mensal/editar-funcao/<int:funcao_id>/', views.escala_mensal_editar_funcao, name='escala_mensal_editar_funcao'),
    path('escala-mensal/atribuir-membro/<int:funcao_id>/', views.escala_mensal_atribuir_membro, name='escala_mensal_atribuir_membro'),
    path('escala-mensal/remover-membro/<int:funcao_id>/', views.escala_mensal_remover_membro, name='escala_mensal_remover_membro'),
    path('escala-mensal/confirmar-funcao/<int:funcao_id>/', views.escala_mensal_confirmar_funcao, name='escala_mensal_confirmar_funcao'),
    path('escala-mensal/negar-funcao/<int:funcao_id>/', views.escala_mensal_negar_funcao, name='escala_mensal_negar_funcao'),
    path('escala-mensal/editar-horario/<int:missa_id>/', views.escala_mensal_editar_horario, name='escala_mensal_editar_horario'),
    
    # URLs para Funções Litúrgicas
    path('funcao-liturgica/<int:missa_id>/adicionar/', views.funcao_liturgica_adicionar, name='funcao_liturgica_adicionar'),
    path('funcao-liturgica/<int:pk>/editar/', views.funcao_liturgica_editar, name='funcao_liturgica_editar'),
    path('funcao-liturgica/<int:pk>/excluir/', views.funcao_liturgica_excluir, name='funcao_liturgica_excluir'),
    
    # APIs
    path('api/carregar-funcoes/', views.carregar_funcoes, name='carregar_funcoes'),
    path('api/cep/<str:cep>/', views.api_cep, name='api_cep'),
    path('api/carregar-acoes-plano/', views.carregar_acoes_plano, name='carregar_acoes_plano'),
    
    # URLs públicas
    path('horarios-missas/', views.horarios_missas_publico, name='horarios_missas_publico'),
    path('paroquia-info/', views.paroquia_info_publico, name='paroquia_info_publico'),
    path('teste-cep/', views.teste_cep_lookup, name='teste_cep_lookup'),
    path('liturgia-diaria/', views.liturgia_diaria, name='liturgia_diaria'),
    path('aniversariantes/', views.aniversariantes_mes_publico, name='aniversariantes_mes_publico'),
    path('eventos-publico/', views.eventos_publico, name='eventos_publico'),
    path('eventos-calendario/', views.eventos_calendario_publico, name='eventos_calendario_publico'),
    path('avisos-publico/', views.avisos_publico, name='avisos_publico'),
    path('mural-publico/', views.mural_publico, name='mural_publico'),
    
    # URLs públicas para celebrações
    path('celebracao-publico/', views.celebracao_publico_list, name='celebracao_publico_list'),
    path('celebracao-publico/nova/', views.celebracao_publico_create, name='celebracao_publico_create'),
    path('celebracao-publico/<str:telefone>/', views.celebracao_publico_detail, name='celebracao_publico_detail'),
    path('celebracao-publico/<str:telefone>/editar/', views.celebracao_publico_update, name='celebracao_publico_update'),
    path('celebracao-publico/<str:telefone>/excluir/', views.celebracao_publico_delete, name='celebracao_publico_delete'),
    
    # URLs públicas para dizimistas
    path('dizimista-publico/', views.dizimista_publico_list, name='dizimista_publico_list'),
    path('dizimista-publico/novo/', views.dizimista_publico_create, name='dizimista_publico_create'),
    path('dizimista-publico/<str:telefone>/', views.dizimista_publico_detail, name='dizimista_publico_detail'),
    
    # Outros
    path('pix/', views.gerar_qr_code_pix, name='pix_qrcode'),
    path('doacoes/', views.doacoes_view, name='doacoes'),

    # Banners de Patrocinadores
    path('banners/', views.banners_list, name='banners_list'),
    path('banners/criar/', views.banners_create, name='banners_create'),
    path('banners/<int:pk>/editar/', views.banners_update, name='banners_update'),
    path('banners/<int:pk>/excluir/', views.banners_delete, name='banners_delete'),
    path('banners/<int:pk>/ativar/', views.banners_ativar, name='banners_ativar'),
    path('banners/<int:pk>/desativar/', views.banners_desativar, name='banners_desativar'),
] 