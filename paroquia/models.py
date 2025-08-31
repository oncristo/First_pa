from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import json

def limpar_telefone_para_display(telefone):
    """Função auxiliar para limpar e formatar telefone para exibição"""
    if not telefone:
        return telefone
    
    # Remove todos os caracteres não numéricos
    numero_limpo = ''.join(filter(str.isdigit, str(telefone)))
    
    # Testa se é um número válido
    try:
        int(numero_limpo)
    except ValueError:
        return telefone
    
    # Adiciona 55 no início
    return '55' + numero_limpo

class Diocese(models.Model):
    nome_diocesse = models.CharField(max_length=100, verbose_name="Nome da Diocese", blank=True, null=True)
    endereco = models.CharField(max_length=200, verbose_name="Endereço", blank=True, null=True)
    numero = models.CharField(max_length=20, verbose_name="Número", blank=True, null=True)
    complemento = models.CharField(max_length=100, blank=True, null=True, verbose_name="Complemento")
    cidade = models.CharField(max_length=50, verbose_name="Cidade", blank=True, null=True)
    uf = models.CharField(max_length=2, verbose_name="UF", blank=True, null=True)
    cep = models.CharField(max_length=10, verbose_name="CEP", blank=True, null=True)
    telefone = models.CharField(max_length=20, verbose_name="Telefone", blank=True, null=True)
    email = models.EmailField(verbose_name="E-mail", blank=True, null=True)
    bispo = models.CharField(max_length=100, verbose_name="Bispo", blank=True, null=True)
    contato_diocesse = models.CharField(max_length=100, verbose_name="Contato da Diocese", blank=True, null=True)
    foto_bispo = models.ImageField(upload_to='bispos/', blank=True, null=True, verbose_name="Foto do Bispo")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Data de Criação")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return self.nome_diocesse or "Diocese"
    
    class Meta:
        verbose_name = "Diocese"
        verbose_name_plural = "Dioceses"
        db_table = 'tbdiocesse'

class HorarioCelebracao(models.Model):
    """Modelo para horários fixos de celebrações da paróquia - Versão flexível"""
    
    DIAS_SEMANA_CHOICES = [
        ('domingo', 'Domingo'),
        ('segunda', 'Segunda-feira'),
        ('terca', 'Terça-feira'),
        ('quarta', 'Quarta-feira'),
        ('quinta', 'Quinta-feira'),
        ('sexta', 'Sexta-feira'),
        ('sabado', 'Sábado'),
    ]
    
    paroquia = models.ForeignKey('Paroquia', on_delete=models.CASCADE, verbose_name="Paróquia")
    dia_semana = models.CharField(max_length=10, choices=DIAS_SEMANA_CHOICES, verbose_name="Dia da Semana")
    horarios_json = models.TextField(verbose_name="Horários (JSON)", default='[]', help_text="Lista de horários em formato JSON")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        horarios = self.get_horarios_list()
        return f"{self.get_dia_semana_display()} - {', '.join(horarios) if horarios else 'Sem horários'}"
    
    class Meta:
        verbose_name = "Horário de Celebração"
        verbose_name_plural = "Horários de Celebração"
        db_table = 'tbhorarioscelebracao'
        unique_together = ['paroquia', 'dia_semana']
        ordering = ['dia_semana']
    
    def get_horarios_list(self):
        """Retorna lista de horários preenchidos"""
        try:
            horarios = json.loads(self.horarios_json)
            return [h for h in horarios if h.strip()]
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_horarios_list(self, horarios_list):
        """Define a lista de horários"""
        self.horarios_json = json.dumps(horarios_list)
    
    def get_horarios_display(self):
        """Retorna horários formatados para exibição"""
        horarios = self.get_horarios_list()
        if horarios:
            return ' | '.join(horarios)
        return 'Sem horários definidos'
    
    def add_horario(self, horario):
        """Adiciona um horário à lista"""
        horarios = self.get_horarios_list()
        if horario not in horarios:
            horarios.append(horario)
            horarios.sort()  # Ordena os horários
            self.set_horarios_list(horarios)
    
    def remove_horario(self, horario):
        """Remove um horário da lista"""
        horarios = self.get_horarios_list()
        if horario in horarios:
            horarios.remove(horario)
            self.set_horarios_list(horarios)

