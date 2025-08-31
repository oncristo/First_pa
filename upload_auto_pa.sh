#!/bin/bash

echo "🚀 UPLOAD AUTOMÁTICO PARA PYTHONANYWHERE VIA SSH"
echo "================================================"

# Configurações
PA_USERNAME="gandolfovaldir"
PA_HOST="ssh.pythonanywhere.com"
PA_PATH="/home/gandolfovaldir/projeto_on_cristo"
LOCAL_PATH="/home/joaonote/projeto_on_cristo"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}📋 Verificando arquivos locais...${NC}"

# Verificar se os arquivos existem localmente
files=(
    "static/js/app.js"
    "static/js/app_pa.js"
    "static/js/sw.js"
    "templates/base.html"
)

for file in "${files[@]}"; do
    if [ -f "$LOCAL_PATH/$file" ]; then
        echo -e "${GREEN}✅ $file encontrado${NC}"
    else
        echo -e "${RED}❌ $file não encontrado${NC}"
        exit 1
    fi
done

echo ""
echo -e "${YELLOW}🔐 Conectando ao PythonAnywhere...${NC}"

# Criar script temporário para executar no PA
cat > temp_upload_script.sh << 'EOF'
#!/bin/bash

echo "🚀 INICIANDO UPLOAD NO PYTHONANYWHERE"
echo "====================================="

# Configurações
PA_PATH="/home/gandolfovaldir/projeto_on_cristo"
BACKUP_DIR="$PA_PATH/backup_$(date +%Y%m%d_%H%M%S)"

# Criar backup
echo "📦 Criando backup dos arquivos atuais..."
mkdir -p "$BACKUP_DIR"
cp -r "$PA_PATH/static/js/" "$BACKUP_DIR/" 2>/dev/null || true
cp -r "$PA_PATH/templates/" "$BACKUP_DIR/" 2>/dev/null || true

echo "✅ Backup criado em: $BACKUP_DIR"

# Função para receber arquivo via SSH
receive_file() {
    local file_path="$1"
    local dir=$(dirname "$file_path")
    
    # Criar diretório se não existir
    mkdir -p "$dir"
    
    # Receber arquivo via stdin
    cat > "$file_path"
    echo "✅ $file_path atualizado"
}

echo "📥 Recebendo arquivos..."

# Receber app.js
echo "Recebendo static/js/app.js..."
receive_file "$PA_PATH/static/js/app.js"

# Receber app_pa.js
echo "Recebendo static/js/app_pa.js..."
receive_file "$PA_PATH/static/js/app_pa.js"

# Receber sw.js
echo "Recebendo static/js/sw.js..."
receive_file "$PA_PATH/static/js/sw.js"

# Receber base.html
echo "Recebendo templates/base.html..."
receive_file "$PA_PATH/templates/base.html"

echo ""
echo "🔧 Executando collectstatic..."
cd "$PA_PATH"
source venv/bin/activate
python manage.py collectstatic --noinput

echo ""
echo "✅ UPLOAD CONCLUÍDO!"
echo "📁 Backup salvo em: $BACKUP_DIR"
echo "🔄 Recarregue a aplicação web no PythonAnywhere"
EOF

# Executar upload via SSH
echo -e "${BLUE}📤 Enviando arquivos...${NC}"

# Enviar script e arquivos via SSH
ssh "$PA_USERNAME@$PA_HOST" "bash -s" < temp_upload_script.sh < <(
    echo "=== APP.JS ==="
    cat "$LOCAL_PATH/static/js/app.js"
    echo "=== APP_PA.JS ==="
    cat "$LOCAL_PATH/static/js/app_pa.js"
    echo "=== SW.JS ==="
    cat "$LOCAL_PATH/static/js/sw.js"
    echo "=== BASE.HTML ==="
    cat "$LOCAL_PATH/templates/base.html"
)

# Limpar arquivo temporário
rm -f temp_upload_script.sh

echo ""
echo -e "${GREEN}🎉 UPLOAD AUTOMÁTICO CONCLUÍDO!${NC}"
echo ""
echo "📋 PRÓXIMOS PASSOS:"
echo "1. Acesse o painel do PythonAnywhere"
echo "2. Vá em 'Web' e clique em 'Reload'"
echo "3. Teste o sistema"
echo ""
echo "✅ Os warnings do sw.js devem ter desaparecido!"
