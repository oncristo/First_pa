from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import views  # Adicione esta linha
from paroquia import views as paroquia_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),    
    path('', views.home, name='home'),  # Nova URL para a página inicial
    path('test-popup/', views.test_popup, name='test_popup'),  # URL para testar popup
    path('register/', views.register, name='register'),  # URL para registro
    path('admin-area/', paroquia_views.admin_area, name='admin_area'),  # Área administrativa
    path('diocese/', paroquia_views.diocese_detail, name='diocese_detail'),  # Dados da Diocese
    path('paroquia/', paroquia_views.paroquia_detail_view, name='paroquia_detail_view'),  # Dados da Paróquia
    
    # URLs para Paróquias
    path('paroquias/', paroquia_views.paroquia_list, name='paroquia_list'),
    path('paroquias/nova/', paroquia_views.paroquia_create, name='paroquia_create'),
    path('paroquias/<int:pk>/', paroquia_views.paroquia_detail, name='paroquia_detail'),
    path('paroquias/<int:pk>/editar/', paroquia_views.paroquia_update, name='paroquia_update'),
    path('paroquias/<int:pk>/excluir/', paroquia_views.paroquia_delete, name='paroquia_delete'),
    path('paroquias/dashboard/', paroquia_views.paroquia_dashboard, name='paroquia_dashboard'),
    path('pix/', paroquia_views.gerar_qr_code_pix, name='pix_qrcode'),
    path('doacoes/', paroquia_views.doacoes_view, name='doacoes'),
    
    # URLs para Grupos Litúrgicos
    path('grupos/', paroquia_views.grupos_list, name='grupos_list'),
    path('grupos/novo/', paroquia_views.grupos_create, name='grupos_create'),
    path('grupos/<int:pk>/', paroquia_views.grupos_detail, name='grupos_detail'),
    path('grupos/<int:pk>/editar/', paroquia_views.grupos_update, name='grupos_update'),
    path('grupos/<int:pk>/excluir/', paroquia_views.grupos_delete, name='grupos_delete'),
    
    # URLs para Funções
    path('funcoes/', paroquia_views.funcoes_list, name='funcoes_list'),
    path('funcoes/novo/', paroquia_views.funcoes_create, name='funcoes_create'),
    path('funcoes/<int:pk>/', paroquia_views.funcoes_detail, name='funcoes_detail'),
    path('funcoes/<int:pk>/editar/', paroquia_views.funcoes_update, name='funcoes_update'),
    path('funcoes/<int:pk>/excluir/', paroquia_views.funcoes_delete, name='funcoes_delete'),
    
    # URLs para Membros
    path('membros/', paroquia_views.membros_list, name='membros_list'),
    path('membros/<int:pk>/', paroquia_views.membros_detail, name='membros_detail'),
    path('membros/<int:pk>/editar/', paroquia_views.membros_update, name='membros_update'),
    path('membros/<int:pk>/ativar/', paroquia_views.membros_ativar, name='membros_ativar'),
    path('membros/<int:pk>/desativar/', paroquia_views.membros_desativar, name='membros_desativar'),
    path('membros/dashboard/', paroquia_views.membros_dashboard, name='membros_dashboard'),
    path('api/carregar-funcoes/', paroquia_views.carregar_funcoes, name='carregar_funcoes'),
    
    # URLs para Celebrantes
    path('celebrantes/', paroquia_views.celebrantes_list, name='celebrantes_list'),
    path('celebrantes/novo/', paroquia_views.celebrantes_create, name='celebrantes_create'),
    path('celebrantes/<int:pk>/', paroquia_views.celebrantes_detail, name='celebrantes_detail'),
    path('celebrantes/<int:pk>/editar/', paroquia_views.celebrantes_update, name='celebrantes_update'),
    path('celebrantes/<int:pk>/excluir/', paroquia_views.celebrantes_delete, name='celebrantes_delete'),
    
    # URLs para Missas (removidas - funcionalidade substituída pela Agenda Mensal)
    
    # URLs para Horários de Celebração (removidas - funcionalidade substituída pelos horários fixos da paróquia)
    
    # URL para editar horários fixos da paróquia
    path('paroquia/editar-horarios/', paroquia_views.paroquia_editar_horarios, name='paroquia_editar_horarios'),
    
    # URL pública para horários de missas
    path('horarios-missas/', paroquia_views.horarios_missas_publico, name='horarios_missas_publico'),
    
    # URL pública para informações da paróquia
    path('paroquia-info/', paroquia_views.paroquia_info_publico, name='paroquia_info_publico'),
    
    # URL pública para liturgia diária
    path('liturgia-diaria/', paroquia_views.liturgia_diaria, name='liturgia_diaria'),