class Paroquia(models.Model):
    # Campos principais
    nome_paroquia = models.CharField(max_length=255, verbose_name="Nome da Paróquia", null=True, blank=True)
    diocese = models.ForeignKey(Diocese, on_delete=models.CASCADE, verbose_name="Diocese", blank=True, null=True)
    
    # Endereço
    cep = models.CharField(max_length=10, verbose_name="CEP", blank=True, null=True)
    endereco = models.TextField(verbose_name="Endereço", blank=True, null=True)
    cidade = models.CharField(max_length=100, verbose_name="Cidade", blank=True, null=True)
    uf = models.CharField(max_length=2, verbose_name="UF", blank=True, null=True)
    bairro = models.CharField(max_length=100, verbose_name="Bairro", blank=True, null=True)
    
    # Contato
    telefone = models.CharField(max_length=20, verbose_name="Telefone", blank=True, null=True)
    email = models.EmailField(verbose_name="E-mail", blank=True, null=True)
    
    # Pessoas
    paroco = models.CharField(max_length=255, verbose_name="Pároco", blank=True, null=True)
    foto_paroco = models.ImageField(upload_to='parocos/', verbose_name="Foto do Pároco", blank=True, null=True)
    secretario = models.CharField(max_length=255, verbose_name="Secretário(a)", blank=True, null=True)
    
    # Dados bancários
    cnpj = models.CharField(max_length=18, verbose_name="CNPJ", blank=True, null=True)
    banco = models.CharField(max_length=100, verbose_name="Banco", blank=True, null=True)
    agencia = models.CharField(max_length=20, verbose_name="Agência", blank=True, null=True)
    conta = models.CharField(max_length=20, verbose_name="Conta", blank=True, null=True)
    
    # Dados PIX
    pix_chave = models.CharField(max_length=255, verbose_name="Chave PIX", blank=True, null=True, help_text="Chave PIX (CPF, CNPJ, e-mail, telefone ou chave aleatória)")
    pix_tipo = models.CharField(max_length=20, verbose_name="Tipo da Chave PIX", blank=True, null=True, choices=[
        ('cpf', 'CPF'),
        ('cnpj', 'CNPJ'),
        ('email', 'E-mail'),
        ('telefone', 'Telefone'),
        ('aleatoria', 'Chave Aleatória'),
    ])
    pix_beneficiario = models.CharField(max_length=255, verbose_name="Nome do Beneficiário PIX", blank=True, null=True)
    pix_cidade = models.CharField(max_length=100, verbose_name="Cidade do Beneficiário PIX", blank=True, null=True)
    pix_uf = models.CharField(max_length=2, verbose_name="UF do Beneficiário PIX", blank=True, null=True)
    
    # Horários Fixos de Celebração (JSON)
    horarios_fixos_json = models.TextField(
        verbose_name="Horários Fixos de Celebração", 
        blank=True, 
        null=True,
        default='{}',
        help_text="Horários fixos de celebração por dia da semana em formato JSON"
    )
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro", null=True, blank=True)
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return self.nome_paroquia
    
    class Meta:
        verbose_name = "Paróquia"
        verbose_name_plural = "Paróquias"
        db_table = 'tbparoquia'
    
    def get_horarios_fixos(self):
        """Retorna os horários fixos como dicionário"""
        try:
            return json.loads(self.horarios_fixos_json or '{}')
        except (json.JSONDecodeError, TypeError):
            return {}
    
    def set_horarios_fixos(self, horarios_dict):
        """Define os horários fixos"""
        self.horarios_fixos_json = json.dumps(horarios_dict)
    
    def get_horarios_dia(self, dia_semana):
        """Retorna horários para um dia específico"""
        horarios = self.get_horarios_fixos()
        return horarios.get(dia_semana, [])
    
    def set_horarios_dia(self, dia_semana, horarios_list):
        """Define horários para um dia específico"""
        horarios = self.get_horarios_fixos()
        horarios[dia_semana] = horarios_list
        self.set_horarios_fixos(horarios)
    
    def add_horario_dia(self, dia_semana, horario):
        """Adiciona um horário para um dia específico"""
        horarios = self.get_horarios_dia(dia_semana)
        if horario not in horarios:
            horarios.append(horario)
            horarios.sort()  # Ordena os horários
            self.set_horarios_dia(dia_semana, horarios)
    
    def remove_horario_dia(self, dia_semana, horario):
        """Remove um horário de um dia específico"""
        horarios = self.get_horarios_dia(dia_semana)
        if horario in horarios:
            horarios.remove(horario)
            self.set_horarios_dia(dia_semana, horarios)
    
    def get_horarios_display(self, dia_semana):
        """Retorna horários formatados para exibição de um dia"""
        horarios = self.get_horarios_dia(dia_semana)
        if horarios:
            return ' | '.join(horarios)
        return 'Sem horários definidos'
        
    def clean(self):
        from django.core.exceptions import ValidationError
        import re
        
        # Validação de CNPJ
        if self.cnpj:
            # Remove caracteres não numéricos
            cnpj_limpo = re.sub(r'[^0-9]', '', self.cnpj)
            if len(cnpj_limpo) != 14:
                raise ValidationError({'cnpj': 'CNPJ deve ter 14 dígitos.'})
        
        # Validação de CEP
        if self.cep:
            cep_limpo = re.sub(r'[^0-9]', '', self.cep)
            if len(cep_limpo) != 8:
                raise ValidationError({'cep': 'CEP deve ter 8 dígitos.'})
        
        # Validação de UF
        if self.uf:
            ufs_validas = [
                'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
                'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
                'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
            ]
            if self.uf.upper() not in ufs_validas:
                raise ValidationError({'uf': 'UF inválida.'})
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class Grupos(models.Model):
    """Modelo para cadastro de grupos litúrgicos da paróquia"""
    
    nome_grupo = models.CharField(max_length=255, verbose_name="Nome do Grupo")
    
    # Eventos do grupo (JSON)
    eventos_json = models.TextField(
        verbose_name="Eventos do Grupo", 
        blank=True, 
        null=True,
        default='[]',
        help_text="Lista de eventos/atividades do grupo em formato JSON"
    )
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return self.nome_grupo
    
    class Meta:
        verbose_name = "Grupo"
        verbose_name_plural = "Grupos"
        db_table = 'tbgrupos'
        ordering = ['nome_grupo']
    
    def get_eventos_list(self):
        """Retorna lista de eventos preenchidos"""
        try:
            eventos = json.loads(self.eventos_json or '[]')
            return [e for e in eventos if e.strip()]
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_eventos_list(self, eventos_list):
        """Define a lista de eventos"""
        self.eventos_json = json.dumps(eventos_list)
    
    def get_eventos_display(self):
        """Retorna eventos formatados para exibição"""
        eventos = self.get_eventos_list()
        if eventos:
            return ' | '.join(eventos)
        return 'Sem eventos definidos'
    
    def add_evento(self, evento):
        """Adiciona um evento à lista"""
        eventos = self.get_eventos_list()
        if evento not in eventos:
            eventos.append(evento)
            eventos.sort()  # Ordena os eventos
            self.set_eventos_list(eventos)
    
    def remove_evento(self, evento):
        """Remove um evento da lista"""
        eventos = self.get_eventos_list()
        if evento in eventos:
            eventos.remove(evento)
            self.set_eventos_list(eventos)

class Funcao(models.Model):
    """Modelo para cadastro de funções dos grupos litúrgicos"""
    
    nome_funcao = models.CharField(max_length=255, verbose_name="Nome da Função")
    grupo = models.ForeignKey(Grupos, on_delete=models.CASCADE, verbose_name="Grupo")
    
    def __str__(self):
        return self.nome_funcao
    
    class Meta:
        verbose_name = "Função"
        verbose_name_plural = "Funções"
        db_table = 'tbfuncao'
        ordering = ['nome_funcao']

class Membro(models.Model):
    """Modelo para cadastro de membros da paróquia"""
    
    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    
    ESTADO_CIVIL_CHOICES = [
        ('solteiro', 'Solteiro(a)'),
        ('casado', 'Casado(a)'),
        ('divorciado', 'Divorciado(a)'),
        ('viuvo', 'Viúvo(a)'),
        ('separado', 'Separado(a)'),
    ]
    
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('ATIVO', 'Ativo'),
        ('INATIVO', 'Inativo'),
    ]
    
    # Campos obrigatórios
    telefone = models.CharField(max_length=20, verbose_name="Telefone", unique=True)
    nome_completo = models.CharField(max_length=200, verbose_name="Nome Completo")
    apelido = models.CharField(max_length=100, verbose_name="Apelido", blank=True, null=True, help_text="Nome pelo qual a pessoa é conhecida")
    
    # Endereço
    cep = models.CharField(max_length=10, verbose_name="CEP", blank=True, null=True)
    endereco = models.CharField(max_length=200, verbose_name="Endereço", blank=True, null=True)
    numero = models.CharField(max_length=10, verbose_name="Número", blank=True, null=True)
    complemento = models.CharField(max_length=100, verbose_name="Complemento", blank=True, null=True)
    bairro = models.CharField(max_length=100, verbose_name="Bairro", blank=True, null=True)
    cidade = models.CharField(max_length=100, verbose_name="Cidade", blank=True, null=True)
    estado = models.CharField(max_length=2, verbose_name="Estado", blank=True, null=True)
    
    # Dados pessoais
    data_nascimento = models.DateField(verbose_name="Data de Nascimento", blank=True, null=True)
    sexo = models.CharField(max_length=1, verbose_name="Sexo", choices=SEXO_CHOICES, blank=True, null=True)
    estado_civil = models.CharField(max_length=20, verbose_name="Estado Civil", choices=ESTADO_CIVIL_CHOICES, blank=True, null=True)
    
    # Foto
    foto = models.ImageField(upload_to='membros/', verbose_name="Foto", blank=True, null=True)
    
    # Função pretendida
    funcao_pretendida = models.CharField(max_length=100, verbose_name="Função Pretendida", blank=True, null=True)
    
    # Status e controle
    status = models.CharField(max_length=20, verbose_name="Status", choices=STATUS_CHOICES, default='PENDENTE')
    membro_ativo = models.BooleanField(default=False, verbose_name="Membro Ativo")
    
    # Relacionamentos com grupos e funções
    grupo = models.ForeignKey(Grupos, on_delete=models.SET_NULL, verbose_name="Grupo", blank=True, null=True)
    funcao = models.ForeignKey(Funcao, on_delete=models.SET_NULL, verbose_name="Função", blank=True, null=True)
    
    # Datas
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        if self.apelido:
            return f"{self.nome_completo} ({self.apelido}) - {limpar_telefone_para_display(self.telefone)}"
        return f"{self.nome_completo} - {limpar_telefone_para_display(self.telefone)}"
    
    class Meta:
        verbose_name = "Membro"
        verbose_name_plural = "Membros"
        db_table = 'tbmembros'
        ordering = ['nome_completo']
    
    def clean(self):
        from django.core.exceptions import ValidationError
        import re
        
        # Validação de CEP
        if self.cep:
            cep_limpo = re.sub(r'[^0-9]', '', self.cep)
            if len(cep_limpo) != 8:
                raise ValidationError({'cep': 'CEP deve ter 8 dígitos.'})
        
        # Validação de Estado
        if self.estado:
            estados_validos = [
                'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
                'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
                'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
            ]
            if self.estado.upper() not in estados_validos:
                raise ValidationError({'estado': 'Estado inválido.'})
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    def get_foto_url(self):
        """Retorna a URL da foto ou uma imagem padrão"""
        if self.foto and hasattr(self.foto, 'url'):
            return self.foto.url
        return '/static/img/default-avatar.png'

