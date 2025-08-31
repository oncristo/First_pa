from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .forms import UserRegisterForm
from django.urls import reverse
from paroquia.models import Paroquia, ConfiguracaoVisual, Mural, Banner
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

def home(request):
    # Buscar a paróquia (sempre será apenas um registro)
    paroquia = Paroquia.objects.first()
    
    # Buscar configurações visuais
    config_visual = None
    if paroquia:
        config_visual, created = ConfiguracaoVisual.objects.get_or_create(
            paroquia=paroquia,
            defaults={'ativo': True}
        )
    
    # Buscar murais recentes (últimos 4 ativos)
    murais_recentes = Mural.objects.filter(ativo=True).order_by('-data_mural', '-data_cadastro')[:4]
    
    # Buscar banners ativos
    banners = Banner.objects.filter(ativo=True).order_by('ordem', 'titulo')
    
    context = {
        'paroquia': paroquia,
        'config_visual': config_visual,
        'murais_recentes': murais_recentes,
        'banners': banners
    }
    
    # Criar resposta com headers para evitar cache
    response = render(request, 'home.html', context)
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    return response

def test_popup(request):
    """View para testar o popup"""
    return render(request, 'test_popup.html')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Conta criada com sucesso!')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def get_success_url(self):
        if self.request.user.is_superuser:
            return reverse('admin_area')
        else:
            # Para usuários não-superusuários, redireciona para home
            return reverse('home')

    def form_valid(self, form):
        remember_me = self.request.POST.get('remember')
        if not remember_me:
            # Se não marcar "lembrar-me", a sessão expira quando o navegador for fechado
            self.request.session.set_expiry(0)
        return super().form_valid(form)

def custom_logout(request):
    """View personalizada para logout que garante limpeza completa da sessão"""
    # Fazer logout do usuário
    logout(request)
    
    # Limpar todas as variáveis de sessão
    request.session.flush()
    
    # Deletar o cookie de sessão
    request.session.delete()
    
    # Adicionar mensagem de sucesso
    messages.success(request, 'Você foi desconectado com sucesso!')
    
    # Redirecionar para a página inicial
    return redirect('home')

def teste_icones(request):
    """View para testar se os ícones estão funcionando corretamente"""
    return render(request, 'teste_icones.html')

def offline_view(request):
    """View para a página offline do PWA"""
    return render(request, 'offline.html')

# ===== VIEWS PERSONALIZADAS PARA RESET DE SENHA =====

class CustomPasswordResetView(auth_views.PasswordResetView):
    """View personalizada para reset de senha"""
    template_name = 'registration/password_reset_form.html'
    email_template_name = 'registration/password_reset_email.html'
    subject_template_name = 'registration/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Redefinir Senha'
        context['subtitulo'] = 'Digite seu email para receber instruções'
        print(f"🔍 [DEBUG] CustomPasswordResetView usando template: {self.template_name}")
        return context

class CustomPasswordResetDoneView(auth_views.PasswordResetDoneView):
    """View personalizada para confirmação de envio"""
    template_name = 'registration/password_reset_done.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Email Enviado'
        context['subtitulo'] = 'Verifique sua caixa de entrada'
        print(f"🔍 [DEBUG] CustomPasswordResetDoneView usando template: {self.template_name}")
        return context

class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    """View personalizada para definição da nova senha"""
    template_name = 'registration/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Nova Senha'
        context['subtitulo'] = 'Digite sua nova senha'
        print(f"🔍 [DEBUG] CustomPasswordResetConfirmView usando template: {self.template_name}")
        return context

class CustomPasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    """View personalizada para confirmação de sucesso"""
    template_name = 'registration/password_reset_complete.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Senha Alterada'
        context['subtitulo'] = 'Sua senha foi redefinida com sucesso'
        print(f"🔍 [DEBUG] CustomPasswordResetCompleteView usando template: {self.template_name}")
        return context 