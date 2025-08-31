#!/usr/bin/env python3
"""
Script de correção rápida para o problema da view pedidos_oracao_list
Execute este script no terminal do PythonAnywhere
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'igreja.settings')
django.setup()

def fix_pedidos_oracao_list():
    print("🔧 CORREÇÃO DA VIEW PEDIDOS_ORACAO_LIST")
    print("=" * 50)
    
    # Caminho do arquivo views.py
    views_path = "paroquia/views.py"
    
    if not os.path.exists(views_path):
        print(f"❌ Arquivo não encontrado: {views_path}")
        return
    
    print(f"✅ Arquivo encontrado: {views_path}")
    
    # Ler o arquivo atual
    with open(views_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Verificar se já tem tratamento de erro
    if "try:" in content and "except Exception as e:" in content:
        print("✅ View já tem tratamento de erro")
        return
    
    print("🔧 Aplicando correção...")
    
    # Substituir a view com tratamento de erro
    old_view = '''@login_required
def pedidos_oracao_list(request):
    """Lista os pedidos de orações do usuário logado"""
    search_form = PedidoOracaoSearchForm(request.GET)
    pedidos = PedidoOracao.objects.filter(usuario=request.user, ativo=True)
    
    if search_form.is_valid():
        nome_solicitante = search_form.cleaned_data.get('nome_solicitante')
        tipo_oracao = search_form.cleaned_data.get('tipo_oracao')
        status = search_form.cleaned_data.get('status')
        data_inicio = search_form.cleaned_data.get('data_inicio')
        data_fim = search_form.cleaned_data.get('data_fim')
        
        if nome_solicitante:
            pedidos = pedidos.filter(nome_solicitante__icontains=nome_solicitante)
        if tipo_oracao:
            pedidos = pedidos.filter(tipo_oracao__icontains=tipo_oracao)
        if status:
            pedidos = pedidos.filter(status=status)
        if data_inicio:
            pedidos = pedidos.filter(data_pedido__gte=data_inicio)
        if data_fim:
            pedidos = pedidos.filter(data_pedido__lte=data_fim)
    
    # Ordenação
    pedidos = pedidos.order_by('-data_pedido', '-data_cadastro')
    
    # Paginação
    paginator = Paginator(pedidos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estatísticas
    total_pedidos = pedidos.count()
    pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
    pedidos_realizados = pedidos.filter(status='REALIZADO').count()
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_pedidos': total_pedidos,
        'pedidos_pendentes': pedidos_pendentes,
        'pedidos_realizados': pedidos_realizados,
    }
    
    return render(request, 'paroquia/pedidos_oracao_list.html', context)'''
    
    new_view = '''@login_required
def pedidos_oracao_list(request):
    """Lista os pedidos de orações do usuário logado"""
    try:
        search_form = PedidoOracaoSearchForm(request.GET)
        pedidos = PedidoOracao.objects.filter(usuario=request.user, ativo=True)
        
        if search_form.is_valid():
            nome_solicitante = search_form.cleaned_data.get('nome_solicitante')
            tipo_oracao = search_form.cleaned_data.get('tipo_oracao')
            status = search_form.cleaned_data.get('status')
            data_inicio = search_form.cleaned_data.get('data_inicio')
            data_fim = search_form.cleaned_data.get('data_fim')
            
            if nome_solicitante:
                pedidos = pedidos.filter(nome_solicitante__icontains=nome_solicitante)
            if tipo_oracao:
                pedidos = pedidos.filter(tipo_oracao__icontains=tipo_oracao)
            if status:
                pedidos = pedidos.filter(status=status)
            if data_inicio:
                pedidos = pedidos.filter(data_pedido__gte=data_inicio)
            if data_fim:
                pedidos = pedidos.filter(data_pedido__lte=data_fim)
        
        # Ordenação
        pedidos = pedidos.order_by('-data_pedido', '-data_cadastro')
        
        # Paginação
        paginator = Paginator(pedidos, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        # Estatísticas
        total_pedidos = pedidos.count()
        pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
        pedidos_realizados = pedidos.filter(status='REALIZADO').count()
        
        context = {
            'page_obj': page_obj,
            'search_form': search_form,
            'total_pedidos': total_pedidos,
            'pedidos_pendentes': pedidos_pendentes,
            'pedidos_realizados': pedidos_realizados,
        }
        
        return render(request, 'paroquia/pedidos_oracao_list.html', context)
    
    except Exception as e:
        # Log do erro para debug
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erro na view pedidos_oracao_list: {str(e)}")
        
        # Retornar uma página de erro amigável
        from django.contrib import messages
        messages.error(request, f'Erro ao carregar pedidos de oração: {str(e)}')
        return render(request, 'paroquia/error.html', {
            'error_message': 'Erro ao carregar pedidos de oração. Tente novamente.',
            'back_url': 'servicos'
        })'''
    
    # Fazer backup
    backup_path = f"{views_path}.backup"
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Backup criado: {backup_path}")
    
    # Aplicar correção
    if old_view in content:
        new_content = content.replace(old_view, new_view)
        with open(views_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("✅ Correção aplicada com sucesso!")
    else:
        print("⚠️ View não encontrada no formato esperado")
        print("Aplicando correção manual...")
        
        # Buscar a view e aplicar correção
        lines = content.split('\n')
        new_lines = []
        in_view = False
        view_start = -1
        
        for i, line in enumerate(lines):
            if '@login_required' in line and 'def pedidos_oracao_list' in line:
                in_view = True
                view_start = i
                new_lines.append(line)
                new_lines.append('    """Lista os pedidos de orações do usuário logado"""')
                new_lines.append('    try:')
                continue
            
            if in_view and line.strip() == 'return render(request, \'paroquia/pedidos_oracao_list.html\', context)':
                new_lines.append('        ' + line)
                new_lines.append('    ')
                new_lines.append('    except Exception as e:')
                new_lines.append('        # Log do erro para debug')
                new_lines.append('        import logging')
                new_lines.append('        logger = logging.getLogger(__name__)')
                new_lines.append('        logger.error(f"Erro na view pedidos_oracao_list: {str(e)}")')
                new_lines.append('        ')
                new_lines.append('        # Retornar uma página de erro amigável')
                new_lines.append('        from django.contrib import messages')
                new_lines.append('        messages.error(request, f\'Erro ao carregar pedidos de oração: {str(e)}\')')
                new_lines.append('        return render(request, \'paroquia/error.html\', {')
                new_lines.append('            \'error_message\': \'Erro ao carregar pedidos de oração. Tente novamente.\',')
                new_lines.append('            \'back_url\': \'servicos\'')
                new_lines.append('        })')
                in_view = False
                continue
            
            if in_view:
                if line.strip().startswith('@'):
                    in_view = False
                new_lines.append('        ' + line)
            else:
                new_lines.append(line)
        
        new_content = '\n'.join(new_lines)
        with open(views_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("✅ Correção manual aplicada!")

def create_error_template():
    print("\n🔧 CRIANDO TEMPLATE DE ERRO...")
    
    error_template = '''{% extends 'base.html' %}
{% load static %}

{% block title %}Erro - Projeto On Cristo{% endblock %}

{% block content %}
<div class="container mt-5">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card border-danger">
                <div class="card-header bg-danger text-white">
                    <h4 class="mb-0">
                        <i class="fas fa-exclamation-triangle me-2"></i>
                        Erro
                    </h4>
                </div>
                <div class="card-body text-center">
                    <i class="fas fa-times-circle text-danger" style="font-size: 4rem;"></i>
                    <h3 class="mt-3 text-danger">Ops! Algo deu errado</h3>
                    <p class="lead">{{ error_message|default:"Ocorreu um erro inesperado." }}</p>
                    
                    <div class="mt-4">
                        {% if back_url %}
                            <a href="{% url back_url %}" class="btn btn-primary me-2">
                                <i class="fas fa-arrow-left me-1"></i>
                                Voltar
                            </a>
                        {% endif %}
                        <a href="{% url 'home' %}" class="btn btn-secondary">
                            <i class="fas fa-home me-1"></i>
                            Página Inicial
                        </a>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}'''
    
    error_path = "templates/paroquia/error.html"
    os.makedirs(os.path.dirname(error_path), exist_ok=True)
    
    with open(error_path, 'w', encoding='utf-8') as f:
        f.write(error_template)
    
    print(f"✅ Template de erro criado: {error_path}")

if __name__ == "__main__":
    print("🚀 INICIANDO CORREÇÃO RÁPIDA")
    print("=" * 50)
    
    fix_pedidos_oracao_list()
    create_error_template()
    
    print("\n🎯 CORREÇÃO FINALIZADA!")
    print("Agora teste a página /pedidos-oracao/ novamente.")
