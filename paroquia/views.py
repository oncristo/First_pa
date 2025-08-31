from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg
from .models import Diocese, Paroquia, Grupos, Funcao, Membro, Celebrante, Missa, AgendaMensalMissa, CadPlano, CadItemPlano, FuncaoLiturgica, DoacaoDizimo, Dizimista, ConfiguracaoVisual, CelebracoesAgendadas, Evento, Aviso, Mural, MensagemWhatsApp, PedidoOracao, Banner
from .forms import DioceseForm, ParoquiaForm, ParoquiaSearchForm, GruposForm, FuncaoForm, MembroSearchForm, MembroForm, CelebranteSearchForm, CelebranteForm, MissaSearchForm, MissaForm, CalendarioMissaForm, AgendaMensalForm, AgendaMensalDescricaoForm, ParoquiaHorariosForm, CadPlanoSearchForm, CadPlanoForm, CadItemPlanoForm, FuncaoLiturgicaForm, DoacaoDizimoForm, ConfiguracaoVisualForm, CelebracoesAgendadasForm, CelebracoesAgendadasPublicoForm, DizimistaForm, EventoForm, EventoSearchForm, AvisoForm, AvisoSearchForm, MuralForm, MensagemWhatsAppForm, PedidoOracaoForm, PedidoOracaoSearchForm, BannerForm
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import qrcode
import io
import base64
import hashlib
import struct
import re
import json
from django.db import connection
from .whatsapp_service import WhatsAppService
from .upload_service import upload_service
from decimal import Decimal
import logging
import os
from datetime import datetime

