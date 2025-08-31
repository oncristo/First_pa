from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from paroquia.models import Banner
import os

class Command(BaseCommand):
    help = 'Adiciona imagens de exemplo aos banners existentes'

    def handle(self, *args, **options):
        # Criar imagens SVG de exemplo para cada banner
        banners_imagens = {
            'Ótica Visão': '''<svg width="400" height="200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#e3f2fd;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#bbdefb;stop-opacity:1" />
    </linearGradient>
  </defs>
  <rect width="400" height="200" fill="url(#grad1)"/>
  <circle cx="200" cy="100" r="40" fill="#1976d2" opacity="0.8"/>
  <circle cx="200" cy="100" r="30" fill="#42a5f5"/>
  <circle cx="200" cy="100" r="20" fill="#90caf9"/>
  <text x="200" y="160" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#1976d2">ÓTICA VISÃO</text>
  <text x="200" y="180" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#1976d2">Enxergue o mundo com clareza</text>
</svg>''',
            
            'Clínica Santa Rita': '''<svg width="400" height="200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#e8f5e8;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#c8e6c9;stop-opacity:1" />
    </linearGradient>
  </defs>
  <rect width="400" height="200" fill="url(#grad1)"/>
  <rect x="150" y="60" width="100" height="60" fill="#4caf50" rx="10"/>
  <circle cx="200" cy="90" r="15" fill="white"/>
  <path d="M 190 90 L 195 95 L 210 80" stroke="white" stroke-width="3" fill="none"/>
  <text x="200" y="160" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#2e7d32">CLÍNICA SANTA RITA</text>
  <text x="200" y="180" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#2e7d32">Cuidando da sua saúde</text>
</svg>''',
            
            'Mercado Bom Preço': '''<svg width="400" height="200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#fff3e0;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#ffe0b2;stop-opacity:1" />
    </linearGradient>
  </defs>
  <rect width="400" height="200" fill="url(#grad1)"/>
  <rect x="160" y="70" width="80" height="50" fill="#ff9800" rx="5"/>
  <rect x="170" y="80" width="60" height="30" fill="#ffb74d"/>
  <circle cx="200" cy="95" r="8" fill="#f57c00"/>
  <text x="200" y="160" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#e65100">MERCADO BOM PREÇO</text>
  <text x="200" y="180" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#e65100">Qualidade e economia</text>
</svg>'''
        }

        banners_atualizados = 0

        for titulo, svg_content in banners_imagens.items():
            try:
                banner = Banner.objects.get(titulo=titulo)
                
                # Criar arquivo SVG
                nome_arquivo = f"{titulo.lower().replace(' ', '_')}.svg"
                arquivo = ContentFile(svg_content.encode('utf-8'), name=nome_arquivo)
                
                # Salvar imagem
                banner.imagem.save(nome_arquivo, arquivo, save=True)
                
                banners_atualizados += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Imagem adicionada ao banner: {banner.titulo}')
                )
                
            except Banner.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'⚠️ Banner não encontrado: {titulo}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Resumo:\n'
                f'   • Banners atualizados: {banners_atualizados}\n'
                f'   • Total processado: {len(banners_imagens)}'
            )
        )
        
        self.stdout.write(
            self.style.SUCCESS(
                '\n📝 Próximos passos:\n'
                '   1. Acesse: http://localhost:8000/\n'
                '   2. Veja os banners rotativos funcionando\n'
                '   3. Para personalizar, edite os banners na área administrativa'
            )
        ) 