class Celebrante(models.Model):
    """Modelo para cadastro de celebrantes da paróquia"""
    
    nome_celebrante = models.CharField(max_length=255, verbose_name="Nome do Celebrante")
    ordenacao = models.CharField(max_length=100, verbose_name="Ordenação", blank=True, null=True)
    foto = models.ImageField(upload_to='celebrantes/', verbose_name="Foto", blank=True, null=True)
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return self.nome_celebrante
    
    class Meta:
        verbose_name = "Celebrante"
        verbose_name_plural = "Celebrantes"
        db_table = 'tbcelebrantes'
        ordering = ['nome_celebrante']
    
    def clean(self):
        from django.core.exceptions import ValidationError
        
        # Validação básica
        if not self.nome_celebrante:
            raise ValidationError({'nome_celebrante': 'Nome do celebrante é obrigatório.'})
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class Missa(models.Model):
    """Modelo para cadastro de missas no calendário"""
    
    HORARIOS_CHOICES = [
        ('06:00', '06:00'),
        ('07:00', '07:00'),
        ('08:00', '08:00'),
        ('09:00', '09:00'),
        ('10:00', '10:00'),
        ('11:00', '11:00'),
        ('12:00', '12:00'),
        ('16:00', '16:00'),
        ('17:00', '17:00'),
        ('18:00', '18:00'),
        ('19:00', '19:00'),
        ('19:30', '19:30'),
        ('20:00', '20:00'),
    ]
    
    data = models.DateField(verbose_name="Data da Missa")
    horario = models.CharField(max_length=5, choices=HORARIOS_CHOICES, verbose_name="Horário")
    descricao = models.CharField(max_length=255, verbose_name="Descrição", blank=True, null=True)
    celebrante = models.ForeignKey(Celebrante, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Celebrante")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"Missa - {self.data.strftime('%d/%m/%Y')} às {self.horario}"
    
    class Meta:
        verbose_name = "Missa"
        verbose_name_plural = "Missas"
        db_table = 'tbmissas'
        ordering = ['data', 'horario']
        unique_together = ['data', 'horario']  # Não pode ter duas missas no mesmo dia e horário
    
    def clean(self):
        from django.core.exceptions import ValidationError
        
        # Validação básica
        if not self.data:
            raise ValidationError({'data': 'Data é obrigatória.'})
        
        if not self.horario:
            raise ValidationError({'horario': 'Horário é obrigatório.'})
        
        # Verificar se já existe missa no mesmo dia e horário
        if Missa.objects.filter(data=self.data, horario=self.horario, ativo=True).exclude(pk=self.pk).exists():
            raise ValidationError('Já existe uma missa agendada neste dia e horário.')
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class AgendaMensalMissa(models.Model):
    """Modelo para agenda mensal de missas"""
    data = models.DateField(verbose_name="Data")
    horario = models.TimeField(verbose_name="Horário")
    descricao = models.CharField(max_length=200, verbose_name="Descrição", blank=True, null=True)
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tb_agenda_mensal_missa'
        verbose_name = 'Agenda Mensal de Missa'
        verbose_name_plural = 'Agenda Mensal de Missas'
        ordering = ['data', 'horario']
        unique_together = ['data', 'horario']  # Não pode ter mesmo horário no mesmo dia
    
    def __str__(self):
        return f"{self.data.strftime('%d/%m/%Y')} - {self.horario.strftime('%H:%M')} - {self.descricao or 'Missas'}"
    
    @property
    def dia_semana(self):
        """Retorna o dia da semana por extenso"""
        dias = {
            0: 'Segunda-feira',
            1: 'Terça-feira', 
            2: 'Quarta-feira',
            3: 'Quinta-feira',
            4: 'Sexta-feira',
            5: 'Sábado',
            6: 'Domingo'
        }
        return dias[self.data.weekday()]
    
    @property
    def mes_ano_extenso(self):
        """Retorna mês/ano por extenso"""
        meses = {
            1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
            5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
            9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
        }
        return f"{meses[self.data.month]}/{self.data.year}"


class Dizimista(models.Model):
    """Modelo para cadastro de dizimistas da paróquia"""
    
    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    
    STATUS_CHOICES = [
        (True, 'Ativo'),
        (False, 'Pendente'),
    ]
    
    # Campos obrigatórios
    telefone = models.CharField(max_length=20, verbose_name="Telefone", unique=True)
    nome = models.CharField(max_length=200, verbose_name="Nome Completo")
    
    # Dados pessoais
    email = models.EmailField(verbose_name="E-mail", blank=True, null=True)
    data_nascimento = models.DateField(verbose_name="Data de Nascimento", blank=True, null=True)
    sexo = models.CharField(max_length=1, verbose_name="Sexo", choices=SEXO_CHOICES, blank=True, null=True)
    
    # Endereço
    cep = models.CharField(max_length=10, verbose_name="CEP", blank=True, null=True)
    endereco = models.CharField(max_length=200, verbose_name="Endereço", blank=True, null=True)
    numero = models.CharField(max_length=10, verbose_name="Número", blank=True, null=True)
    complemento = models.CharField(max_length=100, verbose_name="Complemento", blank=True, null=True, help_text="Casa, apartamento, sala, etc.")
    bairro = models.CharField(max_length=100, verbose_name="Bairro", blank=True, null=True)
    cidade = models.CharField(max_length=100, verbose_name="Cidade", blank=True, null=True)
    estado = models.CharField(max_length=2, verbose_name="Estado", blank=True, null=True)
    
    # Foto
    foto = models.ImageField(upload_to='dizimistas/', verbose_name="Foto", blank=True, null=True)
    
    # Dados pessoais adicionais
    cpf = models.CharField(max_length=14, verbose_name="CPF", blank=True, null=True, help_text="Formato: 000.000.000-00")
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor do Dízimo", blank=True, null=True, help_text="Valor que o dizimista deseja doar")
    
    # Status
    status = models.BooleanField(verbose_name="Status", default=False, help_text="True = Ativo, False = Pendente")
    
    # Datas
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.nome} ({limpar_telefone_para_display(self.telefone)})"
    
    class Meta:
        verbose_name = "Dizimista"
        verbose_name_plural = "Dizimistas"
        db_table = 'tbdizimistas'
        ordering = ['nome']
    
    def get_status_display(self):
        """Retorna o status formatado"""
        return "Ativo" if self.status else "Pendente"
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        return "success" if self.status else "warning"
    
    def get_foto_url(self):
        """Retorna a URL da foto ou uma imagem padrão"""
        if self.foto:
            return self.foto.url
        return "/static/img/default-avatar.png"
    
    def clean(self):
        """Validação personalizada"""
        from django.core.exceptions import ValidationError
        
        # Validação do telefone
        if self.telefone:
            # Remove caracteres não numéricos
            telefone_limpo = ''.join(filter(str.isdigit, str(self.telefone)))
            if len(telefone_limpo) < 10:
                raise ValidationError("Telefone deve ter pelo menos 10 dígitos")
        
        # Validação do CEP
        if self.cep:
            cep_limpo = ''.join(filter(str.isdigit, str(self.cep)))
            if len(cep_limpo) != 8:
                raise ValidationError("CEP deve ter 8 dígitos")
        
        # Validação do CPF
        if self.cpf:
            if not self.validar_cpf(self.cpf):
                raise ValidationError("CPF inválido")
    
    def validar_cpf(self, cpf):
        """Valida CPF com dígito verificador"""
        # Remove caracteres não numéricos
        cpf_limpo = ''.join(filter(str.isdigit, str(cpf)))
        
        # Verifica se tem 11 dígitos
        if len(cpf_limpo) != 11:
            return False
        
        # Verifica se todos os dígitos são iguais
        if cpf_limpo == cpf_limpo[0] * 11:
            return False
        
        # Calcula primeiro dígito verificador
        soma = 0
        for i in range(9):
            soma += int(cpf_limpo[i]) * (10 - i)
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto
        
        # Calcula segundo dígito verificador
        soma = 0
        for i in range(10):
            soma += int(cpf_limpo[i]) * (11 - i)
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto
        
        # Verifica se os dígitos calculados são iguais aos do CPF
        return cpf_limpo[-2:] == f"{digito1}{digito2}"
    
    def formatar_cpf(self):
        """Retorna o CPF formatado"""
        if self.cpf:
            cpf_limpo = ''.join(filter(str.isdigit, str(self.cpf)))
            if len(cpf_limpo) == 11:
                return f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
        return self.cpf
    
    def save(self, *args, **kwargs):
        """Salva o modelo com validações"""
        self.clean()
        super().save(*args, **kwargs)