# URL pública para aniversariantes do mês
path('aniversariantes/', paroquia_views.aniversariantes_mes_publico, name='aniversariantes_mes_publico'),

# PWA - Página offline
path('offline.html', views.offline_view, name='offline'),

# URLs públicas para celebrações (apenas usuários logados)
path('celebracao-publico/', paroquia_views.celebracao_publico_list, name='celebracao_publico_list'),
path('celebracao-publico/nova/', paroquia_views.celebracao_publico_create, name='celebracao_publico_create'),
path('celebracao-publico/<str:telefone>/', paroquia_views.celebracao_publico_detail, name='celebracao_publico_detail'),
path('celebracao-publico/<str:telefone>/editar/', paroquia_views.celebracao_publico_update, name='celebracao_publico_update'),
path('celebracao-publico/<str:telefone>/excluir/', paroquia_views.celebracao_publico_delete, name='celebracao_publico_delete'),

# URLs públicas para dizimistas (apenas usuários logados)
path('dizimista-publico/', paroquia_views.dizimista_publico_list, name='dizimista_publico_list'),
path('dizimista-publico/novo/', paroquia_views.dizimista_publico_create, name='dizimista_publico_create'),
path('dizimista-publico/<str:telefone>/', paroquia_views.dizimista_publico_detail, name='dizimista_publico_detail'),

