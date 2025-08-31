from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Diocese, Paroquia, Grupos, Funcao, Membro, Celebrante, Missa, CadPlano, CadItemPlano, FuncaoLiturgica, DoacaoDizimo, Dizimista, Evento, Aviso, Mural, MensagemWhatsApp, PedidoOracao, CustomUser
)

@admin.register(Diocese)
class DioceseAdmin(admin.ModelAdmin):
    list_display = ['nome_diocesse', 'cidade', 'uf', 'telefone', 'email', 'ativo']
    search_fields = ['nome_diocesse', 'cidade', 'email']
    list_filter = ['uf', 'ativo', 'data_criacao']
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome_diocesse', 'bispo', 'contato_diocesse')
        }),
        ('Endereço', {
            'fields': ('endereco', 'numero', 'complemento', 'cidade', 'uf', 'cep')
        }),
        ('Contato', {
            'fields': ('telefone', 'email')
        }),
        ('Foto', {
            'fields': ('foto_bispo',)
        }),
        ('Status', {
            'fields': ('ativo',)
        })
    )

@admin.register(Paroquia)
class ParoquiaAdmin(admin.ModelAdmin):
    list_display = ['nome_paroquia', 'diocese', 'paroco', 'telefone', 'pix_chave', 'data_cadastro']
    list_filter = ['diocese', 'pix_tipo', 'data_cadastro']
    search_fields = ['nome_paroquia', 'paroco', 'cidade', 'bairro', 'email', 'telefone', 'pix_chave', 'pix_beneficiario']
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome_paroquia', 'diocese', 'paroco', 'secretario')
        }),
        ('Endereço', {
            'fields': ('cep', 'endereco', 'cidade', 'uf', 'bairro')
        }),
        ('Contato', {
            'fields': ('telefone', 'email')
        }),
        ('Foto', {
            'fields': ('foto_paroco',)
        }),
        ('Dados Bancários', {
            'fields': ('cnpj', 'banco', 'agencia', 'conta')
        }),
        ('Dados PIX', {
            'fields': ('pix_chave', 'pix_tipo', 'pix_beneficiario', 'pix_cidade', 'pix_uf'),
            'description': 'Configure os dados PIX para receber doações'
        }),
        ('Status', {
            'fields': ('ativo',)
        })
    )