class CelebracoesAgendadas(models.Model):
    """Modelo para celebrações agendadas via WhatsApp"""
    
    TIPO_CHOICES = [
        ('Missa de 7º dia', 'Missa de 7º dia'),
        ('Missa de agradecimento', 'Missa de agradecimento'),
        ('Missa de louvor', 'Missa de louvor'),
        ('Missa de aniversário', 'Missa de aniversário'),
        ('Missa de casamento', 'Missa de casamento'),
        ('Missa de batizado', 'Missa de batizado'),
        ('Missa de primeira comunhão', 'Missa de primeira comunhão'),
        ('Missa de crisma', 'Missa de crisma'),
        ('Outro', 'Outro'),
    ]
    
    STATUS_CHOICES = [
        ('AGENDADA', 'Agendada'),
        ('CONFIRMADA', 'Confirmada'),
        ('REALIZADA', 'Realizada'),
        ('CANCELADA', 'Cancelada'),
        ('PENDENTE', 'Pendente'),
    ]
    
    # Dados da celebração
    tipo_celebracao = models.CharField(max_length=50, verbose_name="Tipo de Celebração", choices=TIPO_CHOICES)
    data_celebracao = models.DateField(verbose_name="Data da Celebração")
    horario = models.TimeField(verbose_name="Horário")
    local = models.CharField(max_length=100, verbose_name="Local", default="Igreja")
    
    # Dados do solicitante
    nome_solicitante = models.CharField(max_length=200, verbose_name="Nome do Solicitante")
    telefone = models.CharField(max_length=20, verbose_name="Telefone")
    email = models.EmailField(verbose_name="E-mail", blank=True, null=True)
    
    # Informações adicionais
    participantes = models.IntegerField(verbose_name="Número de Participantes", default=0)
    observacoes = models.TextField(verbose_name="Observações", blank=True, null=True)
    
    # Status e controle
    status = models.CharField(max_length=20, verbose_name="Status", choices=STATUS_CHOICES, default='AGENDADA')
    
    # Datas
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.tipo_celebracao} - {self.nome_solicitante} ({self.data_celebracao.strftime('%d/%m/%Y')})"
    
    class Meta:
        verbose_name = "Celebração Agendada"
        verbose_name_plural = "Celebrações Agendadas"
        db_table = 'tbcelebracoes'
        ordering = ['data_celebracao', 'horario']
    
    def get_status_display(self):
        """Retorna o status formatado"""
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        status_classes = {
            'AGENDADA': 'primary',
            'CONFIRMADA': 'success',
            'REALIZADA': 'info',
            'CANCELADA': 'danger',
            'PENDENTE': 'warning',
        }
        return status_classes.get(self.status, 'secondary')
    
    def is_futura(self):
        """Verifica se a celebração é futura"""
        from django.utils import timezone
        hoje = timezone.now().date()
        return self.data_celebracao >= hoje
    
    def get_dias_restantes(self):
        """Retorna quantos dias restam até a celebração"""
        from django.utils import timezone
        hoje = timezone.now().date()
        if self.data_celebracao >= hoje:
            return (self.data_celebracao - hoje).days
        return 0
    
    def clean(self):
        """Validação personalizada"""
        from django.core.exceptions import ValidationError
        from django.utils import timezone
        
        # Validação da data
        if self.data_celebracao:
            hoje = timezone.now().date()
            if self.data_celebracao < hoje:
                raise ValidationError("A data da celebração não pode ser no passado")
        
        # Validação do telefone
        if self.telefone:
            telefone_limpo = ''.join(filter(str.isdigit, str(self.telefone)))
            if len(telefone_limpo) < 10:
                raise ValidationError("Telefone deve ter pelo menos 10 dígitos")
        
        # Validação do número de participantes
        if self.participantes and self.participantes < 0:
            raise ValidationError("Número de participantes não pode ser negativo")
    
    def save(self, *args, **kwargs):
        """Salva o modelo com validações"""
        self.clean()
        super().save(*args, **kwargs)





class CadPlano(models.Model):
    """Modelo para cabeçalho do plano de ação"""
    
    titulo_plano = models.CharField(max_length=50, verbose_name="Título do Plano")
    
    def __str__(self):
        return self.titulo_plano
    
    class Meta:
        verbose_name = "Plano de Ação"
        verbose_name_plural = "Planos de Ação"
        db_table = 'cadplano'
        ordering = ['titulo_plano']

