import requests
import logging
import os
from datetime import datetime
from typing import Dict, Optional
from django.conf import settings

# Configurar logging para WhatsApp Service
def setup_whatsapp_service_logger():
    """Configura o logger específico para WhatsApp Service"""
    # Criar diretório de logs se não existir
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Configurar logger
    logger = logging.getLogger('whatsapp_service')
    logger.setLevel(logging.DEBUG)
    
    # Evitar duplicação de handlers
    if not logger.handlers:
        # Handler para arquivo
        file_handler = logging.FileHandler(f'{log_dir}/whatsapp_service.log', encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Formato do log
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
    
    return logger

class WhatsAppService:
    def __init__(self):
        self.api_key = getattr(settings, 'WHATSAPP_API_KEY', '')
        self.channel_id = getattr(settings, 'WHATSAPP_CHANNEL_ID', '')
        self.base_url = getattr(settings, 'WHATSAPP_BASE_URL', 'https://api.whapi.cloud')
        self.headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "authorization": f"Bearer {self.api_key}"
        }
        self.logger = setup_whatsapp_service_logger()
        
        self.logger.info("=== WHATSAPP SERVICE INICIALIZADO ===")
        self.logger.info(f"Base URL: {self.base_url}")
        self.logger.info(f"Channel ID: {self.channel_id}")
        self.logger.info(f"API Key: {self.api_key[:10]}..." if self.api_key else "API Key não configurada")
    
    def enviar_texto(self, telefone: str, texto: str, typing_time: int = 0) -> Dict:
        """Enviar mensagem de texto"""
        self.logger.info(f"📤 ENVIANDO TEXTO - Telefone: {telefone}")
        self.logger.info(f"📝 Texto: {texto[:100]}...")
        self.logger.info(f"⏱️ Typing Time: {typing_time}")
        
        url = f"{self.base_url}/messages/text"
        payload = {
            "typing_time": typing_time,
            "to": telefone,
            "body": texto
        }
        
        self.logger.info(f"🔗 URL: {url}")
        self.logger.info(f"📦 Payload: {payload}")
        self.logger.info(f"📋 Headers: {self.headers}")
        
        try:
            self.logger.info("📡 Fazendo requisição para API...")
            response = requests.post(url, json=payload, headers=self.headers)
            
            self.logger.info(f"📡 Status Code: {response.status_code}")
            self.logger.info(f"📡 Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"✅ Resposta da API: {result}")
                
                # Verificar se há aviso sobre WhatsApp Web
                if result.get('sent') and result.get('message', {}).get('status') == 'pending':
                    self.logger.warning(f"⚠️ Mensagem enviada para {telefone} mas status PENDING. Verifique se o WhatsApp Web está conectado.")
                    result['warning'] = 'Mensagem enviada mas aguardando entrega. Verifique WhatsApp Web.'
                
                return result
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text}"
                self.logger.error(f"❌ {error_msg}")
                return {'error': error_msg}
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Erro de conexão: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
    
    def enviar_imagem(self, telefone: str, url_imagem: str, legenda: str = "") -> Dict:
        """Enviar imagem"""
        self.logger.info(f"📤 ENVIANDO IMAGEM - Telefone: {telefone}")
        self.logger.info(f"🖼️ URL Imagem: {url_imagem}")
        self.logger.info(f"📝 Legenda: {legenda}")
        
        url = f"{self.base_url}/messages/image"
        payload = {
            "to": telefone,
            "media": url_imagem
        }
        
        # Adicionar legenda se fornecida
        if legenda:
            payload["caption"] = legenda
        
        self.logger.info(f"🔗 URL: {url}")
        self.logger.info(f"📦 Payload: {payload}")
        
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            self.logger.info(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"✅ Resposta da API: {result}")
                return result
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text}"
                self.logger.error(f"❌ {error_msg}")
                return {'error': error_msg}
                
        except Exception as e:
            error_msg = f"Erro ao enviar imagem: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
    
    def enviar_audio(self, telefone: str, url_audio: str) -> Dict:
        """Enviar áudio"""
        self.logger.info(f"📤 ENVIANDO ÁUDIO - Telefone: {telefone}")
        self.logger.info(f"🎵 URL Áudio: {url_audio}")
        
        url = f"{self.base_url}/messages/audio"
        payload = {
            "to": telefone,
            "media": url_audio
        }
        
        self.logger.info(f"🔗 URL: {url}")
        self.logger.info(f"📦 Payload: {payload}")
        
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            self.logger.info(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"✅ Resposta da API: {result}")
                return result
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text}"
                self.logger.error(f"❌ {error_msg}")
                return {'error': error_msg}
                
        except Exception as e:
            error_msg = f"Erro ao enviar áudio: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
    
    def enviar_video(self, telefone: str, url_video: str, legenda: str = "") -> Dict:
        """Enviar vídeo"""
        self.logger.info(f"📤 ENVIANDO VÍDEO - Telefone: {telefone}")
        self.logger.info(f"🎬 URL Vídeo: {url_video}")
        self.logger.info(f"📝 Legenda: {legenda}")
        
        url = f"{self.base_url}/messages/video"
        payload = {
            "to": telefone,
            "media": url_video
        }
        
        # Adicionar legenda se fornecida
        if legenda:
            payload["caption"] = legenda
        
        self.logger.info(f"🔗 URL: {url}")
        self.logger.info(f"📦 Payload: {payload}")
        
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            self.logger.info(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"✅ Resposta da API: {result}")
                return result
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text}"
                self.logger.error(f"❌ {error_msg}")
                return {'error': error_msg}
                
        except Exception as e:
            error_msg = f"Erro ao enviar vídeo: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
    
    def verificar_status(self) -> Dict:
        """Verificar status da API"""
        self.logger.info("🔍 VERIFICANDO STATUS DA API")
        
        url = f"{self.base_url}/status"
        
        try:
            response = requests.get(url, headers=self.headers)
            self.logger.info(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"✅ Status da API: {result}")
                return result
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text}"
                self.logger.error(f"❌ {error_msg}")
                return {'error': error_msg}
                
        except Exception as e:
            error_msg = f"Erro ao verificar status: {str(e)}"
            self.logger.error(f"💥 {error_msg}")
            return {'error': error_msg}
    
    def testar_conexao(self) -> Dict:
        """Testar conexão com a API"""
        self.logger.info("🧪 TESTANDO CONEXÃO COM API")
        
        # Testar status primeiro
        status_result = self.verificar_status()
        
        if 'error' in status_result:
            self.logger.error(f"❌ Falha no teste de conexão: {status_result['error']}")
            return status_result
        
        # Se status OK, tentar enviar mensagem de teste
        self.logger.info("📤 Testando envio de mensagem...")
        test_result = self.enviar_texto("5518997366866", "Teste de conexão - " + datetime.now().strftime("%H:%M:%S"))
        
        self.logger.info(f"🧪 Resultado do teste: {test_result}")
        return test_result 