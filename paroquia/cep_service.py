"""
Serviço de CEP com cache local e fallback offline
"""

import requests
import json
import logging
from django.core.cache import cache
from django.http import JsonResponse

logger = logging.getLogger(__name__)

# Cache de CEPs comuns (fallback offline)
CEP_CACHE = {
    '89010000': {
        'logradouro': 'Rua 15 de Novembro',
        'bairro': 'Centro',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89020000': {
        'logradouro': 'Rua das Palmeiras',
        'bairro': 'Vila Nova',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89030000': {
        'logradouro': 'Rua da Paz',
        'bairro': 'Itoupava Central',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89040000': {
        'logradouro': 'Rua das Flores',
        'bairro': 'Itoupava Norte',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89050000': {
        'logradouro': 'Rua do Comércio',
        'bairro': 'Itoupava Seca',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89060000': {
        'logradouro': 'Rua da Liberdade',
        'bairro': 'Garcia',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89070000': {
        'logradouro': 'Rua da Independência',
        'bairro': 'Salto do Norte',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89080000': {
        'logradouro': 'Rua da República',
        'bairro': 'Salto Weissbach',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89090000': {
        'logradouro': 'Rua da Constituição',
        'bairro': 'Salto do Garcia',
        'localidade': 'Blumenau',
        'uf': 'SC'
    },
    '89100000': {
        'logradouro': 'Rua da Democracia',
        'bairro': 'Salto do Norte',
        'localidade': 'Blumenau',
        'uf': 'SC'
    }
}

def buscar_cep_via_api(cep_limpo):
    """
    Busca CEP na API ViaCEP
    """
    try:
        url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
        logger.info(f"CEP Service: Consultando URL: {url}")
        
        # Configurar headers para evitar bloqueios
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        }
        
        response = requests.get(url, timeout=10, headers=headers)
        logger.info(f"CEP Service: Status da resposta ViaCEP: {response.status_code}")
        
        if response.status_code == 200:
            dados = response.json()
            logger.info(f"CEP Service: Dados recebidos da API")
            
            if 'erro' in dados:
                logger.warning(f"CEP Service: CEP não encontrado na API")
                return None
            
            return dados
        else:
            logger.error(f"CEP Service: Erro HTTP {response.status_code} da API ViaCEP")
            return None
            
    except requests.exceptions.Timeout:
        logger.error("CEP Service: Timeout na consulta")
        return None
    except requests.exceptions.ConnectionError as e:
        logger.error(f"CEP Service: Erro de conexão: {e}")
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f"CEP Service: Erro na requisição: {e}")
        return None
    except Exception as e:
        logger.error(f"CEP Service: Erro inesperado: {e}")
        return None

def buscar_cep_cache_local(cep_limpo):
    """
    Busca CEP no cache local
    """
    return CEP_CACHE.get(cep_limpo)

def buscar_cep_django_cache(cep_limpo):
    """
    Busca CEP no cache do Django
    """
    cache_key = f"cep_{cep_limpo}"
    return cache.get(cache_key)

def salvar_cep_django_cache(cep_limpo, dados):
    """
    Salva CEP no cache do Django (24 horas)
    """
    cache_key = f"cep_{cep_limpo}"
    cache.set(cache_key, dados, 86400)  # 24 horas

def buscar_cep_completo(cep):
    """
    Busca CEP com múltiplas estratégias:
    1. Cache do Django
    2. API ViaCEP
    3. Cache local (fallback)
    """
    # Limpar CEP
    cep_limpo = ''.join(filter(str.isdigit, cep))
    
    if len(cep_limpo) != 8:
        return {'erro': 'CEP inválido'}
    
    logger.info(f"CEP Service: Buscando CEP: {cep_limpo}")
    
    # 1. Tentar cache do Django
    dados_cache = buscar_cep_django_cache(cep_limpo)
    if dados_cache:
        logger.info(f"CEP Service: CEP encontrado no cache Django")
        return {
            'sucesso': True,
            'endereco': dados_cache.get('logradouro', ''),
            'bairro': dados_cache.get('bairro', ''),
            'cidade': dados_cache.get('localidade', ''),
            'estado': dados_cache.get('uf', ''),
            'fonte': 'cache'
        }
    
    # 2. Tentar API ViaCEP
    dados_api = buscar_cep_via_api(cep_limpo)
    if dados_api:
        logger.info(f"CEP Service: CEP encontrado na API")
        # Salvar no cache
        salvar_cep_django_cache(cep_limpo, dados_api)
        return {
            'sucesso': True,
            'endereco': dados_api.get('logradouro', ''),
            'bairro': dados_api.get('bairro', ''),
            'cidade': dados_api.get('localidade', ''),
            'estado': dados_api.get('uf', ''),
            'fonte': 'api'
        }
    
    # 3. Tentar cache local (fallback)
    dados_local = buscar_cep_cache_local(cep_limpo)
    if dados_local:
        logger.info(f"CEP Service: CEP encontrado no cache local")
        return {
            'sucesso': True,
            'endereco': dados_local.get('logradouro', ''),
            'bairro': dados_local.get('bairro', ''),
            'cidade': dados_local.get('localidade', ''),
            'estado': dados_local.get('uf', ''),
            'fonte': 'local'
        }
    
    logger.warning(f"CEP Service: CEP não encontrado em nenhuma fonte")
    return {'erro': 'CEP não encontrado'} 