class CadItemPlano(models.Model):
    """Modelo para itens do plano de ação"""
    
    plano = models.ForeignKey(CadPlano, on_delete=models.CASCADE, verbose_name="Plano")
    itemacao = models.CharField(max_length=30, verbose_name="Ação")
    hora = models.TimeField(verbose_name="Hora", blank=True, null=True)
    
    def __str__(self):
        hora_str = self.hora.strftime('%H:%M') if self.hora else "Sem hora"
        return f"{self.itemacao} - {hora_str}"
    
    class Meta:
        verbose_name = "Item do Plano"
        verbose_name_plural = "Itens do Plano"
        db_table = 'caditem_plano'
        ordering = ['hora', 'itemacao']


class FuncaoLiturgica(models.Model):
    """Modelo para funções litúrgicas da agenda mensal"""
    
    FUNCAO_CHOICES = [
        ('Primeira Leitura', 'Primeira Leitura'),
        ('Salmos', 'Salmos'),
        ('Segunda Leitura', 'Segunda Leitura'),
        ('Aclamação', 'Aclamação'),
        ('Oração dos Fiéis', 'Oração dos Fiéis'),
        ('Canto de Entrada', 'Canto de Entrada'),
        ('Canto de Comunhão', 'Canto de Comunhão'),
        ('Canto Final', 'Canto Final'),
        ('Acólito', 'Acólito'),
        ('Ministro da Eucaristia', 'Ministro da Eucaristia'),
        ('Cantor', 'Cantor'),
        ('Organista', 'Organista'),
        ('Outro', 'Outro'),
    ]
    
    missa = models.ForeignKey(AgendaMensalMissa, on_delete=models.CASCADE, verbose_name="Missa")
    funcao = models.CharField(max_length=50, choices=FUNCAO_CHOICES, verbose_name="Função")
    membro = models.ForeignKey(Membro, on_delete=models.SET_NULL, verbose_name="Membro", null=True, blank=True)
    ordem = models.IntegerField(verbose_name="Ordem", default=1)
    
    def __str__(self):
        return f"{self.missa.data} {self.missa.horario} - {self.funcao}"
    
    class Meta:
        verbose_name = "Função Litúrgica"
        verbose_name_plural = "Funções Litúrgicas"
        db_table = 'tb_funcao_liturgica'
        ordering = ['missa__data', 'missa__horario', 'ordem']
        unique_together = ['missa', 'funcao', 'ordem']

class DoacaoDizimo(models.Model):
    """Modelo para gestão de doações e dízimos"""
    
    TIPO_CHOICES = [
        ('DIZIMO', 'Dízimo'),
        ('DOACAO', 'Doação'),
        ('OFERTA', 'Oferta'),
        ('OUTRO', 'Outro'),
    ]
    
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('RECEBIDO', 'Recebido'),
        ('ATRASADO', 'Atrasado'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    FORMA_PAGAMENTO_CHOICES = [
        ('DINHEIRO', 'Dinheiro'),
        ('PIX', 'PIX'),
        ('CARTAO', 'Cartão'),
        ('TRANSFERENCIA', 'Transferência'),
        ('CHEQUE', 'Cheque'),
        ('OUTRO', 'Outro'),
    ]
    
    # Relacionamento com dizimista
    dizimista = models.ForeignKey(Dizimista, on_delete=models.CASCADE, verbose_name="Dizimista")
    
    # Dados da doação/dízimo
    tipo = models.CharField(max_length=20, verbose_name="Tipo", choices=TIPO_CHOICES, default='DIZIMO')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor")
    data_vencimento = models.DateField(verbose_name="Data de Vencimento")
    data_recebimento = models.DateField(verbose_name="Data de Recebimento", blank=True, null=True)
    
    # Status e forma de pagamento
    status = models.CharField(max_length=20, verbose_name="Status", choices=STATUS_CHOICES, default='PENDENTE')
    forma_pagamento = models.CharField(max_length=20, verbose_name="Forma de Pagamento", choices=FORMA_PAGAMENTO_CHOICES, blank=True, null=True)
    
    # Observações
    observacoes = models.TextField(verbose_name="Observações", blank=True, null=True)
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.dizimista.nome} - {self.tipo} - R$ {self.valor} - {self.get_status_display()}"
    
    class Meta:
        verbose_name = "Doação/Dízimo"
        verbose_name_plural = "Doações/Dízimos"
        db_table = 'tb_doacao_dizimo'
        ordering = ['-data_vencimento', 'dizimista__nome']
    
    def get_status_display(self):
        """Retorna o status formatado"""
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        status_classes = {
            'PENDENTE': 'warning',
            'RECEBIDO': 'success',
            'ATRASADO': 'danger',
            'CANCELADO': 'secondary',
        }
        return status_classes.get(self.status, 'secondary')
    
    def get_tipo_class(self):
        """Retorna a classe CSS para o tipo"""
        tipo_classes = {
            'DIZIMO': 'primary',
            'DOACAO': 'success',
            'OFERTA': 'info',
            'OUTRO': 'secondary',
        }
        return tipo_classes.get(self.tipo, 'secondary')
    
    def is_atrasado(self):
        """Verifica se está atrasado"""
        from django.utils import timezone
        hoje = timezone.now().date()
        return self.status == 'PENDENTE' and self.data_vencimento < hoje
    
    def get_dias_atraso(self):
        """Retorna quantos dias está atrasado"""
        from django.utils import timezone
        hoje = timezone.now().date()
        if self.is_atrasado():
            return (hoje - self.data_vencimento).days
        return 0
    
    def get_dias_vencimento(self):
        """Retorna quantos dias para o vencimento"""
        from django.utils import timezone
        hoje = timezone.now().date()
        if self.data_vencimento >= hoje:
            return (self.data_vencimento - hoje).days
        return 0
    
    def clean(self):
        """Validação personalizada"""
        from django.core.exceptions import ValidationError
        
        # Validação do valor
        if self.valor and self.valor <= 0:
            raise ValidationError("O valor deve ser maior que zero")
        
        # Validação da data de vencimento
        if self.data_vencimento and self.data_recebimento:
            if self.data_recebimento < self.data_vencimento:
                raise ValidationError("A data de recebimento não pode ser anterior ao vencimento")
    
    def save(self, *args, **kwargs):
        """Salva o modelo com validações"""
        # Atualizar status se estiver atrasado
        if self.status == 'PENDENTE' and self.is_atrasado():
            self.status = 'ATRASADO'
        
        self.clean()
        super().save(*args, **kwargs)