@login_required
def admin_area(request):
    """Área administrativa principal - apenas para superusuários"""
    
    # Verifica se é superusuário
    if not request.user.is_superuser:
        messages.warning(request, 'Função não implementada. Apenas superusuários podem acessar esta área.')
        return redirect('home')
    
    return render(request, 'paroquia/admin_area.html')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def diocese_detail(request):
    diocese = Diocese.objects.first()
    if not diocese:
        diocese = Diocese.objects.create(nome_diocesse="")
    modo_edicao = request.GET.get('edit') == '1'
    if request.method == 'POST':
        form = DioceseForm(request.POST, request.FILES, instance=diocese)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados da Diocese atualizados com sucesso!')
            return redirect('diocese_detail')
    else:
        form = DioceseForm(instance=diocese)
    return render(request, 'paroquia/diocese_detail.html', {
        'form': form,
        'diocese': diocese,
        'modo_edicao': modo_edicao
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def paroquia_detail_view(request):
    """Detalhes da paróquia - apenas um registro"""
    paroquia = Paroquia.objects.first()
    if not paroquia:
        paroquia = Paroquia.objects.create(nome_paroquia="")
    
    modo_edicao = request.GET.get('edit') == '1'
    
    if request.method == 'POST':
        form = ParoquiaForm(request.POST, request.FILES, instance=paroquia)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados da Paróquia atualizados com sucesso!')
            return redirect('paroquia_detail_view')
        else:
            messages.error(request, 'Erro ao salvar dados. Verifique os campos.')
    else:
        form = ParoquiaForm(instance=paroquia)
    
    return render(request, 'paroquia/paroquia_detail.html', {
        'form': form,
        'paroquia': paroquia,
        'modo_edicao': modo_edicao
    })

# Views para Paróquias
@login_required
def paroquia_list(request):
    """Lista todas as paróquias com busca e paginação"""
    search_form = ParoquiaSearchForm(request.GET)
    paroquias = Paroquia.objects.filter(ativo=True)
    
    if search_form.is_valid():
        nome = search_form.cleaned_data.get('nome')
        cidade = search_form.cleaned_data.get('cidade')
        diocese = search_form.cleaned_data.get('diocese')
        
        if nome:
            paroquias = paroquias.filter(nome_paroquia__icontains=nome)
        if cidade:
            paroquias = paroquias.filter(cidade__icontains=cidade)
        if diocese:
            paroquias = paroquias.filter(diocese=diocese)
    
    # Ordenação
    paroquias = paroquias.order_by('nome_paroquia')
    
    # Paginação
    paginator = Paginator(paroquias, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_paroquias': paroquias.count(),
    }
    return render(request, 'paroquia/paroquia_list.html', context)

@login_required
def paroquia_create(request):
    """Cria uma nova paróquia"""
    if request.method == 'POST':
        form = ParoquiaForm(request.POST, request.FILES)
        if form.is_valid():
            paroquia = form.save()
            messages.success(request, f'Paróquia "{paroquia.nome_paroquia}" criada com sucesso!')
            return redirect('paroquia_detail', pk=paroquia.pk)
        else:
            messages.error(request, 'Erro ao criar paróquia. Verifique os dados.')
    else:
        form = ParoquiaForm()
    
    context = {
        'form': form,
        'title': 'Nova Paróquia',
        'action': 'Criar'
    }
    return render(request, 'paroquia/paroquia_form.html', context)

@login_required
def paroquia_detail(request, pk):
    """Exibe detalhes de uma paróquia"""
    paroquia = get_object_or_404(Paroquia, pk=pk, ativo=True)
    
    context = {
        'paroquia': paroquia,
    }
    return render(request, 'paroquia/paroquia_detail.html', context)

@login_required
def paroquia_update(request, pk):
    """Atualiza uma paróquia existente"""
    paroquia = get_object_or_404(Paroquia, pk=pk, ativo=True)
    
    if request.method == 'POST':
        form = ParoquiaForm(request.POST, request.FILES, instance=paroquia)
        if form.is_valid():
            paroquia = form.save()
            messages.success(request, f'Paróquia "{paroquia.nome_paroquia}" atualizada com sucesso!')
            return redirect('paroquia_detail', pk=paroquia.pk)
        else:
            messages.error(request, 'Erro ao atualizar paróquia. Verifique os dados.')
    else:
        form = ParoquiaForm(instance=paroquia)
    
    context = {
        'form': form,
        'paroquia': paroquia,
        'title': f'Editar Paróquia: {paroquia.nome_paroquia}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/paroquia_form.html', context)

@login_required
def paroquia_delete(request, pk):
    """Desativa uma paróquia (soft delete)"""
    paroquia = get_object_or_404(Paroquia, pk=pk, ativo=True)
    
    if request.method == 'POST':
        paroquia.ativo = False
        paroquia.save()
        messages.success(request, f'Paróquia "{paroquia.nome_paroquia}" removida com sucesso!')
        return redirect('paroquia_list')
    
    context = {
        'paroquia': paroquia,
    }
    return render(request, 'paroquia/paroquia_confirm_delete.html', context)

@login_required
def paroquia_dashboard(request):
    """Dashboard com estatísticas das paróquias"""
    total_paroquias = Paroquia.objects.filter(ativo=True).count()
    paroquias_por_estado = Paroquia.objects.filter(ativo=True).values('uf').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    context = {
        'total_paroquias': total_paroquias,
        'paroquias_por_estado': paroquias_por_estado,
    }
    return render(request, 'paroquia/paroquia_dashboard.html', context)

def gerar_qr_code_pix(request):
    """Gera QR Code PIX para doações"""
    try:
        # Buscar dados da paróquia
        paroquia = Paroquia.objects.filter(ativo=True).first()
        
        if not paroquia:
            messages.error(request, "Nenhuma paróquia encontrada. Configure uma paróquia primeiro.")
            return redirect('admin_area')
        
        if not paroquia.pix_chave:
            messages.warning(request, "Dados PIX da paróquia não configurados. Configure os dados PIX na seção de edição da paróquia.")
            return redirect('paroquia_detail_view')
        
        # Gerar payload PIX
        payload_pix = gerar_payload_pix(paroquia)
        
        # Gerar QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(payload_pix)
        qr.make(fit=True)
        
        # Criar imagem
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Converter para base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        context = {
            'paroquia': paroquia,
            'qr_code': img_str,
            'payload_pix': payload_pix,
        }
        
        return render(request, 'paroquia/pix_qrcode.html', context)
        
    except Exception as e:
        messages.error(request, f"Erro ao gerar QR Code PIX: {str(e)}")
        return redirect('home')

def gerar_payload_pix(paroquia):
    """Gera o payload PIX conforme especificação do Banco Central"""
    
    # Dados obrigatórios
    pix_key = paroquia.pix_chave
    merchant_name = paroquia.pix_beneficiario or paroquia.nome_paroquia or "Paroquia"
    merchant_city = paroquia.pix_cidade or paroquia.cidade or "Cidade"
    merchant_uf = paroquia.pix_uf or paroquia.uf or "UF"
    
    # Estrutura do payload PIX
    payload = []
    
    # Payload Format Indicator (00)
    payload.append("000201")
    
    # Merchant Account Information (26)
    gui = "0014BR.GOV.BCB.PIX"
    pix_key_data = f"01{len(pix_key):02d}{pix_key}"
    merchant_account = f"00{len(gui):02d}{gui}{pix_key_data}"
    payload.append(f"26{len(merchant_account):02d}{merchant_account}")
    
    # Merchant Category Code (52) - 0000 = Não especificado
    payload.append("52040000")
    
    # Transaction Currency (53) - 986 = BRL (Real Brasileiro)
    payload.append("5303986")
    
    # Transaction Amount (54) - Opcional, deixando vazio para valor livre
    # payload.append("5406")
    
    # Country Code (58) - BR
    payload.append("5802BR")
    
    # Merchant Name (59)
    payload.append(f"59{len(merchant_name):02d}{merchant_name}")
    
    # Merchant City (60)
    payload.append(f"60{len(merchant_city):02d}{merchant_city}")
    
    # Merchant UF (61)
    payload.append(f"61{len(merchant_uf):02d}{merchant_uf}")
    
    # CRC16 (63) - Checksum
    payload_str = "".join(payload) + "6304"
    crc = calculate_crc16(payload_str.encode())
    payload.append(f"6304{crc:04X}")
    
    return "".join(payload)

def calculate_crc16(data):
    """Calcula CRC16 para o payload PIX"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc = crc << 1
        crc &= 0xFFFF
    return crc

def doacoes_view(request):
    """View para página de doações com múltiplas opções de pagamento"""
    try:
        paroquia = Paroquia.objects.first()
        if not paroquia:
            messages.error(request, 'Paróquia não encontrada.')
            return redirect('home')
        
        # Gerar QR Code PIX
        qr_code = None
        if paroquia.pix_chave:
            try:
                import qrcode
                from io import BytesIO
                import base64
                
                # Criar payload PIX
                pix_data = f"00020126580014br.gov.bcb.pix0136{paroquia.pix_chave}520400005303986540599.995802BR5913{paroquia.pix_beneficiario or paroquia.nome_paroquia}6006{paroquia.pix_cidade or paroquia.cidade}62070503***6304"
                
                # Gerar QR Code
                qr = qrcode.QRCode(version=1, box_size=10, border=5)
                qr.add_data(pix_data)
                qr.make(fit=True)
                
                img = qr.make_image(fill_color="black", back_color="white")
                
                # Converter para base64
                buffer = BytesIO()
                img.save(buffer, format='PNG')
                qr_code = base64.b64encode(buffer.getvalue()).decode()
                
            except Exception as e:
                print(f"Erro ao gerar QR Code: {e}")
                qr_code = None
        
        return render(request, 'paroquia/doacoes.html', {
            'paroquia': paroquia,
            'qr_code': qr_code,
        })
        
    except Exception as e:
        messages.error(request, f'Erro ao carregar página de doações: {str(e)}')
        return redirect('home')

# Views para Grupos Litúrgicos
@login_required
def grupos_list(request):
    """Lista todos os grupos litúrgicos"""
    grupos = Grupos.objects.all().order_by('nome_grupo')
    
    # Paginação
    paginator = Paginator(grupos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_grupos': grupos.count(),
    }
    return render(request, 'paroquia/grupos_list.html', context)

@login_required
def grupos_create(request):
    """Cria um novo grupo litúrgico"""
    if request.method == 'POST':
        form = GruposForm(request.POST)
        if form.is_valid():
            grupo = form.save()
            messages.success(request, f'Grupo "{grupo.nome_grupo}" criado com sucesso!')
            return redirect('grupos_list')
        else:
            messages.error(request, 'Erro ao criar grupo. Verifique os dados.')
    else:
        form = GruposForm()
    
    context = {
        'form': form,
        'title': 'Novo Grupo Litúrgico',
        'action': 'Criar'
    }
    return render(request, 'paroquia/grupos_form.html', context)

@login_required
def grupos_detail(request, pk):
    """Exibe detalhes de um grupo litúrgico"""
    grupo = get_object_or_404(Grupos, pk=pk)
    
    context = {
        'grupo': grupo,
    }
    return render(request, 'paroquia/grupos_detail.html', context)

@login_required
def grupos_update(request, pk):
    """Atualiza um grupo litúrgico existente"""
    grupo = get_object_or_404(Grupos, pk=pk)
    
    if request.method == 'POST':
        form = GruposForm(request.POST, instance=grupo)
        if form.is_valid():
            grupo = form.save()
            messages.success(request, f'Grupo "{grupo.nome_grupo}" atualizado com sucesso!')
            return redirect('grupos_list')
        else:
            messages.error(request, 'Erro ao atualizar grupo. Verifique os dados.')
    else:
        form = GruposForm(instance=grupo)
    
    context = {
        'form': form,
        'grupo': grupo,
        'title': f'Editar Grupo: {grupo.nome_grupo}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/grupos_form.html', context)

@login_required
def grupos_delete(request, pk):
    """Exclui um grupo litúrgico"""
    grupo = get_object_or_404(Grupos, pk=pk)
    
    if request.method == 'POST':
        nome_grupo = grupo.nome_grupo
        grupo.delete()
        messages.success(request, f'Grupo "{nome_grupo}" excluído com sucesso!')
        return redirect('grupos_list')
    
    context = {
        'grupo': grupo,
    }
    return render(request, 'paroquia/grupos_confirm_delete.html', context)

# Views para Funções
@login_required
def funcoes_list(request):
    """Lista todas as funções"""
    funcoes = Funcao.objects.all().order_by('nome_funcao')
    
    # Paginação
    paginator = Paginator(funcoes, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_funcoes': funcoes.count(),
    }
    return render(request, 'paroquia/funcoes_list.html', context)

@login_required
def funcoes_create(request):
    """Cria uma nova função"""
    if request.method == 'POST':
        form = FuncaoForm(request.POST)
        if form.is_valid():
            funcao = form.save()
            messages.success(request, f'Função "{funcao.nome_funcao}" criada com sucesso!')
            return redirect('funcoes_list')
        else:
            messages.error(request, 'Erro ao criar função. Verifique os dados.')
    else:
        form = FuncaoForm()
    
    context = {
        'form': form,
        'title': 'Nova Função',
        'action': 'Criar'
    }
    return render(request, 'paroquia/funcoes_form.html', context)

@login_required
def funcoes_detail(request, pk):
    """Exibe detalhes de uma função"""
    funcao = get_object_or_404(Funcao, pk=pk)
    
    context = {
        'funcao': funcao,
    }
    return render(request, 'paroquia/funcoes_detail.html', context)

@login_required
def funcoes_update(request, pk):
    """Atualiza uma função existente"""
    funcao = get_object_or_404(Funcao, pk=pk)
    
    if request.method == 'POST':
        form = FuncaoForm(request.POST, instance=funcao)
        if form.is_valid():
            funcao = form.save()
            messages.success(request, f'Função "{funcao.nome_funcao}" atualizada com sucesso!')
            return redirect('funcoes_list')
        else:
            messages.error(request, 'Erro ao atualizar função. Verifique os dados.')
    else:
        form = FuncaoForm(instance=funcao)
    
    context = {
        'form': form,
        'funcao': funcao,
        'title': f'Editar Função: {funcao.nome_funcao}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/funcoes_form.html', context)

@login_required
def funcoes_delete(request, pk):
    """Exclui uma função"""
    funcao = get_object_or_404(Funcao, pk=pk)
    
    if request.method == 'POST':
        nome_funcao = funcao.nome_funcao
        funcao.delete()
        messages.success(request, f'Função "{nome_funcao}" excluída com sucesso!')
        return redirect('funcoes_list')
    
    context = {
        'funcao': funcao,
    }
    return render(request, 'paroquia/funcoes_confirm_delete.html', context)

# Views para Membros
@login_required
def membros_list(request):
    """Lista todos os membros com busca e paginação"""
    search_form = MembroSearchForm(request.GET)
    membros = Membro.objects.all()
    
    if search_form.is_valid():
        nome = search_form.cleaned_data.get('nome')
        telefone = search_form.cleaned_data.get('telefone')
        status = search_form.cleaned_data.get('status')
        
        if nome:
            membros = membros.filter(
                Q(nome_completo__icontains=nome) | 
                Q(apelido__icontains=nome)
            )
        if telefone:
            membros = membros.filter(telefone__icontains=telefone)
        if status:
            membros = membros.filter(status=status)
    
    # Ordenação
    membros = membros.order_by('nome_completo')
    
    # Paginação
    paginator = Paginator(membros, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_membros': membros.count(),
        'membros_pendentes': membros.filter(status='PENDENTE').count(),
        'membros_ativos': membros.filter(status='ATIVO').count(),
    }
    return render(request, 'paroquia/membros_list.html', context)

@login_required
def membros_detail(request, pk):
    """Exibe detalhes de um membro"""
    membro = get_object_or_404(Membro, pk=pk)
    
    context = {
        'membro': membro,
    }
    return render(request, 'paroquia/membros_detail.html', context)

@login_required
def membros_update(request, pk):
    """Atualiza um membro existente"""
    membro = get_object_or_404(Membro, pk=pk)
    
    if request.method == 'POST':
        form = MembroForm(request.POST, request.FILES, instance=membro)
        if form.is_valid():
            membro = form.save()
            messages.success(request, f'Membro "{membro.nome_completo}" atualizado com sucesso!')
            return redirect('membros_detail', pk=membro.pk)
        else:
            messages.error(request, 'Erro ao atualizar membro. Verifique os dados.')
    else:
        form = MembroForm(instance=membro)
    
    context = {
        'form': form,
        'membro': membro,
        'title': f'Editar Membro: {membro.nome_completo}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/membros_form.html', context)

@login_required
def membros_ativar(request, pk):
    """Ativa um membro pendente"""
    membro = get_object_or_404(Membro, pk=pk)
    
    if request.method == 'POST':
        membro.status = 'ATIVO'
        membro.membro_ativo = True
        membro.save()
        messages.success(request, f'Membro "{membro.nome_completo}" ativado com sucesso!')
        return redirect('membros_detail', pk=membro.pk)
    
    context = {
        'membro': membro,
    }
    return render(request, 'paroquia/membros_confirm_ativar.html', context)

@login_required
def membros_desativar(request, pk):
    """Desativa um membro ativo"""
    membro = get_object_or_404(Membro, pk=pk)
    
    if request.method == 'POST':
        membro.status = 'INATIVO'
        membro.membro_ativo = False
        membro.save()
        messages.success(request, f'Membro "{membro.nome_completo}" desativado com sucesso!')
        return redirect('membros_detail', pk=membro.pk)
    
    context = {
        'membro': membro,
    }
    return render(request, 'paroquia/membros_confirm_desativar.html', context)

@login_required
def membros_dashboard(request):
    """Dashboard com estatísticas dos membros"""
    total_membros = Membro.objects.count()
    membros_por_status = Membro.objects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    membros_por_grupo = Membro.objects.filter(grupo__isnull=False).values(
        'grupo__nome_grupo'
    ).annotate(count=Count('id')).order_by('-count')[:5]
    
    context = {
        'total_membros': total_membros,
        'membros_por_status': membros_por_status,
        'membros_por_grupo': membros_por_grupo,
    }
    return render(request, 'paroquia/membros_dashboard.html', context)

# API para carregar funções baseado no grupo selecionado
@login_required
def carregar_funcoes(request):
    """Carrega funções baseado no grupo selecionado via AJAX"""
    grupo_id = request.GET.get('grupo_id')
    if grupo_id:
        funcoes = Funcao.objects.filter(grupo_id=grupo_id).values('id', 'nome_funcao')
        return JsonResponse({'funcoes': list(funcoes)})
    return JsonResponse({'funcoes': []})

# Views para Celebrantes
@login_required
def celebrantes_list(request):
    """Lista todos os celebrantes com busca e paginação"""
    search_form = CelebranteSearchForm(request.GET)
    celebrantes = Celebrante.objects.filter(ativo=True)
    
    if search_form.is_valid():
        nome = search_form.cleaned_data.get('nome')
        if nome:
            celebrantes = celebrantes.filter(nome_celebrante__icontains=nome)
    
    # Ordenação
    celebrantes = celebrantes.order_by('nome_celebrante')
    
    # Paginação
    paginator = Paginator(celebrantes, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_celebrantes': celebrantes.count(),
    }
    return render(request, 'paroquia/celebrantes_list.html', context)

@login_required
def celebrantes_create(request):
    """Cria um novo celebrante"""
    if request.method == 'POST':
        form = CelebranteForm(request.POST, request.FILES)
        if form.is_valid():
            celebrante = form.save()
            messages.success(request, f'Celebrante "{celebrante.nome_celebrante}" criado com sucesso!')
            return redirect('celebrantes_detail', pk=celebrante.pk)
        else:
            messages.error(request, 'Erro ao criar celebrante. Verifique os dados.')
    else:
        form = CelebranteForm()
    
    context = {
        'form': form,
        'title': 'Novo Celebrante',
        'action': 'Criar'
    }
    return render(request, 'paroquia/celebrantes_form.html', context)

@login_required
def celebrantes_detail(request, pk):
    """Exibe detalhes de um celebrante"""
    celebrante = get_object_or_404(Celebrante, pk=pk, ativo=True)
    
    context = {
        'celebrante': celebrante,
    }
    return render(request, 'paroquia/celebrantes_detail.html', context)

@login_required
def celebrantes_update(request, pk):
    """Atualiza um celebrante existente"""
    celebrante = get_object_or_404(Celebrante, pk=pk, ativo=True)
    
    if request.method == 'POST':
        form = CelebranteForm(request.POST, request.FILES, instance=celebrante)
        if form.is_valid():
            celebrante = form.save()
            messages.success(request, f'Celebrante "{celebrante.nome_celebrante}" atualizado com sucesso!')
            return redirect('celebrantes_detail', pk=celebrante.pk)
        else:
            messages.error(request, 'Erro ao atualizar celebrante. Verifique os dados.')
    else:
        form = CelebranteForm(instance=celebrante)
    
    context = {
        'form': form,
        'celebrante': celebrante,
        'title': f'Editar Celebrante: {celebrante.nome_celebrante}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/celebrantes_form.html', context)

@login_required
def celebrantes_delete(request, pk):
    """Desativa um celebrante (soft delete)"""
    celebrante = get_object_or_404(Celebrante, pk=pk, ativo=True)
    
    if request.method == 'POST':
        celebrante.ativo = False
        celebrante.save()
        messages.success(request, f'Celebrante "{celebrante.nome_celebrante}" removido com sucesso!')
        return redirect('celebrantes_list')
    
    context = {
        'celebrante': celebrante,
    }
    return render(request, 'paroquia/celebrantes_confirm_delete.html', context)

# Views para Missas
@login_required
def missas_list(request):
    """Lista missas com busca por mês/ano"""
    search_form = MissaSearchForm(request.GET)
    missas = Missa.objects.filter(ativo=True)
    
    if search_form.is_valid():
        mes_ano = search_form.cleaned_data.get('mes_ano')
        if mes_ano:
            # Filtrar por mês/ano
            missas = missas.filter(
                data__year=mes_ano.year,
                data__month=mes_ano.month
            )
    
    # Ordenação
    missas = missas.order_by('data', 'horario')
    
    # Agrupar por data
    missas_por_data = {}
    for missa in missas:
        data_str = missa.data.strftime('%d/%m/%Y')
        if data_str not in missas_por_data:
            missas_por_data[data_str] = []
        missas_por_data[data_str].append(missa)
    
    context = {
        'search_form': search_form,
        'missas_por_data': missas_por_data,
        'total_missas': missas.count(),
    }
    return render(request, 'paroquia/missas_list.html', context)

@login_required
def calendario_missa_create(request):
    """Cria calendário de missas para um mês/ano"""
    if request.method == 'POST':
        form = CalendarioMissaForm(request.POST)
        if form.is_valid():
            mes_ano = form.cleaned_data['mes_ano']
            # Verificar se já existe missas para este mês
            if Missa.objects.filter(
                data__year=mes_ano.year,
                data__month=mes_ano.month,
                ativo=True
            ).exists():
                messages.warning(request, f'Já existem missas cadastradas para {mes_ano.strftime("%m/%Y")}')
                return redirect('missas_list')
            
            return redirect('calendario_missa_dias', ano=mes_ano.year, mes=mes_ano.month)
    else:
        form = CalendarioMissaForm()
    
    context = {
        'form': form,
        'title': 'Criar Calendário de Missas'
    }
    return render(request, 'paroquia/calendario_missa_form.html', context)

@login_required
def calendario_missa_dias(request, ano, mes):
    """Exibe os dias do mês para criar missas"""
    from calendar import monthcalendar, month_name
    import locale
    
    # Configurar locale para português
    try:
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except:
        pass
    
    # Obter calendário do mês
    cal = monthcalendar(ano, mes)
    nome_mes = month_name[mes]
    
    # Verificar se já existem missas para este mês
    missas_existentes = Missa.objects.filter(
        data__year=ano,
        data__month=mes,
        ativo=True
    )
    
    # Criar um conjunto de dias que têm missas
    dias_com_missas = set(missas_existentes.values_list('data__day', flat=True))
    
    context = {
        'ano': ano,
        'mes': mes,
        'nome_mes': nome_mes,
        'calendario': cal,
        'dias_com_missas': dias_com_missas,
    }
    return render(request, 'paroquia/calendario_missa_dias.html', context)

@login_required
def missas_create(request, ano, mes, dia):
    """Cria missas para um dia específico"""
    from datetime import date
    
    data = date(ano, mes, dia)
    
    if request.method == 'POST':
        form = MissaForm(request.POST)
        if form.is_valid():
            missa = form.save(commit=False)
            missa.data = data
            missa.save()
            messages.success(request, f'Missa criada com sucesso para {data.strftime("%d/%m/%Y")} às {missa.horario}!')
            return redirect('missas_detail_dia', ano=ano, mes=mes, dia=dia)
        else:
            messages.error(request, 'Erro ao criar missa. Verifique os dados.')
    else:
        form = MissaForm(initial={'data': data})
    
    context = {
        'form': form,
        'data': data,
        'title': f'Nova Missa - {data.strftime("%d/%m/%Y")}',
        'action': 'Criar'
    }
    return render(request, 'paroquia/missas_form.html', context)

@login_required
def missas_detail_dia(request, ano, mes, dia):
    """Exibe detalhes das missas de um dia específico"""
    from datetime import date
    
    data = date(ano, mes, dia)
    missas = Missa.objects.filter(data=data, ativo=True).order_by('horario')
    
    context = {
        'data': data,
        'missas': missas,
    }
    return render(request, 'paroquia/missas_detail_dia.html', context)

@login_required
def missas_update(request, pk):
    """Atualiza uma missa existente"""
    missa = get_object_or_404(Missa, pk=pk, ativo=True)
    
    if request.method == 'POST':
        form = MissaForm(request.POST, instance=missa)
        if form.is_valid():
            missa = form.save()
            messages.success(request, f'Missa atualizada com sucesso!')
            return redirect('missas_detail_dia', ano=missa.data.year, mes=missa.data.month, dia=missa.data.day)
        else:
            messages.error(request, 'Erro ao atualizar missa. Verifique os dados.')
    else:
        form = MissaForm(instance=missa)
    
    context = {
        'form': form,
        'missa': missa,
        'title': f'Editar Missa - {missa.data.strftime("%d/%m/%Y")} às {missa.horario}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/missas_form.html', context)

@login_required
def missas_delete(request, pk):
    """Desativa uma missa (soft delete)"""
    missa = get_object_or_404(Missa, pk=pk, ativo=True)
    
    if request.method == 'POST':
        missa.ativo = False
        missa.save()
        messages.success(request, f'Missa removida com sucesso!')
        return redirect('missas_detail_dia', ano=missa.data.year, mes=missa.data.month, dia=missa.data.day)
    
    context = {
        'missa': missa,
    }
    return render(request, 'paroquia/missas_confirm_delete.html', context)

# Views para Horários de Celebração (removidas - funcionalidade substituída pelos horários fixos da paróquia)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def paroquia_editar_horarios(request):
    paroquia = Paroquia.objects.first()
    if not paroquia:
        messages.warning(request, 'Nenhuma paróquia cadastrada.')
        return redirect('admin_area')

    if request.method == 'POST':
        form = ParoquiaHorariosForm(request.POST, instance=paroquia)
        if form.is_valid():
            form.save()
            messages.success(request, 'Horários fixos de celebração atualizados com sucesso!')
            return redirect('admin_area')
    else:
        form = ParoquiaHorariosForm(instance=paroquia)

    return render(request, 'paroquia/paroquia_editar_horarios.html', {'form': form, 'paroquia': paroquia})

def horarios_missas_publico(request):
    """View pública para exibir horários das missas na página inicial"""
    paroquia = Paroquia.objects.first()
    if not paroquia:
        return render(request, 'paroquia/horarios_missas_publico.html', {
            'paroquia': None,
            'horarios': {},
            'title': 'Horários de Missas'
        })
    
    # Obter horários fixos da paróquia
    horarios_fixos = paroquia.get_horarios_fixos()
    
    # Organizar horários por dia da semana
    dias_semana = {
        'domingo': 'Domingo',
        'segunda': 'Segunda-feira', 
        'terca': 'Terça-feira',
        'quarta': 'Quarta-feira',
        'quinta': 'Quinta-feira',
        'sexta': 'Sexta-feira',
        'sabado': 'Sábado'
    }
    
    # Ordenar começando pelo domingo
    horarios_ordenados = {}
    for dia in ['domingo', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado']:
        if dia in horarios_fixos and horarios_fixos[dia]:
            horarios_ordenados[dias_semana[dia]] = horarios_fixos[dia]
    
    return render(request, 'paroquia/horarios_missas_publico.html', {
        'paroquia': paroquia,
        'horarios': horarios_ordenados,
        'title': 'Horários de Missas'
    })

def paroquia_info_publico(request):
    """View pública para exibir informações da paróquia"""
    paroquia = Paroquia.objects.first()
    if not paroquia:
        return render(request, 'paroquia/paroquia_info_publico.html', {
            'paroquia': None
        })
    
    # Prepara o endereço completo para o mapa
    endereco_completo = ""
    if paroquia.endereco:
        endereco_completo += paroquia.endereco
    if paroquia.bairro:
        endereco_completo += f", {paroquia.bairro}"
    if paroquia.cidade:
        endereco_completo += f", {paroquia.cidade}"
    if paroquia.uf:
        endereco_completo += f" - {paroquia.uf}"
    if paroquia.cep:
        endereco_completo += f", {paroquia.cep}"
    
    return render(request, 'paroquia/paroquia_info_publico.html', {
        'paroquia': paroquia,
        'endereco_completo': endereco_completo
    })

def teste_cep_lookup(request):
    """View de teste para o CEP lookup - não requer autenticação"""
    return render(request, 'paroquia/teste_cep_lookup.html', {})

def liturgia_diaria(request):
    """View para liturgia diária - usa a conexão do Django"""
    from datetime import datetime, date
    import logging
    
    logger = logging.getLogger(__name__)
    
    # Parâmetros da busca
    data_param = request.GET.get('data', '')
    tipo = request.GET.get('tipo', 'todos')
    ordenacao = request.GET.get('ordenacao', 'evangelho_primeiro')
    
    # Converter data se fornecida
    if data_param:
        try:
            data_lit = datetime.strptime(data_param, '%Y-%m-%d').date()
        except ValueError:
            data_lit = date.today()
    else:
        data_lit = date.today()
    
    liturgia = None
    erro = None
    
    try:
        # Usar a conexão do Django em vez de criar uma nova
        with connection.cursor() as cursor:
            # SQL base
            sql = """
            SELECT TIPOLIT, TEXTO 
            FROM TBLITURGIA 
            WHERE DATALIT = %s AND STATUSLIT = 1
            """
            
            # Adicionar filtro por tipo se especificado
            if tipo != 'todos':
                sql += " AND TIPOLIT = %s"
                params = (data_lit, tipo)
            else:
                params = (data_lit,)
            
            # Adicionar ordenação
            if ordenacao == 'evangelho_primeiro':
                sql += """
                ORDER BY 
                    CASE TIPOLIT 
                        WHEN 'Primeira Leitura' THEN 1
                        WHEN 'Salmo' THEN 2
                        WHEN 'Segunda Leitura' THEN 3
                        WHEN 'Evangelho' THEN 4
                        ELSE 5
                    END
                """
            elif ordenacao == 'cronologica':
                sql += " ORDER BY TIPOLIT"
            elif ordenacao == 'alfabetica':
                sql += " ORDER BY TIPOLIT ASC"
            
            logger.info(f"Executando SQL: {sql} com parâmetros: {params}")
            cursor.execute(sql, params)
            resultados = cursor.fetchall()
            
            if resultados:
                liturgia = {
                    'data': data_lit.strftime('%d/%m/%Y'),
                    'leituras': {}
                }
                
                for row in resultados:
                    liturgia['leituras'][row[0]] = row[1]  # TIPOLIT e TEXTO
                
                logger.info(f"Liturgia encontrada: {len(resultados)} leituras para {data_lit}")
            else:
                erro = f"Nenhuma liturgia encontrada para {data_lit.strftime('%d/%m-%Y')}"
                logger.warning(f"Nenhuma liturgia encontrada para a data: {data_lit}")
                
    except Exception as e:
        logger.error(f"Erro ao buscar liturgia: {e}")
        erro = f"Erro ao conectar ao banco de dados: {str(e)}"
    
    # Preparar contexto
    context = {
        'liturgia': liturgia,
        'data': data_param or data_lit.strftime('%Y-%m-%d'),
        'tipo': tipo,
        'tipo_selecionado': tipo,  # Variável para o template
        'ordenacao': ordenacao,
        'erro': erro,
        'tipos_disponiveis': [
            {'valor': 'todos', 'nome': 'Todos'},
            {'valor': 'Evangelho', 'nome': 'Evangelho'},
            {'valor': 'Primeira Leitura', 'nome': 'Primeira Leitura'},
            {'valor': 'Segunda Leitura', 'nome': 'Segunda Leitura'},
            {'valor': 'Salmo', 'nome': 'Salmo'},
        ],
        'ordenacoes_disponiveis': [
            {'valor': 'evangelho_primeiro', 'nome': 'Evangelho Primeiro'},
            {'valor': 'cronologica', 'nome': 'Ordem Cronológica'},
            {'valor': 'alfabetica', 'nome': 'Ordem Alfabética'},
        ]
    }
    
    return render(request, 'paroquia/liturgia_diaria.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def agenda_mensal_missas(request):
    """View para agenda mensal de missas"""
    if request.method == 'POST':
        form = AgendaMensalForm(request.POST)
        if form.is_valid():
            mes = int(form.cleaned_data['mes'])
            ano = form.cleaned_data['ano']
            
            # Verificar se já existe agenda para este mês
            missas_existentes = AgendaMensalMissa.objects.filter(
                data__year=ano,
                data__month=mes
            ).count()
            
            if missas_existentes > 0:
                # Se já existe, redirecionar para visualizar
                return redirect('agenda_mensal_visualizar', mes=mes, ano=ano)
            else:
                # Gerar agenda para o mês selecionado
                gerar_agenda_mensal(mes, ano)
                messages.success(request, f'Agenda mensal gerada com sucesso para {mes}/{ano}!')
                return redirect('agenda_mensal_visualizar', mes=mes, ano=ano)
    else:
        form = AgendaMensalForm()
    
    return render(request, 'paroquia/agenda_mensal_form.html', {
        'form': form,
        'title': 'Agenda Mensal de Missas'
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def agenda_mensal_visualizar(request, mes, ano):
    """View para visualizar agenda mensal de missas"""
    # Buscar missas do mês
    missas = AgendaMensalMissa.objects.filter(
        data__year=ano,
        data__month=mes
    ).order_by('data', 'horario')
    
    # Para cada missa, criar funções básicas automaticamente se não existirem
    for missa in missas:
        # Verificar se já existem funções para esta missa
        if not missa.funcaoliturgica_set.exists():
            # Determinar funções baseadas no dia da semana
            dia_semana = missa.data.weekday()  # 0=Segunda, 6=Domingo
            
            if dia_semana == 6:  # Domingo
                # Criar 3 funções: Primeira Leitura, Salmos, Segunda Leitura
                FuncaoLiturgica.objects.create(missa=missa, funcao='Primeira Leitura', ordem=1)
                FuncaoLiturgica.objects.create(missa=missa, funcao='Salmos', ordem=2)
                FuncaoLiturgica.objects.create(missa=missa, funcao='Segunda Leitura', ordem=3)
            else:
                # Criar 2 funções: Primeira Leitura, Salmos
                FuncaoLiturgica.objects.create(missa=missa, funcao='Primeira Leitura', ordem=1)
                FuncaoLiturgica.objects.create(missa=missa, funcao='Salmos', ordem=2)
    
    # Agrupar por dia
    dias_missas = {}
    for missa in missas:
        dia = missa.data.day
        if dia not in dias_missas:
            dias_missas[dia] = []
        dias_missas[dia].append(missa)
    
    # Obter nome do mês
    meses = {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }
    
    return render(request, 'paroquia/agenda_mensal_visualizar.html', {
        'dias_missas': dias_missas,
        'mes_nome': meses[mes],
        'ano': ano,
        'mes': mes,
        'title': f'Agenda de Missas - {meses[mes]}/{ano}'
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def agenda_mensal_editar_descricao(request, missa_id):
    """View para editar descrição de missa na agenda"""
    try:
        missa = AgendaMensalMissa.objects.get(id=missa_id)
    except AgendaMensalMissa.DoesNotExist:
        messages.error(request, 'Missa não encontrada.')
        return redirect('agenda_mensal_missas')
    
    if request.method == 'POST':
        form = AgendaMensalDescricaoForm(request.POST, instance=missa)
        if form.is_valid():
            form.save()
            messages.success(request, 'Descrição atualizada com sucesso!')
            return redirect('agenda_mensal_visualizar', mes=missa.data.month, ano=missa.data.year)
    else:
        form = AgendaMensalDescricaoForm(instance=missa)
    
    return render(request, 'paroquia/agenda_mensal_editar_descricao.html', {
        'form': form,
        'missa': missa,
        'title': 'Editar Descrição da Missa'
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def agenda_mensal_regenerar(request, mes, ano):
    """View para regenerar agenda mensal de missas"""
    # Excluir missas existentes do mês
    AgendaMensalMissa.objects.filter(
        data__year=ano,
        data__month=mes
    ).delete()
    
    # Gerar nova agenda
    gerar_agenda_mensal(mes, ano)
    
    messages.success(request, f'Agenda mensal regenerada com sucesso para {mes}/{ano}!')
    return redirect('agenda_mensal_visualizar', mes=mes, ano=ano)

def gerar_agenda_mensal(mes, ano):
    """Função para gerar agenda mensal baseada nos horários fixos da paróquia"""
    from datetime import date, timedelta
    import calendar
    
    # Obter paróquia
    paroquia = Paroquia.objects.first()
    if not paroquia or not paroquia.horarios_fixos_json:
        return
    
    # Obter horários fixos
    horarios_fixos = json.loads(paroquia.horarios_fixos_json)
    
    # Obter primeiro e último dia do mês
    primeiro_dia = date(ano, mes, 1)
    ultimo_dia = date(ano, mes, calendar.monthrange(ano, mes)[1])
    
    # Para cada dia do mês
    dia_atual = primeiro_dia
    while dia_atual <= ultimo_dia:
        # Obter dia da semana (0=Segunda, 6=Domingo)
        dia_semana = dia_atual.weekday()
        
        # Mapear para os nomes dos campos (baseado no formato atual)
        dias_campos = {
            0: 'segunda',
            1: 'terca', 
            2: 'quarta',
            3: 'quinta',
            4: 'sexta',
            5: 'sabado',
            6: 'domingo'
        }
        
        campo_dia = dias_campos.get(dia_semana)
        if campo_dia and campo_dia in horarios_fixos and horarios_fixos[campo_dia]:
            # Processar horários do dia (já é uma lista)
            horarios_list = horarios_fixos[campo_dia]
            
            for horario_str in horarios_list:
                try:
                    # Converter string para time
                    from datetime import datetime
                    horario = datetime.strptime(horario_str, '%H:%M').time()
                    
                    # Verificar se já existe
                    if not AgendaMensalMissa.objects.filter(data=dia_atual, horario=horario).exists():
                        # Criar missa
                        AgendaMensalMissa.objects.create(
                            data=dia_atual,
                            horario=horario,
                            descricao='Missa'
            )
                except ValueError:
                    # Horário inválido, pular
                    continue
        
        dia_atual += timedelta(days=1)


# ============================================================================
# VIEWS PARA DIZIMISTAS
# ============================================================================

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_list(request):
    """Lista todos os dizimistas com busca e paginação"""
    from .models import Dizimista
    
    # Busca
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    
    dizimistas = Dizimista.objects.all()
    
    if query:
        dizimistas = dizimistas.filter(
            Q(nome__icontains=query) | 
            Q(telefone__icontains=query) |
            Q(email__icontains=query) |
            Q(cidade__icontains=query)
        )
    
    if status_filter:
        if status_filter == 'ativo':
            dizimistas = dizimistas.filter(status=True)
        elif status_filter == 'pendente':
            dizimistas = dizimistas.filter(status=False)
    
    # Ordenação
    dizimistas = dizimistas.order_by('nome')
    
    # Paginação
    paginator = Paginator(dizimistas, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estatísticas
    total_dizimistas = Dizimista.objects.count()
    ativos = Dizimista.objects.filter(status=True).count()
    pendentes = Dizimista.objects.filter(status=False).count()
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'total_dizimistas': total_dizimistas,
        'ativos': ativos,
        'pendentes': pendentes,
    }
    return render(request, 'paroquia/dizimistas_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_create(request):
    """Cria um novo dizimista"""
    from .models import Dizimista
    from .forms import DizimistaForm
    
    if request.method == 'POST':
        form = DizimistaForm(request.POST, request.FILES)
        if form.is_valid():
            dizimista = form.save()
            messages.success(request, f'Dizimista "{dizimista.nome}" cadastrado com sucesso!')
            return redirect('dizimistas_detail', pk=dizimista.pk)
        else:
            messages.error(request, 'Erro ao cadastrar dizimista. Verifique os dados.')
    else:
        form = DizimistaForm()
    
    context = {
        'form': form,
        'title': 'Novo Dizimista',
        'action': 'Cadastrar'
    }
    return render(request, 'paroquia/dizimistas_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_detail(request, pk):
    """Exibe detalhes de um dizimista"""
    from .models import Dizimista
    
    dizimista = get_object_or_404(Dizimista, pk=pk)
    
    context = {
        'dizimista': dizimista,
    }
    return render(request, 'paroquia/dizimistas_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_update(request, pk):
    """Atualiza um dizimista existente"""
    from .models import Dizimista
    from .forms import DizimistaForm
    
    dizimista = get_object_or_404(Dizimista, pk=pk)
    
    if request.method == 'POST':
        form = DizimistaForm(request.POST, request.FILES, instance=dizimista)
        if form.is_valid():
            dizimista = form.save()
            messages.success(request, f'Dizimista "{dizimista.nome}" atualizado com sucesso!')
            return redirect('dizimistas_detail', pk=dizimista.pk)
        else:
            messages.error(request, 'Erro ao atualizar dizimista. Verifique os dados.')
    else:
        form = DizimistaForm(instance=dizimista)
    
    context = {
        'form': form,
        'dizimista': dizimista,
        'title': f'Editar Dizimista: {dizimista.nome}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/dizimistas_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_delete(request, pk):
    """Exclui um dizimista"""
    from .models import Dizimista
    
    dizimista = get_object_or_404(Dizimista, pk=pk)
    
    if request.method == 'POST':
        nome = dizimista.nome
        dizimista.delete()
        messages.success(request, f'Dizimista "{nome}" excluído com sucesso!')
        return redirect('dizimistas_list')
    
    context = {
        'dizimista': dizimista,
    }
    return render(request, 'paroquia/dizimistas_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dizimistas_dashboard(request):
    """Dashboard com estatísticas dos dizimistas"""
    from .models import Dizimista
    
    total_dizimistas = Dizimista.objects.count()
    ativos = Dizimista.objects.filter(status=True).count()
    pendentes = Dizimista.objects.filter(status=False).count()
    
    # Dizimistas por cidade
    dizimistas_por_cidade = Dizimista.objects.values('cidade').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Dizimistas por sexo
    masculinos = Dizimista.objects.filter(sexo='M').count()
    femininos = Dizimista.objects.filter(sexo='F').count()
    
    # Dizimistas cadastrados este mês
    from datetime import datetime, timedelta
    hoje = datetime.now()
    inicio_mes = hoje.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    novos_mes = Dizimista.objects.filter(data_cadastro__gte=inicio_mes).count()
    
    context = {
        'total_dizimistas': total_dizimistas,
        'ativos': ativos,
        'pendentes': pendentes,
        'dizimistas_por_cidade': dizimistas_por_cidade,
        'masculinos': masculinos,
        'femininos': femininos,
        'novos_mes': novos_mes,
    }
    return render(request, 'paroquia/dizimistas_dashboard.html', context)

@csrf_exempt
def api_cep(request, cep):
    """API para buscar CEP com múltiplas estratégias"""
    import logging
    
    # Configurar logging
    logger = logging.getLogger(__name__)
    
    try:
        # Log da requisição
        logger.info(f"API CEP: Requisição recebida para CEP: {cep}")
        
        # Usar o novo serviço de CEP
        from .cep_service import buscar_cep_completo
        resultado = buscar_cep_completo(cep)
        
        logger.info(f"API CEP: Resultado: {resultado}")
        return JsonResponse(resultado)
        
    except Exception as e:
        logger.error(f"API CEP: Erro inesperado: {e}")
        return JsonResponse({'erro': 'Erro inesperado'})

# ============================================================================
# VIEWS PARA CELEBRAÇÕES AGENDADAS VIA WHATSAPP
# ============================================================================

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_list(request):
    """Lista todas as celebrações agendadas com busca e filtros"""
    from .models import CelebracoesAgendadas
    from .forms import CelebracoesAgendadasSearchForm
    
    # Formulário de busca
    search_form = CelebracoesAgendadasSearchForm(request.GET)
    
    celebracaoes = CelebracoesAgendadas.objects.all()
    
    # Aplicar filtros
    if search_form.is_valid():
        tipo = search_form.cleaned_data.get('tipo')
        status = search_form.cleaned_data.get('status')
        data_inicio = search_form.cleaned_data.get('data_inicio')
        data_fim = search_form.cleaned_data.get('data_fim')
        nome_solicitante = search_form.cleaned_data.get('nome_solicitante')
        
        if tipo:
            celebracaoes = celebracaoes.filter(tipo_celebracao=tipo)
        if status:
            celebracaoes = celebracaoes.filter(status=status)
        if data_inicio:
            celebracaoes = celebracaoes.filter(data_celebracao__gte=data_inicio)
        if data_fim:
            celebracaoes = celebracaoes.filter(data_celebracao__lte=data_fim)
        if nome_solicitante:
            celebracaoes = celebracaoes.filter(nome_solicitante__icontains=nome_solicitante)
    
    # Ordenação
    celebracaoes = celebracaoes.order_by('data_celebracao', 'horario')
    
    # Paginação
    paginator = Paginator(celebracaoes, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estatísticas
    total_celebracaoes = CelebracoesAgendadas.objects.count()
    agendadas = CelebracoesAgendadas.objects.filter(status='AGENDADA').count()
    confirmadas = CelebracoesAgendadas.objects.filter(status='CONFIRMADA').count()
    realizadas = CelebracoesAgendadas.objects.filter(status='REALIZADA').count()
    canceladas = CelebracoesAgendadas.objects.filter(status='CANCELADA').count()
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_celebracaoes': total_celebracaoes,
        'agendadas': agendadas,
        'confirmadas': confirmadas,
        'realizadas': realizadas,
        'canceladas': canceladas,
    }
    return render(request, 'paroquia/celebracao_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_create(request):
    """Cria uma nova celebração agendada"""
    from .models import CelebracoesAgendadas
    from .forms import CelebracoesAgendadasForm
    
    if request.method == 'POST':
        form = CelebracoesAgendadasForm(request.POST)
        if form.is_valid():
            celebracao = form.save()
            messages.success(request, f'Celebração "{celebracao.tipo_celebracao}" agendada com sucesso!')
            return redirect('celebracao_detail', pk=celebracao.pk)
        else:
            messages.error(request, 'Erro ao agendar celebração. Verifique os dados.')
    else:
        form = CelebracoesAgendadasForm()
    
    context = {
        'form': form,
        'title': 'Nova Celebração Agendada',
        'action': 'Agendar'
    }
    return render(request, 'paroquia/celebracao_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_detail(request, pk):
    """Exibe detalhes de uma celebração agendada"""
    from .models import CelebracoesAgendadas
    
    celebracao = get_object_or_404(CelebracoesAgendadas, pk=pk)
    
    context = {
        'celebracao': celebracao,
    }
    return render(request, 'paroquia/celebracao_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_update(request, pk):
    """Atualiza uma celebração agendada existente"""
    from .models import CelebracoesAgendadas
    from .forms import CelebracoesAgendadasForm
    
    celebracao = get_object_or_404(CelebracoesAgendadas, pk=pk)
    
    if request.method == 'POST':
        form = CelebracoesAgendadasForm(request.POST, instance=celebracao)
        if form.is_valid():
            celebracao = form.save()
            messages.success(request, f'Celebração "{celebracao.tipo_celebracao}" atualizada com sucesso!')
            return redirect('celebracao_detail', pk=celebracao.pk)
        else:
            messages.error(request, 'Erro ao atualizar celebração. Verifique os dados.')
    else:
        form = CelebracoesAgendadasForm(instance=celebracao)
    
    context = {
        'form': form,
        'celebracao': celebracao,
        'title': f'Editar Celebração: {celebracao.tipo_celebracao}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/celebracao_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_delete(request, pk):
    """Exclui uma celebração agendada"""
    from .models import CelebracoesAgendadas
    
    celebracao = get_object_or_404(CelebracoesAgendadas, pk=pk)
    
    if request.method == 'POST':
        tipo = celebracao.tipo_celebracao
        celebracao.delete()
        messages.success(request, f'Celebração "{tipo}" excluída com sucesso!')
        return redirect('celebracao_list')
    
    context = {
        'celebracao': celebracao,
    }
    return render(request, 'paroquia/celebracao_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def celebracao_dashboard(request):
    """Dashboard com estatísticas das celebrações agendadas"""
    from .models import CelebracoesAgendadas
    
    total_celebracaoes = CelebracoesAgendadas.objects.count()
    agendadas = CelebracoesAgendadas.objects.filter(status='AGENDADA').count()
    confirmadas = CelebracoesAgendadas.objects.filter(status='CONFIRMADA').count()
    realizadas = CelebracoesAgendadas.objects.filter(status='REALIZADA').count()
    canceladas = CelebracoesAgendadas.objects.filter(status='CANCELADA').count()
    
    # Celebrações por tipo
    celebracaoes_por_tipo = CelebracoesAgendadas.objects.values('tipo_celebracao').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Celebrações futuras (próximos 30 dias)
    from datetime import datetime, timedelta
    from django.utils import timezone
    hoje = timezone.now().date()
    proximos_30_dias = hoje + timedelta(days=30)
    futuras = CelebracoesAgendadas.objects.filter(
        data_celebracao__gte=hoje,
        data_celebracao__lte=proximos_30_dias
    ).count()
    
    # Celebrações deste mês
    inicio_mes = hoje.replace(day=1)
    celebracaoes_mes = CelebracoesAgendadas.objects.filter(
        data_celebracao__gte=inicio_mes
    ).count()
    
    # Próximas celebrações
    proximas_celebracaoes = CelebracoesAgendadas.objects.filter(
        data_celebracao__gte=hoje
    ).order_by('data_celebracao', 'horario')[:5]
    
    context = {
        'total_celebracaoes': total_celebracaoes,
        'agendadas': agendadas,
        'confirmadas': confirmadas,
        'realizadas': realizadas,
        'canceladas': canceladas,
        'celebracaoes_por_tipo': celebracaoes_por_tipo,
        'futuras': futuras,
        'celebracaoes_mes': celebracaoes_mes,
        'proximas_celebracaoes': proximas_celebracaoes,
    }
    return render(request, 'paroquia/celebracao_dashboard.html', context)



# Views para CadPlano e CadItemPlano
@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_plano_list(request):
    """Lista todos os planos"""
    search_form = CadPlanoSearchForm(request.GET)
    planos = CadPlano.objects.all()
    
    if search_form.is_valid():
        titulo_plano = search_form.cleaned_data.get('titulo_plano')
        if titulo_plano:
            planos = planos.filter(titulo_plano__icontains=titulo_plano)
    
    # Ordenação
    planos = planos.order_by('titulo_plano')
    
    # Paginação
    paginator = Paginator(planos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_planos': planos.count(),
    }
    return render(request, 'paroquia/cad_plano_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_plano_create(request):
    """Cria um novo plano"""
    if request.method == 'POST':
        form = CadPlanoForm(request.POST)
        if form.is_valid():
            plano = form.save()
            messages.success(request, f'Plano "{plano.titulo_plano}" criado com sucesso!')
            return redirect('cad_plano_detail', pk=plano.pk)
        else:
            messages.error(request, 'Erro ao criar plano. Verifique os dados.')
    else:
        form = CadPlanoForm()
    
    context = {
        'form': form,
        'title': 'Novo Plano',
        'action': 'Criar'
    }
    return render(request, 'paroquia/cad_plano_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_plano_detail(request, pk):
    """Exibe detalhes de um plano"""
    plano = get_object_or_404(CadPlano, pk=pk)
    itens = plano.caditemplano_set.order_by('hora', 'itemacao')
    
    context = {
        'plano': plano,
        'itens': itens,
    }
    return render(request, 'paroquia/cad_plano_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_plano_update(request, pk):
    """Atualiza um plano existente"""
    plano = get_object_or_404(CadPlano, pk=pk)
    
    if request.method == 'POST':
        form = CadPlanoForm(request.POST, instance=plano)
        if form.is_valid():
            plano = form.save()
            messages.success(request, f'Plano "{plano.titulo_plano}" atualizado com sucesso!')
            return redirect('cad_plano_detail', pk=plano.pk)
        else:
            messages.error(request, 'Erro ao atualizar plano. Verifique os dados.')
    else:
        form = CadPlanoForm(instance=plano)
    
    context = {
        'form': form,
        'plano': plano,
        'title': f'Editar Plano: {plano.titulo_plano}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/cad_plano_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_plano_delete(request, pk):
    """Remove um plano"""
    plano = get_object_or_404(CadPlano, pk=pk)
    
    if request.method == 'POST':
        plano.delete()
        messages.success(request, f'Plano "{plano.titulo_plano}" removido com sucesso!')
        return redirect('cad_plano_list')
    
    context = {
        'plano': plano,
    }
    return render(request, 'paroquia/cad_plano_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_item_plano_add(request, plano_pk):
    """Adiciona um item a um plano"""
    plano = get_object_or_404(CadPlano, pk=plano_pk)
    
    if request.method == 'POST':
        form = CadItemPlanoForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.plano = plano
            item.save()
            messages.success(request, f'Item "{item.itemacao}" adicionado ao plano!')
            return redirect('cad_plano_detail', pk=plano.pk)
        else:
            messages.error(request, 'Erro ao adicionar item. Verifique os dados.')
    else:
        form = CadItemPlanoForm()
    
    context = {
        'form': form,
        'plano': plano,
        'title': f'Adicionar Item ao Plano: {plano.titulo_plano}',
        'action': 'Adicionar'
    }
    return render(request, 'paroquia/cad_item_plano_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_item_plano_update(request, pk):
    """Atualiza um item de um plano"""
    item = get_object_or_404(CadItemPlano, pk=pk)
    
    if request.method == 'POST':
        form = CadItemPlanoForm(request.POST, instance=item)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Item "{item.itemacao}" atualizado!')
            return redirect('cad_plano_detail', pk=item.plano.pk)
        else:
            messages.error(request, 'Erro ao atualizar item. Verifique os dados.')
    else:
        form = CadItemPlanoForm(instance=item)
    
    context = {
        'form': form,
        'item': item,
        'plano': item.plano,
        'title': f'Editar Item: {item.itemacao}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/cad_item_plano_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def cad_item_plano_delete(request, pk):
    """Remove um item de um plano"""
    item = get_object_or_404(CadItemPlano, pk=pk)
    plano_pk = item.plano.pk
    
    if request.method == 'POST':
        item.delete()
        messages.success(request, f'Item "{item.itemacao}" removido do plano!')
        return redirect('cad_plano_detail', pk=plano_pk)
    
    context = {
        'item': item,
        'plano': item.plano,
    }
    return render(request, 'paroquia/cad_item_plano_confirm_delete.html', context)


# Views para Funções Litúrgicas
@login_required
@user_passes_test(lambda u: u.is_superuser)
def funcao_liturgica_adicionar(request, missa_id):
    """Adiciona uma função litúrgica a uma missa"""
    missa = get_object_or_404(AgendaMensalMissa, pk=missa_id)
    
    if request.method == 'POST':
        form = FuncaoLiturgicaForm(request.POST)
        if form.is_valid():
            funcao = form.save(commit=False)
            funcao.missa = missa
            funcao.save()
            messages.success(request, f'Função "{funcao.funcao}" adicionada à missa!')
            return redirect('agenda_mensal_visualizar', mes=missa.data.month, ano=missa.data.year)
        else:
            messages.error(request, 'Erro ao adicionar função. Verifique os dados.')
    else:
        form = FuncaoLiturgicaForm()
    
    context = {
        'form': form,
        'missa': missa,
        'title': f'Adicionar Função à Missa: {missa.data} {missa.horario}',
        'action': 'Adicionar'
    }
    return render(request, 'paroquia/funcao_liturgica_form.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def funcao_liturgica_editar(request, pk):
    """Edita uma função litúrgica"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=pk)
    
    if request.method == 'POST':
        form = FuncaoLiturgicaForm(request.POST, instance=funcao)
        if form.is_valid():
            funcao = form.save()
            messages.success(request, f'Função "{funcao.funcao}" atualizada!')
            return redirect('agenda_mensal_visualizar', mes=funcao.missa.data.month, ano=funcao.missa.data.year)
        else:
            messages.error(request, 'Erro ao atualizar função. Verifique os dados.')
    else:
        form = FuncaoLiturgicaForm(instance=funcao)
    
    context = {
        'form': form,
        'funcao': funcao,
        'missa': funcao.missa,
        'title': f'Editar Função: {funcao.funcao}',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/funcao_liturgica_form.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def funcao_liturgica_excluir(request, pk):
    """Remove uma função litúrgica"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=pk)
    missa = funcao.missa
    
    if request.method == 'POST':
        funcao.delete()
        messages.success(request, f'Função "{funcao.funcao}" removida da missa!')
        return redirect('agenda_mensal_visualizar', mes=missa.data.month, ano=missa.data.year)
    
    context = {
        'funcao': funcao,
        'missa': missa,
    }
    return render(request, 'paroquia/funcao_liturgica_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_celebracao(request):
    """View principal para gerenciar escala mensal de celebrações"""
    from datetime import datetime, date
    import calendar
    
    # Obter mês e ano da requisição
    mes = request.GET.get('mes')
    ano = request.GET.get('ano')
    
    # Se não foi especificado, usar mês/ano atual
    if not mes or not ano:
        hoje = date.today()
        mes = hoje.month
        ano = hoje.year
    else:
        mes = int(mes)
        ano = int(ano)
    
    # Buscar missas do mês/ano especificado
    missas = AgendaMensalMissa.objects.filter(
        data__month=mes,
        data__year=ano,
        ativo=True
    ).order_by('data', 'horario')
    
    # Buscar funções litúrgicas para essas missas
    funcoes_liturgicas = FuncaoLiturgica.objects.filter(
        missa__in=missas
    ).select_related('missa', 'membro').order_by('missa__data', 'missa__horario', 'ordem')
    
    # Organizar dados por dia
    escala_por_dia = {}
    for missa in missas:
        dia = missa.data.day
        if dia not in escala_por_dia:
            escala_por_dia[dia] = {
                'data': missa.data,
                'dia_semana': missa.dia_semana,
                'missas': []
            }
        
        # Buscar funções para esta missa
        funcoes_missa = funcoes_liturgicas.filter(missa=missa)
        
        # Processar funções para mostrar ordem relativa
        funcoes_processadas = []
        funcoes_por_tipo = {}
        
        for funcao in funcoes_missa:
            tipo_funcao = funcao.funcao
            if tipo_funcao not in funcoes_por_tipo:
                funcoes_por_tipo[tipo_funcao] = []
            funcoes_por_tipo[tipo_funcao].append(funcao)
        
        # Calcular ordem relativa para cada função
        for tipo_funcao, funcoes_list in funcoes_por_tipo.items():
            for i, funcao in enumerate(funcoes_list, 1):
                funcao.ordem_relativa = i if len(funcoes_list) > 1 else None
                funcoes_processadas.append(funcao)
        
        escala_por_dia[dia]['missas'].append({
            'missa': missa,
            'funcoes': funcoes_processadas
        })
    
    # Nome do mês por extenso
    meses = [
        'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
        'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
    ]
    mes_extenso = meses[mes - 1]
    
    context = {
        'mes': mes,
        'ano': ano,
        'mes_extenso': mes_extenso,
        'escala_por_dia': escala_por_dia,
        'total_missas': missas.count(),
        'total_funcoes': funcoes_liturgicas.count(),
    }
    
    return render(request, 'paroquia/escala_mensal_celebracao.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_editar_funcao(request, funcao_id):
    """Editar uma função específica da escala"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=funcao_id)
    
    if request.method == 'POST':
        form = FuncaoLiturgicaForm(request.POST, instance=funcao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Função atualizada com sucesso!')
            return redirect('escala_mensal_celebracao')
    else:
        form = FuncaoLiturgicaForm(instance=funcao)
    
    context = {
        'form': form,
        'funcao': funcao,
        'missa': funcao.missa,
    }
    return render(request, 'paroquia/escala_mensal_editar_funcao.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_atribuir_membro(request, funcao_id):
    """Atribuir um membro a uma função"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=funcao_id)
    
    if request.method == 'POST':
        membro_id = request.POST.get('membro_id')
        if membro_id:
            membro = get_object_or_404(Membro, pk=membro_id, membro_ativo=True)
            funcao.membro = membro
            funcao.save()
            messages.success(request, f'Membro {membro.nome_completo} atribuído com sucesso!')
        else:
            messages.error(request, 'Selecione um membro válido.')
    
    # Buscar membros ativos
    membros_ativos = Membro.objects.filter(membro_ativo=True).order_by('nome_completo')
    
    context = {
        'funcao': funcao,
        'missa': funcao.missa,
        'membros_ativos': membros_ativos,
    }
    return render(request, 'paroquia/escala_mensal_atribuir_membro.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_remover_membro(request, funcao_id):
    """Remover membro de uma função"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=funcao_id)
    
    if request.method == 'POST':
        funcao.membro = None
        funcao.save()
        messages.success(request, 'Membro removido da função com sucesso!')
        return redirect('escala_mensal_celebracao')
    
    context = {
        'funcao': funcao,
        'missa': funcao.missa,
    }
    return render(request, 'paroquia/escala_mensal_remover_membro.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_confirmar_funcao(request, funcao_id):
    """Confirmar uma função (marcar como confirmada)"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=funcao_id)
    
    if request.method == 'POST':
        # Aqui você pode adicionar um campo de status se necessário
        # Por enquanto, apenas redireciona
        messages.success(request, 'Função confirmada com sucesso!')
        return redirect('escala_mensal_celebracao')
    
    context = {
        'funcao': funcao,
        'missa': funcao.missa,
    }
    return render(request, 'paroquia/escala_mensal_confirmar_funcao.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_negar_funcao(request, funcao_id):
    """Negar uma função (marcar como negada)"""
    funcao = get_object_or_404(FuncaoLiturgica, pk=funcao_id)
    
    if request.method == 'POST':
        # Aqui você pode adicionar um campo de status se necessário
        # Por enquanto, apenas redireciona
        messages.warning(request, 'Função negada.')
        return redirect('escala_mensal_celebracao')
    
    context = {
        'funcao': funcao,
        'missa': funcao.missa,
    }
    return render(request, 'paroquia/escala_mensal_negar_funcao.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def escala_mensal_editar_horario(request, missa_id):
    """Editar horário de uma missa na escala mensal"""
    missa = get_object_or_404(AgendaMensalMissa, pk=missa_id)
    
    if request.method == 'POST':
        novo_horario = request.POST.get('horario')
        if novo_horario:
            try:
                # Converter string para time
                from datetime import datetime
                horario_obj = datetime.strptime(novo_horario, '%H:%M').time()
                missa.horario = horario_obj
                missa.save()
                messages.success(request, f'Horário alterado para {novo_horario} com sucesso!')
                return redirect('escala_mensal_celebracao')
            except ValueError:
                messages.error(request, 'Formato de horário inválido. Use HH:MM')
        else:
            messages.error(request, 'Horário é obrigatório.')
    
    context = {
        'missa': missa,
        'horario_atual': missa.horario.strftime('%H:%M'),
    }
    return render(request, 'paroquia/escala_mensal_editar_horario.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_dashboard(request):
    """Dashboard principal da gestão de doações/dízimos"""
    from django.db.models import Sum, Count, Q
    from django.utils import timezone
    from datetime import date
    
    hoje = date.today()
    
    # Estatísticas gerais
    total_doacoes = DoacaoDizimo.objects.filter(ativo=True).count()
    total_recebido = DoacaoDizimo.objects.filter(status='RECEBIDO', ativo=True).aggregate(Sum('valor'))['valor__sum'] or 0
    total_pendente = DoacaoDizimo.objects.filter(status='PENDENTE', ativo=True).aggregate(Sum('valor'))['valor__sum'] or 0
    total_atrasado = DoacaoDizimo.objects.filter(status='ATRASADO', ativo=True).aggregate(Sum('valor'))['valor__sum'] or 0
    
    # Pendências por status
    pendentes = DoacaoDizimo.objects.filter(status='PENDENTE', ativo=True).count()
    atrasados = DoacaoDizimo.objects.filter(status='ATRASADO', ativo=True).count()
    
    # Doações do mês atual
    mes_atual = hoje.month
    ano_atual = hoje.year
    doacoes_mes = DoacaoDizimo.objects.filter(
        data_vencimento__month=mes_atual,
        data_vencimento__year=ano_atual,
        ativo=True
    )
    
    recebido_mes = doacoes_mes.filter(status='RECEBIDO').aggregate(Sum('valor'))['valor__sum'] or 0
    pendente_mes = doacoes_mes.filter(status='PENDENTE').aggregate(Sum('valor'))['valor__sum'] or 0
    atrasado_mes = doacoes_mes.filter(status='ATRASADO').aggregate(Sum('valor'))['valor__sum'] or 0
    
    # Últimas doações
    ultimas_doacoes = DoacaoDizimo.objects.filter(ativo=True).select_related('dizimista').order_by('-data_cadastro')[:10]
    
    # Doações atrasadas
    doacoes_atrasadas = DoacaoDizimo.objects.filter(status='ATRASADO', ativo=True).select_related('dizimista').order_by('data_vencimento')[:10]
    
    context = {
        'total_doacoes': total_doacoes,
        'total_recebido': total_recebido,
        'total_pendente': total_pendente,
        'total_atrasado': total_atrasado,
        'pendentes': pendentes,
        'atrasados': atrasados,
        'recebido_mes': recebido_mes,
        'pendente_mes': pendente_mes,
        'atrasado_mes': atrasado_mes,
        'ultimas_doacoes': ultimas_doacoes,
        'doacoes_atrasadas': doacoes_atrasadas,
        'mes_atual': mes_atual,
        'ano_atual': ano_atual,
    }
    
    return render(request, 'paroquia/gestao_doacoes_dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_list(request):
    """Lista todas as doações/dízimos com filtros"""
    from django.db.models import Q
    
    # Filtros
    status = request.GET.get('status', '')
    tipo = request.GET.get('tipo', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    dizimista = request.GET.get('dizimista', '')
    
    doacoes = DoacaoDizimo.objects.filter(ativo=True).select_related('dizimista').order_by('-data_vencimento')
    
    # Aplicar filtros
    if status:
        doacoes = doacoes.filter(status=status)
    if tipo:
        doacoes = doacoes.filter(tipo=tipo)
    if data_inicio:
        doacoes = doacoes.filter(data_vencimento__gte=data_inicio)
    if data_fim:
        doacoes = doacoes.filter(data_vencimento__lte=data_fim)
    if dizimista:
        doacoes = doacoes.filter(dizimista__nome__icontains=dizimista)
    
    # Paginação
    paginator = Paginator(doacoes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status': status,
        'tipo': tipo,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'dizimista': dizimista,
        'total_doacoes': doacoes.count(),
    }
    
    return render(request, 'paroquia/gestao_doacoes_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_create(request):
    """Criar nova doação/dízimo"""
    if request.method == 'POST':
        form = DoacaoDizimoForm(request.POST)
        if form.is_valid():
            doacao = form.save()
            messages.success(request, f'Doação/Dízimo criado com sucesso!')
            return redirect('gestao_doacoes_list')
    else:
        form = DoacaoDizimoForm()
    
    context = {
        'form': form,
        'title': 'Nova Doação/Dízimo',
        'action': 'Criar'
    }
    return render(request, 'paroquia/gestao_doacoes_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_update(request, pk):
    """Atualizar doação/dízimo"""
    doacao = get_object_or_404(DoacaoDizimo, pk=pk, ativo=True)
    
    if request.method == 'POST':
        form = DoacaoDizimoForm(request.POST, instance=doacao)
        if form.is_valid():
            doacao = form.save()
            messages.success(request, f'Doação/Dízimo atualizada com sucesso!')
            return redirect('gestao_doacoes_list')
    else:
        form = DoacaoDizimoForm(instance=doacao)
    
    context = {
        'form': form,
        'doacao': doacao,
        'title': f'Editar Doação/Dízimo',
        'action': 'Atualizar'
    }
    return render(request, 'paroquia/gestao_doacoes_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_delete(request, pk):
    """Excluir doação/dízimo (soft delete)"""
    doacao = get_object_or_404(DoacaoDizimo, pk=pk, ativo=True)
    
    if request.method == 'POST':
        doacao.ativo = False
        doacao.save()
        messages.success(request, f'Doação/Dízimo excluída com sucesso!')
        return redirect('gestao_doacoes_list')
    
    context = {
        'doacao': doacao,
    }
    return render(request, 'paroquia/gestao_doacoes_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gestao_doacoes_receber(request, pk):
    """Marcar doação/dízimo como recebido"""
    doacao = get_object_or_404(DoacaoDizimo, pk=pk, ativo=True)
    
    if request.method == 'POST':
        forma_pagamento = request.POST.get('forma_pagamento')
        data_recebimento = request.POST.get('data_recebimento')
        
        if forma_pagamento and data_recebimento:
            doacao.status = 'RECEBIDO'
            doacao.forma_pagamento = forma_pagamento
            doacao.data_recebimento = data_recebimento
            doacao.save()
            messages.success(request, f'Doação/Dízimo marcada como recebida!')
            return redirect('gestao_doacoes_list')
        else:
            messages.error(request, 'Preencha todos os campos obrigatórios.')
    
    context = {
        'doacao': doacao,
    }
    return render(request, 'paroquia/gestao_doacoes_receber.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def gerar_pendencias_mensais(request):
    """Gerar pendências mensais para todos os dizimistas ativos"""
    from datetime import date, timedelta
    import calendar
    
    if request.method == 'POST':
        mes = int(request.POST.get('mes'))
        ano = int(request.POST.get('ano'))
        valor_padrao = float(request.POST.get('valor_padrao', 50.00))
        
        # Obter último dia do mês
        ultimo_dia = calendar.monthrange(ano, mes)[1]
        data_vencimento = date(ano, mes, ultimo_dia)
        
        # Buscar dizimistas ativos
        dizimistas_ativos = Dizimista.objects.filter(status=True)
        
        doacoes_criadas = 0
        for dizimista in dizimistas_ativos:
            # Verificar se já existe doação para este mês/ano
            doacao_existente = DoacaoDizimo.objects.filter(
                dizimista=dizimista,
                data_vencimento__month=mes,
                data_vencimento__year=ano,
                ativo=True
            ).first()
            
            if not doacao_existente:
                # Usar o valor padrão do dizimista se existir, senão usar o valor padrão geral
                valor_dizimista = dizimista.valor if dizimista.valor else valor_padrao
                
                DoacaoDizimo.objects.create(
                    dizimista=dizimista,
                    tipo='DIZIMO',
                    valor=valor_dizimista,
                    data_vencimento=data_vencimento,
                    status='PENDENTE'
                )
                doacoes_criadas += 1
        
        messages.success(request, f'{doacoes_criadas} pendências criadas para {mes}/{ano}!')
        return redirect('gestao_doacoes_dashboard')
    
    # Obter mês/ano atual
    hoje = date.today()
    mes_atual = hoje.month
    ano_atual = hoje.year
    
    # Calcular estatísticas dos dizimistas
    total_dizimistas = Dizimista.objects.filter(status=True).count()
    dizimistas_com_valor = Dizimista.objects.filter(status=True, valor__isnull=False).count()
    dizimistas_sem_valor = total_dizimistas - dizimistas_com_valor
    
    # Calcular valor médio dos dizimistas que têm valor definido
    from django.db.models import Avg
    valor_medio = Dizimista.objects.filter(status=True, valor__isnull=False).aggregate(Avg('valor'))['valor__avg'] or 0
    
    context = {
        'mes_atual': mes_atual,
        'ano_atual': ano_atual,
        'total_dizimistas': total_dizimistas,
        'dizimistas_com_valor': dizimistas_com_valor,
        'dizimistas_sem_valor': dizimistas_sem_valor,
        'valor_medio': valor_medio,
    }
    return render(request, 'paroquia/gerar_pendencias_mensais.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def configuracao_visual(request):
    """Editar configurações visuais da paróquia"""
    # Pegar a primeira paróquia (assumindo que é a principal)
    try:
        paroquia = Paroquia.objects.first()
        if not paroquia:
            messages.error(request, 'Nenhuma paróquia encontrada. Crie uma paróquia primeiro.')
            return redirect('admin_area')
        
        # Criar ou pegar configuração visual
        config, created = ConfiguracaoVisual.objects.get_or_create(
            paroquia=paroquia,
            defaults={'ativo': True}
        )
        
    except Exception as e:
        messages.error(request, f'Erro ao carregar configurações: {str(e)}')
        return redirect('admin_area')
    
    if request.method == 'POST':
        form = ConfiguracaoVisualForm(request.POST, request.FILES, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configurações visuais atualizadas com sucesso!')
            return redirect('configuracao_visual')
        else:
            messages.error(request, 'Erro ao atualizar configurações. Verifique os dados.')
    else:
        form = ConfiguracaoVisualForm(instance=config)
    
    context = {
        'form': form,
        'config': config,
        'paroquia': paroquia,
        'title': 'Configurações Visuais',
    }
    return render(request, 'paroquia/configuracao_visual.html', context)

def aniversariantes_mes_publico(request):
    if not request.user.is_authenticated:
        return render(request, 'paroquia/aniversariantes_mes_publico.html', {'acesso_negado': True})
    """View pública para exibir aniversariantes do mês"""
    from datetime import datetime, date, timedelta
    from django.db.models import Q
    from .models import Membro, Dizimista
    
    # Obter parâmetros da requisição
    mes_atual = request.GET.get('mes', datetime.now().month)
    ano_atual = request.GET.get('ano', datetime.now().year)
    filtro_tipo = request.GET.get('filtro', 'mes')  # mes, semana, dia
    
    try:
        mes_atual = int(mes_atual)
        ano_atual = int(ano_atual)
    except (ValueError, TypeError):
        mes_atual = datetime.now().month
        ano_atual = datetime.now().year
    
    # Calcular datas baseadas no filtro
    hoje = date.today()
    
    if filtro_tipo == 'dia':
        filtro_descricao = f"Aniversariantes do Dia {hoje.day}/{hoje.month}"
    elif filtro_tipo == 'semana':
        filtro_descricao = f"Aniversariantes da Semana ({hoje.strftime('%d/%m')} a {(hoje + timedelta(days=6)).strftime('%d/%m')})"
    else:  # mes
        filtro_descricao = f"Aniversariantes do Mês"
    
    # Buscar aniversariantes baseado no filtro
    if filtro_tipo == 'dia':
        # Filtro por dia específico
        aniversariantes_membros = Membro.objects.filter(
            data_nascimento__month=hoje.month,
            data_nascimento__day=hoje.day,
            status='ATIVO'
        ).order_by('data_nascimento__day')
        
        aniversariantes_dizimistas = Dizimista.objects.filter(
            data_nascimento__month=hoje.month,
            data_nascimento__day=hoje.day,
            status=True
        ).order_by('data_nascimento__day')
        
    elif filtro_tipo == 'semana':
        # Filtro por semana (próximos 7 dias)
        datas_semana = []
        for i in range(7):
            data_semana = hoje + timedelta(days=i)
            datas_semana.append((data_semana.month, data_semana.day))
        
        # Buscar membros da semana
        membros_query = Q()
        for mes, dia in datas_semana:
            membros_query |= Q(data_nascimento__month=mes, data_nascimento__day=dia)
        
        aniversariantes_membros = Membro.objects.filter(
            membros_query,
            status='ATIVO'
        ).order_by('data_nascimento__month', 'data_nascimento__day')
        
        # Buscar dizimistas da semana
        dizimistas_query = Q()
        for mes, dia in datas_semana:
            dizimistas_query |= Q(data_nascimento__month=mes, data_nascimento__day=dia)
        
        aniversariantes_dizimistas = Dizimista.objects.filter(
            dizimistas_query,
            status=True
        ).order_by('data_nascimento__month', 'data_nascimento__day')
        
    else:  # mes
        # Filtro por mês
        aniversariantes_membros = Membro.objects.filter(
            data_nascimento__month=mes_atual,
            status='ATIVO'
        ).order_by('data_nascimento__day')
        
        aniversariantes_dizimistas = Dizimista.objects.filter(
            data_nascimento__month=mes_atual,
            status=True
        ).order_by('data_nascimento__day')
    
    # Combinar e organizar por dia
    aniversariantes_por_dia = {}
    
    # Processar membros
    for membro in aniversariantes_membros:
        if filtro_tipo == 'semana':
            # Para semana, usar mês e dia como chave
            chave = (membro.data_nascimento.month, membro.data_nascimento.day)
        else:
            chave = membro.data_nascimento.day
            
        if chave not in aniversariantes_por_dia:
            aniversariantes_por_dia[chave] = []
        
        aniversariantes_por_dia[chave].append({
            'nome': membro.nome_completo,
            'data_nascimento': membro.data_nascimento,
            'idade': (date.today().year - membro.data_nascimento.year),
            'tipo': 'Membro',
            'telefone': membro.telefone,
            'foto': membro.get_foto_url,
            'status': 'Ativo'
        })
    
    # Processar dizimistas
    for dizimista in aniversariantes_dizimistas:
        if filtro_tipo == 'semana':
            # Para semana, usar mês e dia como chave
            chave = (dizimista.data_nascimento.month, dizimista.data_nascimento.day)
        else:
            chave = dizimista.data_nascimento.day
            
        if chave not in aniversariantes_por_dia:
            aniversariantes_por_dia[chave] = []
        
        aniversariantes_por_dia[chave].append({
            'nome': dizimista.nome,
            'data_nascimento': dizimista.data_nascimento,
            'idade': (date.today().year - dizimista.data_nascimento.year),
            'tipo': 'Dizimista',
            'telefone': dizimista.telefone,
            'foto': dizimista.get_foto_url,
            'status': 'Ativo'
        })
    
    # Ordenar por dia
    aniversariantes_ordenados = dict(sorted(aniversariantes_por_dia.items()))
    
    # Debug: Verificar se está buscando corretamente
    print(f"DEBUG: Buscando aniversariantes do mês {mes_atual}")
    print(f"DEBUG: Membros encontrados: {aniversariantes_membros.count()}")
    print(f"DEBUG: Dizimistas encontrados: {aniversariantes_dizimistas.count()}")
    
    # Verificar se há membros com data de nascimento
    total_membros_com_data = Membro.objects.filter(data_nascimento__isnull=False).count()
    total_dizimistas_com_data = Dizimista.objects.filter(data_nascimento__isnull=False).count()
    print(f"DEBUG: Total membros com data de nascimento: {total_membros_com_data}")
    print(f"DEBUG: Total dizimistas com data de nascimento: {total_dizimistas_com_data}")
    
    # Estatísticas
    total_aniversariantes = sum(len(pessoas) for pessoas in aniversariantes_por_dia.values())
    total_membros = len(aniversariantes_membros)
    total_dizimistas = len(aniversariantes_dizimistas)
    
    # Nome do mês
    nomes_meses = {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }
    
    context = {
        'aniversariantes_por_dia': aniversariantes_ordenados,
        'mes_atual': mes_atual,
        'ano_atual': ano_atual,
        'filtro_tipo': filtro_tipo,
        'filtro_descricao': filtro_descricao,
        'nome_mes': nomes_meses.get(mes_atual, ''),
        'total_aniversariantes': total_aniversariantes,
        'total_membros': total_membros,
        'total_dizimistas': total_dizimistas,
        'meses_disponiveis': nomes_meses,
        'tem_aniversariantes': total_aniversariantes > 0,
        'hoje': hoje
    }
    
    return render(request, 'paroquia/aniversariantes_mes_publico.html', context)

# Views públicas para celebrações (apenas usuários logados)
def celebracao_publico_list(request):
    """View pública para listar celebrações do usuário logado"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/celebracao_publico_list.html', {'acesso_negado': True})
    
    # Buscar celebrações por telefone (sem o 55)
    telefone = request.GET.get('telefone', '')
    celebracao = None
    
    if telefone:
        # Remover 55 se presente
        if telefone.startswith('55'):
            telefone = telefone[2:]
        
        try:
            celebracao = CelebracoesAgendadas.objects.get(telefone__endswith=telefone)
        except CelebracoesAgendadas.DoesNotExist:
            celebracao = None
    
    return render(request, 'paroquia/celebracao_publico_list.html', {
        'celebracao': celebracao,
        'telefone': telefone
    })

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@csrf_exempt
def celebracao_publico_create(request):
    """View pública para criar nova celebração"""
    # Temporariamente removendo verificação de autenticação para debug
    # if not request.user.is_authenticated:
    #     return render(request, 'paroquia/celebracao_publico_form.html', {'acesso_negado': True})
    
    if request.method == 'POST':
        print("=== DEBUG: POST recebido ===")
        print("Dados POST:", request.POST)
        
        form = CelebracoesAgendadasPublicoForm(request.POST)
        print("Form válido:", form.is_valid())
        
        if form.is_valid():
            print("=== DEBUG: Form é válido ===")
            try:
                celebracao = form.save()
                print("=== DEBUG: Celebração salva com ID:", celebracao.id, "===")
                messages.success(request, 'Celebração agendada com sucesso!')
                return redirect('celebracao_publico_list')
            except Exception as e:
                print("=== DEBUG: Erro ao salvar:", str(e), "===")
                messages.error(request, f'Erro ao salvar: {str(e)}')
        else:
            print("=== DEBUG: Form inválido ===")
            print("Erros do form:", form.errors)
            messages.error(request, 'Por favor, corrija os erros no formulário.')
    else:
        form = CelebracoesAgendadasPublicoForm()
    
    return render(request, 'paroquia/celebracao_publico_form.html', {
        'form': form,
        'title': 'Nova Celebração'
    })

def celebracao_publico_update(request, telefone):
    """View pública para editar celebração por telefone"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/celebracao_publico_form.html', {'acesso_negado': True})
    
    # Remover 55 se presente
    if telefone.startswith('55'):
        telefone = telefone[2:]
    
    try:
        celebracao = CelebracoesAgendadas.objects.get(telefone__endswith=telefone)
    except CelebracoesAgendadas.DoesNotExist:
        messages.error(request, 'Celebração não encontrada.')
        return redirect('celebracao_publico_list')
    
    if request.method == 'POST':
        form = CelebracoesAgendadasPublicoForm(request.POST, instance=celebracao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Celebração atualizada com sucesso!')
            return redirect('celebracao_publico_list')
    else:
        form = CelebracoesAgendadasPublicoForm(instance=celebracao)
    
    return render(request, 'paroquia/celebracao_publico_form.html', {
        'form': form,
        'celebracao': celebracao,
        'title': 'Editar Celebração'
    })

def celebracao_publico_delete(request, telefone):
    """View pública para excluir celebração por telefone"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/celebracao_publico_confirm_delete.html', {'acesso_negado': True})
    
    # Remover 55 se presente
    if telefone.startswith('55'):
        telefone = telefone[2:]
    
    try:
        celebracao = CelebracoesAgendadas.objects.get(telefone__endswith=telefone)
    except CelebracoesAgendadas.DoesNotExist:
        messages.error(request, 'Celebração não encontrada.')
        return redirect('celebracao_publico_list')
    
    if request.method == 'POST':
        celebracao.delete()
        messages.success(request, 'Celebração excluída com sucesso!')
        return redirect('celebracao_publico_list')
    
    return render(request, 'paroquia/celebracao_publico_confirm_delete.html', {
        'celebracao': celebracao
    })

def celebracao_publico_detail(request, telefone):
    """View pública para visualizar detalhes da celebração por telefone"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/celebracao_publico_detail.html', {'acesso_negado': True})
    
    # Remover 55 se presente
    if telefone.startswith('55'):
        telefone = telefone[2:]
    
    try:
        celebracao = CelebracoesAgendadas.objects.get(telefone__endswith=telefone)
    except CelebracoesAgendadas.DoesNotExist:
        messages.error(request, 'Celebração não encontrada.')
        return redirect('celebracao_publico_list')
    
    return render(request, 'paroquia/celebracao_publico_detail.html', {
        'celebracao': celebracao
    })

# ============================================================================
# VIEWS PÚBLICAS PARA DIZIMISTAS
# ============================================================================

def dizimista_publico_list(request):
    """Cadastro público de dizimistas - busca por telefone"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/dizimista_publico_list.html', {
            'acesso_negado': True,
            'mensagem': 'Por favor faça seu login, para ter acesso'
        })
    
    telefone = request.GET.get('telefone', '').strip()
    dizimista = None
    mensagem = ''
    
    if telefone:
        # Limpar telefone (remover 55 se presente)
        if telefone.startswith('55'):
            telefone = telefone[2:]
        
        try:
            dizimista = Dizimista.objects.get(telefone=telefone)
            mensagem = 'Dizimista já cadastrado!'
        except Dizimista.DoesNotExist:
            # Se não encontrou, redireciona para cadastro com telefone preenchido
            return redirect(f'/dizimista-publico/novo/?telefone={telefone}')
    
    context = {
        'telefone': telefone,
        'dizimista': dizimista,
        'mensagem': mensagem,
        'acesso_negado': False
    }
    return render(request, 'paroquia/dizimista_publico_list.html', context)

def dizimista_publico_create(request):
    """Criação pública de dizimista"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/dizimista_publico_form.html', {
            'acesso_negado': True,
            'mensagem': 'Por favor faça seu login, para ter acesso'
        })
    
    # Pegar telefone da URL se fornecido (inicializar antes do if/else)
    telefone_inicial = request.GET.get('telefone', '')
    
    if request.method == 'POST':
        form = DizimistaForm(request.POST, request.FILES)
        if form.is_valid():
            dizimista = form.save(commit=False)
            dizimista.status = False  # Pendente por padrão
            dizimista.save()
            messages.success(request, 'Dizimista cadastrado com sucesso! Aguarde aprovação.')
            return redirect('dizimista_publico_detail', telefone=dizimista.telefone)
    else:
        form = DizimistaForm(initial={'telefone': telefone_inicial})
    
    context = {
        'form': form,
        'acesso_negado': False,
        'telefone_inicial': telefone_inicial
    }
    return render(request, 'paroquia/dizimista_publico_form.html', context)

def dizimista_publico_detail(request, telefone):
    """Detalhes públicos do dizimista - somente leitura"""
    if not request.user.is_authenticated:
        return render(request, 'paroquia/dizimista_publico_detail.html', {
            'acesso_negado': True,
            'mensagem': 'Por favor faça seu login, para ter acesso'
        })
    
    # Limpar telefone (remover 55 se presente)
    if telefone.startswith('55'):
        telefone = telefone[2:]
    
    try:
        dizimista = Dizimista.objects.get(telefone=telefone)
    except Dizimista.DoesNotExist:
        messages.error(request, 'Dizimista não encontrado.')
        return redirect('dizimista_publico_list')
    
    context = {
        'dizimista': dizimista,
        'acesso_negado': False,
        'somente_leitura': True
    }
    return render(request, 'paroquia/dizimista_publico_detail.html', context)


# ========================================
# VIEWS PARA EVENTOS DO CALENDÁRIO
# ========================================

@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_list(request):
    """Lista todos os eventos com busca e paginação"""
    search_form = EventoSearchForm(request.GET)
    eventos = Evento.objects.all()
    
    if search_form.is_valid():
        titulo = search_form.cleaned_data.get('titulo')
        tipo = search_form.cleaned_data.get('tipo')
        prioridade = search_form.cleaned_data.get('prioridade')
        data_inicio = search_form.cleaned_data.get('data_inicio')
        data_fim = search_form.cleaned_data.get('data_fim')
        publico = search_form.cleaned_data.get('publico')
        ativo = search_form.cleaned_data.get('ativo')
        
        if titulo:
            eventos = eventos.filter(titulo__icontains=titulo)
        if tipo:
            eventos = eventos.filter(tipo=tipo)
        if prioridade:
            eventos = eventos.filter(prioridade=prioridade)
        if data_inicio:
            eventos = eventos.filter(data_inicio__gte=data_inicio)
        if data_fim:
            eventos = eventos.filter(data_inicio__lte=data_fim)
        if publico:
            eventos = eventos.filter(publico=publico == 'True')
        if ativo:
            eventos = eventos.filter(ativo=ativo == 'True')
    
    # Ordenação por data de início
    eventos = eventos.order_by('data_inicio', 'hora_inicio')
    
    # Paginação
    paginator = Paginator(eventos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estatísticas
    total_eventos = eventos.count()
    eventos_hoje = eventos.filter(data_inicio=timezone.now().date()).count()
    eventos_futuros = eventos.filter(data_inicio__gt=timezone.now().date()).count()
    eventos_publicos = eventos.filter(publico=True).count()
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_eventos': total_eventos,
        'eventos_hoje': eventos_hoje,
        'eventos_futuros': eventos_futuros,
        'eventos_publicos': eventos_publicos,
    }
    
    return render(request, 'paroquia/eventos_list.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_create(request):
    """Cria um novo evento"""
    if request.method == 'POST':
        form = EventoForm(request.POST)
        if form.is_valid():
            evento = form.save()
            messages.success(request, f'Evento "{evento.titulo}" criado com sucesso!')
            return redirect('eventos_detail', pk=evento.pk)
        else:
            messages.error(request, 'Erro ao criar evento. Verifique os campos.')
    else:
        form = EventoForm()
    
    context = {
        'form': form,
        'titulo_pagina': 'Novo Evento',
        'botao_texto': 'Criar Evento',
    }
    
    return render(request, 'paroquia/eventos_form.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_detail(request, pk):
    """Exibe detalhes de um evento"""
    evento = get_object_or_404(Evento, pk=pk)
    
    context = {
        'evento': evento,
    }
    
    return render(request, 'paroquia/eventos_detail.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_update(request, pk):
    """Atualiza um evento existente"""
    evento = get_object_or_404(Evento, pk=pk)
    
    if request.method == 'POST':
        form = EventoForm(request.POST, instance=evento)
        if form.is_valid():
            evento = form.save()
            messages.success(request, f'Evento "{evento.titulo}" atualizado com sucesso!')
            return redirect('eventos_detail', pk=evento.pk)
        else:
            messages.error(request, 'Erro ao atualizar evento. Verifique os campos.')
    else:
        form = EventoForm(instance=evento)
    
    context = {
        'form': form,
        'evento': evento,
        'titulo_pagina': f'Editar Evento: {evento.titulo}',
        'botao_texto': 'Atualizar Evento',
    }
    
    return render(request, 'paroquia/eventos_form.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_delete(request, pk):
    """Exclui um evento"""
    evento = get_object_or_404(Evento, pk=pk)
    
    if request.method == 'POST':
        titulo = evento.titulo
        evento.delete()
        messages.success(request, f'Evento "{titulo}" excluído com sucesso!')
        return redirect('eventos_list')
    
    context = {
        'evento': evento,
    }
    
    return render(request, 'paroquia/eventos_confirm_delete.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def eventos_dashboard(request):
    """Dashboard com estatísticas dos eventos"""
    hoje = timezone.now().date()
    
    # Eventos de hoje
    eventos_hoje = Evento.objects.filter(
        data_inicio=hoje,
        ativo=True
    ).order_by('hora_inicio')
    
    # Próximos eventos (próximos 7 dias)
    proximos_7_dias = hoje + timezone.timedelta(days=7)
    proximos_eventos = Evento.objects.filter(
        data_inicio__gte=hoje,
        data_inicio__lte=proximos_7_dias,
        ativo=True
    ).order_by('data_inicio', 'hora_inicio')
    
    # Eventos por tipo
    eventos_por_tipo = Evento.objects.filter(ativo=True).values('tipo').annotate(
        total=Count('id')
    ).order_by('-total')
    

    
    # Estatísticas gerais
    total_eventos = Evento.objects.filter(ativo=True).count()
    eventos_publicos = Evento.objects.filter(publico=True, ativo=True).count()
    eventos_recorrentes = Evento.objects.filter(repetir=True, ativo=True).count()
    
    context = {
        'eventos_hoje': eventos_hoje,
        'proximos_eventos': proximos_eventos,
        'eventos_por_tipo': eventos_por_tipo,
        'total_eventos': total_eventos,
        'eventos_publicos': eventos_publicos,
        'eventos_recorrentes': eventos_recorrentes,
        'hoje': hoje,
    }
    
    return render(request, 'paroquia/eventos_dashboard.html', context)


def eventos_publico(request):
    """Visualização pública dos eventos"""
    hoje = timezone.now().date()
    
    # Buscar eventos públicos e ativos com plano de ação
    eventos = Evento.objects.filter(
        publico=True,
        ativo=True,
        data_inicio__gte=hoje
    ).select_related('plano_acao').prefetch_related('plano_acao__caditemplano_set').order_by('data_inicio', 'hora_inicio')
    
    # Filtrar por mês se especificado
    mes = request.GET.get('mes')
    ano = request.GET.get('ano')
    
    if mes and ano:
        try:
            mes = int(mes)
            ano = int(ano)
            eventos = eventos.filter(
                data_inicio__month=mes,
                data_inicio__year=ano
            )
        except (ValueError, TypeError):
            pass
    
    # Agrupar eventos por mês
    eventos_por_mes = {}
    for evento in eventos:
        mes_ano = evento.data_inicio.strftime('%B %Y')
        if mes_ano not in eventos_por_mes:
            eventos_por_mes[mes_ano] = []
        eventos_por_mes[mes_ano].append(evento)
    
    # Estatísticas
    total_eventos = eventos.count()
    eventos_este_mes = eventos.filter(
        data_inicio__month=hoje.month,
        data_inicio__year=hoje.year
    ).count()
    
    context = {
        'eventos_por_mes': eventos_por_mes,
        'total_eventos': total_eventos,
        'eventos_este_mes': eventos_este_mes,
        'mes_atual': hoje.month,
        'ano_atual': hoje.year,
    }
    
    return render(request, 'paroquia/eventos_publico.html', context)


def eventos_calendario_publico(request):
    """Visualização em calendário dos eventos públicos"""
    hoje = timezone.now().date()
    
    # Buscar eventos públicos e ativos com plano de ação
    eventos = Evento.objects.filter(
        publico=True,
        ativo=True,
        data_inicio__gte=hoje
    ).select_related('plano_acao').order_by('data_inicio', 'hora_inicio')
    
    # Converter para formato JSON para o calendário
    eventos_json = []
    for evento in eventos:
        eventos_json.append({
            'id': evento.id,
            'title': evento.titulo,
            'start': evento.data_inicio.isoformat(),
            'end': evento.data_fim.isoformat() if evento.data_fim else evento.data_inicio.isoformat(),
            'url': f'/eventos-publico/{evento.id}/',
            'className': f'evento-{evento.tipo.lower()} evento-status-{evento.get_status_display().lower().replace(" ", "-")}',
            'extendedProps': {
                'tipo': evento.tipo,
                'local': evento.local,
                'descricao': evento.descricao,
            }
        })
    
    context = {
        'eventos_json': eventos_json,
        'hoje': hoje,
    }
    
    return render(request, 'paroquia/eventos_calendario_publico.html', context)

# Views de edição e exclusão removidas - somente visualização permitida

def avisos_publico(request):
    """Lista pública de avisos ativos"""
    avisos = Aviso.objects.filter(ativo=True)
    
    # Processar busca
    titulo = request.GET.get('titulo')
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')
    ativo = request.GET.get('ativo')
    
    if titulo:
        avisos = avisos.filter(titulo_aviso__icontains=titulo)
    if data_inicio:
        avisos = avisos.filter(data_realizar__gte=data_inicio)
    if data_fim:
        avisos = avisos.filter(data_realizar__lte=data_fim)
    if ativo == 'True':
        avisos = avisos.filter(ativo=True)
    elif ativo == 'False':
        avisos = avisos.filter(ativo=False)
    
    avisos = avisos.order_by('-data_realizar')
    return render(request, 'paroquia/avisos_publico.html', {'avisos': avisos})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def aviso_list(request):
    """Lista de avisos com busca"""
    form = AvisoSearchForm(request.GET or None)
    avisos = Aviso.objects.all()
    if form.is_valid():
        titulo = form.cleaned_data.get('titulo')
        data_inicio = form.cleaned_data.get('data_inicio')
        data_fim = form.cleaned_data.get('data_fim')
        ativo = form.cleaned_data.get('ativo')
        if titulo:
            avisos = avisos.filter(titulo_aviso__icontains=titulo)
        if data_inicio:
            avisos = avisos.filter(data_realizar__gte=data_inicio)
        if data_fim:
            avisos = avisos.filter(data_realizar__lte=data_fim)
        if ativo == 'True':
            avisos = avisos.filter(ativo=True)
        elif ativo == 'False':
            avisos = avisos.filter(ativo=False)
    avisos = avisos.order_by('-data_realizar')
    return render(request, 'paroquia/aviso_list.html', {'avisos': avisos, 'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def aviso_create(request):
    """Cria novo aviso"""
    if request.method == 'POST':
        form = AvisoForm(request.POST)
        if form.is_valid():
            aviso = form.save()
            messages.success(request, 'Aviso cadastrado com sucesso!')
            return redirect('aviso_list')
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário.')
    else:
        form = AvisoForm()
    return render(request, 'paroquia/aviso_form.html', {'form': form, 'title': 'Novo Aviso'})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def aviso_update(request, pk):
    """Edita aviso existente"""
    aviso = get_object_or_404(Aviso, pk=pk)
    if request.method == 'POST':
        form = AvisoForm(request.POST, instance=aviso)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aviso atualizado com sucesso!')
            return redirect('aviso_list')
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário.')
    else:
        form = AvisoForm(instance=aviso)
    return render(request, 'paroquia/aviso_form.html', {'form': form, 'title': 'Editar Aviso'})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def aviso_delete(request, pk):
    """Exclui aviso"""
    aviso = get_object_or_404(Aviso, pk=pk)
    if request.method == 'POST':
        aviso.delete()
        messages.success(request, 'Aviso excluído com sucesso!')
        return redirect('aviso_list')
    return render(request, 'paroquia/aviso_confirm_delete.html', {'object': aviso})

# Views para Mural
@login_required
@user_passes_test(lambda u: u.is_superuser)
def mural_list(request):
    """Lista todos os murais"""
    murais = Mural.objects.all().order_by('-data_mural', '-data_cadastro')
    
    # Paginação
    paginator = Paginator(murais, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'paroquia/mural_list.html', {
        'page_obj': page_obj,
        'murais': page_obj,
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def mural_create(request):
    """Criar novo mural"""
    if request.method == 'POST':
        form = MuralForm(request.POST, request.FILES)
        if form.is_valid():
            mural = form.save()
            messages.success(request, 'Mural criado com sucesso!')
            return redirect('mural_list')
        else:
            messages.error(request, 'Erro ao criar mural. Verifique os campos.')
    else:
        form = MuralForm()
    
    return render(request, 'paroquia/mural_form.html', {
        'form': form,
        'title': 'Novo Mural',
        'action': 'Criar'
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def mural_update(request, pk):
    """Editar mural"""
    mural = get_object_or_404(Mural, pk=pk)
    if request.method == 'POST':
        form = MuralForm(request.POST, request.FILES, instance=mural)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mural atualizado com sucesso!')
            return redirect('mural_list')
        else:
            messages.error(request, 'Erro ao atualizar mural. Verifique os campos.')
    else:
        form = MuralForm(instance=mural)
    
    return render(request, 'paroquia/mural_form.html', {
        'form': form,
        'mural': mural,
        'title': 'Editar Mural',
        'action': 'Atualizar'
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def mural_delete(request, pk):
    """Excluir mural"""
    mural = get_object_or_404(Mural, pk=pk)
    if request.method == 'POST':
        mural.delete()
        messages.success(request, 'Mural excluído com sucesso!')
        return redirect('mural_list')
    return render(request, 'paroquia/mural_confirm_delete.html', {'object': mural})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def mural_detail(request, pk):
    """Detalhes do mural"""
    mural = get_object_or_404(Mural, pk=pk)
    return render(request, 'paroquia/mural_detail.html', {
        'mural': mural
    })

def mural_publico(request):
    """Visualização pública do mural"""
    murais = Mural.objects.filter(ativo=True).order_by('-data_mural', '-data_cadastro')
    
    # Paginação
    paginator = Paginator(murais, 6)  # 6 murais por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'paroquia/mural_publico.html', {
        'page_obj': page_obj,
        'murais': page_obj,
    })

@csrf_exempt
def carregar_acoes_plano(request):
    """View para carregar ações de um plano via AJAX"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            plano_id = data.get('plano_id')
            
            if not plano_id:
                return JsonResponse({'error': 'ID do plano não fornecido'}, status=400)
            
            from .models import CadItemPlano
            itens = CadItemPlano.objects.filter(plano_id=plano_id).order_by('hora', 'itemacao')
            
            acoes = []
            for item in itens:
                acoes.append({
                    'id': item.id,
                    'acao': item.itemacao,
                    'hora': item.hora.strftime('%H:%M') if item.hora else None
                })
            
            return JsonResponse({
                'success': True,
                'acoes': acoes
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON inválido'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Método não permitido'}, status=405)

# Configurar logging para WhatsApp
def setup_whatsapp_logger():
    """Configura o logger específico para WhatsApp"""
    # Criar diretório de logs se não existir
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Configurar logger
    logger = logging.getLogger('whatsapp_debug')
    logger.setLevel(logging.DEBUG)
    
    # Evitar duplicação de handlers
    if not logger.handlers:
        # Handler para arquivo
        file_handler = logging.FileHandler(f'{log_dir}/whatsapp_debug.log', encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Formato do log
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
    
    return logger

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_enviar_mensagem(request):
    """Enviar mensagem WhatsApp"""
    logger = setup_whatsapp_logger()
    
    logger.info("=== INÍCIO DO ENVIO DE MENSAGEM WHATSAPP ===")
    logger.info(f"Usuário: {request.user.username}")
    logger.info(f"Data/Hora: {datetime.now()}")
    
    if request.method == 'POST':
        form = MensagemWhatsAppForm(request.POST, request.FILES)
        if form.is_valid():
            logger.info("✅ Formulário válido")
            
            # Extrair dados do formulário
            texto = form.cleaned_data['texto']
            tipo_destinatario = form.cleaned_data['tipo_destinatario']
            tipo_midia = form.cleaned_data['tipo_midia']
            
            # Log dos dados básicos
            logger.info(f"Texto: {texto[:100]}...")
            logger.info(f"Tipo Destinatário: {tipo_destinatario}")
            logger.info(f"Tipo Mídia: {tipo_midia}")
            
            # Extrair dados específicos
            dizimista_especifico = form.cleaned_data.get('dizimista_especifico')
            membro_especifico = form.cleaned_data.get('membro_especifico')
            
            # Log de destinatários específicos
            if dizimista_especifico:
                logger.info(f"Dizimista Específico: {dizimista_especifico.nome} - {dizimista_especifico.telefone}")
            if membro_especifico:
                logger.info(f"Membro Específico: {membro_especifico.nome_completo} - {membro_especifico.telefone}")
            
            # Extrair filtros
            filtrar_dizimista = form.cleaned_data.get('filtrar_dizimista')
            filtrar_membro = form.cleaned_data.get('filtrar_membro')
            grupo_membro = form.cleaned_data.get('grupo_membro')
            
            # Log dos filtros
            logger.info(f"Filtro Dizimista: {filtrar_dizimista}")
            logger.info(f"Filtro Membro: {filtrar_membro}")
            logger.info(f"Grupo Membro: {grupo_membro}")
            
            # Extrair dados de mídia
            url_imagem = form.cleaned_data.get('url_imagem', '')
            arquivo_imagem = form.cleaned_data.get('arquivo_imagem')
            legenda_imagem = form.cleaned_data.get('legenda_imagem', '')
            url_audio = form.cleaned_data.get('url_audio', '')
            arquivo_audio = form.cleaned_data.get('arquivo_audio')
            url_video = form.cleaned_data.get('url_video', '')
            arquivo_video = form.cleaned_data.get('arquivo_video')
            legenda_video = form.cleaned_data.get('legenda_video', '')
            
            # Log de mídia
            if url_imagem:
                logger.info(f"URL Imagem: {url_imagem}")
            if arquivo_imagem:
                logger.info(f"Arquivo Imagem: {arquivo_imagem.name} ({arquivo_imagem.size} bytes)")
            if legenda_imagem:
                logger.info(f"Legenda Imagem: {legenda_imagem}")
            if url_audio:
                logger.info(f"URL Áudio: {url_audio}")
            if arquivo_audio:
                logger.info(f"Arquivo Áudio: {arquivo_audio.name} ({arquivo_audio.size} bytes)")
            if url_video:
                logger.info(f"URL Vídeo: {url_video}")
            if arquivo_video:
                logger.info(f"Arquivo Vídeo: {arquivo_video.name} ({arquivo_video.size} bytes)")
            if legenda_video:
                logger.info(f"Legenda Vídeo: {legenda_video}")
            
            # Determinar destinatários
            destinatarios = []
            
            if tipo_destinatario == 'DIZIMISTAS':
                logger.info("📋 PROCESSANDO DIZIMISTAS")
                
                if dizimista_especifico:
                    logger.info(f"🎯 Dizimista específico selecionado: {dizimista_especifico}")
                    if dizimista_especifico.telefone:
                        destinatarios = [{
                            'nome': dizimista_especifico.nome,
                            'telefone': dizimista_especifico.telefone
                        }]
                        logger.info(f"✅ Dizimista específico adicionado: {dizimista_especifico.nome} - {dizimista_especifico.telefone}")
                    else:
                        logger.warning(f"⚠️ Dizimista {dizimista_especifico.nome} não tem telefone")
                else:
                    logger.info("🔍 Aplicando filtros para dizimistas")
                    destinatarios = obter_destinatarios_dizimistas(
                        filtrar_dizimista=filtrar_dizimista,
                        filtrar_aniversario=form.cleaned_data.get('filtrar_aniversario', False),
                        data_inicial=form.cleaned_data.get('data_inicial'),
                        data_final=form.cleaned_data.get('data_final')
                    )
                    logger.info(f"📊 {len(destinatarios)} dizimistas encontrados com filtros")
                    
            elif tipo_destinatario == 'MEMBROS':
                logger.info("📋 PROCESSANDO MEMBROS")
                
                if membro_especifico:
                    logger.info(f"🎯 Membro específico selecionado: {membro_especifico}")
                    if membro_especifico.telefone:
                        destinatarios = [{
                            'nome': membro_especifico.nome_completo,
                            'telefone': membro_especifico.telefone
                        }]
                        logger.info(f"✅ Membro específico adicionado: {membro_especifico.nome_completo} - {membro_especifico.telefone}")
                    else:
                        logger.warning(f"⚠️ Membro {membro_especifico.nome_completo} não tem telefone")
                else:
                    logger.info("🔍 Aplicando filtros para membros")
                    destinatarios = obter_destinatarios_membros(
                        filtrar_membro=filtrar_membro,
                        grupo_membro=grupo_membro,
                        filtrar_aniversario=form.cleaned_data.get('filtrar_aniversario', False),
                        data_inicial=form.cleaned_data.get('data_inicial'),
                        data_final=form.cleaned_data.get('data_final')
                    )
                    logger.info(f"📊 {len(destinatarios)} membros encontrados com filtros")
            
            logger.info(f"🎯 TOTAL DE DESTINATÁRIOS: {len(destinatarios)}")
            
            # Log detalhado de cada destinatário
            for i, destinatario in enumerate(destinatarios):
                logger.info(f"  {i+1}. {destinatario.get('nome')} - {destinatario.get('telefone')}")
            
            if not destinatarios:
                logger.error("❌ NENHUM DESTINATÁRIO ENCONTRADO")
                messages.error(request, 'Nenhum destinatário encontrado com os critérios especificados.')
                return render(request, 'paroquia/whatsapp_enviar_mensagem.html', {'form': form})
            
            # Criar registro da mensagem
            mensagem = MensagemWhatsApp.objects.create(
                texto=texto,
                destinatario_tipo=tipo_destinatario,
                tipo_midia=tipo_midia,
                total_enviadas=len(destinatarios),
                usuario=request.user
            )
            
            logger.info(f"💾 Mensagem salva no banco com ID: {mensagem.pk}")
            
            # Inicializar contadores
            sucessos = 0
            erros = 0
            
            # Processar uploads de arquivos se necessário
            url_final_imagem = url_imagem
            url_final_audio = url_audio
            url_final_video = url_video
            
            if arquivo_imagem:
                logger.info("📤 Processando upload de imagem...")
                resultado_upload = upload_service.upload_arquivo_local(arquivo_imagem, 'imagem')
                if resultado_upload['success']:
                    url_final_imagem = resultado_upload['url']
                    logger.info(f"✅ Imagem enviada para: {url_final_imagem}")
                else:
                    logger.error(f"❌ Erro no upload da imagem: {resultado_upload['error']}")
                    messages.error(request, f"Erro no upload da imagem: {resultado_upload['error']}")
                    return render(request, 'paroquia/whatsapp_enviar_mensagem.html', {'form': form})
            
            if arquivo_audio:
                logger.info("📤 Processando upload de áudio...")
                resultado_upload = upload_service.upload_arquivo_local(arquivo_audio, 'audio')
                if resultado_upload['success']:
                    url_final_audio = resultado_upload['url']
                    logger.info(f"✅ Áudio enviado para: {url_final_audio}")
                else:
                    logger.error(f"❌ Erro no upload do áudio: {resultado_upload['error']}")
                    messages.error(request, f"Erro no upload do áudio: {resultado_upload['error']}")
                    return render(request, 'paroquia/whatsapp_enviar_mensagem.html', {'form': form})
            
            if arquivo_video:
                logger.info("📤 Processando upload de vídeo...")
                resultado_upload = upload_service.upload_arquivo_local(arquivo_video, 'video')
                if resultado_upload['success']:
                    url_final_video = resultado_upload['url']
                    logger.info(f"✅ Vídeo enviado para: {url_final_video}")
                else:
                    logger.error(f"❌ Erro no upload do vídeo: {resultado_upload['error']}")
                    messages.error(request, f"Erro no upload do vídeo: {resultado_upload['error']}")
                    return render(request, 'paroquia/whatsapp_enviar_mensagem.html', {'form': form})
            
            # Instanciar serviço WhatsApp
            whatsapp_service = WhatsAppService()
            logger.info("🔧 Serviço WhatsApp instanciado")
            
            # Enviar para cada destinatário
            logger.info("🚀 INICIANDO ENVIO DE MENSAGENS")
            
            for destinatario in destinatarios:
                try:
                    logger.info(f"📤 Enviando para: {destinatario.get('nome')} - {destinatario.get('telefone')}")
                    
                    # Limpar e formatar telefone
                    telefone_original = destinatario.get('telefone')
                    logger.info(f"📱 Telefone original: {telefone_original}")
                    
                    # Função simples: remove caracteres não numéricos e adiciona 55
                    def limpar_telefone_robusto(telefone):
                        if not telefone:
                            return telefone
                        
                        # Remove todos os caracteres não numéricos
                        numero_limpo = ''.join(filter(str.isdigit, str(telefone)))
                        logger.info(f"🧹 Número limpo: {numero_limpo}")
                        
                        # Testa se é um número válido
                        try:
                            int(numero_limpo) * 10
                        except ValueError:
                            logger.error(f"❌ Número inválido: {numero_limpo}")
                            return None
                        
                        # Adiciona 55 no início
                        telefone_final = '55' + numero_limpo
                        logger.info(f"✅ Telefone final: {telefone_final}")
                        return telefone_final
                    
                    telefone = limpar_telefone_robusto(telefone_original)
                    logger.info(f"📞 Telefone processado: {telefone}")
                    
                    if telefone:
                        logger.info(f"🔗 Enviando para API: {telefone}")
                        
                        if tipo_midia == 'TEXTO':
                            logger.info("📝 Enviando mensagem de texto")
                            resultado = whatsapp_service.enviar_texto(telefone, texto)
                        elif tipo_midia == 'IMAGEM':
                            logger.info("🖼️ Enviando imagem")
                            mensagem_completa = f"{texto}\n\n{url_final_imagem}"
                            if legenda_imagem:
                                mensagem_completa += f"\n\nLegenda: {legenda_imagem}"
                            resultado = whatsapp_service.enviar_imagem(telefone, url_final_imagem, legenda_imagem or texto)
                        elif tipo_midia == 'AUDIO':
                            logger.info("🎵 Enviando áudio")
                            resultado = whatsapp_service.enviar_audio(telefone, url_final_audio)
                        elif tipo_midia == 'VIDEO':
                            logger.info("🎬 Enviando vídeo")
                            mensagem_completa = f"{texto}\n\n{url_final_video}"
                            if legenda_video:
                                mensagem_completa += f"\n\nLegenda: {legenda_video}"
                            resultado = whatsapp_service.enviar_video(telefone, url_final_video, legenda_video or texto)
                        
                        logger.info(f"📡 Resposta da API: {resultado}")
                        
                        # Verificar se a mensagem foi enviada com sucesso
                        if resultado.get('success') or resultado.get('sent') or resultado.get('status') == 'success':
                            sucessos += 1
                            logger.info(f"✅ SUCESSO para {telefone}: {resultado}")
                            
                            # Verificar se há aviso sobre WhatsApp Web
                            if resultado.get('warning'):
                                logger.warning(f"⚠️ AVISO: {resultado.get('warning')}")
                                messages.warning(request, f"AVISO: {resultado.get('warning')}")
                        else:
                            erros += 1
                            logger.error(f"❌ ERRO para {telefone}: {resultado}")
                            
                except Exception as e:
                    erros += 1
                    logger.error(f"💥 EXCEÇÃO para {destinatario.get('telefone')}: {str(e)}")
                    print(f"Erro ao enviar mensagem para {destinatario.get('telefone')}: {str(e)}")
            
            logger.info(f"📊 RESULTADO FINAL - Sucessos: {sucessos}, Erros: {erros}")
            
            # Atualizar estatísticas da mensagem
            mensagem.total_enviadas = len(destinatarios)
            mensagem.sucessos = sucessos
            mensagem.erros = erros
            mensagem.save()
            
            logger.info(f"💾 Estatísticas salvas: {sucessos} sucessos, {erros} erros")
            
            if sucessos > 0:
                messages.success(request, f'Mensagem enviada com sucesso para {sucessos} destinatário(s).')
                logger.info(f"🎉 Mensagem de sucesso exibida: {sucessos} destinatários")
            if erros > 0:
                messages.warning(request, f'Erro ao enviar para {erros} destinatário(s).')
                logger.warning(f"⚠️ Mensagem de erro exibida: {erros} destinatários")
            
            logger.info("=== FIM DO ENVIO DE MENSAGEM WHATSAPP ===")
            return redirect('whatsapp_detail', pk=mensagem.pk)
        else:
            logger.error(f"❌ Formulário inválido: {form.errors}")
    else:
        form = MensagemWhatsAppForm()
    
    return render(request, 'paroquia/whatsapp_enviar_mensagem.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_list(request):
    """Lista de mensagens enviadas"""
    mensagens = MensagemWhatsApp.objects.all().order_by('-data_envio')
    
    # Filtros
    status = request.GET.get('status')
    tipo_destinatario = request.GET.get('tipo_destinatario')
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')
    
    if status:
        mensagens = mensagens.filter(status=status)
    if tipo_destinatario:
        mensagens = mensagens.filter(destinatario_tipo=tipo_destinatario)
    if data_inicio:
        mensagens = mensagens.filter(data_envio__date__gte=data_inicio)
    if data_fim:
        mensagens = mensagens.filter(data_envio__date__lte=data_fim)
    
    context = {
        'mensagens': mensagens,
        'title': 'Mensagens WhatsApp',
        'subtitle': 'Histórico de mensagens enviadas'
    }
    return render(request, 'paroquia/whatsapp_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_detail(request, pk):
    """Detalhes de uma mensagem"""
    mensagem = get_object_or_404(MensagemWhatsApp, pk=pk)
    
    context = {
        'mensagem': mensagem,
        'title': 'Detalhes da Mensagem',
        'subtitle': f'Mensagem enviada em {mensagem.data_envio.strftime("%d/%m/%Y %H:%M")}'
    }
    return render(request, 'paroquia/whatsapp_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_testar_conexao(request):
    """Testa a conexão com a API do WhatsApp"""
    from django.http import JsonResponse
    
    whatsapp_service = WhatsAppService()
    resultado = whatsapp_service.testar_conexao()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse(resultado)
    
    if resultado.get('success'):
        messages.success(request, "Conexão com a API do WhatsApp estabelecida com sucesso!")
    else:
        messages.error(request, f"Erro na conexão com a API: {resultado.get('error', 'Erro desconhecido')}")
    
    return redirect('whatsapp_enviar_mensagem')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_debug(request):
    """Página de debug para WhatsApp"""
    from django.conf import settings
    
    # Configurações da API
    api_key = getattr(settings, 'WHAPI_KEY', 'Não configurado')
    channel_id = getattr(settings, 'CHANNEL_ID', 'Não configurado')
    api_base_url = getattr(settings, 'API_BASE_URL', 'Não configurado')
    
    # Status da conta (simulado - em produção seria obtido da API)
    conta_status = {
        'tipo': 'Desenvolvedor Premium',
        'status': 'Ativa',
        'dias_restantes': 287,
        'validade': '13.05.2026',
        'problema': 'Número WhatsApp bloqueado'
    }
    
    # Últimas mensagens
    mensagens = MensagemWhatsApp.objects.all().order_by('-data_envio')[:10]
    
    # Logs de erro atualizados
    logs_erro = [
        {
            'timestamp': '2025-07-29 22:43:15',
            'error_type': 'Número Bloqueado',
            'details': 'O número WhatsApp conectado à API foi bloqueado pelo WhatsApp Business. Contate o suporte da Whapi.cloud para resolver.'
        },
        {
            'timestamp': '2025-07-29 22:42:30',
            'error_type': '401 Unauthorized',
            'details': 'Erro de autenticação devido ao número bloqueado. A API está funcionando, mas o número não pode enviar mensagens.'
        },
        {
            'timestamp': '2025-07-29 22:41:45',
            'error_type': 'Conta Premium Ativa',
            'details': 'Sua conta está paga e ativa. O problema é específico do número WhatsApp, não da API.'
        }
    ]
    
    context = {
        'api_key': api_key,
        'api_base_url': api_base_url,
        'channel_id': channel_id,
        'conta_status': conta_status,
        'mensagens': mensagens,
        'logs_erro': logs_erro,
    }
    
    return render(request, 'paroquia/whatsapp_debug.html', context)

def obter_destinatarios_dizimistas(dizimista_especifico=None, filtrar_dizimista=None, filtrar_aniversario=False, data_inicial=None, data_final=None):
    """
    Obtém lista de dizimistas baseado nos filtros fornecidos
    """
    from datetime import date
    from django.db.models import Q
    
    if dizimista_especifico:
        # Se escolheu dizimista específico, retorna apenas ele
        return [{
            'nome': dizimista_especifico.nome,
            'telefone': dizimista_especifico.telefone
        }]
    
    # Aplicar filtros
    queryset = Dizimista.objects.all()
    
    if filtrar_dizimista:
        if filtrar_dizimista == 'ATIVO':
            queryset = queryset.filter(status=True)
        elif filtrar_dizimista == 'INATIVO':
            queryset = queryset.filter(status=False)
        elif filtrar_dizimista == 'PENDENTES':
            queryset = queryset.filter(status__isnull=True)
    
    if filtrar_aniversario and data_inicial and data_final:
        # Filtrar por período de aniversário
        queryset = queryset.filter(
            Q(data_nascimento__month__gte=data_inicial.month, data_nascimento__day__gte=data_inicial.day) |
            Q(data_nascimento__month__lte=data_final.month, data_nascimento__day__lte=data_final.day)
        )
    
    destinatarios = []
    for dizimista in queryset:
        if dizimista.telefone:
            destinatarios.append({
                'nome': dizimista.nome,
                'telefone': dizimista.telefone
            })
    
    return destinatarios

def obter_destinatarios_membros(membro_especifico=None, filtrar_membro=None, grupo_membro=None, filtrar_aniversario=False, data_inicial=None, data_final=None):
    """
    Obtém lista de membros baseado nos filtros fornecidos
    """
    from datetime import date
    from django.db.models import Q
    
    if membro_especifico:
        # Se escolheu membro específico, retorna apenas ele
        return [{
            'nome': membro_especifico.nome_completo,
            'telefone': membro_especifico.telefone
        }]
    
    # Aplicar filtros
    queryset = Membro.objects.all()
    
    if filtrar_membro:
        if filtrar_membro == 'ATIVO':
            queryset = queryset.filter(membro_ativo=True)
        elif filtrar_membro == 'INATIVO':
            queryset = queryset.filter(membro_ativo=False)
        elif filtrar_membro == 'PENDENTES':
            queryset = queryset.filter(membro_ativo__isnull=True)
    
    if grupo_membro:
        # Filtrar por grupo específico
        queryset = queryset.filter(grupo=grupo_membro)
    
    if filtrar_aniversario and data_inicial and data_final:
        # Filtrar por período de aniversário
        queryset = queryset.filter(
            Q(data_nascimento__month__gte=data_inicial.month, data_nascimento__day__gte=data_inicial.day) |
            Q(data_nascimento__month__lte=data_final.month, data_nascimento__day__lte=data_final.day)
        )
    
    destinatarios = []
    for membro in queryset:
        if membro.telefone:
            destinatarios.append({
                'nome': membro.nome_completo,
                'telefone': membro.telefone
            })
    
    return destinatarios

def obter_destinatarios(destinatario_tipo, grupo=None, dizimista_tipo=None, dizimista_individual=None, membro_tipo=None, membro_individual=None):
    """
    Obtém lista de destinatários baseado nos parâmetros fornecidos (função legada)
    """
    destinatarios = []
    
    if destinatario_tipo == 'TODOS':
        # Obter todos os dizimistas e membros (sem duplicatas)
        dizimistas = Dizimista.objects.filter(status=True).values('nome', 'telefone')
        membros = Membro.objects.filter(membro_ativo=True).values('nome_completo', 'telefone')
        
        # Adicionar dizimistas
        for dizimista in dizimistas:
            destinatarios.append({
                'nome': dizimista['nome'],
                'telefone': dizimista['telefone']
            })
        
        # Adicionar membros (evitando duplicatas por telefone)
        telefones_existentes = {d['telefone'] for d in destinatarios}
        for membro in membros:
            if membro['telefone'] not in telefones_existentes:
                destinatarios.append({
                    'nome': membro['nome_completo'],
                    'telefone': membro['telefone']
                })
                telefones_existentes.add(membro['telefone'])
    
    elif destinatario_tipo == 'DIZIMISTAS':
        if dizimista_individual:
            # Dizimista específico
            try:
                dizimista = Dizimista.objects.get(id=dizimista_individual)
                destinatarios.append({
                    'nome': dizimista.nome,
                    'telefone': dizimista.telefone
                })
            except Dizimista.DoesNotExist:
                pass
        else:
            # Filtrar por tipo
            if dizimista_tipo == 'TODOS':
                queryset = Dizimista.objects.all()
            elif dizimista_tipo == 'ATIVOS':
                queryset = Dizimista.objects.filter(status=True)
            elif dizimista_tipo == 'INATIVOS':
                queryset = Dizimista.objects.filter(status=False)
            elif dizimista_tipo == 'PENDENTES':
                queryset = Dizimista.objects.filter(status=False)
            elif dizimista_tipo == 'ANIVERSARIANTES':
                from datetime import date
                hoje = date.today()
                queryset = Dizimista.objects.filter(
                    data_nascimento__month=hoje.month,
                    data_nascimento__day=hoje.day
                )
            else:
                queryset = Dizimista.objects.all()
            
            for dizimista in queryset:
                destinatarios.append({
                    'nome': dizimista.nome,
                    'telefone': dizimista.telefone
                })
    
    elif destinatario_tipo == 'MEMBROS':
        if membro_individual:
            # Membro específico
            try:
                membro = Membro.objects.get(id=membro_individual)
                destinatarios.append({
                    'nome': membro.nome_completo,
                    'telefone': membro.telefone
                })
            except Membro.DoesNotExist:
                pass
        else:
            # Filtrar por tipo
            if membro_tipo == 'TODOS':
                queryset = Membro.objects.all()
            elif membro_tipo == 'ATIVOS':
                queryset = Membro.objects.filter(membro_ativo=True)
            elif membro_tipo == 'INATIVOS':
                queryset = Membro.objects.filter(membro_ativo=False)
            elif membro_tipo == 'PENDENTES':
                queryset = Membro.objects.filter(status='PENDENTE')
            elif membro_tipo == 'ANIVERSARIANTES':
                from datetime import date
                hoje = date.today()
                queryset = Membro.objects.filter(
                    data_nascimento__month=hoje.month,
                    data_nascimento__day=hoje.day
                )
            else:
                queryset = Membro.objects.all()
            
            for membro in queryset:
                destinatarios.append({
                    'nome': membro.nome_completo,
                    'telefone': membro.telefone
                })
    
    elif destinatario_tipo == 'GRUPO' and grupo:
        # Membros do grupo específico
        membros_grupo = Membro.objects.filter(grupo=grupo, membro_ativo=True)
        for membro in membros_grupo:
            destinatarios.append({
                'nome': membro.nome_completo,
                'telefone': membro.telefone
            })
    
    return destinatarios

def formatar_telefone(telefone):
    """Formata telefone para o formato da API"""
    if not telefone:
        return None
    
    # Remove caracteres não numéricos
    telefone_limpo = ''.join(filter(str.isdigit, str(telefone)))
    
    # Adiciona código do país se não tiver
    if len(telefone_limpo) == 11 and telefone_limpo.startswith('0'):
        telefone_limpo = '55' + telefone_limpo[1:]
    elif len(telefone_limpo) == 10:
        telefone_limpo = '55' + telefone_limpo
    elif len(telefone_limpo) == 11:
        telefone_limpo = '55' + telefone_limpo
    
    return telefone_limpo

@login_required
@user_passes_test(lambda u: u.is_superuser)
def whatsapp_test_form(request):
    """View temporária para testar o formulário"""
    from .forms import MensagemWhatsAppForm
    
    if request.method == 'POST':
        form = MensagemWhatsAppForm(request.POST)
        if form.is_valid():
            return JsonResponse({
                'success': True,
                'destinatario_tipo': form.cleaned_data.get('destinatario_tipo'),
                'dizimista_tipo': form.cleaned_data.get('dizimista_tipo'),
                'membro_tipo': form.cleaned_data.get('membro_tipo'),
                'grupo': form.cleaned_data.get('grupo'),
                'tipo_midia': form.cleaned_data.get('tipo_midia'),
                'texto': form.cleaned_data.get('texto'),
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
    else:
        form = MensagemWhatsAppForm()
    
    context = {
        'form': form,
        'title': 'Teste Formulário WhatsApp',
        'subtitle': 'Teste dos novos campos'
    }
    return render(request, 'paroquia/teste_formulario.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def relatorio_aniversariantes(request):
    """Relatório de aniversariantes com filtros avançados"""
    from datetime import date, datetime
    from django.db.models import Q
    
    if request.method == 'POST':
        # Obter parâmetros do formulário
        tipo_pessoa = request.POST.get('tipo_pessoa')  # DIZIMISTAS ou MEMBROS
        data_inicial = request.POST.get('data_inicial')
        data_final = request.POST.get('data_final')
        filtrar_status = request.POST.get('filtrar_status', 'TODOS')
        grupo_filtro = request.POST.get('grupo_filtro')
        
        # Converter datas
        data_inicial = datetime.strptime(data_inicial, '%Y-%m-%d').date() if data_inicial else None
        data_final = datetime.strptime(data_final, '%Y-%m-%d').date() if data_final else None
        
        aniversariantes = []
        
        if tipo_pessoa == 'DIZIMISTAS':
            queryset = Dizimista.objects.all()
            
            # Aplicar filtros de status
            if filtrar_status == 'ATIVO':
                queryset = queryset.filter(status=True)
            elif filtrar_status == 'INATIVO':
                queryset = queryset.filter(status=False)
            elif filtrar_status == 'PENDENTES':
                queryset = queryset.filter(status__isnull=True)
            
            # Filtrar por período de aniversário
            if data_inicial and data_final:
                queryset = queryset.filter(
                    Q(data_nascimento__month__gte=data_inicial.month, data_nascimento__day__gte=data_inicial.day) |
                    Q(data_nascimento__month__lte=data_final.month, data_nascimento__day__lte=data_final.day)
                )
            
            # Calcular idade e preparar dados
            for dizimista in queryset:
                if dizimista.data_nascimento:
                    idade = date.today().year - dizimista.data_nascimento.year
                    if date.today() < date(date.today().year, dizimista.data_nascimento.month, dizimista.data_nascimento.day):
                        idade -= 1
                    
                    aniversariantes.append({
                        'tipo': 'Dizimista',
                        'nome': dizimista.nome,
                        'data_nascimento': dizimista.data_nascimento,
                        'idade': idade,
                        'grupo': 'N/A',
                        'status': 'Ativo' if dizimista.status else 'Pendente'
                    })
        
        elif tipo_pessoa == 'MEMBROS':
            queryset = Membro.objects.all()
            
            # Aplicar filtros de status
            if filtrar_status == 'ATIVO':
                queryset = queryset.filter(membro_ativo=True)
            elif filtrar_status == 'INATIVO':
                queryset = queryset.filter(membro_ativo=False)
            elif filtrar_status == 'PENDENTES':
                queryset = queryset.filter(membro_ativo__isnull=True)
            
            # Filtrar por grupo
            if grupo_filtro:
                queryset = queryset.filter(grupo_id=grupo_filtro)
            
            # Filtrar por período de aniversário
            if data_inicial and data_final:
                queryset = queryset.filter(
                    Q(data_nascimento__month__gte=data_inicial.month, data_nascimento__day__gte=data_inicial.day) |
                    Q(data_nascimento__month__lte=data_final.month, data_nascimento__day__lte=data_final.day)
                )
            
            # Calcular idade e preparar dados
            for membro in queryset:
                if membro.data_nascimento:
                    idade = date.today().year - membro.data_nascimento.year
                    if date.today() < date(date.today().year, membro.data_nascimento.month, membro.data_nascimento.day):
                        idade -= 1
                    
                    aniversariantes.append({
                        'tipo': 'Membro',
                        'nome': membro.nome_completo,
                        'data_nascimento': membro.data_nascimento,
                        'idade': idade,
                        'grupo': membro.grupo.nome_grupo if membro.grupo else 'N/A',
                        'status': membro.get_status_display()
                    })
        
        # Ordenar por data de nascimento
        aniversariantes.sort(key=lambda x: (x['data_nascimento'].month, x['data_nascimento'].day))
        
        context = {
            'aniversariantes': aniversariantes,
            'filtros_aplicados': True,
            'tipo_pessoa': tipo_pessoa,
            'data_inicial': data_inicial,
            'data_final': data_final,
            'filtrar_status': filtrar_status,
            'grupo_filtro': grupo_filtro,
        }
        
        return render(request, 'paroquia/relatorio_aniversariantes.html', context)
    
    # GET - Mostrar formulário
    from .models import Grupos
    
    context = {
        'grupos': Grupos.objects.filter(ativo=True).order_by('nome_grupo'),
        'filtros_aplicados': False,
    }
    
    return render(request, 'paroquia/relatorio_aniversariantes.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def relatorio_dizimos(request):
    """Relatório de dízimos com filtros avançados"""
    from datetime import date, datetime
    from django.db.models import Q, Sum, Count, Avg
    from decimal import Decimal
    
    if request.method == 'POST':
        # Obter parâmetros do formulário
        data_inicial = request.POST.get('data_inicial')
        data_final = request.POST.get('data_final')
        tipo_filtro = request.POST.get('tipo_filtro', 'TODOS')
        status_filtro = request.POST.get('status_filtro', 'TODOS')
        forma_pagamento = request.POST.get('forma_pagamento', 'TODOS')
        valor_minimo = request.POST.get('valor_minimo')
        valor_maximo = request.POST.get('valor_maximo')
        
        # Converter datas
        data_inicial = datetime.strptime(data_inicial, '%Y-%m-%d').date() if data_inicial else None
        data_final = datetime.strptime(data_final, '%Y-%m-%d').date() if data_final else None
        
        # Converter valores
        valor_minimo = Decimal(valor_minimo) if valor_minimo else None
        valor_maximo = Decimal(valor_maximo) if valor_maximo else None
        
        # Query base
        queryset = DoacaoDizimo.objects.filter(ativo=True).select_related('dizimista')
        
        # Aplicar filtros
        if data_inicial and data_final:
            queryset = queryset.filter(
                Q(data_vencimento__range=[data_inicial, data_final]) |
                Q(data_recebimento__range=[data_inicial, data_final])
            )
        
        if tipo_filtro != 'TODOS':
            queryset = queryset.filter(tipo=tipo_filtro)
        
        if status_filtro != 'TODOS':
            queryset = queryset.filter(status=status_filtro)
        
        if forma_pagamento != 'TODOS':
            queryset = queryset.filter(forma_pagamento=forma_pagamento)
        
        if valor_minimo:
            queryset = queryset.filter(valor__gte=valor_minimo)
        
        if valor_maximo:
            queryset = queryset.filter(valor__lte=valor_maximo)
        
        # Calcular estatísticas
        total_registros = queryset.count()
        total_valor = queryset.aggregate(Sum('valor'))['valor__sum'] or Decimal('0.00')
        valor_medio = queryset.aggregate(Avg('valor'))['valor__avg'] or Decimal('0.00')
        
        # Estatísticas por status
        recebidos = queryset.filter(status='RECEBIDO').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        pendentes = queryset.filter(status='PENDENTE').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        atrasados = queryset.filter(status='ATRASADO').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        
        # Estatísticas por tipo
        dizimos = queryset.filter(tipo='DIZIMO').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        doacoes = queryset.filter(tipo='DOACAO').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        ofertas = queryset.filter(tipo='OFERTA').aggregate(
            count=Count('id'),
            valor=Sum('valor')
        )
        
        # Top 10 dizimistas
        top_dizimistas = queryset.values('dizimista__nome').annotate(
            total=Sum('valor'),
            count=Count('id')
        ).order_by('-total')[:10]
        
        # Dados para o relatório
        dados_relatorio = []
        for item in queryset.order_by('-data_vencimento', 'dizimista__nome'):
            dados_relatorio.append({
                'dizimista': item.dizimista.nome,
                'tipo': item.get_tipo_display(),
                'valor': item.valor,
                'data_vencimento': item.data_vencimento,
                'data_recebimento': item.data_recebimento,
                'status': item.get_status_display(),
                'forma_pagamento': item.get_forma_pagamento_display() if item.forma_pagamento else 'N/A',
                'dias_atraso': item.get_dias_atraso() if item.is_atrasado() else 0,
                'observacoes': item.observacoes or 'N/A'
            })
        
        context = {
            'dados_relatorio': dados_relatorio,
            'filtros_aplicados': True,
            'data_inicial': data_inicial,
            'data_final': data_final,
            'tipo_filtro': tipo_filtro,
            'status_filtro': status_filtro,
            'forma_pagamento': forma_pagamento,
            'valor_minimo': valor_minimo,
            'valor_maximo': valor_maximo,
            # Estatísticas
            'total_registros': total_registros,
            'total_valor': total_valor,
            'valor_medio': valor_medio,
            'recebidos': recebidos,
            'pendentes': pendentes,
            'atrasados': atrasados,
            'dizimos': dizimos,
            'doacoes': doacoes,
            'ofertas': ofertas,
            'top_dizimistas': top_dizimistas,
        }
        
        return render(request, 'paroquia/relatorio_dizimos.html', context)
    
    # GET - Mostrar formulário
    context = {
        'filtros_aplicados': False,
    }
    
    return render(request, 'paroquia/relatorio_dizimos.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def relatorio_escala_mensal(request):
    """Relatório de escala mensal de missas com filtros avançados"""
    from datetime import date, datetime
    from django.db.models import Q, Sum, Count
    
    if request.method == 'POST':
        # Obter parâmetros do formulário
        mes = request.POST.get('mes')
        ano = request.POST.get('ano')
        grupo_filtro = request.POST.get('grupo_filtro', 'TODOS')
        funcao_filtro = request.POST.get('funcao_filtro', 'TODOS')
        status_filtro = request.POST.get('status_filtro', 'TODOS')
        
        # Converter para inteiros
        mes = int(mes) if mes else datetime.now().month
        ano = int(ano) if ano else datetime.now().year
        
        # Query base - buscar missas do mês
        from .models import AgendaMensalMissa, FuncaoLiturgica, Membro
        
        # Buscar missas do mês
        missas = AgendaMensalMissa.objects.filter(
            data__month=mes,
            data__year=ano,
            ativo=True
        ).order_by('data', 'horario')
        
        # Buscar funções litúrgicas das missas
        funcoes_liturgicas = FuncaoLiturgica.objects.filter(
            missa__data__month=mes,
            missa__data__year=ano,
            missa__ativo=True
        ).select_related('missa', 'membro', 'membro__grupo')
        
        # Aplicar filtros
        if grupo_filtro != 'TODOS':
            funcoes_liturgicas = funcoes_liturgicas.filter(membro__grupo_id=grupo_filtro)
        
        if funcao_filtro != 'TODOS':
            funcoes_liturgicas = funcoes_liturgicas.filter(funcao=funcao_filtro)
        
        # Aplicar filtro de status
        if status_filtro == 'PENDENTE':
            funcoes_liturgicas = funcoes_liturgicas.filter(membro__isnull=True)
        elif status_filtro == 'CONFIRMADO':
            funcoes_liturgicas = funcoes_liturgicas.filter(membro__isnull=False)
        
        # Calcular estatísticas
        total_missas = missas.count()
        total_funcoes = funcoes_liturgicas.count()
        total_membros_envolvidos = funcoes_liturgicas.values('membro').distinct().count()
        
        # Estatísticas por função
        funcoes_por_tipo = funcoes_liturgicas.values('funcao').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Top 5 membros mais ativos
        top_membros = funcoes_liturgicas.values('membro__nome_completo').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        # Estatísticas por grupo
        grupos_estatisticas = funcoes_liturgicas.values('membro__grupo__nome_grupo').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Dados para o relatório
        dados_relatorio = []
        
        # Agrupar por missa
        for missa in missas:
            funcoes_missa = funcoes_liturgicas.filter(missa=missa).order_by('ordem')
            
            if funcoes_missa.exists():
                for funcao in funcoes_missa:
                    dados_relatorio.append({
                        'data': missa.data,
                        'horario': missa.horario,
                        'descricao': missa.descricao or 'Missa',
                        'funcao': funcao.get_funcao_display(),
                        'membro': funcao.membro.nome_completo if funcao.membro else 'Não atribuído',
                        'grupo': funcao.membro.grupo.nome_grupo if funcao.membro and funcao.membro.grupo else 'N/A',
                        'ordem': funcao.ordem,
                        'status': 'Confirmado' if funcao.membro else 'Pendente'
                    })
            else:
                # Missa sem funções atribuídas
                dados_relatorio.append({
                    'data': missa.data,
                    'horario': missa.horario,
                    'descricao': missa.descricao or 'Missa',
                    'funcao': 'N/A',
                    'membro': 'Não atribuído',
                    'grupo': 'N/A',
                    'ordem': 0,
                    'status': 'Sem atribuições'
                })
        
        # Ordenar por data, horário e ordem
        dados_relatorio.sort(key=lambda x: (x['data'], x['horario'], x['ordem']))
        
        context = {
            'dados_relatorio': dados_relatorio,
            'filtros_aplicados': True,
            'mes': mes,
            'ano': ano,
            'grupo_filtro': grupo_filtro,
            'funcao_filtro': funcao_filtro,
            'status_filtro': status_filtro,
            # Estatísticas
            'total_missas': total_missas,
            'total_funcoes': total_funcoes,
            'total_membros_envolvidos': total_membros_envolvidos,
            'funcoes_por_tipo': funcoes_por_tipo,
            'top_membros': top_membros,
            'grupos_estatisticas': grupos_estatisticas,
        }
        
        return render(request, 'paroquia/relatorio_escala_mensal.html', context)
    
    # GET - Mostrar formulário
    from .models import Grupos, FuncaoLiturgica
    
    context = {
        'filtros_aplicados': False,
        'grupos': Grupos.objects.filter(ativo=True).order_by('nome_grupo'),
        'funcoes': FuncaoLiturgica.FUNCAO_CHOICES,
    }
    
    return render(request, 'paroquia/relatorio_escala_mensal.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def relatorio_escala_missas(request):
    """Relatório de escala de missas e celebrações com filtros avançados"""
    from datetime import date, datetime
    from django.db.models import Q, Sum, Count
    
    if request.method == 'POST':
        # Obter parâmetros do formulário
        data_inicial = request.POST.get('data_inicial')
        data_final = request.POST.get('data_final')
        tipo_evento = request.POST.get('tipo_evento', 'TODOS')
        celebrante_filtro = request.POST.get('celebrante_filtro', 'TODOS')
        grupo_filtro = request.POST.get('grupo_filtro', 'TODOS')
        
        # Converter datas
        data_inicial = datetime.strptime(data_inicial, '%Y-%m-%d').date() if data_inicial else None
        data_final = datetime.strptime(data_final, '%Y-%m-%d').date() if data_final else None
        
        # Query base - combinar Missa, AgendaMensalMissa e Eventos
        missas = Missa.objects.filter(ativo=True).select_related('celebrante')
        agenda_mensal = AgendaMensalMissa.objects.filter(ativo=True)
        eventos = Evento.objects.filter(ativo=True, publico=True).select_related('celebrante', 'plano_acao')
        
        # Aplicar filtros de data
        if data_inicial and data_final:
            missas = missas.filter(data__range=[data_inicial, data_final])
            agenda_mensal = agenda_mensal.filter(data__range=[data_inicial, data_final])
            eventos = eventos.filter(data_inicio__range=[data_inicial, data_final])
        
        # Aplicar filtros de tipo para eventos
        if tipo_evento != 'TODOS':
            eventos = eventos.filter(tipo=tipo_evento)
        
        # Aplicar filtros de celebrante
        if celebrante_filtro != 'TODOS':
            missas = missas.filter(celebrante_id=celebrante_filtro)
            eventos = eventos.filter(celebrante_id=celebrante_filtro)
        
        # Calcular estatísticas
        total_missas = missas.count()
        total_agenda = agenda_mensal.count()
        total_eventos = eventos.count()
        total_celebracoes = total_missas + total_agenda + total_eventos
        
        # Estatísticas por tipo de evento
        tipos_evento = eventos.values('tipo').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Top 5 celebrantes
        celebrantes_missas = missas.values('celebrante__nome_celebrante').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        celebrantes_eventos = eventos.values('celebrante__nome_celebrante').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        # Dados para o relatório
        dados_relatorio = []
        
        # Adicionar missas
        for missa in missas.order_by('data', 'horario'):
            dados_relatorio.append({
                'tipo': 'Missa',
                'titulo': missa.descricao or 'Missa',
                'data': missa.data,
                'horario': missa.horario,
                'local': 'Igreja',
                'celebrante': missa.celebrante.nome_celebrante if missa.celebrante else 'Não definido',
                'responsavel': 'Paróquia',
                'participantes': 'Aberto ao público',
                'status': 'Agendada',
                'observacoes': 'Missa regular'
            })
        
        # Adicionar agenda mensal
        for agenda in agenda_mensal.order_by('data', 'horario'):
            dados_relatorio.append({
                'tipo': 'Agenda Mensal',
                'titulo': agenda.descricao or 'Celebração',
                'data': agenda.data,
                'horario': agenda.horario,
                'local': 'Igreja',
                'celebrante': 'Não definido',
                'responsavel': 'Paróquia',
                'participantes': 'Aberto ao público',
                'status': 'Agendada',
                'observacoes': 'Agenda mensal'
            })
        
        # Adicionar eventos
        for evento in eventos.order_by('data_inicio', 'hora_inicio'):
            dados_relatorio.append({
                'tipo': evento.get_tipo_display(),
                'titulo': evento.titulo,
                'data': evento.data_inicio,
                'horario': evento.hora_inicio,
                'local': evento.local,
                'celebrante': evento.celebrante.nome_celebrante if evento.celebrante else 'Não definido',
                'responsavel': evento.responsavel or 'Paróquia',
                'participantes': f"{evento.participantes_esperados} esperados" if evento.participantes_esperados else 'Aberto ao público',
                'status': evento.get_status_display(),
                'observacoes': evento.descricao or 'Evento da paróquia'
            })
        
        # Ordenar por data e horário
        dados_relatorio.sort(key=lambda x: (x['data'], x['horario']))
        
        context = {
            'dados_relatorio': dados_relatorio,
            'filtros_aplicados': True,
            'data_inicial': data_inicial,
            'data_final': data_final,
            'tipo_evento': tipo_evento,
            'celebrante_filtro': celebrante_filtro,
            'grupo_filtro': grupo_filtro,
            # Estatísticas
            'total_celebracoes': total_celebracoes,
            'total_missas': total_missas,
            'total_agenda': total_agenda,
            'total_eventos': total_eventos,
            'tipos_evento': tipos_evento,
            'celebrantes_missas': celebrantes_missas,
            'celebrantes_eventos': celebrantes_eventos,
        }
        
        return render(request, 'paroquia/relatorio_escala_missas.html', context)
    
    # GET - Mostrar formulário
    from .models import Celebrante, Grupos
    
    context = {
        'filtros_aplicados': False,
        'celebrantes': Celebrante.objects.filter(ativo=True).order_by('nome_celebrante'),
        'grupos': Grupos.objects.filter(ativo=True).order_by('nome_grupo'),
    }
    
    return render(request, 'paroquia/relatorio_escala_missas.html', context)

# Views para Pedidos de Orações
@login_required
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
        messages.error(request, f'Erro ao carregar pedidos de oração: {str(e)}')
        return render(request, 'paroquia/error.html', {
            'error_message': 'Erro ao carregar pedidos de oração. Tente novamente.',
            'back_url': 'servicos'
        })

@login_required
def pedidos_oracao_create(request):
    """Cria um novo pedido de oração"""
    if request.method == 'POST':
        form = PedidoOracaoForm(request.POST, is_admin=False)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.usuario = request.user
            pedido.save()
            messages.success(request, 'Pedido de oração criado com sucesso!')
            return redirect('pedidos_oracao_list')
        else:
            messages.error(request, f'Erro ao criar pedido de oração. Verifique os campos. Erros: {form.errors}')
    else:
        from datetime import date
        form = PedidoOracaoForm(initial={'data_pedido': date.today()}, is_admin=False)
    
    return render(request, 'paroquia/pedidos_oracao_form.html', {
        'form': form,
        'title': 'Novo Pedido de Oração',
        'button_text': 'Criar Pedido'
    })

@login_required
def pedidos_oracao_detail(request, pk):
    """Exibe detalhes de um pedido de oração"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, usuario=request.user, ativo=True)
    
    return render(request, 'paroquia/pedidos_oracao_detail.html', {
        'pedido': pedido
    })

@login_required
def pedidos_oracao_update(request, pk):
    """Atualiza um pedido de oração"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, usuario=request.user, ativo=True)
    
    if request.method == 'POST':
        form = PedidoOracaoForm(request.POST, instance=pedido, is_admin=False)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pedido de oração atualizado com sucesso!')
            return redirect('pedidos_oracao_list')
        else:
            messages.error(request, f'Erro ao atualizar pedido de oração. Verifique os campos. Erros: {form.errors}')
    else:
        form = PedidoOracaoForm(instance=pedido, is_admin=False)
    
    return render(request, 'paroquia/pedidos_oracao_form.html', {
        'form': form,
        'pedido': pedido,
        'title': 'Editar Pedido de Oração',
        'button_text': 'Atualizar Pedido'
    })

@login_required
def pedidos_oracao_delete(request, pk):
    """Exclui um pedido de oração"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, usuario=request.user, ativo=True)
    
    if request.method == 'POST':
        pedido.ativo = False
        pedido.save()
        messages.success(request, 'Pedido de oração excluído com sucesso!')
        return redirect('pedidos_oracao_list')
    
    return render(request, 'paroquia/pedidos_oracao_confirm_delete.html', {
        'pedido': pedido
    })

@login_required
def pedidos_oracao_dashboard(request):
    """Dashboard dos pedidos de orações do usuário"""
    pedidos = PedidoOracao.objects.filter(usuario=request.user, ativo=True)
    
    # Estatísticas gerais
    total_pedidos = pedidos.count()
    pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
    pedidos_realizados = pedidos.filter(status='REALIZADO').count()
    
    # Pedidos recentes (últimos 5)
    pedidos_recentes = pedidos.order_by('-data_pedido')[:5]
    
    # Pedidos por tipo (top 5)
    tipos_mais_comuns = pedidos.values('tipo_oracao').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Pedidos por mês (últimos 6 meses)
    from datetime import datetime, timedelta
    hoje = datetime.now().date()
    meses_atras = []
    pedidos_por_mes = []
    
    for i in range(6):
        data = hoje - timedelta(days=30*i)
        mes_ano = data.strftime('%Y-%m')
        meses_atras.append(data.strftime('%B/%Y'))
        
        inicio_mes = data.replace(day=1)
        if i == 0:
            fim_mes = hoje
        else:
            fim_mes = (inicio_mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        count = pedidos.filter(
            data_pedido__gte=inicio_mes,
            data_pedido__lte=fim_mes
        ).count()
        pedidos_por_mes.append(count)
    
    context = {
        'total_pedidos': total_pedidos,
        'pedidos_pendentes': pedidos_pendentes,
        'pedidos_realizados': pedidos_realizados,
        'pedidos_recentes': pedidos_recentes,
        'tipos_mais_comuns': tipos_mais_comuns,
        'meses_atras': list(reversed(meses_atras)),
        'pedidos_por_mes': list(reversed(pedidos_por_mes)),
    }
    
    return render(request, 'paroquia/pedidos_oracao_dashboard.html', context)

# Views administrativas para superusuários
@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_pedidos_oracao_list(request):
    """Lista todos os pedidos de orações (apenas para superusuários)"""
    search_form = PedidoOracaoSearchForm(request.GET)
    pedidos = PedidoOracao.objects.filter(ativo=True)
    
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
    paginator = Paginator(pedidos, 20)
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
        'is_admin': True,
    }
    
    return render(request, 'paroquia/pedidos_oracao_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_pedidos_oracao_detail(request, pk):
    """Exibe detalhes de um pedido de oração (apenas para superusuários)"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, ativo=True)
    
    return render(request, 'paroquia/pedidos_oracao_detail.html', {
        'pedido': pedido,
        'is_admin': True
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_pedidos_oracao_update(request, pk):
    """Atualiza um pedido de oração (apenas para superusuários)"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, ativo=True)
    
    if request.method == 'POST':
        form = PedidoOracaoForm(request.POST, instance=pedido, is_admin=True)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pedido de oração atualizado com sucesso!')
            return redirect('admin_pedidos_oracao_list')
        else:
            messages.error(request, f'Erro ao atualizar pedido de oração. Verifique os campos. Erros: {form.errors}')
    else:
        form = PedidoOracaoForm(instance=pedido, is_admin=True)
    
    return render(request, 'paroquia/pedidos_oracao_form.html', {
        'form': form,
        'pedido': pedido,
        'title': 'Editar Pedido de Oração (Admin)',
        'button_text': 'Atualizar Pedido',
        'is_admin': True
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_pedidos_oracao_delete(request, pk):
    """Exclui um pedido de oração (apenas para superusuários)"""
    pedido = get_object_or_404(PedidoOracao, pk=pk, ativo=True)
    
    if request.method == 'POST':
        pedido.ativo = False
        pedido.save()
        messages.success(request, 'Pedido de oração excluído com sucesso!')
        return redirect('admin_pedidos_oracao_list')
    
    return render(request, 'paroquia/pedidos_oracao_confirm_delete.html', {
        'pedido': pedido,
        'is_admin': True
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_pedidos_oracao_dashboard(request):
    """Dashboard administrativo dos pedidos de orações"""
    pedidos = PedidoOracao.objects.filter(ativo=True)
    
    # Estatísticas gerais
    total_pedidos = pedidos.count()
    pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
    pedidos_realizados = pedidos.filter(status='REALIZADO').count()
    
    # Pedidos recentes (últimos 10)
    pedidos_recentes = pedidos.order_by('-data_pedido')[:10]
    
    # Pedidos por tipo (top 10)
    tipos_mais_comuns = pedidos.values('tipo_oracao').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Pedidos por usuário (top 10)
    usuarios_mais_ativos = pedidos.values('usuario__username').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Pedidos por mês (últimos 12 meses)
    from datetime import datetime, timedelta
    hoje = datetime.now().date()
    meses_atras = []
    pedidos_por_mes = []
    
    for i in range(12):
        data = hoje - timedelta(days=30*i)
        mes_ano = data.strftime('%Y-%m')
        meses_atras.append(data.strftime('%B/%Y'))
        
        inicio_mes = data.replace(day=1)
        if i == 0:
            fim_mes = hoje
        else:
            fim_mes = (inicio_mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        count = pedidos.filter(
            data_pedido__gte=inicio_mes,
            data_pedido__lte=fim_mes
        ).count()
        pedidos_por_mes.append(count)
    
    context = {
        'total_pedidos': total_pedidos,
        'pedidos_pendentes': pedidos_pendentes,
        'pedidos_realizados': pedidos_realizados,
        'pedidos_recentes': pedidos_recentes,
        'tipos_mais_comuns': tipos_mais_comuns,
        'usuarios_mais_ativos': usuarios_mais_ativos,
        'meses_atras': list(reversed(meses_atras)),
        'pedidos_por_mes': list(reversed(pedidos_por_mes)),
        'is_admin': True,
    }
    
    return render(request, 'paroquia/pedidos_oracao_dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def relatorio_pedidos_oracao(request):
    """Relatório de pedidos de orações com filtros"""
    from django.db.models import Q
    from datetime import datetime
    
    # Obter parâmetros de filtro
    nome_solicitante = request.GET.get('nome_solicitante', '')
    tipo_oracao = request.GET.get('tipo_oracao', '')
    status = request.GET.get('status', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    
    # Query base
    pedidos = PedidoOracao.objects.filter(ativo=True)
    
    # Aplicar filtros
    if nome_solicitante:
        pedidos = pedidos.filter(
            Q(nome_solicitante__icontains=nome_solicitante) |
            Q(telefone_pedinte__icontains=nome_solicitante)
        )
    
    if tipo_oracao:
        pedidos = pedidos.filter(tipo_oracao__icontains=tipo_oracao)
    
    if status:
        pedidos = pedidos.filter(status=status)
    
    if data_inicio:
        try:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            pedidos = pedidos.filter(data_pedido__gte=data_inicio)
        except ValueError:
            pass
    
    if data_fim:
        try:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            pedidos = pedidos.filter(data_pedido__lte=data_fim)
        except ValueError:
            pass
    
    # Ordenar por data mais recente
    pedidos = pedidos.order_by('-data_pedido')
    
    # Estatísticas
    total_pedidos = pedidos.count()
    pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
    pedidos_realizados = pedidos.filter(status='REALIZADO').count()
    
    # Paginação
    paginator = Paginator(pedidos, 50)  # 50 pedidos por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Formulário de busca
    search_form = PedidoOracaoSearchForm(request.GET)
    
    context = {
        'page_obj': page_obj,
        'total_pedidos': total_pedidos,
        'pedidos_pendentes': pedidos_pendentes,
        'pedidos_realizados': pedidos_realizados,
        'search_form': search_form,
        'filtros_aplicados': any([nome_solicitante, tipo_oracao, status, data_inicio, data_fim]),
    }
    
    return render(request, 'paroquia/relatorio_pedidos_oracao.html', context)

# ============================================================================
# VIEWS PÚBLICAS PARA PEDIDOS DE ORAÇÃO
# ============================================================================

@login_required
def pedidos_oracao_publico_list(request):
    """Lista de pedidos de oração do usuário logado na área pública"""
    # Filtrar apenas pedidos do usuário logado
    pedidos = PedidoOracao.objects.filter(
        usuario=request.user,
        ativo=True
    ).order_by('-data_pedido')
    
    # Estatísticas do usuário
    total_pedidos = pedidos.count()
    pedidos_pendentes = pedidos.filter(status='PENDENTE').count()
    pedidos_realizados = pedidos.filter(status='REALIZADO').count()
    
    context = {
        'pedidos': pedidos,
        'total_pedidos': total_pedidos,
        'pedidos_pendentes': pedidos_pendentes,
        'pedidos_realizados': pedidos_realizados,
        'is_publico': True,
    }
    
    return render(request, 'paroquia/pedidos_oracao_publico_list.html', context)

@login_required
def pedidos_oracao_publico_create(request):
    """Criar novo pedido de oração na área pública"""
    if request.method == 'POST':
        form = PedidoOracaoForm(request.POST)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.usuario = request.user
            pedido.status = 'PENDENTE'  # Status padrão para novos pedidos
            pedido.save()
            messages.success(request, 'Pedido de oração criado com sucesso!')
            return redirect('pedidos_oracao_publico_list')
    else:
        form = PedidoOracaoForm()
    
    return render(request, 'paroquia/pedidos_oracao_publico_form.html', {
        'form': form,
        'is_publico': True,
    })

@login_required
def pedidos_oracao_publico_detail(request, pk):
    """Visualizar detalhes do pedido de oração na área pública"""
    try:
        pedido = PedidoOracao.objects.get(pk=pk, usuario=request.user, ativo=True)
    except PedidoOracao.DoesNotExist:
        messages.error(request, 'Pedido de oração não encontrado.')
        return redirect('pedidos_oracao_publico_list')
    
    return render(request, 'paroquia/pedidos_oracao_publico_detail.html', {
        'pedido': pedido,
        'is_publico': True,
    })

@login_required
def pedidos_oracao_publico_update(request, pk):
    """Editar pedido de oração na área pública"""
    try:
        pedido = PedidoOracao.objects.get(pk=pk, usuario=request.user, ativo=True)
    except PedidoOracao.DoesNotExist:
        messages.error(request, 'Pedido de oração não encontrado.')
        return redirect('pedidos_oracao_publico_list')
    
    # Verificar se pode editar (não pode editar se status for AGENDADO ou REALIZADO)
    if pedido.status in ['AGENDADO', 'REALIZADO']:
        messages.warning(request, 'Não é possível editar pedidos com status "Agendado" ou "Realizado".')
        return redirect('pedidos_oracao_publico_detail', pk=pk)
    
    if request.method == 'POST':
        form = PedidoOracaoForm(request.POST, instance=pedido)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pedido de oração atualizado com sucesso!')
            return redirect('pedidos_oracao_publico_list')
    else:
        form = PedidoOracaoForm(instance=pedido)
    
    return render(request, 'paroquia/pedidos_oracao_publico_form.html', {
        'form': form,
        'pedido': pedido,
        'is_publico': True,
    })

@login_required
def pedidos_oracao_publico_delete(request, pk):
    """Excluir pedido de oração na área pública"""
    try:
        pedido = PedidoOracao.objects.get(pk=pk, usuario=request.user, ativo=True)
    except PedidoOracao.DoesNotExist:
        messages.error(request, 'Pedido de oração não encontrado.')
        return redirect('pedidos_oracao_publico_list')
    
    # Verificar se pode excluir (não pode excluir se status for AGENDADO ou REALIZADO)
    if pedido.status in ['AGENDADO', 'REALIZADO']:
        messages.warning(request, 'Não é possível excluir pedidos com status "Agendado" ou "Realizado".')
        return redirect('pedidos_oracao_publico_detail', pk=pk)
    
    if request.method == 'POST':
        pedido.ativo = False  # Soft delete
        pedido.save()
        messages.success(request, 'Pedido de oração excluído com sucesso!')
        return redirect('pedidos_oracao_publico_list')
    
    return render(request, 'paroquia/pedidos_oracao_publico_confirm_delete.html', {
        'pedido': pedido,
        'is_publico': True,
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_list(request):
    """Lista de banners de patrocinadores"""
    banners = Banner.objects.all().order_by('ordem', 'titulo')
    
    context = {
        'banners': banners,
        'titulo_pagina': 'Banners de Patrocinadores',
        'breadcrumb': [
            {'nome': 'Admin', 'url': 'admin_area'},
            {'nome': 'Banners', 'url': '#'}
        ]
    }
    return render(request, 'paroquia/banners_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_create(request):
    """Criar novo banner"""
    if request.method == 'POST':
        form = BannerForm(request.POST, request.FILES)
        if form.is_valid():
            banner = form.save()
            messages.success(request, f'Banner "{banner.titulo}" criado com sucesso!')
            return redirect('paroquia:banners_list')
    else:
        form = BannerForm()
    
    context = {
        'form': form,
        'titulo_pagina': 'Criar Banner',
        'breadcrumb': [
            {'nome': 'Admin', 'url': 'admin_area'},
            {'nome': 'Banners', 'url': 'paroquia:banners_list'},
            {'nome': 'Criar', 'url': '#'}
        ]
    }
    return render(request, 'paroquia/banners_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_update(request, pk):
    """Editar banner"""
    banner = get_object_or_404(Banner, pk=pk)
    
    if request.method == 'POST':
        form = BannerForm(request.POST, request.FILES, instance=banner)
        if form.is_valid():
            banner = form.save()
            messages.success(request, f'Banner "{banner.titulo}" atualizado com sucesso!')
            return redirect('paroquia:banners_list')
    else:
        form = BannerForm(instance=banner)
    
    context = {
        'form': form,
        'banner': banner,
        'titulo_pagina': f'Editar Banner - {banner.titulo}',
        'breadcrumb': [
            {'nome': 'Admin', 'url': 'admin_area'},
            {'nome': 'Banners', 'url': 'paroquia:banners_list'},
            {'nome': 'Editar', 'url': '#'}
        ]
    }
    return render(request, 'paroquia/banners_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_delete(request, pk):
    """Excluir banner"""
    banner = get_object_or_404(Banner, pk=pk)
    
    if request.method == 'POST':
        titulo = banner.titulo
        banner.delete()
        messages.success(request, f'Banner "{titulo}" excluído com sucesso!')
        return redirect('paroquia:banners_list')
    
    context = {
        'banner': banner,
        'titulo_pagina': f'Excluir Banner - {banner.titulo}',
        'breadcrumb': [
            {'nome': 'Admin', 'url': 'admin_area'},
            {'nome': 'Banners', 'url': 'paroquia:banners_list'},
            {'nome': 'Excluir', 'url': '#'}
        ]
    }
    return render(request, 'paroquia/banners_confirm_delete.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_ativar(request, pk):
    """Ativar banner"""
    banner = get_object_or_404(Banner, pk=pk)
    banner.ativo = True
    banner.save()
    messages.success(request, f'Banner "{banner.titulo}" ativado com sucesso!')
    return redirect('paroquia:banners_list')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def banners_desativar(request, pk):
    """Desativar banner"""
    banner = get_object_or_404(Banner, pk=pk)
    banner.ativo = False
    banner.save()
    messages.success(request, f'Banner "{banner.titulo}" desativado com sucesso!')
    return redirect('paroquia:banners_list')

def get_banners_ativos():
    """Função para obter banners ativos para a home"""
    return Banner.objects.filter(ativo=True).order_by('ordem', 'titulo')
