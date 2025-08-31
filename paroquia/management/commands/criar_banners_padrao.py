from django.core.management.base import BaseCommand
from paroquia.models import Banner

class Command(BaseCommand):
    help = 'Cria banners padrão para patrocinadores'

    def handle(self, *args, **options):
        banners_padrao = [
            {
                'titulo': 'Ótica Visão',
                'descricao': 'A melhor ótica da região! Oferecemos uma ampla variedade de armações e lentes de qualidade. Atendimento personalizado e preços competitivos. Venha nos visitar e descubra o conforto de enxergar bem.',
                'telefone': '(18) 3333-4444',
                'endereco': 'Rua das Flores, 123 - Centro',
                'link': 'https://www.oticavisaocontato.com.br',
                'ordem': 0,
                'ativo': True
            },
            {
                'titulo': 'Clínica Santa Rita',
                'descricao': 'Cuidando da sua saúde com excelência e carinho. Nossa equipe médica especializada está pronta para atender você e sua família. Agende sua consulta e cuide daquilo que é mais precioso: sua saúde.',
                'telefone': '(18) 3333-5555',
                'endereco': 'Av. Principal, 456 - Jardim das Palmeiras',
                'link': 'https://www.clinicasantarita.com.br',
                'ordem': 1,
                'ativo': True
            },
            {
                'titulo': 'Mercado Bom Preço',
                'descricao': 'O melhor preço da cidade! Produtos frescos, variedade e qualidade garantida. Faça suas compras com tranquilidade e economia. Promoções especiais toda semana para nossa comunidade.',
                'telefone': '(18) 3333-6666',
                'endereco': 'Rua do Comércio, 789 - Centro',
                'link': 'https://www.mercadobompreco.com.br',
                'ordem': 2,
                'ativo': True
            }
        ]

        banners_criados = 0
        banners_atualizados = 0

        for dados_banner in banners_padrao:
            banner, created = Banner.objects.get_or_create(
                titulo=dados_banner['titulo'],
                defaults=dados_banner
            )
            
            if created:
                banners_criados += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Banner criado: {banner.titulo}')
                )
            else:
                # Atualizar banner existente
                for campo, valor in dados_banner.items():
                    setattr(banner, campo, valor)
                banner.save()
                banners_atualizados += 1
                self.stdout.write(
                    self.style.WARNING(f'🔄 Banner atualizado: {banner.titulo}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Resumo:\n'
                f'   • Banners criados: {banners_criados}\n'
                f'   • Banners atualizados: {banners_atualizados}\n'
                f'   • Total processado: {banners_criados + banners_atualizados}'
            )
        )
        
        self.stdout.write(
            self.style.SUCCESS(
                '\n📝 Próximos passos:\n'
                '   1. Acesse a área administrativa\n'
                '   2. Vá em "Banners de Patrocinadores"\n'
                '   3. Edite cada banner e adicione as imagens\n'
                '   4. Os banners aparecerão automaticamente na home'
            )
        ) 