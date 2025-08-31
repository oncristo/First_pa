#!/usr/bin/env python3
"""
Script de diagnóstico para identificar problemas na view pedidos_oracao_list
Execute este script no terminal do PythonAnywhere
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'igreja.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from paroquia.views import pedidos_oracao_list
from paroquia.models import PedidoOracao, CustomUser

def diagnose_pedidos_oracao_list():
    print("🔍 DIAGNÓSTICO DA VIEW PEDIDOS_ORACAO_LIST")
    print("=" * 50)
    
    try:
        # 1. Verificar se o modelo PedidoOracao existe
        print("1. Verificando modelo PedidoOracao...")
        print(f"   - Modelo existe: {PedidoOracao is not None}")
        print(f"   - Campos: {[field.name for field in PedidoOracao._meta.fields]}")
        
        # 2. Verificar se há usuários
        print("\n2. Verificando usuários...")
        User = get_user_model()
        users = User.objects.all()
        print(f"   - Total de usuários: {users.count()}")
        if users.exists():
            test_user = users.first()
            print(f"   - Usuário de teste: {test_user.email}")
        else:
            print("   - Nenhum usuário encontrado!")
            return
        
        # 3. Verificar se há pedidos de oração
        print("\n3. Verificando pedidos de oração...")
        pedidos = PedidoOracao.objects.all()
        print(f"   - Total de pedidos: {pedidos.count()}")
        
        # 4. Verificar pedidos do usuário de teste
        print("\n4. Verificando pedidos do usuário de teste...")
        user_pedidos = PedidoOracao.objects.filter(usuario=test_user, ativo=True)
        print(f"   - Pedidos do usuário: {user_pedidos.count()}")
        
        # 5. Testar a view
        print("\n5. Testando a view...")
        factory = RequestFactory()
        request = factory.get('/pedidos-oracao/')
        request.user = test_user
        
        # Simular autenticação
        from django.contrib.auth.middleware import AuthenticationMiddleware
        from django.contrib.sessions.middleware import SessionMiddleware
        
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()
        
        auth_middleware = AuthenticationMiddleware(lambda x: None)
        auth_middleware.process_request(request)
        
        # Chamar a view
        response = pedidos_oracao_list(request)
        print(f"   - Status da resposta: {response.status_code}")
        print(f"   - Tipo da resposta: {type(response)}")
        
        if hasattr(response, 'content'):
            print(f"   - Tamanho do conteúdo: {len(response.content)} bytes")
        
        print("\n✅ DIAGNÓSTICO CONCLUÍDO COM SUCESSO!")
        
    except Exception as e:
        print(f"\n❌ ERRO NO DIAGNÓSTICO: {str(e)}")
        import traceback
        print("\nTraceback completo:")
        traceback.print_exc()

def check_template():
    print("\n🔍 VERIFICANDO TEMPLATE...")
    print("=" * 30)
    
    template_path = "templates/paroquia/pedidos_oracao_list.html"
    if os.path.exists(template_path):
        print(f"✅ Template encontrado: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"   - Tamanho: {len(content)} caracteres")
            print(f"   - Primeiras 100 chars: {content[:100]}...")
    else:
        print(f"❌ Template não encontrado: {template_path}")

def check_base_template():
    print("\n🔍 VERIFICANDO TEMPLATE BASE...")
    print("=" * 30)
    
    template_path = "templates/base.html"
    if os.path.exists(template_path):
        print(f"✅ Template base encontrado: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"   - Tamanho: {len(content)} caracteres")
            
            # Verificar se há problemas de sintaxe
            if '{% if request.get_host ==' in content:
                print("   - ✅ Condicionais de host encontradas")
            else:
                print("   - ⚠️ Condicionais de host não encontradas")
    else:
        print(f"❌ Template base não encontrado: {template_path}")

if __name__ == "__main__":
    print("🚀 INICIANDO DIAGNÓSTICO COMPLETO")
    print("=" * 50)
    
    diagnose_pedidos_oracao_list()
    check_template()
    check_base_template()
    
    print("\n🎯 DIAGNÓSTICO FINALIZADO!")
    print("Verifique os resultados acima para identificar o problema.")