@admin.register(Grupos)
class GruposAdmin(admin.ModelAdmin):
    list_display = ['nome_grupo', 'get_eventos_display', 'ativo', 'data_cadastro']
    list_filter = ['ativo', 'data_cadastro']
    search_fields = ['nome_grupo']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    
    fieldsets = (
        ('Informações do Grupo', {
            'fields': ('nome_grupo',)
        }),
        ('Eventos do Grupo', {
            'fields': ('eventos_json',),
            'description': 'Lista de eventos/atividades do grupo em formato JSON'
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_grupos', 'desativar_grupos']
    
    def ativar_grupos(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} grupo(s) ativado(s) com sucesso.')
    ativar_grupos.short_description = "Ativar grupos selecionados"
    
    def desativar_grupos(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} grupo(s) desativado(s) com sucesso.')
    desativar_grupos.short_description = "Desativar grupos selecionados"

@admin.register(Funcao)
class FuncaoAdmin(admin.ModelAdmin):
    list_display = ['nome_funcao', 'grupo']
    list_filter = ['grupo']
    search_fields = ['nome_funcao', 'grupo__nome_grupo']
    
    fieldsets = (
        ('Informações da Função', {
            'fields': ('nome_funcao', 'grupo')
        }),
    )

@admin.register(Membro)
class MembroAdmin(admin.ModelAdmin):
    list_display = ['nome_completo', 'apelido', 'telefone', 'status', 'membro_ativo', 'grupo', 'data_cadastro']
    list_filter = ['status', 'membro_ativo', 'sexo', 'estado_civil', 'grupo', 'data_cadastro']
    search_fields = ['nome_completo', 'apelido', 'telefone', 'cidade', 'bairro', 'funcao_pretendida']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome_completo', 'apelido', 'telefone', 'data_nascimento', 'sexo', 'estado_civil')
        }),
        ('Endereço', {
            'fields': ('cep', 'endereco', 'numero', 'complemento', 'bairro', 'cidade', 'estado')
        }),
        ('Função e Status', {
            'fields': ('funcao_pretendida', 'status', 'membro_ativo')
        }),
        ('Grupo e Função', {
            'fields': ('grupo', 'funcao'),
            'description': 'Atribuir grupo e função específica ao membro'
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_membros', 'desativar_membros']
    
    def ativar_membros(self, request, queryset):
        updated = queryset.update(status='ATIVO', membro_ativo=True)
        self.message_user(request, f'{updated} membro(s) ativado(s) com sucesso.')
    ativar_membros.short_description = "Ativar membros selecionados"
    
    def desativar_membros(self, request, queryset):
        updated = queryset.update(status='INATIVO', membro_ativo=False)
        self.message_user(request, f'{updated} membro(s) desativado(s) com sucesso.')
    desativar_membros.short_description = "Desativar membros selecionados"

@admin.register(Celebrante)
class CelebranteAdmin(admin.ModelAdmin):
    list_display = ['nome_celebrante', 'ordenacao', 'ativo', 'data_cadastro']
    list_filter = ['ativo', 'data_cadastro']
    search_fields = ['nome_celebrante', 'ordenacao']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome_celebrante', 'ordenacao')
        }),
        ('Foto', {
            'fields': ('foto',)
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_celebrantes', 'desativar_celebrantes']
    
    def ativar_celebrantes(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} celebrante(s) ativado(s) com sucesso.')
    ativar_celebrantes.short_description = "Ativar celebrantes selecionados"
    
    def desativar_celebrantes(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} celebrante(s) desativado(s) com sucesso.')
    desativar_celebrantes.short_description = "Desativar celebrantes selecionados"

@admin.register(Missa)
class MissaAdmin(admin.ModelAdmin):
    list_display = ['data', 'horario', 'celebrante', 'ativo', 'data_cadastro']
    list_filter = ['ativo', 'data', 'horario', 'celebrante', 'data_cadastro']
    search_fields = ['descricao', 'celebrante__nome_celebrante']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data'
    
    fieldsets = (
        ('Informações da Missa', {
            'fields': ('data', 'horario', 'descricao', 'celebrante')
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_missas', 'desativar_missas']
    
    def ativar_missas(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} missa(s) ativada(s) com sucesso.')
    ativar_missas.short_description = "Ativar missas selecionadas"
    
    def desativar_missas(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} missa(s) desativada(s) com sucesso.')
    desativar_missas.short_description = "Desativar missas selecionadas"

# HorarioCelebracaoAdmin removido - funcionalidade substituída pelos horários fixos da paróquia



@admin.register(CadPlano)
class CadPlanoAdmin(admin.ModelAdmin):
    """Admin para CadPlano"""
    list_display = ['titulo_plano']
    search_fields = ['titulo_plano']
    ordering = ['titulo_plano']
    
    fieldsets = (
        ('Informações do Plano', {
            'fields': ('titulo_plano',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('caditemplano_set')

@admin.register(CadItemPlano)
class CadItemPlanoAdmin(admin.ModelAdmin):
    """Admin para CadItemPlano"""
    list_display = ['itemacao', 'plano', 'hora']
    list_filter = ['plano', 'hora']
    search_fields = ['itemacao', 'plano__titulo_plano']
    ordering = ['plano', 'hora', 'itemacao']
    
    fieldsets = (
        ('Informações do Item', {
            'fields': ('plano', 'itemacao', 'hora')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('plano')


@admin.register(FuncaoLiturgica)
class FuncaoLiturgicaAdmin(admin.ModelAdmin):
    """Admin para FuncaoLiturgica"""
    list_display = ['missa', 'funcao', 'membro', 'ordem']
    list_filter = ['funcao', 'missa__data']
    search_fields = ['funcao', 'membro__nome_completo']
    autocomplete_fields = ['membro']
    ordering = ['missa__data', 'missa__horario', 'ordem']
    
    fieldsets = (
        ('Informações da Função', {
            'fields': ('missa', 'funcao', 'membro', 'ordem')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('missa', 'membro')

@admin.register(Dizimista)
class DizimistaAdmin(admin.ModelAdmin):
    """Admin para Dizimista"""
    list_display = ['nome', 'telefone', 'email', 'status', 'data_cadastro']
    list_filter = ['status', 'sexo', 'cidade', 'estado', 'data_cadastro']
    search_fields = ['nome', 'telefone', 'email', 'cidade', 'bairro']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data_cadastro'
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'telefone', 'email', 'data_nascimento', 'sexo')
        }),
        ('Endereço', {
            'fields': ('cep', 'endereco', 'numero', 'bairro', 'cidade', 'estado')
        }),
        ('Foto', {
            'fields': ('foto',)
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_dizimistas', 'desativar_dizimistas']
    
    def ativar_dizimistas(self, request, queryset):
        updated = queryset.update(status=True)
        self.message_user(request, f'{updated} dizimista(s) ativado(s) com sucesso.')
    ativar_dizimistas.short_description = "Ativar dizimistas selecionados"
    
    def desativar_dizimistas(self, request, queryset):
        updated = queryset.update(status=False)
        self.message_user(request, f'{updated} dizimista(s) desativado(s) com sucesso.')
    desativar_dizimistas.short_description = "Desativar dizimistas selecionados"

@admin.register(DoacaoDizimo)
class DoacaoDizimoAdmin(admin.ModelAdmin):
    """Admin para DoacaoDizimo"""
    list_display = ['dizimista', 'tipo', 'valor', 'data_vencimento', 'status', 'data_recebimento', 'forma_pagamento']
    list_filter = ['tipo', 'status', 'forma_pagamento', 'data_vencimento', 'data_recebimento', 'data_cadastro']
    search_fields = ['dizimista__nome', 'dizimista__telefone', 'observacoes']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data_vencimento'
    autocomplete_fields = ['dizimista']
    
    fieldsets = (
        ('Dizimista', {
            'fields': ('dizimista',)
        }),
        ('Informações da Doação', {
            'fields': ('tipo', 'valor', 'data_vencimento')
        }),
        ('Recebimento', {
            'fields': ('status', 'data_recebimento', 'forma_pagamento'),
            'description': 'Preencha apenas se a doação foi recebida'
        }),
        ('Observações', {
            'fields': ('observacoes',)
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['marcar_como_recebido', 'marcar_como_pendente', 'marcar_como_atrasado']
    
    def marcar_como_recebido(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='RECEBIDO', data_recebimento=timezone.now().date())
        self.message_user(request, f'{updated} doação(ões) marcada(s) como recebida(s).')
    marcar_como_recebido.short_description = "Marcar como recebido"
    
    def marcar_como_pendente(self, request, queryset):
        updated = queryset.update(status='PENDENTE', data_recebimento=None, forma_pagamento=None)
        self.message_user(request, f'{updated} doação(ões) marcada(s) como pendente(s).')
    marcar_como_pendente.short_description = "Marcar como pendente"
    
    def marcar_como_atrasado(self, request, queryset):
        updated = queryset.update(status='ATRASADO')
        self.message_user(request, f'{updated} doação(ões) marcada(s) como atrasada(s).')
    marcar_como_atrasado.short_description = "Marcar como atrasado"


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    """Admin para Evento"""
    list_display = ['titulo', 'tipo', 'data_inicio', 'hora_inicio', 'local', 'publico', 'ativo']
    list_filter = ['tipo', 'publico', 'ativo', 'repetir', 'data_inicio', 'data_cadastro']
    search_fields = ['titulo', 'descricao', 'local', 'responsavel', 'celebrante__nome_celebrante']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data_inicio'
    autocomplete_fields = ['celebrante']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('titulo', 'descricao', 'tipo')
        }),
        ('Data e Horário', {
            'fields': ('data_inicio', 'hora_inicio', 'data_fim', 'hora_fim')
        }),
        ('Localização', {
            'fields': ('local', 'endereco')
        }),
        ('Organização', {
            'fields': ('responsavel', 'celebrante', 'plano_acao')
        }),
        ('Participantes', {
            'fields': ('participantes_esperados', 'participantes_confirmados')
        }),
        ('Recursos', {
            'fields': ('recursos_necessarios',)
        }),
        ('Configurações', {
            'fields': ('publico', 'ativo')
        }),
        ('Recorrência', {
            'fields': ('repetir', 'frequencia', 'fim_repeticao'),
            'description': 'Configure se o evento deve se repetir'
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_eventos', 'desativar_eventos', 'marcar_como_publico', 'marcar_como_privado']
    
    def ativar_eventos(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} evento(s) ativado(s) com sucesso.')
    ativar_eventos.short_description = "Ativar eventos selecionados"
    
    def desativar_eventos(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} evento(s) desativado(s) com sucesso.')
    desativar_eventos.short_description = "Desativar eventos selecionados"
    
    def marcar_como_publico(self, request, queryset):
        updated = queryset.update(publico=True)
        self.message_user(request, f'{updated} evento(s) marcado(s) como público(s).')
    marcar_como_publico.short_description = "Marcar como público"
    
    def marcar_como_privado(self, request, queryset):
        updated = queryset.update(publico=False)
        self.message_user(request, f'{updated} evento(s) marcado(s) como privado(s) com sucesso.')
    marcar_como_privado.short_description = "Marcar eventos como privados"

@admin.register(Aviso)
class AvisoAdmin(admin.ModelAdmin):
    """Admin para Aviso"""
    list_display = ['titulo_aviso', 'data_realizar', 'ativo', 'data_cadastro']
    list_filter = ['ativo', 'data_realizar', 'data_cadastro']
    search_fields = ['titulo_aviso', 'texto_aviso']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data_realizar'
    ordering = ['-data_realizar', '-data_cadastro']
    
    fieldsets = (
        ('Informações do Aviso', {
            'fields': ('titulo_aviso', 'texto_aviso')
        }),
        ('Data', {
            'fields': ('data_realizar',)
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_avisos', 'desativar_avisos']
    
    def ativar_avisos(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} aviso(s) ativado(s) com sucesso.')
    ativar_avisos.short_description = "Ativar avisos selecionados"
    
    def desativar_avisos(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} aviso(s) desativado(s) com sucesso.')
    desativar_avisos.short_description = "Desativar avisos selecionados"

@admin.register(Mural)
class MuralAdmin(admin.ModelAdmin):
    """Admin para Mural"""
    list_display = ['titulo_mural', 'data_mural', 'get_fotos_count', 'ativo', 'data_cadastro']
    list_filter = ['ativo', 'data_mural', 'data_cadastro']
    search_fields = ['titulo_mural', 'legenda1_mural', 'legenda2_mural', 'legenda3_mural', 'legenda4_mural', 'legenda5_mural']
    readonly_fields = ['data_cadastro', 'data_atualizacao']
    date_hierarchy = 'data_mural'
    ordering = ['-data_mural', '-data_cadastro']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('titulo_mural', 'data_mural')
        }),
        ('Fotos', {
            'fields': ('foto1_mural', 'foto2_mural', 'foto3_mural', 'foto4_mural', 'foto5_mural'),
            'description': 'Faça upload de até 5 fotos para o mural'
        }),
        ('Legendas', {
            'fields': ('legenda1_mural', 'legenda2_mural', 'legenda3_mural', 'legenda4_mural', 'legenda5_mural'),
            'description': 'Legendas correspondentes às fotos (opcional)'
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['ativar_murais', 'desativar_murais']
    
    def ativar_murais(self, request, queryset):
        updated = queryset.update(ativo=True)
        self.message_user(request, f'{updated} mural(is) ativado(s) com sucesso.')
    ativar_murais.short_description = "Ativar murais selecionados"
    
    def desativar_murais(self, request, queryset):
        updated = queryset.update(ativo=False)
        self.message_user(request, f'{updated} mural(is) desativado(s) com sucesso.')
    desativar_murais.short_description = "Desativar murais selecionados"

@admin.register(MensagemWhatsApp)
class MensagemWhatsAppAdmin(admin.ModelAdmin):
    """Admin para MensagemWhatsApp"""
    list_display = ['destinatario_tipo', 'tipo_midia', 'status', 'total_enviadas', 'sucessos', 'erros', 'data_envio']  # usuario comentado temporariamente
    list_filter = ['destinatario_tipo', 'tipo_midia', 'status', 'data_envio']
    search_fields = ['texto']  # usuario__username comentado temporariamente
    readonly_fields = ['data_envio', 'data_atualizacao']  # usuario comentado temporariamente
    date_hierarchy = 'data_envio'
    ordering = ['-data_envio']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('destinatario_tipo', 'tipo_midia', 'texto', 'link')
        }),
        ('Configurações de Envio', {
            'fields': ('total_enviadas', 'destinatarios')
        }),
        ('Controle de Envio', {
            'fields': ('status',)  # usuario comentado temporariamente
        }),
        ('Estatísticas', {
            'fields': ('sucessos', 'erros')
        }),
        ('Controle', {
            'fields': ('ativo', 'data_envio', 'data_atualizacao')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request)  # .select_related('usuario') comentado temporariamente

@admin.register(PedidoOracao)
class PedidoOracaoAdmin(admin.ModelAdmin):
    """Admin para PedidoOracao"""
    list_display = ['nome_solicitante', 'telefone_pedinte', 'tipo_oracao', 'status', 'data_pedido']  # usuario comentado temporariamente
    list_filter = ['status', 'tipo_oracao', 'data_pedido', 'ativo']
    search_fields = ['nome_solicitante', 'telefone_pedinte', 'tipo_oracao', 'descricao']  # usuario__username comentado temporariamente
    readonly_fields = ['data_pedido', 'data_cadastro', 'data_atualizacao']  # usuario comentado temporariamente
    date_hierarchy = 'data_pedido'
    ordering = ['-data_pedido', '-data_cadastro']
    
    fieldsets = (
        ('Informações do Solicitante', {
            'fields': ('nome_solicitante', 'telefone_pedinte')
        }),
        ('Detalhes do Pedido', {
            'fields': ('tipo_oracao', 'descricao', 'data_pedido')
        }),
        ('Status e Controle', {
            'fields': ('status', 'ativo')
        }),
        ('Controle', {
            'fields': ('data_cadastro', 'data_atualizacao')
        }),
        # ('Usuário', {  # Comentado temporariamente
        #     'fields': ('usuario',),
        # }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request)  # .select_related('usuario') comentado temporariamente

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin para o modelo de usuário personalizado"""
    model = CustomUser
    
    # Campos para listagem
    list_display = ['email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined']
    list_filter = ['is_staff', 'is_active', 'is_superuser', 'date_joined']
    search_fields = ['email', 'first_name', 'last_name']
    
    # Campos para criação/edição
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informações Pessoais', {'fields': ('first_name', 'last_name', 'telefone')}),
        ('Permissões', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Datas Importantes', {'fields': ('last_login', 'date_joined')}),
    )
    
    # Campos para criação
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )
    
    # Ordenação
    ordering = ['email']
