#!/bin/bash

# Script para Iniciar Servidor Django em Desenvolvimento
# Usa arquivo .env.local para configurações locais

echo "🚀 INICIANDO SERVIDOR DJANGO - DESENVOLVIMENTO LOCAL"
echo "======================================================"

# Verificar se estamos no diretório correto
if [ ! -f "manage.py" ]; then
    echo "❌ ERRO: Execute este script no diretório raiz do projeto Django!"
    exit 1
fi

echo "✅ Diretório correto detectado"
echo ""

# Verificar se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "❌ ERRO: Ambiente virtual não encontrado!"
    echo "   Execute: python3 -m venv venv"
    echo "   Depois: pip install -r requirements.txt"
    exit 1
fi

echo "✅ Ambiente virtual encontrado"
echo ""

# Verificar se o arquivo .env.local existe
if [ ! -f ".env.local" ]; then
    echo "❌ ERRO: Arquivo .env.local não encontrado!"
    echo "   Este arquivo contém as configurações para desenvolvimento local"
    exit 1
fi

echo "✅ Arquivo .env.local encontrado"
echo ""

# Ativar ambiente virtual
echo "🔌 Ativando ambiente virtual..."
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo "❌ ERRO: Falha ao ativar ambiente virtual!"
    exit 1
fi

echo "✅ Ambiente virtual ativado"
echo ""

# Configurar variáveis de ambiente para usar .env.local
echo "🔧 Configurando variáveis de ambiente..."
export $(cat .env.local | grep -v '^#' | xargs)

echo "✅ Variáveis de ambiente configuradas"
echo ""

# Verificar se o Django está funcionando
echo "🔍 Verificando projeto Django..."
python manage.py check

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ PROBLEMA NO PROJETO DJANGO!"
    echo "================================="
    echo ""
    echo "🔍 POSSÍVEIS CAUSAS:"
    echo "   1. Configurações incorretas no .env.local"
    echo "   2. Dependências não instaladas"
    echo "   3. Problemas de banco de dados"
    echo ""
    echo "🔧 SOLUÇÕES:"
    echo "   1. Verifique o arquivo .env.local"
    echo "   2. Execute: pip install -r requirements.txt"
    echo "   3. Configure o SSH tunnel se necessário"
    echo ""
    exit 1
fi

echo "✅ Projeto Django verificado com sucesso!"
echo ""

# Verificar migrações
echo "🔄 Verificando migrações..."
python manage.py showmigrations --list | grep -q "\[ \]"

if [ $? -eq 0 ]; then
    echo "⚠️  Migrações pendentes detectadas!"
    echo "🔄 Executando migrações..."
    python manage.py migrate
    
    if [ $? -ne 0 ]; then
        echo "❌ ERRO: Falha ao executar migrações!"
        echo "   Isso pode ser normal se o banco não estiver acessível"
    else
        echo "✅ Migrações executadas com sucesso!"
    fi
else
    echo "✅ Todas as migrações já aplicadas"
fi

echo ""

# Iniciar servidor
echo "🌐 INICIANDO SERVIDOR DJANGO..."
echo "================================"
echo "📱 URL: http://localhost:8000"
echo "🔧 Admin: http://localhost:8000/admin"
echo "📖 Liturgia: http://localhost:8000/liturgia-diaria/"
echo "🏠 Home: http://localhost:8000/"
echo ""
echo "💡 DICAS:"
echo "   - Pressione Ctrl+C para parar o servidor"
echo "   - O servidor roda em modo de desenvolvimento"
echo "   - Todas as mudanças são aplicadas automaticamente"
echo ""
echo "🚀 SERVIDOR INICIANDO..."
echo "=========================="

python manage.py runserver 0.0.0.0:8000
