#!/usr/bin/env python3
"""
Script para upload automático de arquivos corrigidos no PythonAnywhere
Execute este script no terminal do PythonAnywhere
"""

import os
import shutil
from datetime import datetime

def main():
    print("🚀 UPLOAD AUTOMÁTICO NO PYTHONANYWHERE")
    print("=" * 50)
    
    # Configurações
    pa_path = "/home/gandolfovaldir/projeto_on_cristo"
    backup_dir = f"{pa_path}/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Criar backup
    print("📦 Criando backup dos arquivos atuais...")
    os.makedirs(backup_dir, exist_ok=True)
    
    try:
        shutil.copytree(f"{pa_path}/static/js", f"{backup_dir}/static_js", dirs_exist_ok=True)
        shutil.copytree(f"{pa_path}/templates", f"{backup_dir}/templates", dirs_exist_ok=True)
        print(f"✅ Backup criado em: {backup_dir}")
    except Exception as e:
        print(f"⚠️  Erro ao criar backup: {e}")
    
    # Conteúdo dos arquivos corrigidos
    files_content = {
        "static/js/app.js": '''// PWA - Projeto On Cristo
class OnCristoPWA {
  constructor() {
    this.deferredPrompt = null;
    this.installButton = null;
    this.init();
  }

  init() {
    this.registerServiceWorker();
    this.setupInstallPrompt();
    this.setupNotifications();
    this.setupOfflineDetection();
    this.setupAppUpdate();
  }

  // Registrar Service Worker
  async registerServiceWorker() {
    if ('serviceWorker' in navigator) {
      try {
        // Verificar se estamos em produção (PythonAnywhere) ou desenvolvimento
        const isProduction = window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1';
        
        // Desabilitar Service Worker no PythonAnywhere se houver problemas
        if (isProduction && window.location.hostname.includes('pythonanywhere')) {
          console.log('Service Worker desabilitado no PythonAnywhere para evitar problemas');
          return;
        }
        
        // Caminho do Service Worker baseado no ambiente
        const swPath = '/static/js/sw.js';
        
        const registration = await navigator.serviceWorker.register(swPath);
        console.log('Service Worker registrado:', registration);
        
        // Verificar atualizações
        registration.addEventListener('updatefound', () => {
          const newWorker = registration.installing;
          newWorker.addEventListener('statechange', () => {
            if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
              this.showUpdateNotification();
            }
          });
        });
      } catch (error) {
        console.error('Erro ao registrar Service Worker:', error);
        // Fallback: tentar registrar sem Service Worker
        console.log('PWA funcionará sem cache offline');
      }
    }
  }

  // Configurar prompt de instalação
  setupInstallPrompt() {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      this.deferredPrompt = e;
      this.showInstallButton();
    });

    window.addEventListener('appinstalled', () => {
      console.log('PWA instalado com sucesso!');
      this.hideInstallButton();
      this.deferredPrompt = null;
    });
  }

  // Mostrar botão de instalação
  showInstallButton() {
    // Criar botão de instalação se não existir
    if (!this.installButton) {
      this.installButton = document.createElement('button');
      this.installButton.id = 'install-button';
      this.installButton.className = 'btn btn-success btn-lg position-fixed';
      this.installButton.style.cssText = `
        bottom: 20px;
        right: 20px;
        z-index: 1000;
        border-radius: 50px;
        padding: 15px 25px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        animation: pulse 2s infinite;
      `;
      this.installButton.innerHTML = `
        <i class="fas fa-download me-2"></i>
        Instalar App
      `;
      
      this.installButton.addEventListener('click', () => {
        this.installPWA();
      });

      document.body.appendChild(this.installButton);
    }
  }

  // Esconder botão de instalação
  hideInstallButton() {
    if (this.installButton) {
      this.installButton.remove();
      this.installButton = null;
    }
  }

  // Instalar PWA
  async installPWA() {
    if (this.deferredPrompt) {
      this.deferredPrompt.prompt();
      const { outcome } = await this.deferredPrompt.userChoice;
      console.log('Resultado da instalação:', outcome);
      this.deferredPrompt = null;
    }
  }

  // Configurar notificações
  setupNotifications() {
    if ('Notification' in window) {
      Notification.requestPermission().then(permission => {
        console.log('Permissão de notificação:', permission);
      });
    }
  }

  // Detectar status offline
  setupOfflineDetection() {
    window.addEventListener('online', () => {
      console.log('Aplicação online');
      this.hideOfflineMessage();
    });

    window.addEventListener('offline', () => {
      console.log('Aplicação offline');
      this.showOfflineMessage();
    });
  }

  // Mostrar mensagem offline
  showOfflineMessage() {
    if (!document.getElementById('offline-message')) {
      const message = document.createElement('div');
      message.id = 'offline-message';
      message.className = 'alert alert-warning alert-dismissible fade show position-fixed';
      message.style.cssText = `
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 1000;
        min-width: 300px;
      `;
      message.innerHTML = `
        <i class="fas fa-wifi-slash me-2"></i>
        <strong>Modo Offline:</strong> Algumas funcionalidades podem não estar disponíveis.
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      `;
      document.body.appendChild(message);
    }
  }

  // Esconder mensagem offline
  hideOfflineMessage() {
    const message = document.getElementById('offline-message');
    if (message) {
      message.remove();
    }
  }

  // Configurar atualizações do app
  setupAppUpdate() {
    // Verificar atualizações periodicamente
    setInterval(() => {
      this.checkForUpdates();
    }, 300000); // Verificar a cada 5 minutos
  }

  // Verificar atualizações
  async checkForUpdates() {
    try {
      const response = await fetch('/static/js/app.js', { cache: 'no-cache' });
      if (response.ok) {
        console.log('Verificação de atualizações concluída');
      }
    } catch (error) {
      console.warn('Erro ao verificar atualizações:', error);
    }
  }

  // Mostrar notificação de atualização
  showUpdateNotification() {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification('On Cristo', {
        body: 'Uma nova versão está disponível! Recarregue a página para atualizar.',
        icon: '/static/icons/icon-192x192.png'
      });
    }
  }
}

// Inicializar PWA quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
  new OnCristoPWA();
});''',
        
        "static/js/app_pa.js": '''// PWA - Projeto On Cristo (Versão PythonAnywhere)
class OnCristoPWA {
  constructor() {
    this.deferredPrompt = null;
    this.installButton = null;
    this.init();
  }

  init() {
    // Não registrar Service Worker no PythonAnywhere
    // this.registerServiceWorker();
    this.setupInstallPrompt();
    this.setupNotifications();
    this.setupOfflineDetection();
    this.setupAppUpdate();
  }

  // Registrar Service Worker (DESABILITADO para PythonAnywhere)
  async registerServiceWorker() {
    console.log('Service Worker desabilitado no PythonAnywhere');
    return;
  }

  // Configurar prompt de instalação
  setupInstallPrompt() {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      this.deferredPrompt = e;
      this.showInstallButton();
    });

    window.addEventListener('appinstalled', () => {
      console.log('PWA instalado com sucesso!');
      this.hideInstallButton();
      this.deferredPrompt = null;
    });
  }

  // Mostrar botão de instalação
  showInstallButton() {
    // Criar botão de instalação se não existir
    if (!this.installButton) {
      this.installButton = document.createElement('button');
      this.installButton.id = 'install-button';
      this.installButton.className = 'btn btn-success btn-lg position-fixed';
      this.installButton.style.cssText = `
        bottom: 20px;
        right: 20px;
        z-index: 1000;
        border-radius: 50px;
        padding: 15px 25px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        animation: pulse 2s infinite;
      `;
      this.installButton.innerHTML = `
        <i class="fas fa-download me-2"></i>
        Instalar App
      `;
      
      this.installButton.addEventListener('click', () => {
        this.installPWA();
      });

      document.body.appendChild(this.installButton);
    }
  }

  // Esconder botão de instalação
  hideInstallButton() {
    if (this.installButton) {
      this.installButton.remove();
      this.installButton = null;
    }
  }

  // Instalar PWA
  async installPWA() {
    if (this.deferredPrompt) {
      this.deferredPrompt.prompt();
      const { outcome } = await this.deferredPrompt.userChoice;
      console.log('Resultado da instalação:', outcome);
      this.deferredPrompt = null;
    }
  }

  // Configurar notificações
  setupNotifications() {
    if ('Notification' in window) {
      Notification.requestPermission().then(permission => {
        console.log('Permissão de notificação:', permission);
      });
    }
  }

  // Detectar status offline
  setupOfflineDetection() {
    window.addEventListener('online', () => {
      console.log('Aplicação online');
      this.hideOfflineMessage();
    });

    window.addEventListener('offline', () => {
      console.log('Aplicação offline');
      this.showOfflineMessage();
    });
  }

  // Mostrar mensagem offline
  showOfflineMessage() {
    if (!document.getElementById('offline-message')) {
      const message = document.createElement('div');
      message.id = 'offline-message';
      message.className = 'alert alert-warning alert-dismissible fade show position-fixed';
      message.style.cssText = `
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 1000;
        min-width: 300px;
      `;
      message.innerHTML = `
        <i class="fas fa-wifi-slash me-2"></i>
        <strong>Modo Offline:</strong> Algumas funcionalidades podem não estar disponíveis.
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      `;
      document.body.appendChild(message);
    }
  }

  // Esconder mensagem offline
  hideOfflineMessage() {
    const message = document.getElementById('offline-message');
    if (message) {
      message.remove();
    }
  }

  // Configurar atualizações do app
  setupAppUpdate() {
    // Verificar atualizações periodicamente
    setInterval(() => {
      this.checkForUpdates();
    }, 300000); // Verificar a cada 5 minutos
  }

  // Verificar atualizações
  async checkForUpdates() {
    try {
      const response = await fetch('/static/js/app.js', { cache: 'no-cache' });
      if (response.ok) {
        console.log('Verificação de atualizações concluída');
      }
    } catch (error) {
      console.warn('Erro ao verificar atualizações:', error);
    }
  }

  // Mostrar notificação de atualização
  showUpdateNotification() {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification('On Cristo', {
        body: 'Uma nova versão está disponível! Recarregue a página para atualizar.',
        icon: '/static/icons/icon-192x192.png'
      });
    }
  }
}

// Inicializar PWA quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
  new OnCristoPWA();
});''',
        
        "static/js/sw.js": '''const CACHE_NAME = 'on-cristo-v1.0.1';
const urlsToCache = [
  '/',
  '/static/css/style.css',
  '/static/js/app.js',
  '/static/img/catedral.jpg',
  '/static/icons/icon-192x192.png',
  '/static/icons/icon-512x512.png',
  '/avisos-publico/',
  '/horarios-missas/',
  '/eventos-publico/',
  '/paroquia-info/',
  '/liturgia-diaria/',
  '/aniversariantes/'
];

// Instalação do Service Worker
self.addEventListener('install', (event) => {
  console.log('Service Worker instalando...');
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('Cache aberto');
        // Adicionar URLs ao cache uma por vez para melhor tratamento de erros
        return Promise.allSettled(
          urlsToCache.map(url => 
            cache.add(url).catch(error => {
              console.warn(`Falha ao cachear ${url}:`, error);
              return null;
            })
          )
        );
      })
      .then(() => {
        console.log('Service Worker instalado com sucesso');
        return self.skipWaiting();
      })
      .catch((error) => {
        console.error('Erro na instalação do Service Worker:', error);
      })
  );
});

// Ativação do Service Worker
self.addEventListener('activate', (event) => {
  console.log('Service Worker ativando...');
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            console.log('Removendo cache antigo:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    }).then(() => {
      console.log('Service Worker ativado');
      return self.clients.claim();
    })
  );
});

// Interceptação de requisições
self.addEventListener('fetch', (event) => {
  // Ignorar requisições não-GET
  if (event.request.method !== 'GET') {
    return;
  }

  event.respondWith(
    caches.match(event.request)
      .then((response) => {
        // Retorna do cache se disponível
        if (response) {
          return response;
        }

        // Se não estiver no cache, busca da rede
        return fetch(event.request)
          .then((response) => {
            // Verifica se a resposta é válida
            if (!response || response.status !== 200 || response.type !== 'basic') {
              return response;
            }

            // Clona a resposta para armazenar no cache
            const responseToCache = response.clone();

            caches.open(CACHE_NAME)
              .then((cache) => {
                cache.put(event.request, responseToCache);
              })
              .catch(error => {
                console.warn('Erro ao salvar no cache:', error);
              });

            return response;
          })
          .catch((error) => {
            console.warn('Erro na requisição:', error);
            // Se offline e não estiver no cache, retorna página offline
            if (event.request.destination === 'document') {
              return caches.match('/offline.html');
            }
            // Para outros recursos, retorna uma resposta vazia
            return new Response('', { status: 404 });
          });
      })
  );
});

// Sincronização em background
self.addEventListener('sync', (event) => {
  if (event.tag === 'background-sync') {
    console.log('Sincronização em background iniciada');
    event.waitUntil(doBackgroundSync());
  }
});

// Função de sincronização em background
async function doBackgroundSync() {
  try {
    console.log('Executando sincronização em background...');
    // Aqui você pode adicionar lógica de sincronização
  } catch (error) {
    console.error('Erro na sincronização:', error);
  }
}''',
        
        "templates/base.html": '''{% load static %}
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Projeto On Cristo{% endblock %}</title>
    
    <!-- PWA Meta Tags -->
    <meta name="description" content="Sistema de gestão paroquial - Comunicação, eventos e administração">
    <meta name="theme-color" content="#8B4513">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="default">
    <meta name="apple-mobile-web-app-title" content="On Cristo">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="msapplication-TileColor" content="#8B4513">
    <meta name="msapplication-config" content="none">
    
    <!-- PWA Manifest -->
    <link rel="manifest" href="{% static 'manifest.json' %}">
    
    <!-- Favicon -->
    <link rel="icon" type="image/x-icon" href="{% static 'favicon.ico' %}">
    
    <!-- PWA Icons -->
    <link rel="icon" type="image/png" href="{% static 'icons/icon-192x192.png' %}">
    <link rel="apple-touch-icon" href="{% static 'icons/icon-192x192.png' %}">
    <link rel="apple-touch-icon" sizes="72x72" href="{% static 'icons/icon-72x72.png' %}">
    <link rel="apple-touch-icon" sizes="96x96" href="{% static 'icons/icon-96x96.png' %}">
    <link rel="apple-touch-icon" sizes="128x128" href="{% static 'icons/icon-128x128.png' %}">
    <link rel="apple-touch-icon" sizes="144x144" href="{% static 'icons/icon-144x144.png' %}">
    <link rel="apple-touch-icon" sizes="152x152" href="{% static 'icons/icon-152x152.png' %}">
    <link rel="apple-touch-icon" sizes="192x192" href="{% static 'icons/icon-192x192.png' %}">
    <link rel="apple-touch-icon" sizes="384x384" href="{% static 'icons/icon-384x384.png' %}">
    <link rel="apple-touch-icon" sizes="512x512" href="{% static 'icons/icon-512x512.png' %}">
    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <!-- Font Awesome -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <!-- Custom CSS -->
    <link rel="stylesheet" href="{% static 'css/style.css' %}?v=1.2">
    {% block extra_css %}{% endblock %}
    <style>
        body {
            background-color: #f8f9fa;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .card {
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .btn {
            border-radius: 8px;
            font-weight: 500;
        }
        .alert {
            border-radius: 10px;
        }
        
        /* Estilos do novo header */
        .header {
            background: linear-gradient(135deg, #2D0000 0%, #4A0000 25%, #8B0000 50%, #A52A2A 75%, #8B0000 100%);
            color: white;
            padding: 15px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
            position: relative;
            overflow: hidden;
        }
        
        /* Faixas decorativas */
        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #FFD700, #FFA500, #FFD700);
            z-index: 1;
        }
        
        .header::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, #8B0000, #A52A2A, #8B0000);
            z-index: 1;
        }
        
        /* Efeito de brilho sutil */
        .header .container {
            position: relative;
            z-index: 2;
        }
        
        /* Animação sutil do degradê */
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .header {
            background-size: 200% 200%;
            animation: gradientShift 8s ease infinite;
        }
        
        .header h1 {
            font-size: 2.2rem;
            font-weight: bold;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            margin: 0;
        }
        
        /* Estilos dos emojis do cabeçalho */
        .header-emojis {
            font-size: 2rem;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            animation: emojiGlow 3s ease-in-out infinite alternate;
        }
        
        .header-emojis:hover {
            transform: scale(1.1);
            filter: brightness(1.2);
        }
        
        @keyframes emojiGlow {
            0% { filter: brightness(1); }
            100% { filter: brightness(1.1); }
        }
        
        .header .nav-link {
            font-weight: 500;
            transition: all 0.3s ease;
            text-decoration: none;
        }
        
        .header .nav-link:hover {
            color: #FFD700 !important;
            transform: translateY(-1px);
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
        }
        
        .header .nav-link i {
            transition: all 0.3s ease;
        }
        
        .header .nav-link:hover i {
            transform: scale(1.1);
        }
        
        /* Responsividade */
        @media (max-width: 768px) {
            .header h1 {
                font-size: 1.8rem;
            }
            
            .header-emojis {
                font-size: 1.6rem;
                margin-top: 5px;
            }
            
            .header .nav-link {
                font-size: 0.9rem;
                margin-bottom: 5px;
            }
            
            .header .d-flex.justify-content-end {
                flex-direction: column;
                align-items: center !important;
            }
            
            .header .d-flex.align-items-center {
                justify-content: center;
                text-align: center;
            }
        }
        
        @media (max-width: 576px) {
            .header h1 {
                font-size: 1.5rem;
            }
            
            .header-emojis {
                font-size: 1.4rem;
            }
            
            .header .d-flex.align-items-center {
                flex-direction: column;
                gap: 10px;
            }
        }
        
        /* Estilos da seção de boas-vindas */
        .welcome-section {
            background: linear-gradient(135deg, #E8F5E8 0%, #D4EDDA 25%, #C3E6CB 50%, #B8DFC1 75%, #A8D5B3 100%);
            position: relative;
            overflow: hidden;
        }
        
        .welcome-section::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #28A745, #20C997, #28A745);
            z-index: 1;
        }
        
        .welcome-section::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, #28A745, #20C997, #28A745);
            z-index: 1;
        }
        
        .welcome-section .container {
            position: relative;
            z-index: 2;
        }
        
        .paroquia-nome {
            color: #155724;
            font-weight: 600;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
        }
        
        .catedral-image {
            max-width: 350px;
            height: auto;
            border: 4px solid #28A745;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            transition: all 0.3s ease;
        }
        
        .catedral-image:hover {
            transform: scale(1.02);
            box-shadow: 0 12px 35px rgba(0,0,0,0.2);
        }
        
        /* Responsividade da seção de boas-vindas */
        @media (max-width: 768px) {
            .welcome-section {
                padding: 3rem 0 !important;
            }
            
            .catedral-image {
                max-width: 280px;
                margin-top: 2rem;
            }
        }
        
        @media (max-width: 576px) {
            .welcome-section {
                padding: 2rem 0 !important;
            }
            
            .catedral-image {
                max-width: 250px;
            }
            
            .welcome-section h2 {
                font-size: 1.5rem;
            }
            
            .welcome-section .lead {
                font-size: 1.1rem;
            }
        }
        

        
        /* Otimizações do header para mobile */
        @media (max-width: 768px) {
            .header {
                padding: 10px 0;
            }
            
            .header h1 {
                font-size: 1.8rem !important;
                margin-bottom: 0.5rem;
            }
            
            .header-emojis {
                font-size: 1.2rem;
                margin-top: 0.5rem;
            }
            
            /* Forçar botões horizontalmente em mobile */
            .header .navigation-menu {
                flex-direction: row !important;
                flex-wrap: nowrap !important;
                justify-content: center !important;
                align-items: center;
                gap: 0.5rem;
                width: 100%;
            }
            
            .header .nav-link {
                padding: 0.5rem 0.75rem;
                font-size: 0.9rem;
                white-space: nowrap;
                border-radius: 8px;
                background: rgba(255, 255, 255, 0.1);
                margin: 0;
                transition: all 0.3s ease;
                flex-shrink: 0;
                min-width: auto;
            }
            
            .header .nav-link:hover {
                background: rgba(255, 255, 255, 0.2);
                transform: translateY(-2px);
            }
            
            /* Ajustar espaçamento entre elementos */
            .header .me-3 {
                margin-right: 0 !important;
            }
            
            .header .me-md-4 {
                margin-right: 0 !important;
            }
            
            /* Mensagem de boas-vindas em mobile */
            .header span {
                font-size: 0.85rem;
                padding: 0.5rem 0.75rem;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                margin: 0.25rem;
                display: inline-block;
            }
            
            /* Garantir que a coluna de navegação ocupe toda a largura em mobile */
            .header .col-lg-6.col-md-7.col-sm-12 {
                text-align: center;
                margin-top: 1rem;
            }
        }
        
        /* Ajustes para telas muito pequenas */
        @media (max-width: 576px) {
            .header h1 {
                font-size: 1.5rem !important;
            }
            
            .header .nav-link {
                padding: 0.4rem 0.6rem;
                font-size: 0.8rem;
            }
            
            .header span {
                font-size: 0.8rem;
                padding: 0.4rem 0.6rem;
            }
            
            /* Forçar layout horizontal em telas muito pequenas */
            .header .navigation-menu {
                flex-direction: row !important;
                flex-wrap: nowrap !important;
                justify-content: center !important;
                gap: 0.3rem;
            }
            
            .header .nav-link {
                padding: 0.3rem 0.5rem;
                font-size: 0.75rem;
            }
        }
        
        /* CSS adicional para garantir layout horizontal em todos os breakpoints mobile */
        @media (max-width: 991px) {
            .header .navigation-menu {
                flex-direction: row !important;
                flex-wrap: nowrap !important;
                justify-content: center !important;
                align-items: center;
                gap: 0.5rem;
            }
            
            .header .nav-link {
                flex-shrink: 0;
                white-space: nowrap;
            }
        }
    </style>
</head>
<body>
    <!-- Header estilo index.html com degradê vinho elaborado -->
    <div class="header">
        <div class="container">
            <div class="row align-items-center">
                <!-- Logo e título à esquerda -->
                <div class="col-lg-6 col-md-5 col-sm-12">
                    <div class="d-flex align-items-center flex-wrap" style="margin-left: -15px;">
                        <span style="font-size: 2.5rem; margin-right: 15px; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">📖</span>
                        <h1 class="mb-0 me-3" style="font-size: 2.2rem; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                            Projeto On Crist
                        </h1>
                        <div class="header-emojis">
                            🍞🍷🍇🕊️
                        </div>
                    </div>
                </div>
                
                <!-- Menu de navegação à direita -->
                <div class="col-lg-6 col-md-7 col-sm-12">
                    <div class="d-flex justify-content-end align-items-center flex-wrap navigation-menu">
                        <a href="/" class="nav-link text-white me-3 me-md-4" style="font-weight: 500; transition: all 0.3s ease;">
                            <i class="fas fa-home me-1"></i>
                            Início
                        </a>
                        {% if user.is_authenticated %}
                            <span class="text-white me-3 me-md-4" style="font-weight: 500;">
                                <i class="fas fa-user-circle me-1"></i>
                                Olá, {{ user.get_full_name|default:user.email }}, seja bem-vindo!
                            </span>
                            <a href="{% url 'logout' %}" class="nav-link text-white" style="font-weight: 500; transition: all 0.3s ease;">
                                <i class="fas fa-sign-out-alt me-1"></i>
                                Logout
                            </a>
                        {% else %}
                            <a href="{% url 'login' %}" class="nav-link text-white me-3 me-md-4" style="font-weight: 500; transition: all 0.3s ease;">
                                <i class="fas fa-sign-in-alt me-1"></i>
                                Login
                            </a>
                            <a href="{% url 'register' %}" class="nav-link text-white" style="font-weight: 500; transition: all 0.3s ease;">
                                <i class="fas fa-user-plus me-1"></i>
                                Cadastrar
                            </a>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
    </div>

    {% if messages %}
    <div class="container mt-3">
        {% for message in messages %}
        <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
            <i class="fas fa-info-circle me-2"></i>
            {{ message }}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
        {% endfor %}
    </div>
    {% endif %}



    {% block content %}
    {% endblock %}

    <!-- Footer -->
    <footer class="bg-dark text-white text-center py-4 mt-5">
        <div class="container">
            <div class="row">
                <div class="col-md-6">
                    <h5><i class="fas fa-cross me-2"></i>Projeto On Crist</h5>
                    <p class="mb-0">Conectando fé e tecnologia</p>
                </div>
                <div class="col-md-6">
                    <div class="d-flex justify-content-center justify-content-md-end">
                        <a href="#" class="text-white me-3" onclick="enviarWhatsApp()">
                            <i class="fab fa-whatsapp fa-2x"></i>
                        </a>
                        <a href="#" class="text-white me-3" onclick="compartilharPagina()">
                            <i class="fas fa-share-alt fa-2x"></i>
                        </a>
                                                 <a href="mailto:vag.gandolfo@gmail.com" class="text-white">
                             <i class="fas fa-envelope fa-2x"></i>
                         </a>
                    </div>
                </div>
            </div>
            <hr class="my-3">
            <p class="mb-0">&copy; 2024 Projeto On Crist. Todos os direitos reservados. By. V.Gandolfo</p>
        </div>
    </footer>

    <!-- Bootstrap JS and Popper.js -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    
    <!-- PWA JavaScript -->
    {% if request.get_host == 'localhost:8000' or request.get_host == '127.0.0.1:8000' %}
        <script src="{% static 'js/app.js' %}"></script>
    {% else %}
        <script src="{% static 'js/app_pa.js' %}"></script>
    {% endif %}
    
    <!-- JavaScript global -->
    <script>
    function enviarWhatsApp() {
        const mensagem = encodeURIComponent('Olá! Conheça nossa paróquia: ' + window.location.href);
        const numero = '5518997366866'; // WhatsApp do V.Gandolfo
        
        // Tentar abrir o app do WhatsApp primeiro
        const appUrl = `whatsapp://send?phone=${numero}&text=${mensagem}`;
        const webUrl = `https://wa.me/${numero}?text=${mensagem}`;
        
        // Verificar se o app está instalado
        if (navigator.userAgent.match(/Android|iPhone|iPad|iPod/i)) {
            // Em dispositivos móveis, tentar abrir o app
            window.location.href = appUrl;
            
            // Fallback: se o app não abrir em 2 segundos, abrir no navegador
            setTimeout(() => {
                window.open(webUrl, '_blank');
            }, 2000);
        } else {
            // Em desktop, abrir no navegador
            window.open(webUrl, '_blank');
        }
    }

    function compartilharPagina() {
        if (navigator.share) {
            navigator.share({
                title: 'Projeto On Cristo - Paróquia',
                text: 'Conheça nossa paróquia!',
                url: window.location.href
            });
        } else {
            navigator.clipboard.writeText(window.location.href).then(function() {
                alert('Link copiado para a área de transferência!');
            });
        }

    </script>
</body>
</html>'''
    }
    
    # Criar diretórios se não existirem
    print("📁 Criando diretórios...")
    for file_path in files_content.keys():
        os.makedirs(os.path.dirname(f"{pa_path}/{file_path}"), exist_ok=True)
    
    # Escrever arquivos
    print("📝 Atualizando arquivos...")
    for file_path, content in files_content.items():
        full_path = f"{pa_path}/{file_path}"
        try:
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ {file_path} atualizado")
        except Exception as e:
            print(f"❌ Erro ao atualizar {file_path}: {e}")
    
    # Executar collectstatic
    print("\n🔧 Executando collectstatic...")
    try:
        os.chdir(pa_path)
        os.system("source venv/bin/activate && python manage.py collectstatic --noinput")
        print("✅ collectstatic executado com sucesso")
    except Exception as e:
        print(f"❌ Erro ao executar collectstatic: {e}")
    
    print("\n🎉 UPLOAD CONCLUÍDO!")
    print(f"📁 Backup salvo em: {backup_dir}")
    print("\n📋 PRÓXIMOS PASSOS:")
    print("1. Acesse o painel do PythonAnywhere")
    print("2. Vá em 'Web' e clique em 'Reload'")
    print("3. Teste o sistema")
    print("\n✅ Os warnings do sw.js devem ter desaparecido!")

if __name__ == "__main__":
    main()