class ConfiguracaoVisual(models.Model):
    """Modelo para configurações visuais da paróquia"""
    
    paroquia = models.OneToOneField(Paroquia, on_delete=models.CASCADE, verbose_name="Paróquia")
    
    # Fotos da paróquia
    foto_capa = models.ImageField(
        upload_to='paroquias/capa/', 
        verbose_name="Foto de Capa (Igreja)",
        help_text="Foto principal da igreja para a página inicial",
        blank=True, 
        null=True
    )
    foto_brasao = models.ImageField(
        upload_to='paroquias/brasao/', 
        verbose_name="Foto do Brasão (Logo)",
        help_text="Logo/brasão da paróquia",
        blank=True, 
        null=True
    )
    foto_padroeiro = models.ImageField(
        upload_to='paroquias/padroeiro/', 
        verbose_name="Foto do(a) Santo(a) Padroeiro(a)",
        help_text="Imagem do santo padroeiro da paróquia",
        blank=True, 
        null=True
    )
    
    # Imagem Principal da Homepage
    imagem_principal = models.ImageField(
        upload_to='paroquias/principal/', 
        verbose_name="Imagem Principal (Homepage)",
        help_text="Imagem principal que aparece no topo da página inicial (dimensões recomendadas: 286x253px)",
        blank=True, 
        null=True
    )
    
    # Redes Sociais
    facebook_url = models.URLField(
        verbose_name="URL do Facebook",
        help_text="Link completo do Facebook da paróquia",
        blank=True, 
        null=True
    )
    instagram_url = models.URLField(
        verbose_name="URL do Instagram",
        help_text="Link completo do Instagram da paróquia",
        blank=True, 
        null=True
    )
    whatsapp_url = models.URLField(
        verbose_name="URL do WhatsApp",
        help_text="Link do WhatsApp (formato: https://wa.me/5511999999999)",
        blank=True, 
        null=True
    )
    youtube_url = models.URLField(
        verbose_name="URL do YouTube",
        help_text="Link completo do canal do YouTube da paróquia",
        blank=True, 
        null=True
    )
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Data de Criação")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"Configuração Visual - {self.paroquia.nome_paroquia}"
    
    class Meta:
        verbose_name = "Configuração Visual"
        verbose_name_plural = "Configurações Visuais"
        db_table = 'tbconfiguracaovisual'
    
    def get_foto_capa_url(self):
        """Retorna URL da foto de capa ou imagem padrão"""
        if self.foto_capa:
            return self.foto_capa.url
        return '/static/img/catedral.jpg'
    
    def get_foto_brasao_url(self):
        """Retorna URL do brasão ou imagem padrão"""
        if self.foto_brasao:
            return self.foto_brasao.url
        return '/static/img/default-logo.png'
    
    def get_foto_padroeiro_url(self):
        """Retorna URL do padroeiro ou imagem padrão"""
        if self.foto_padroeiro:
            return self.foto_padroeiro.url
        return '/static/img/default-padroeiro.png'
    
    def get_imagem_principal_url(self):
        """Retorna URL da imagem principal ou imagem padrão"""
        if self.imagem_principal:
            return self.imagem_principal.url
        return '/static/img/oncristo2.png'


class Evento(models.Model):
    """Modelo para eventos do calendário da paróquia"""
    
    TIPO_CHOICES = [
        ('MISSA', 'Missa'),
        ('CELEBRACAO', 'Celebração'),
        ('REUNIAO', 'Reunião'),
        ('FORMACAO', 'Formação'),
        ('FESTA', 'Festa'),
        ('RETIRO', 'Retiro'),
        ('CONFISSAO', 'Confissão'),
        ('ADORACAO', 'Adoração'),
        ('NOVENA', 'Nove'),
        ('OUTRO', 'Outro'),
    ]
    

    
    # Dados básicos do evento
    titulo = models.CharField(max_length=200, verbose_name="Título do Evento")
    descricao = models.CharField(max_length=255, verbose_name="Descrição", blank=True, null=True)
    tipo = models.CharField(max_length=20, verbose_name="Tipo", choices=TIPO_CHOICES, default='OUTRO')
    
    # Data e horário
    data_inicio = models.DateField(verbose_name="Data de Início")
    hora_inicio = models.TimeField(verbose_name="Hora de Início", blank=True, null=True)
    data_fim = models.DateField(verbose_name="Data de Fim", blank=True, null=True)
    hora_fim = models.TimeField(verbose_name="Hora de Fim", blank=True, null=True)
    
    # Localização
    local = models.CharField(max_length=200, verbose_name="Local", default="Igreja")
    endereco = models.CharField(max_length=300, verbose_name="Endereço", blank=True, null=True)
    
    # Organização
    responsavel = models.CharField(max_length=200, verbose_name="Responsável", blank=True, null=True)
    celebrante = models.ForeignKey(Celebrante, on_delete=models.SET_NULL, verbose_name="Celebrante", blank=True, null=True)
    plano_acao = models.ForeignKey(CadPlano, on_delete=models.SET_NULL, verbose_name="Plano de Ação", blank=True, null=True, help_text="Selecione um plano para carregar as ações automaticamente")
    
    # Participantes
    participantes_esperados = models.IntegerField(verbose_name="Participantes Esperados", default=0, blank=True, null=True)
    participantes_confirmados = models.IntegerField(verbose_name="Participantes Confirmados", default=0, blank=True, null=True)
    
    # Recursos necessários
    recursos_necessarios = models.TextField(verbose_name="Recursos Necessários", blank=True, null=True)
    
    # Configurações
    publico = models.BooleanField(default=True, verbose_name="Evento Público", help_text="Se marcado, o evento aparecerá no calendário público")
    repetir = models.BooleanField(default=False, verbose_name="Evento Recorrente", help_text="Se marcado, o evento se repete")
    
    # Frequência de repetição (se aplicável)
    FREQUENCIA_CHOICES = [
        ('DIARIA', 'Diária'),
        ('SEMANAL', 'Semanal'),
        ('QUINZENAL', 'Quinzenal'),
        ('MENSAL', 'Mensal'),
        ('ANUAL', 'Anual'),
    ]
    frequencia = models.CharField(max_length=20, verbose_name="Frequência", choices=FREQUENCIA_CHOICES, blank=True, null=True)
    fim_repeticao = models.DateField(verbose_name="Fim da Repetição", blank=True, null=True)
    
    # Status e controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.titulo} - {self.data_inicio.strftime('%d/%m/%Y')}"
    
    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        db_table = 'tbeventos'
        ordering = ['data_inicio', 'hora_inicio']
    
    def get_duracao(self):
        """Retorna a duração do evento em horas"""
        if self.hora_inicio and self.hora_fim:
            from datetime import datetime, timedelta
            inicio = datetime.combine(self.data_inicio, self.hora_inicio)
            fim = datetime.combine(self.data_fim or self.data_inicio, self.hora_fim)
            duracao = fim - inicio
            return duracao.total_seconds() / 3600  # Retorna em horas
        return None
    
    def get_duracao_display(self):
        """Retorna a duração formatada para exibição"""
        duracao = self.get_duracao()
        if duracao:
            horas = int(duracao)
            minutos = int((duracao - horas) * 60)
            if horas > 0:
                return f"{horas}h {minutos}min" if minutos > 0 else f"{horas}h"
            else:
                return f"{minutos}min"
        return "Duração não definida"
    
    def is_hoje(self):
        """Verifica se o evento é hoje"""
        from django.utils import timezone
        hoje = timezone.now().date()
        return self.data_inicio == hoje
    
    def is_futuro(self):
        """Verifica se o evento é futuro"""
        from django.utils import timezone
        hoje = timezone.now().date()
        return self.data_inicio > hoje
    
    def is_passado(self):
        """Verifica se o evento é passado"""
        from django.utils import timezone
        hoje = timezone.now().date()
        return self.data_inicio < hoje
    
    def get_status_display(self):
        """Retorna o status do evento baseado na data"""
        if self.is_hoje():
            return "Hoje"
        elif self.is_futuro():
            return "Futuro"
        else:
            return "Passado"
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        if self.is_hoje():
            return "warning"
        elif self.is_futuro():
            return "success"
        else:
            return "secondary"
    

    
    def get_tipo_icon(self):
        """Retorna o ícone FontAwesome para o tipo de evento"""
        icons = {
            'MISSA': 'fas fa-church',
            'CELEBRACAO': 'fas fa-cross',
            'REUNIAO': 'fas fa-users',
            'FORMACAO': 'fas fa-graduation-cap',
            'FESTA': 'fas fa-birthday-cake',
            'RETIRO': 'fas fa-mountain',
            'CONFISSAO': 'fas fa-pray',
            'ADORACAO': 'fas fa-heart',
            'NOVENA': 'fas fa-rosary',
            'OUTRO': 'fas fa-calendar-alt',
        }
        return icons.get(self.tipo, 'fas fa-calendar-alt')
    
    def clean(self):
        """Validação do modelo"""
        from django.core.exceptions import ValidationError
        
        # Verificar se data_fim não é anterior à data_inicio
        if self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError("A data de fim não pode ser anterior à data de início.")
        
        # Verificar se hora_fim não é anterior à hora_inicio (mesmo dia)
        if self.hora_inicio and self.hora_fim and self.data_inicio == self.data_fim:
            if self.hora_fim <= self.hora_inicio:
                raise ValidationError("A hora de fim deve ser posterior à hora de início.")
        
        # Verificar se fim_repeticao não é anterior à data_inicio
        if self.repetir and self.fim_repeticao and self.fim_repeticao < self.data_inicio:
            raise ValidationError("A data de fim da repetição não pode ser anterior à data de início.")
    
    def save(self, *args, **kwargs):
        """Salva o evento e cria eventos recorrentes se necessário"""
        self.clean()
        super().save(*args, **kwargs)
        
        # Se for um evento recorrente, criar eventos futuros
        if self.repetir and self.frequencia and self.fim_repeticao:
            self.criar_eventos_recorrentes()
    
    def criar_eventos_recorrentes(self):
        """Cria eventos recorrentes baseados na frequência"""
        from datetime import timedelta
        from django.utils import timezone
        
        # Não criar se já existem eventos futuros
        eventos_futuros = Evento.objects.filter(
            titulo=self.titulo,
            data_inicio__gt=self.data_inicio,
            data_inicio__lte=self.fim_repeticao
        ).exclude(id=self.id)
        
        if eventos_futuros.exists():
            return
        
        # Calcular próximo evento
        proxima_data = self.data_inicio
        while proxima_data <= self.fim_repeticao:
            if self.frequencia == 'DIARIA':
                proxima_data += timedelta(days=1)
            elif self.frequencia == 'SEMANAL':
                proxima_data += timedelta(weeks=1)
            elif self.frequencia == 'QUINZENAL':
                proxima_data += timedelta(weeks=2)
            elif self.frequencia == 'MENSAL':
                # Adicionar um mês (aproximado)
                if proxima_data.month == 12:
                    proxima_data = proxima_data.replace(year=proxima_data.year + 1, month=1)
                else:
                    proxima_data = proxima_data.replace(month=proxima_data.month + 1)
            elif self.frequencia == 'ANUAL':
                proxima_data = proxima_data.replace(year=proxima_data.year + 1)
            
            if proxima_data <= self.fim_repeticao:
                # Criar novo evento
                novo_evento = Evento.objects.create(
                    titulo=self.titulo,
                    descricao=self.descricao,
                    tipo=self.tipo,
                    data_inicio=proxima_data,
                    hora_inicio=self.hora_inicio,
                    data_fim=self.data_fim,
                    hora_fim=self.hora_fim,
                    local=self.local,
                    endereco=self.endereco,
                    responsavel=self.responsavel,
                    celebrante=self.celebrante,
                    participantes_esperados=self.participantes_esperados,
                    participantes_confirmados=self.participantes_confirmados,
                    recursos_necessarios=self.recursos_necessarios,
                    publico=self.publico,
                    repetir=False,  # Não repetir os eventos criados
                    ativo=self.ativo
                )