# URLs para Agenda Mensal de Missas
    path('agenda-mensal/', paroquia_views.agenda_mensal_missas, name='agenda_mensal_missas'),
    path('agenda-mensal/<int:mes>/<int:ano>/', paroquia_views.agenda_mensal_visualizar, name='agenda_mensal_visualizar'),
    path('agenda-mensal/editar/<int:missa_id>/', paroquia_views.agenda_mensal_editar_descricao, name='agenda_mensal_editar_descricao'),
    
    # URLs para Eventos do Calendário
    path('eventos/', paroquia_views.eventos_list, name='eventos_list'),
    path('eventos/novo/', paroquia_views.eventos_create, name='eventos_create'),
    path('eventos/<int:pk>/', paroquia_views.eventos_detail, name='eventos_detail'),
    path('eventos/<int:pk>/editar/', paroquia_views.eventos_update, name='eventos_update'),
    path('eventos/<int:pk>/excluir/', paroquia_views.eventos_delete, name='eventos_delete'),
    path('eventos/dashboard/', paroquia_views.eventos_dashboard, name='eventos_dashboard'),
    
    # URLs para WhatsApp
    path('whatsapp/', paroquia_views.whatsapp_list, name='whatsapp_list'),
    path('whatsapp/enviar/', paroquia_views.whatsapp_enviar_mensagem, name='whatsapp_enviar_mensagem'),
    path('whatsapp/<int:pk>/', paroquia_views.whatsapp_detail, name='whatsapp_detail'),
    path('whatsapp/testar-conexao/', paroquia_views.whatsapp_testar_conexao, name='whatsapp_testar_conexao'),
    path('whatsapp/debug/', paroquia_views.whatsapp_debug, name='whatsapp_debug'),
    path('whatsapp/teste-form/', paroquia_views.whatsapp_test_form, name='whatsapp_test_form'),
    
    # URLs para Relatórios
    path('relatorios/aniversariantes/', paroquia_views.relatorio_aniversariantes, name='relatorio_aniversariantes'),
    path('relatorios/dizimos/', paroquia_views.relatorio_dizimos, name='relatorio_dizimos'),
    path('relatorios/escala-mensal/', paroquia_views.relatorio_escala_mensal, name='relatorio_escala_mensal'),
    path('relatorios/escala-missas/', paroquia_views.relatorio_escala_missas, name='relatorio_escala_missas'),
    path('relatorios/pedidos-oracao/', paroquia_views.relatorio_pedidos_oracao, name='relatorio_pedidos_oracao'),
    
    # URLs públicas para eventos
    path('eventos-publico/', paroquia_views.eventos_publico, name='eventos_publico'),
    path('eventos-calendario/', paroquia_views.eventos_calendario_publico, name='eventos_calendario_publico'),
 
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('password_reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', views.CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', views.CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
    path('teste-icones/', views.teste_icones, name='teste_icones'),
    
    # URLs para Dizimistas
    path('dizimistas/', paroquia_views.dizimistas_list, name='dizimistas_list'),
    path('dizimistas/novo/', paroquia_views.dizimistas_create, name='dizimistas_create'),
    path('dizimistas/<int:pk>/', paroquia_views.dizimistas_detail, name='dizimistas_detail'),
    path('dizimistas/<int:pk>/editar/', paroquia_views.dizimistas_update, name='dizimistas_update'),
    path('dizimistas/<int:pk>/excluir/', paroquia_views.dizimistas_delete, name='dizimistas_delete'),
    path('dizimistas/dashboard/', paroquia_views.dizimistas_dashboard, name='dizimistas_dashboard'),
    path('api/cep/<str:cep>/', paroquia_views.api_cep, name='api_cep'),
    path('api/carregar-acoes-plano/', paroquia_views.carregar_acoes_plano, name='carregar_acoes_plano'),
    
    # URLs para Celebrações Agendadas via WhatsApp
    path('celebracao/', paroquia_views.celebracao_list, name='celebracao_list'),
    path('celebracao/novo/', paroquia_views.celebracao_create, name='celebracao_create'),
    path('celebracao/<int:pk>/', paroquia_views.celebracao_detail, name='celebracao_detail'),
    path('celebracao/<int:pk>/editar/', paroquia_views.celebracao_update, name='celebracao_update'),
    path('celebracao/<int:pk>/excluir/', paroquia_views.celebracao_delete, name='celebracao_delete'),
    path('celebracao/dashboard/', paroquia_views.celebracao_dashboard, name='celebracao_dashboard'),
    
    # URLs para CadPlano e CadItemPlano
    path('cad-plano/', paroquia_views.cad_plano_list, name='cad_plano_list'),
    path('cad-plano/novo/', paroquia_views.cad_plano_create, name='cad_plano_create'),
    path('cad-plano/<int:pk>/', paroquia_views.cad_plano_detail, name='cad_plano_detail'),
    path('cad-plano/<int:pk>/editar/', paroquia_views.cad_plano_update, name='cad_plano_update'),
    path('cad-plano/<int:pk>/excluir/', paroquia_views.cad_plano_delete, name='cad_plano_delete'),
    path('cad-plano/<int:plano_pk>/adicionar-item/', paroquia_views.cad_item_plano_add, name='cad_item_plano_add'),
    path('cad-item-plano/<int:pk>/editar/', paroquia_views.cad_item_plano_update, name='cad_item_plano_update'),
    path('cad-item-plano/<int:pk>/excluir/', paroquia_views.cad_item_plano_delete, name='cad_item_plano_delete'),
    
    # URLs para Funções Litúrgicas
    path('funcao-liturgica/<int:missa_id>/adicionar/', paroquia_views.funcao_liturgica_adicionar, name='funcao_liturgica_adicionar'),
    path('funcao-liturgica/<int:pk>/editar/', paroquia_views.funcao_liturgica_editar, name='funcao_liturgica_editar'),
    path('funcao-liturgica/<int:pk>/excluir/', paroquia_views.funcao_liturgica_excluir, name='funcao_liturgica_excluir'),
    
    # URLs para Escala Mensal de Celebrações
    path('escala-mensal/', paroquia_views.escala_mensal_celebracao, name='escala_mensal_celebracao'),
    path('escala-mensal/editar-funcao/<int:funcao_id>/', paroquia_views.escala_mensal_editar_funcao, name='escala_mensal_editar_funcao'),
    path('escala-mensal/atribuir-membro/<int:funcao_id>/', paroquia_views.escala_mensal_atribuir_membro, name='escala_mensal_atribuir_membro'),
    path('escala-mensal/remover-membro/<int:funcao_id>/', paroquia_views.escala_mensal_remover_membro, name='escala_mensal_remover_membro'),
    path('escala-mensal/confirmar-funcao/<int:funcao_id>/', paroquia_views.escala_mensal_confirmar_funcao, name='escala_mensal_confirmar_funcao'),
    path('escala-mensal/negar-funcao/<int:funcao_id>/', paroquia_views.escala_mensal_negar_funcao, name='escala_mensal_negar_funcao'),
    path('escala-mensal/editar-horario/<int:missa_id>/', paroquia_views.escala_mensal_editar_horario, name='escala_mensal_editar_horario'),
    
    # Gestão de Doações/Dízimos
    path('gestao-doacoes/dashboard/', paroquia_views.gestao_doacoes_dashboard, name='gestao_doacoes_dashboard'),
    path('gestao-doacoes/', paroquia_views.gestao_doacoes_list, name='gestao_doacoes_list'),
    path('gestao-doacoes/nova/', paroquia_views.gestao_doacoes_create, name='gestao_doacoes_create'),
    path('gestao-doacoes/<int:pk>/editar/', paroquia_views.gestao_doacoes_update, name='gestao_doacoes_update'),
    path('gestao-doacoes/<int:pk>/excluir/', paroquia_views.gestao_doacoes_delete, name='gestao_doacoes_delete'),
    path('gestao-doacoes/<int:pk>/receber/', paroquia_views.gestao_doacoes_receber, name='gestao_doacoes_receber'),
    path('gestao-doacoes/gerar-pendencias/', paroquia_views.gerar_pendencias_mensais, name='gerar_pendencias_mensais'),
    
    # Configuração Visual
    path('configuracao-visual/', paroquia_views.configuracao_visual, name='configuracao_visual'),
    
    # CRUD de Avisos
    path('avisos/', paroquia_views.aviso_list, name='aviso_list'),
    path('avisos/novo/', paroquia_views.aviso_create, name='aviso_create'),
    path('avisos/<int:pk>/editar/', paroquia_views.aviso_update, name='aviso_update'),
    path('avisos/<int:pk>/excluir/', paroquia_views.aviso_delete, name='aviso_delete'),
    
    # URL pública para avisos
    path('avisos-publico/', paroquia_views.avisos_publico, name='avisos_publico'),
    
    # URLs para Mural
    path('mural/', paroquia_views.mural_list, name='mural_list'),
    path('mural/novo/', paroquia_views.mural_create, name='mural_create'),
    path('mural/<int:pk>/editar/', paroquia_views.mural_update, name='mural_update'),
    path('mural/<int:pk>/excluir/', paroquia_views.mural_delete, name='mural_delete'),
    path('mural/<int:pk>/detalhes/', paroquia_views.mural_detail, name='mural_detail'),
    
    # URL pública para Mural
    path('mural-publico/', paroquia_views.mural_publico, name='mural_publico'),
    
    # URLs para Pedidos de Orações (usuários logados)
    path('pedidos-oracao/', paroquia_views.pedidos_oracao_list, name='pedidos_oracao_list'),
    path('pedidos-oracao/novo/', paroquia_views.pedidos_oracao_create, name='pedidos_oracao_create'),
    path('pedidos-oracao/<int:pk>/', paroquia_views.pedidos_oracao_detail, name='pedidos_oracao_detail'),
    path('pedidos-oracao/<int:pk>/editar/', paroquia_views.pedidos_oracao_update, name='pedidos_oracao_update'),
    path('pedidos-oracao/<int:pk>/excluir/', paroquia_views.pedidos_oracao_delete, name='pedidos_oracao_delete'),
    path('pedidos-oracao/dashboard/', paroquia_views.pedidos_oracao_dashboard, name='pedidos_oracao_dashboard'),
    
    # URLs públicas para Pedidos de Orações (área pública)
    path('publico/pedidos-oracao/', paroquia_views.pedidos_oracao_publico_list, name='pedidos_oracao_publico_list'),
    path('publico/pedidos-oracao/novo/', paroquia_views.pedidos_oracao_publico_create, name='pedidos_oracao_publico_create'),
    path('publico/pedidos-oracao/<int:pk>/', paroquia_views.pedidos_oracao_publico_detail, name='pedidos_oracao_publico_detail'),
    path('publico/pedidos-oracao/<int:pk>/editar/', paroquia_views.pedidos_oracao_publico_update, name='pedidos_oracao_publico_update'),
    path('publico/pedidos-oracao/<int:pk>/excluir/', paroquia_views.pedidos_oracao_publico_delete, name='pedidos_oracao_publico_delete'),
    
    # URLs administrativas para Pedidos de Orações (superusuários)
    path('administracao/pedidos-oracao/', paroquia_views.admin_pedidos_oracao_list, name='admin_pedidos_oracao_list'),
    path('administracao/pedidos-oracao/<int:pk>/', paroquia_views.admin_pedidos_oracao_detail, name='admin_pedidos_oracao_detail'),
    path('administracao/pedidos-oracao/<int:pk>/editar/', paroquia_views.admin_pedidos_oracao_update, name='admin_pedidos_oracao_update'),
    path('administracao/pedidos-oracao/<int:pk>/excluir/', paroquia_views.admin_pedidos_oracao_delete, name='admin_pedidos_oracao_delete'),
    path('administracao/pedidos-oracao/dashboard/', paroquia_views.admin_pedidos_oracao_dashboard, name='admin_pedidos_oracao_dashboard'),
    
    # Incluir URLs da paróquia com namespace
    path('', include('paroquia.urls')),
]

# Configuração para servir arquivos de mídia em desenvolvimento
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

