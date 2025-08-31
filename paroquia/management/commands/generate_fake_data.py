from django.core.management.base import BaseCommand
from django.utils import timezone
from paroquia.models import Membro, Dizimista, Grupos, Funcao
from faker import Faker
import random
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Gera dados fake para teste de performance: 100 membros e 100 dizimistas'

    def add_arguments(self, parser):
        parser.add_argument(
            '--membros',
            type=int,
            default=100,
            help='Número de membros a serem criados (padrão: 100)'
        )
        parser.add_argument(
            '--dizimistas',
            type=int,
            default=100,
            help='Número de dizimistas a serem criados (padrão: 100)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Limpar dados existentes antes de criar novos'
        )

    def handle(self, *args, **options):
        fake = Faker('pt_BR')
        
        num_membros = options['membros']
        num_dizimistas = options['dizimistas']
        clear_data = options['clear']
        
        self.stdout.write(
            self.style.SUCCESS(f'🚀 Iniciando geração de dados fake...')
        )
        
        # Limpar dados existentes se solicitado
        if clear_data:
            self.stdout.write('🧹 Limpando dados existentes...')
            Membro.objects.all().delete()
            Dizimista.objects.all().delete()
            self.stdout.write(
                self.style.SUCCESS('✅ Dados existentes removidos!')
            )
        
        # Criar grupos e funções se não existirem
        self._create_groups_and_functions()
        
        # Gerar membros
        self.stdout.write(f'👥 Criando {num_membros} membros...')
        self._generate_membros(fake, num_membros)
        
        # Gerar dizimistas
        self.stdout.write(f'💰 Criando {num_dizimistas} dizimistas...')
        self._generate_dizimistas(fake, num_dizimistas)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'🎉 Concluído! Criados {num_membros} membros e {num_dizimistas} dizimistas!'
            )
        )

    def _create_groups_and_functions(self):
        """Cria grupos e funções básicos se não existirem"""
        grupos_data = [
            'Coral',
            'Acólitos',
            'Ministros da Eucaristia',
            'Catequistas',
            'Pastoral da Juventude',
            'Pastoral da Criança',
            'Pastoral da Família',
            'Pastoral da Saúde',
            'Pastoral Social',
            'Pastoral da Comunicação'
        ]
        
        funcoes_data = [
            'Coordenador',
            'Vice-coordenador',
            'Secretário',
            'Tesoureiro',
            'Membro Ativo',
            'Membro Colaborador',
            'Membro em Formação'
        ]
        
        # Criar grupos
        grupos = []
        for nome in grupos_data:
            grupo, created = Grupos.objects.get_or_create(
                nome_grupo=nome,
                defaults={'ativo': True}
            )
            grupos.append(grupo)
            if created:
                self.stdout.write(f'  ✅ Grupo criado: {nome}')
        
        # Criar funções
        funcoes = []
        for nome in funcoes_data:
            funcao, created = Funcao.objects.get_or_create(
                nome_funcao=nome,
                grupo=random.choice(grupos),
                defaults={}
            )
            funcoes.append(funcao)
            if created:
                self.stdout.write(f'  ✅ Função criada: {nome}')
        
        return grupos, funcoes

    def _generate_phone_47(self):
        """Gera telefone no formato (47)9xxxx-xxxx"""
        # DDD sempre 47
        # Primeiro dígito sempre 9
        # Resto aleatório
        numero = random.randint(10000000, 99999999)
        return f"(47)9{numero:07d}"

    def _generate_membros(self, fake, num_membros):
        """Gera membros fake"""
        grupos = list(Grupos.objects.all())
        funcoes = list(Funcao.objects.all())
        
        sexo_choices = ['M', 'F']
        estado_civil_choices = ['solteiro', 'casado', 'divorciado', 'viuvo', 'separado']
        status_choices = ['PENDENTE', 'ATIVO', 'INATIVO']
        
        cidades_sc = [
            'Blumenau', 'Joinville', 'Florianópolis', 'Criciúma', 'Itajaí',
            'Lages', 'Chapecó', 'São José', 'Palhoça', 'Brusque',
            'Tubarão', 'Balneário Camboriú', 'Canoinhas', 'Concórdia', 'Jaraguá do Sul'
        ]
        
        complementos = ['Apto', 'Casa', 'Sala', 'Loja', 'Galpão']
        
        for i in range(num_membros):
            # Gerar dados pessoais
            nome = fake.name()
            telefone = self._generate_phone_47()
            
            # Gerar data de nascimento (18-80 anos)
            idade = random.randint(18, 80)
            data_nascimento = date.today() - timedelta(days=idade*365 + random.randint(0, 365))
            
            # Criar membro
            membro = Membro.objects.create(
                telefone=telefone,
                nome_completo=nome,
                apelido=fake.first_name() if random.choice([True, False]) else None,
                cep=f"{random.randint(80000, 89999):05d}-{random.randint(100, 999):03d}",
                endereco=fake.street_address(),
                numero=str(random.randint(1, 9999)),
                complemento=f"{random.choice(complementos)} {fake.building_number()}" if random.choice([True, False]) else None,
                bairro=fake.neighborhood(),
                cidade=random.choice(cidades_sc),
                estado='SC',
                data_nascimento=data_nascimento,
                sexo=random.choice(sexo_choices),
                estado_civil=random.choice(estado_civil_choices),
                funcao_pretendida=random.choice(funcoes).nome_funcao if random.choice([True, False]) else None,
                status=random.choice(status_choices),
                membro_ativo=random.choice([True, False]),
                grupo=random.choice(grupos) if random.choice([True, False]) else None,
                funcao=random.choice(funcoes) if random.choice([True, False]) else None
            )
            
            if (i + 1) % 10 == 0:
                self.stdout.write(f'  ✅ Criados {i + 1} membros...')

    def _generate_dizimistas(self, fake, num_dizimistas):
        """Gera dizimistas fake"""
        sexo_choices = ['M', 'F']
        cidades_sc = [
            'Blumenau', 'Joinville', 'Florianópolis', 'Criciúma', 'Itajaí',
            'Lages', 'Chapecó', 'São José', 'Palhoça', 'Brusque',
            'Tubarão', 'Balneário Camboriú', 'Canoinhas', 'Concórdia', 'Jaraguá do Sul'
        ]
        
        complementos = ['Apto', 'Casa', 'Sala', 'Loja', 'Galpão']
        
        for i in range(num_dizimistas):
            # Gerar dados pessoais
            nome = fake.name()
            telefone = self._generate_phone_47()
            
            # Gerar data de nascimento (18-80 anos)
            idade = random.randint(18, 80)
            data_nascimento = date.today() - timedelta(days=idade*365 + random.randint(0, 365))
            
            # Gerar CPF fake (formato válido)
            cpf = self._generate_cpf_fake()
            
            # Gerar valor do dízimo (R$ 10 a R$ 500)
            valor = round(random.uniform(10.0, 500.0), 2)
            
            # Criar dizimista
            dizimista = Dizimista.objects.create(
                telefone=telefone,
                nome=nome,
                email=fake.email() if random.choice([True, False]) else None,
                data_nascimento=data_nascimento,
                sexo=random.choice(sexo_choices),
                cep=f"{random.randint(80000, 89999):05d}-{random.randint(100, 999):03d}",
                endereco=fake.street_address(),
                numero=str(random.randint(1, 9999)),
                complemento=f"{random.choice(complementos)} {fake.building_number()}" if random.choice([True, False]) else None,
                bairro=fake.neighborhood(),
                cidade=random.choice(cidades_sc),
                estado='SC',
                cpf=cpf,
                valor=valor,
                status=random.choice([True, False])
            )
            
            if (i + 1) % 10 == 0:
                self.stdout.write(f'  ✅ Criados {i + 1} dizimistas...')

    def _generate_cpf_fake(self):
        """Gera CPF fake no formato válido"""
        # Gerar 9 dígitos aleatórios
        cpf_base = [random.randint(0, 9) for _ in range(9)]
        
        # Calcular primeiro dígito verificador
        soma = sum(cpf_base[i] * (10 - i) for i in range(9))
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto
        cpf_base.append(digito1)
        
        # Calcular segundo dígito verificador
        soma = sum(cpf_base[i] * (11 - i) for i in range(10))
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto
        cpf_base.append(digito2)
        
        # Formatar CPF
        cpf_str = ''.join(map(str, cpf_base))
        return f"{cpf_str[:3]}.{cpf_str[3:6]}.{cpf_str[6:9]}-{cpf_str[9:]}"