class Aviso(models.Model):
    """Modelo para cadastro de avisos da paróquia"""
    
    data_realizar = models.DateField(verbose_name="Data a Realizar")
    titulo_aviso = models.CharField(max_length=100, verbose_name="Título do Aviso")
    texto_aviso = models.CharField(max_length=255, verbose_name="Aviso")
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.titulo_aviso} - {self.data_realizar.strftime('%d/%m/%Y')}"
    
    class Meta:
        verbose_name = "Aviso"
        verbose_name_plural = "Avisos"
        db_table = 'tbaviso'
        ordering = ['data_realizar', 'titulo_aviso']
    
    def is_futuro(self):
        """Verifica se o aviso é futuro"""
        from django.utils import timezone
        return self.data_realizar > timezone.now().date()
    
    def is_hoje(self):
        """Verifica se o aviso é para hoje"""
        from django.utils import timezone
        return self.data_realizar == timezone.now().date()
    
    def get_status_display(self):
        """Retorna o status do aviso"""
        if self.is_hoje():
            return "Hoje"
        elif self.is_futuro():
            return "Futuro"
        else:
            return "Passado"
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        if self.is_hoje():
            return "warning"
        elif self.is_futuro():
            return "success"
        else:
            return "secondary"




class Mural(models.Model):
    """Modelo para mural de fotos da paróquia"""
    data_mural = models.DateField(verbose_name="Data do Evento")
    titulo_mural = models.CharField(max_length=100, verbose_name="Título do Mural")
    foto1_mural = models.ImageField(upload_to='mural/', verbose_name="Foto 1", blank=True, null=True)
    foto2_mural = models.ImageField(upload_to='mural/', verbose_name="Foto 2", blank=True, null=True)
    foto3_mural = models.ImageField(upload_to='mural/', verbose_name="Foto 3", blank=True, null=True)
    foto4_mural = models.ImageField(upload_to='mural/', verbose_name="Foto 4", blank=True, null=True)
    foto5_mural = models.ImageField(upload_to='mural/', verbose_name="Foto 5", blank=True, null=True)
    legenda1_mural = models.CharField(max_length=100, verbose_name="Legenda Foto 1", blank=True, null=True)
    legenda2_mural = models.CharField(max_length=100, verbose_name="Legenda Foto 2", blank=True, null=True)
    legenda3_mural = models.CharField(max_length=100, verbose_name="Legenda Foto 3", blank=True, null=True)
    legenda4_mural = models.CharField(max_length=100, verbose_name="Legenda Foto 4", blank=True, null=True)
    legenda5_mural = models.CharField(max_length=100, verbose_name="Legenda Foto 5", blank=True, null=True)
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.titulo_mural} - {self.data_mural.strftime('%d/%m/%Y')}"
    
    class Meta:
        verbose_name = "Mural"
        verbose_name_plural = "Mural"
        db_table = 'tbmural'
        ordering = ['-data_mural', '-data_cadastro']
    
    def get_foto_url(self, foto_field):
        """Retorna a URL da foto especificada"""
        foto = getattr(self, foto_field, None)
        if foto and hasattr(foto, 'url'):
            return foto.url
        return '/static/img/default-avatar.png'
    
    def get_fotos_count(self):
        """Retorna o número de fotos cadastradas"""
        fotos = [self.foto1_mural, self.foto2_mural, self.foto3_mural, self.foto4_mural, self.foto5_mural]
        return len([f for f in fotos if f])
    
    def get_legendas_count(self):
        """Retorna o número de legendas cadastradas"""
        legendas = [self.legenda1_mural, self.legenda2_mural, self.legenda3_mural, self.legenda4_mural, self.legenda5_mural]
        return len([l for l in legendas if l])

