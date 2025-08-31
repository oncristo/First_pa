import os
import requests
import logging
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import uuid
from datetime import datetime, timedelta

def setup_upload_logger():
    """Configura o logger específico para Upload Service"""
    logger = logging.getLogger('upload_service')
    logger.setLevel(logging.DEBUG)
    
    if not logger.handlers:
        file_handler = logging.FileHandler('logs/upload_service.log', encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

class UploadService:
    def __init__(self):
        self.logger = setup_upload_logger()
        self.upload_dir = getattr(settings, 'WHATSAPP_UPLOAD_DIR', 'whatsapp_uploads')
        
        # Criar diretório de upload se não existir
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)
            self.logger.info(f"📁 Diretório de upload criado: {self.upload_dir}")
    
    def upload_arquivo_local(self, arquivo, tipo_midia):
        """
        Faz upload do arquivo para o AWS S3 e retorna a URL pública
        """
        try:
            self.logger.info(f"📤 Iniciando upload de arquivo: {arquivo.name}")
            
            # Gerar nome único para o arquivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_id = str(uuid.uuid4())[:8]
            extensao = os.path.splitext(arquivo.name)[1]
            nome_arquivo = f"{tipo_midia}_{timestamp}_{unique_id}{extensao}"
            
            # Verificar se AWS S3 está configurado
            from django.conf import settings
            use_s3 = getattr(settings, 'USE_S3', False)
            
            if use_s3:
                # Upload direto para AWS S3
                self.logger.info("☁️ Fazendo upload para AWS S3...")
                
                # Usar o storage padrão do Django (S3)
                from django.core.files.storage import default_storage
                from django.core.files.base import ContentFile
                
                # Caminho no S3
                s3_path = f"{getattr(settings, 'MEDIA_LOCATION', 'media')}/{getattr(settings, 'WHATSAPP_UPLOAD_DIR', 'whatsapp_uploads')}/{nome_arquivo}"
                
                # Fazer upload
                file_content = ContentFile(arquivo.read())
                arquivo.seek(0)  # Reset file pointer
                
                # Salvar no S3
                saved_path = default_storage.save(s3_path, file_content)
                
                # Gerar URL pública
                url_publica = default_storage.url(saved_path)
                
                self.logger.info(f"✅ Arquivo enviado para S3: {saved_path}")
                self.logger.info(f"🔗 URL pública: {url_publica}")
                
                return {
                    'success': True,
                    'url': url_publica,
                    'arquivo_local': saved_path,
                    'nome_arquivo': nome_arquivo
                }
            else:
                # Fallback para armazenamento local
                self.logger.info("📁 Usando armazenamento local...")
                
                # Caminho completo do arquivo local
                caminho_arquivo = os.path.join(self.upload_dir, nome_arquivo)
                
                # Salvar arquivo localmente
                with open(caminho_arquivo, 'wb+') as destination:
                    for chunk in arquivo.chunks():
                        destination.write(chunk)
                
                self.logger.info(f"✅ Arquivo salvo localmente: {caminho_arquivo}")
                
                # URL local (pode não funcionar com WhatsApp)
                url_local = f"http://localhost:8000/media/{self.upload_dir}/{nome_arquivo}"
                self.logger.warning(f"⚠️ Usando URL local (pode não funcionar): {url_local}")
                
                return {
                    'success': True,
                    'url': url_local,
                    'arquivo_local': caminho_arquivo,
                    'nome_arquivo': nome_arquivo,
                    'warning': 'URL local pode não ser acessível pela API do WhatsApp'
                }
            
        except Exception as e:
            error_msg = f"Erro ao fazer upload: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
    
    def upload_para_servico_publico(self, caminho_arquivo, nome_arquivo):
        """
        Faz upload para um serviço público temporário
        """
        try:
            self.logger.info(f"📤 Tentando upload para serviço público: {nome_arquivo}")
            
            # Verificar se é uma imagem para usar ImgBB
            extensao = os.path.splitext(nome_arquivo)[1].lower()
            if extensao in ['.jpg', '.jpeg', '.png', '.gif']:
                # Tentar ImgBB primeiro
                url_imgbb = self.upload_para_imgbb(caminho_arquivo)
                if url_imgbb:
                    return url_imgbb
                
                # Se ImgBB falhar, tentar upload direto para um serviço alternativo
                return self.upload_para_servico_alternativo(caminho_arquivo, nome_arquivo)
            
            # Para outros tipos de arquivo, usar fallback local
            self.logger.info("⚠️ Tipo de arquivo não suportado para upload público, usando fallback local")
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Erro no upload público: {str(e)}")
            return None
    
    def upload_para_servico_alternativo(self, caminho_arquivo, nome_arquivo):
        """
        Upload para serviço alternativo (sem API key)
        """
        try:
            self.logger.info(f"📤 Tentando upload alternativo: {nome_arquivo}")
            
            # Por enquanto, retornar None para usar fallback
            # Em produção, implementar upload para:
            # - Imgur (sem API key, via web scraping)
            # - Cloudinary (com API key gratuita)
            # - AWS S3 (com configuração)
            
            self.logger.info("⚠️ Serviço alternativo não implementado")
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Erro no upload alternativo: {str(e)}")
            return None
    
    def upload_para_imgbb(self, caminho_arquivo):
        """
        Faz upload para ImgBB (gratuito para imagens)
        """
        try:
            self.logger.info(f"📤 Fazendo upload para ImgBB: {caminho_arquivo}")
            
            # API Key do ImgBB (gratuita, limite de 100 uploads por dia)
            # Você pode obter uma em: https://api.imgbb.com/
            # Por enquanto, vamos usar uma chave de teste
            imgbb_api_key = "2c0d3c0d3c0d3c0d3c0d3c0d3c0d3c0d"  # Exemplo
            
            # Verificar se o arquivo existe
            if not os.path.exists(caminho_arquivo):
                self.logger.error(f"❌ Arquivo não encontrado: {caminho_arquivo}")
                return None
            
            with open(caminho_arquivo, 'rb') as arquivo:
                files = {'image': arquivo}
                data = {'key': imgbb_api_key}
                
                self.logger.info("📤 Enviando para ImgBB...")
                response = requests.post('https://api.imgbb.com/1/upload', files=files, data=data, timeout=30)
                
                self.logger.info(f"📡 Status ImgBB: {response.status_code}")
                
                if response.status_code == 200:
                    resultado = response.json()
                    self.logger.info(f"📦 Resposta ImgBB: {resultado}")
                    
                    if resultado.get('success'):
                        url_publica = resultado['data']['url']
                        self.logger.info(f"✅ Upload para ImgBB bem-sucedido: {url_publica}")
                        return url_publica
                    else:
                        error_msg = resultado.get('error', {}).get('message', 'Erro desconhecido')
                        self.logger.error(f"❌ Erro no ImgBB: {error_msg}")
                        return None
                else:
                    self.logger.error(f"❌ Erro HTTP {response.status_code} no ImgBB: {response.text}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"❌ Erro no upload para ImgBB: {str(e)}")
            return None
    
    def upload_para_servico_externo(self, arquivo, tipo_midia):
        """
        Faz upload para um serviço externo (exemplo: ImgBB, Cloudinary, etc.)
        """
        try:
            self.logger.info(f"📤 Iniciando upload externo: {arquivo.name}")
            
            # Aqui você pode implementar upload para serviços como:
            # - ImgBB (gratuito para imagens)
            # - Cloudinary (gratuito com limite)
            # - AWS S3
            # - Google Cloud Storage
            
            # Por enquanto, vamos usar o upload local
            return self.upload_arquivo_local(arquivo, tipo_midia)
            
        except Exception as e:
            error_msg = f"Erro no upload externo: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
    
    def limpar_arquivos_antigos(self, dias=7):
        """
        Remove arquivos antigos do diretório de upload
        """
        try:
            self.logger.info(f"🧹 Iniciando limpeza de arquivos antigos (mais de {dias} dias)")
            
            data_limite = datetime.now() - timedelta(days=dias)
            arquivos_removidos = 0
            
            for arquivo in os.listdir(self.upload_dir):
                caminho_arquivo = os.path.join(self.upload_dir, arquivo)
                
                if os.path.isfile(caminho_arquivo):
                    data_modificacao = datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))
                    
                    if data_modificacao < data_limite:
                        os.remove(caminho_arquivo)
                        arquivos_removidos += 1
                        self.logger.info(f"🗑️ Arquivo removido: {arquivo}")
            
            self.logger.info(f"✅ Limpeza concluída: {arquivos_removidos} arquivos removidos")
            
        except Exception as e:
            self.logger.error(f"❌ Erro na limpeza: {str(e)}")

# Instância global do serviço
upload_service = UploadService() 