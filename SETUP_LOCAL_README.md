# 🚀 Setup Local - Projeto On Cristo

## 📋 Pré-requisitos

- **Sistema Operacional**: Linux (Ubuntu/Debian recomendado)
- **Python**: 3.10 ou superior
- **SSH Tunnel**: Banco de dados já conectado via SSH
- **Git**: Para clonar o projeto

## 🔧 Instalação de Dependências do Sistema

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-venv python3-pip git

# Verificar instalação
python3 --version
pip3 --version
```

## 🎯 Setup do Projeto

### 1. **Executar Script de Setup**
```bash
# Tornar executável (se necessário)
chmod +x setup_local.sh

# Executar setup
./setup_local.sh
```

**O que o script faz:**
- ✅ Cria ambiente virtual Python
- ✅ Instala todas as dependências do `requirements.txt`
- ✅ Verifica instalação das bibliotecas
- ✅ Cria arquivo `.env` para configurações locais
- ✅ Verifica configurações do Django

### 2. **Configurar Credenciais AWS S3 (Opcional)**
Se você usar funcionalidades de upload de arquivos:

```bash
# Editar arquivo .env
nano .env

# Configurar suas credenciais AWS
AWS_ACCESS_KEY_ID=sua_access_key_real
AWS_SECRET_ACCESS_KEY=sua_secret_key_real
```

## 🚀 Executar o Projeto

### **Opção 1: Script Automático (Recomendado)**
```bash
./run_local.sh
```

### **Opção 2: Comandos Manuais**
```bash
# 1. Ativar ambiente virtual
source venv/bin/activate

# 2. Verificar projeto
python manage.py check

# 3. Executar migrações (se necessário)
python manage.py migrate

# 4. Iniciar servidor
python manage.py runserver 0.0.0.0:8000
```

## 🌐 Acesso ao Projeto

- **URL Principal**: http://localhost:8000
- **Admin Django**: http://localhost:8000/admin
- **Liturgia Diária**: http://localhost:8000/liturgia-diaria/

## 🔍 Verificações Importantes

### **1. Banco de Dados**
- ✅ SSH tunnel ativo
- ✅ Django conectando via configurações em `igreja/settings.py`
- ✅ Não é necessário configurar banco local

### **2. Dependências Python**
- ✅ Django 5.0.2
- ✅ PyMySQL para conexão MySQL
- ✅ Boto3 para AWS S3
- ✅ QRCode para geração de PIX
- ✅ Pillow para processamento de imagens

### **3. Configurações Django**
- ✅ Arquivo `igreja/settings.py` configurado
- ✅ Banco de dados apontando para SSH tunnel
- ✅ AWS S3 configurado (se necessário)

## 🛠️ Comandos Úteis

```bash
# Ativar ambiente virtual
source venv/bin/activate

# Desativar ambiente virtual
deactivate

# Verificar status do Django
python manage.py check

# Ver migrações pendentes
python manage.py showmigrations

# Executar migrações
python manage.py migrate

# Criar superusuário
python manage.py createsuperuser

# Coletar arquivos estáticos
python manage.py collectstatic

# Shell Django
python manage.py shell
```

## 🚨 Solução de Problemas

### **Erro: "Python3 não encontrado"**
```bash
sudo apt install python3 python3-venv python3-pip
```

### **Erro: "pip3 não encontrado"**
```bash
sudo apt install python3-pip
```

### **Erro: "Ambiente virtual não pode ser criado"**
```bash
sudo apt install python3-venv
```

### **Erro: "Dependências não instaladas"**
```bash
# Verificar se requirements.txt existe
ls -la requirements.txt

# Reinstalar dependências
source venv/bin/activate
pip install -r requirements.txt
```

### **Erro: "Projeto Django com problemas"**
```bash
# Verificar configurações
python manage.py check --deploy

# Verificar arquivo de configurações
cat igreja/settings.py | grep -A 20 "DATABASES"
```

## 📁 Estrutura de Arquivos

```
projeto_on_cristo/
├── setup_local.sh          ← Script de setup (EXECUTAR PRIMEIRO)
├── run_local.sh            ← Script de execução (EXECUTAR DEPOIS)
├── requirements.txt        ← Dependências Python
├── manage.py              ← Script Django
├── igreja/                ← Configurações Django
├── paroquia/              ← App principal
├── templates/             ← Templates HTML
├── static/                ← Arquivos estáticos
└── .env                   ← Configurações locais (criado automaticamente)
```

## 🎉 Próximos Passos

1. ✅ **Setup completo**: `./setup_local.sh`
2. ✅ **Executar projeto**: `./run_local.sh`
3. ✅ **Acessar**: http://localhost:8000
4. ✅ **Testar funcionalidades**: Liturgia diária, admin, etc.

## 📞 Suporte

Se encontrar problemas:
1. Verifique se o SSH tunnel está ativo
2. Execute `python manage.py check` para diagnosticar
3. Verifique os logs de erro
4. Consulte este README para soluções comuns

---

**🎯 Projeto configurado e pronto para desenvolvimento local!**