class MensagemWhatsApp(models.Model):
    """Modelo para armazenar mensagens enviadas via WhatsApp"""
    
    TIPO_DESTINATARIO_CHOICES = [
        ('DIZIMISTAS', 'Dizimistas'),
        ('MEMBROS', 'Membros'),
    ]
    
    TIPO_MIDIA_CHOICES = [
        ('TEXTO', 'Texto'),
        ('IMAGEM', 'Imagem'),
        ('AUDIO', 'Áudio'),
        ('VIDEO', 'Vídeo'),
    ]
    
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('ENVIADA', 'Enviada'),
        ('ENTREGUE', 'Entregue'),
        ('LIDA', 'Lida'),
        ('ERRO', 'Erro'),
    ]
    
    # Informações da mensagem
    destinatario_tipo = models.CharField(max_length=20, choices=TIPO_DESTINATARIO_CHOICES, verbose_name="Tipo de Destinatário")
    tipo_midia = models.CharField(max_length=10, choices=TIPO_MIDIA_CHOICES, default='TEXTO', verbose_name="Tipo de Mídia")
    texto = models.TextField(verbose_name="Texto da Mensagem")
    
    # Controle de envio
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    data_envio = models.DateTimeField(auto_now_add=True, verbose_name="Data de Envio")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    # Resposta da API
    api_response = models.JSONField(verbose_name="Resposta da API", blank=True, null=True)
    mensagem_id = models.CharField(max_length=100, verbose_name="ID da Mensagem", blank=True, null=True)
    erro = models.TextField(verbose_name="Erro", blank=True, null=True)
    
    # Estatísticas
    total_enviadas = models.IntegerField(default=0, verbose_name="Total Enviadas")
    sucessos = models.IntegerField(default=0, verbose_name="Sucessos")
    erros = models.IntegerField(default=0, verbose_name="Erros")
    
    # Usuário que enviou
    usuario = models.ForeignKey('paroquia.CustomUser', on_delete=models.SET_NULL, verbose_name="Usuário", null=True)
    
    def __str__(self):
        return f"{self.get_destinatario_tipo_display()} - {self.texto[:50]}..."
    
    class Meta:
        verbose_name = "Mensagem WhatsApp"
        verbose_name_plural = "Mensagens WhatsApp"
        db_table = 'mensagem_whatsapp'
        ordering = ['-data_envio']
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        status_classes = {
            'PENDENTE': 'warning',
            'ENVIADA': 'info',
            'ENTREGUE': 'success',
            'LIDA': 'primary',
            'ERRO': 'danger',
        }
        return status_classes.get(self.status, 'secondary')
    
    def atualizar_estatisticas(self):
        """Atualiza as estatísticas da mensagem"""
        # Aqui você pode implementar lógica para buscar estatísticas da API
        pass

class PedidoOracao(models.Model):
    """Modelo para cadastro de pedidos de orações"""
    
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('REALIZADO', 'Realizado'),
    ]
    
    # Dados do solicitante
    nome_solicitante = models.CharField(max_length=200, verbose_name="Nome do Solicitante")
    telefone_pedinte = models.CharField(max_length=20, verbose_name="Telefone do Pedinte")
    
    # Dados do pedido
    data_pedido = models.DateField(verbose_name="Data do Pedido")
    tipo_oracao = models.CharField(max_length=100, verbose_name="Tipo de Oração", help_text="Ex: Agradecimento, Pedido pela saúde, etc.")
    descricao = models.TextField(verbose_name="Descrição", help_text="Detalhes do pedido de oração")
    
    # Status
    status = models.CharField(max_length=20, verbose_name="Status", choices=STATUS_CHOICES, default='PENDENTE')
    
    # Usuário que fez o pedido (relacionamento com User do Django)
    usuario = models.ForeignKey('paroquia.CustomUser', on_delete=models.CASCADE, verbose_name="Usuário", null=True, blank=True)
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return f"{self.nome_solicitante} - {self.tipo_oracao} ({self.get_status_display()})"
    
    class Meta:
        verbose_name = "Pedido de Oração"
        verbose_name_plural = "Pedidos de Orações"
        db_table = 'tboracoes'
        ordering = ['-data_pedido', '-data_cadastro']
    
    def get_status_display(self):
        """Retorna o status formatado"""
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
    
    def get_status_class(self):
        """Retorna a classe CSS para o status"""
        if self.status == 'PENDENTE':
            return 'warning'
        elif self.status == 'REALIZADO':
            return 'success'
        return 'secondary'
    
    def is_pendente(self):
        """Verifica se o pedido está pendente"""
        return self.status == 'PENDENTE'
    
    def is_realizado(self):
        """Verifica se o pedido foi realizado"""
        return self.status == 'REALIZADO'
    
    def clean(self):
        """Validação personalizada"""
        from django.core.exceptions import ValidationError
        
        if not self.nome_solicitante.strip():
            raise ValidationError("Nome do solicitante é obrigatório.")
        
        if not self.telefone_pedinte.strip():
            raise ValidationError("Telefone do pedinte é obrigatório.")
        
        if not self.tipo_oracao.strip():
            raise ValidationError("Tipo de oração é obrigatório.")
        
        if not self.descricao.strip():
            raise ValidationError("Descrição é obrigatória.")
    
    def save(self, *args, **kwargs):
        """Salva o pedido com validação"""
        self.clean()
        super().save(*args, **kwargs)

class Banner(models.Model):
    """Modelo para banners de patrocinadores na home"""
    titulo = models.CharField(max_length=100, help_text="Nome do patrocinador")
    descricao = models.TextField(help_text="Descrição do comercial/patrocinador")
    imagem = models.ImageField(upload_to='banners/', help_text="Imagem do banner")
    link = models.URLField(blank=True, null=True, help_text="Link para o site do patrocinador (opcional)")
    telefone = models.CharField(max_length=20, blank=True, null=True, help_text="Telefone do patrocinador")
    endereco = models.CharField(max_length=200, blank=True, null=True, help_text="Endereço do patrocinador")
    ordem = models.IntegerField(default=0, help_text="Ordem de exibição (menor número aparece primeiro)")
    ativo = models.BooleanField(default=True, help_text="Se o banner está ativo")
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['ordem', 'titulo']
        verbose_name = 'Banner'
        verbose_name_plural = 'Banners'
    
    def __str__(self):
        return f"{self.titulo} - {'Ativo' if self.ativo else 'Inativo'}"
    
    def get_absolute_url(self):
        return self.link if self.link else '#'

class CustomUser(AbstractUser):
    """
    Modelo de usuário personalizado que usa email como username
    """
    # Remover o campo username padrão
    username = None
    
    # Usar email como identificador único
    email = models.EmailField(unique=True, verbose_name="E-mail")
    
    # Campos adicionais se necessário
    telefone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefone")
    
    # Configurar email como USERNAME_FIELD
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # Sem campos obrigatórios adicionais
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email
    
    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
