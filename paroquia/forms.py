from django import forms
from django.core.exceptions import ValidationError
from .models import Paroquia, Diocese, Grupos, Funcao, Membro, Celebrante, Missa, AgendaMensalMissa, DoacaoDizimo, Dizimista, Evento, Aviso, CadPlano, CadItemPlano, FuncaoLiturgica, ConfiguracaoVisual, CelebracoesAgendadas, Mural, MensagemWhatsApp, PedidoOracao, Banner
import re
from django.utils import timezone
from datetime import date

class DateInputWidget(forms.DateInput):
    """Widget personalizado para campos de data que formata corretamente para HTML5"""
    input_type = 'date'
    
    def format_value(self, value):
        """Formata o valor da data para o formato YYYY-MM-DD esperado pelo HTML5"""
        if value is None:
            return ''
        if isinstance(value, date):
            return value.strftime('%Y-%m-%d')
        elif isinstance(value, str):
            # Se já é uma string, verificar se está no formato correto
            try:
                # Tentar converter para date e depois formatar
                from datetime import datetime
                parsed_date = datetime.strptime(value, '%Y-%m-%d').date()
                return parsed_date.strftime('%Y-%m-%d')
            except ValueError:
                return value
        return value

class DioceseForm(forms.ModelForm):
    class Meta:
        model = Diocese
        fields = ['nome_diocesse', 'endereco', 'numero', 'complemento', 'cidade', 'uf', 'cep', 'telefone', 'email', 'bispo', 'contato_diocesse', 'foto_bispo', 'ativo']
        widgets = {
            'cep': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Digite o CEP', 'style': 'font-weight:bold;'}),
        }

class ParoquiaForm(forms.ModelForm):
    class Meta:
        model = Paroquia
        fields = [
            'nome_paroquia', 'diocese', 'cep', 'endereco', 'cidade', 'uf', 'bairro',
            'telefone', 'email', 'paroco', 'foto_paroco', 'secretario',
            'cnpj', 'banco', 'agencia', 'conta',
            'pix_chave', 'pix_tipo', 'pix_beneficiario', 'pix_cidade', 'pix_uf'
        ]
        widgets = {
            'nome_paroquia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o nome da paróquia'
            }),
            'diocese': forms.Select(attrs={
                'class': 'form-control'
            }),
            'cep': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '00000-000',
                'id': 'cep'
            }),
            'endereco': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Digite o endereço completo'
            }),
            'cidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite a cidade'
            }),
            'uf': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('AC', 'Acre'),
                ('AL', 'Alagoas'),
                ('AP', 'Amapá'),
                ('AM', 'Amazonas'),
                ('BA', 'Bahia'),
                ('CE', 'Ceará'),
                ('DF', 'Distrito Federal'),
                ('ES', 'Espírito Santo'),
                ('GO', 'Goiás'),
                ('MA', 'Maranhão'),
                ('MT', 'Mato Grosso'),
                ('MS', 'Mato Grosso do Sul'),
                ('MG', 'Minas Gerais'),
                ('PA', 'Pará'),
                ('PB', 'Paraíba'),
                ('PR', 'Paraná'),
                ('PE', 'Pernambuco'),
                ('PI', 'Piauí'),
                ('RJ', 'Rio de Janeiro'),
                ('RN', 'Rio Grande do Norte'),
                ('RS', 'Rio Grande do Sul'),
                ('RO', 'Rondônia'),
                ('RR', 'Roraima'),
                ('SC', 'Santa Catarina'),
                ('SP', 'São Paulo'),
                ('SE', 'Sergipe'),
                ('TO', 'Tocantins'),
            ]),
            'bairro': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o bairro'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'paroquia@exemplo.com'
            }),
            'paroco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do pároco'
            }),
            'foto_paroco': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'secretario': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do secretário(a)'
            }),
            'cnpj': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '00.000.000/0000-00'
            }),
            'banco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do banco'
            }),
            'agencia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número da agência'
            }),
            'conta': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número da conta'
            }),
            'pix_chave': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Chave PIX (CPF, CNPJ, e-mail, telefone ou chave aleatória)'
            }),
            'pix_tipo': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione o tipo...'),
                ('cpf', 'CPF'),
                ('cnpj', 'CNPJ'),
                ('email', 'E-mail'),
                ('telefone', 'Telefone'),
                ('aleatoria', 'Chave Aleatória'),
            ]),
            'pix_beneficiario': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do beneficiário PIX'
            }),
            'pix_cidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cidade do beneficiário PIX'
            }),
            'pix_uf': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('AC', 'Acre'),
                ('AL', 'Alagoas'),
                ('AP', 'Amapá'),
                ('AM', 'Amazonas'),
                ('BA', 'Bahia'),
                ('CE', 'Ceará'),
                ('DF', 'Distrito Federal'),
                ('ES', 'Espírito Santo'),
                ('GO', 'Goiás'),
                ('MA', 'Maranhão'),
                ('MT', 'Mato Grosso'),
                ('MS', 'Mato Grosso do Sul'),
                ('MG', 'Minas Gerais'),
                ('PA', 'Pará'),
                ('PB', 'Paraíba'),
                ('PR', 'Paraná'),
                ('PE', 'Pernambuco'),
                ('PI', 'Piauí'),
                ('RJ', 'Rio de Janeiro'),
                ('RN', 'Rio Grande do Norte'),
                ('RS', 'Rio Grande do Sul'),
                ('RO', 'Rondônia'),
                ('RR', 'Roraima'),
                ('SC', 'Santa Catarina'),
                ('SP', 'São Paulo'),
                ('SE', 'Sergipe'),
                ('TO', 'Tocantins'),
            ]),
        }
        labels = {
            'nome_paroquia': 'Nome da Paróquia',
            'diocese': 'Diocese',
            'cep': 'CEP',
            'endereco': 'Endereço',
            'cidade': 'Cidade',
            'uf': 'UF',
            'bairro': 'Bairro',
            'telefone': 'Telefone',
            'email': 'E-mail',
            'paroco': 'Pároco',
            'foto_paroco': 'Foto do Pároco',
            'secretario': 'Secretário(a)',
            'cnpj': 'CNPJ',
            'banco': 'Banco',
            'agencia': 'Agência',
            'conta': 'Conta',
            'pix_chave': 'Chave PIX',
            'pix_tipo': 'Tipo da Chave PIX',
            'pix_beneficiario': 'Nome do Beneficiário PIX',
            'pix_cidade': 'Cidade do Beneficiário PIX',
            'pix_uf': 'UF do Beneficiário PIX',
        }

    def clean_cep(self):
        cep = self.cleaned_data.get('cep')
        if cep:
            # Remove caracteres não numéricos
            cep_limpo = re.sub(r'[^0-9]', '', cep)
            if len(cep_limpo) != 8:
                raise ValidationError('CEP deve ter 8 dígitos.')
            # Formata o CEP
            return f"{cep_limpo[:5]}-{cep_limpo[5:]}"
        return cep

    def clean_cnpj(self):
        cnpj = self.cleaned_data.get('cnpj')
        if cnpj:
            # Remove caracteres não numéricos
            cnpj_limpo = re.sub(r'[^0-9]', '', cnpj)
            if len(cnpj_limpo) != 14:
                raise ValidationError('CNPJ deve ter 14 dígitos.')
            
            # Validação do dígito verificador
            if not self.validar_cnpj(cnpj_limpo):
                raise ValidationError('CNPJ inválido. Verifique os dígitos verificadores.')
            
            # Formata o CNPJ
            return f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}"
        return cnpj
    
    def validar_cnpj(self, cnpj):
        """Valida o CNPJ usando o algoritmo de dígito verificador"""
        if len(cnpj) != 14:
            return False
        
        # Verifica se todos os dígitos são iguais
        if cnpj == cnpj[0] * 14:
            return False
        
        # Calcula o primeiro dígito verificador
        soma = 0
        peso = 5
        for i in range(12):
            soma += int(cnpj[i]) * peso
            peso = peso - 1 if peso > 2 else 9
        
        digito1 = 11 - (soma % 11)
        if digito1 > 9:
            digito1 = 0
        
        # Calcula o segundo dígito verificador
        soma = 0
        peso = 6
        for i in range(13):
            soma += int(cnpj[i]) * peso
            peso = peso - 1 if peso > 2 else 9
        
        digito2 = 11 - (soma % 11)
        if digito2 > 9:
            digito2 = 0
        
        # Verifica se os dígitos calculados são iguais aos informados
        return int(cnpj[12]) == digito1 and int(cnpj[13]) == digito2

    def clean_telefone(self):
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remove caracteres não numéricos
            telefone_limpo = re.sub(r'[^0-9]', '', telefone)
            if len(telefone_limpo) < 10 or len(telefone_limpo) > 11:
                raise ValidationError('Telefone deve ter 10 ou 11 dígitos.')
            # Formata o telefone
            if len(telefone_limpo) == 11:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
            else:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        return telefone

    def clean_foto_paroco(self):
        foto = self.cleaned_data.get('foto_paroco')
        if foto:
            # Verifica o tamanho do arquivo (máximo 5MB)
            if foto.size > 5 * 1024 * 1024:
                raise ValidationError('A foto deve ter no máximo 5MB.')
            # Verifica o tipo do arquivo
            if not foto.content_type.startswith('image/'):
                raise ValidationError('O arquivo deve ser uma imagem.')
        return foto

class ParoquiaSearchForm(forms.Form):
    nome = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome da paróquia'
        })
    )
    cidade = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por cidade'
        })
    )
    diocese = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Todas as dioceses",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['diocese'].queryset = Diocese.objects.filter(ativo=True)

class GruposForm(forms.ModelForm):
    # Campo para eventos (similar ao campo de horários da paróquia)
    eventos = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: primeira leitura, segunda leitura, salmos'
        }),
        required=False,
        label="Eventos do Grupo",
        help_text="Eventos/atividades do grupo separados por vírgula"
    )
    
    class Meta:
        model = Grupos
        fields = ['nome_grupo', 'ativo']
        widgets = {
            'nome_grupo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o nome do grupo'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'nome_grupo': 'Nome do Grupo',
            'ativo': 'Ativo'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Carregar eventos existentes
            eventos_list = self.instance.get_eventos_list()
            self.fields['eventos'].initial = ', '.join(eventos_list)
    
    def clean_eventos(self):
        """Limpa e valida o campo eventos"""
        eventos_text = self.cleaned_data.get('eventos', '')
        if eventos_text:
            # Dividir por vírgula e limpar espaços
            eventos_list = [evento.strip() for evento in eventos_text.split(',') if evento.strip()]
            return ', '.join(eventos_list)
        return ''
    
    def save(self, commit=True):
        grupo = super().save(commit=False)
        
        # Salvar eventos
        eventos_text = self.cleaned_data.get('eventos', '')
        if eventos_text:
            eventos_list = [evento.strip() for evento in eventos_text.split(',') if evento.strip()]
            grupo.set_eventos_list(eventos_list)
        else:
            grupo.set_eventos_list([])
        
        if commit:
            grupo.save()
        return grupo

class FuncaoForm(forms.ModelForm):
    class Meta:
        model = Funcao
        fields = ['nome_funcao', 'grupo']
        widgets = {
            'nome_funcao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o nome da função'
            }),
            'grupo': forms.Select(attrs={
                'class': 'form-select'
            })
        }
        labels = {
            'nome_funcao': 'Nome da Função',
            'grupo': 'Grupo'
        }

class MembroSearchForm(forms.Form):
    """Form para busca de membros"""
    nome = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome ou apelido'
        })
    )
    telefone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por telefone'
        })
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os status')] + Membro.STATUS_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

class MembroForm(forms.ModelForm):
    """Form para edição de membros"""
    class Meta:
        model = Membro
        fields = [
            'telefone', 'nome_completo', 'apelido', 'foto', 'cep', 'endereco', 'numero', 'complemento',
            'bairro', 'cidade', 'estado', 'data_nascimento', 'sexo', 'estado_civil',
            'funcao_pretendida', 'status', 'membro_ativo', 'grupo', 'funcao'
        ]
        widgets = {
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000'
            }),
            'nome_completo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do membro'
            }),
            'apelido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apelido (nome pelo qual é conhecido)'
            }),
            'foto': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'cep': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '00000-000'
            }),
            'endereco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Endereço completo'
            }),
            'numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número'
            }),
            'complemento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Complemento (apto, casa, etc.)'
            }),
            'bairro': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Bairro'
            }),
            'cidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cidade'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('AC', 'Acre'),
                ('AL', 'Alagoas'),
                ('AP', 'Amapá'),
                ('AM', 'Amazonas'),
                ('BA', 'Bahia'),
                ('CE', 'Ceará'),
                ('DF', 'Distrito Federal'),
                ('ES', 'Espírito Santo'),
                ('GO', 'Goiás'),
                ('MA', 'Maranhão'),
                ('MT', 'Mato Grosso'),
                ('MS', 'Mato Grosso do Sul'),
                ('MG', 'Minas Gerais'),
                ('PA', 'Pará'),
                ('PB', 'Paraíba'),
                ('PR', 'Paraná'),
                ('PE', 'Pernambuco'),
                ('PI', 'Piauí'),
                ('RJ', 'Rio de Janeiro'),
                ('RN', 'Rio Grande do Norte'),
                ('RS', 'Rio Grande do Sul'),
                ('RO', 'Rondônia'),
                ('RR', 'Roraima'),
                ('SC', 'Santa Catarina'),
                ('SP', 'São Paulo'),
                ('SE', 'Sergipe'),
                ('TO', 'Tocantins'),
            ]),
            'data_nascimento': DateInputWidget(attrs={
                'class': 'form-control'
            }),
            'sexo': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('M', 'Masculino'),
                ('F', 'Feminino'),
            ]),
            'estado_civil': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('solteiro', 'Solteiro(a)'),
                ('casado', 'Casado(a)'),
                ('divorciado', 'Divorciado(a)'),
                ('viuvo', 'Viúvo(a)'),
                ('separado', 'Separado(a)'),
            ]),
            'funcao_pretendida': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Função pretendida'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'membro_ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'grupo': forms.Select(attrs={
                'class': 'form-control'
            }),
            'funcao': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'telefone': 'Telefone',
            'nome_completo': 'Nome Completo',
            'apelido': 'Apelido',
            'cep': 'CEP',
            'endereco': 'Endereço',
            'numero': 'Número',
            'complemento': 'Complemento',
            'bairro': 'Bairro',
            'cidade': 'Cidade',
            'estado': 'Estado',
            'data_nascimento': 'Data de Nascimento',
            'sexo': 'Sexo',
            'estado_civil': 'Estado Civil',
            'funcao_pretendida': 'Função Pretendida',
            'status': 'Status',
            'membro_ativo': 'Membro Ativo',
            'grupo': 'Grupo',
            'funcao': 'Função',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar funções baseado no grupo selecionado
        if self.instance.pk and self.instance.grupo:
            self.fields['funcao'].queryset = Funcao.objects.filter(grupo=self.instance.grupo)
        else:
            self.fields['funcao'].queryset = Funcao.objects.none()

    def clean_cep(self):
        cep = self.cleaned_data.get('cep')
        if cep:
            # Remove caracteres não numéricos
            cep_limpo = re.sub(r'[^0-9]', '', cep)
            if len(cep_limpo) != 8:
                raise ValidationError('CEP deve ter 8 dígitos.')
        return cep

    def clean_estado(self):
        estado = self.cleaned_data.get('estado')
        if estado:
            estados_validos = [
                'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
                'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
                'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
            ]
            if estado.upper() not in estados_validos:
                raise ValidationError('Estado inválido.')
        return estado

    def clean_telefone(self):
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remove caracteres não numéricos
            telefone_limpo = re.sub(r'[^0-9]', '', telefone)
            
            # Verifica se tem 10 ou 11 dígitos (sem o 55)
            if len(telefone_limpo) < 10 or len(telefone_limpo) > 11:
                raise ValidationError('Telefone deve ter 10 ou 11 dígitos (DDD + número).')
            
            # Se tem 13 dígitos (55 + DDD + número), remove o 55
            if len(telefone_limpo) == 13 and telefone_limpo.startswith('55'):
                telefone_limpo = telefone_limpo[2:]
            
            # Formata o telefone
            if len(telefone_limpo) == 11:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
            else:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        return telefone 

class CelebranteSearchForm(forms.Form):
    """Form para busca de celebrantes"""
    nome = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome do celebrante'
        })
    )

class CelebranteForm(forms.ModelForm):
    """Form para celebrantes"""
    class Meta:
        model = Celebrante
        fields = ['nome_celebrante', 'ordenacao', 'foto', 'ativo']
        widgets = {
            'nome_celebrante': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do celebrante'
            }),
            'ordenacao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Tipo de ordenação (ex: Padre, Diácono, etc.)'
            }),
            'foto': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'nome_celebrante': 'Nome do Celebrante',
            'ordenacao': 'Ordenação',
            'foto': 'Foto',
            'ativo': 'Ativo',
        }

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        if foto:
            # Verifica o tamanho do arquivo (máximo 5MB)
            if foto.size > 5 * 1024 * 1024:
                raise ValidationError('A foto deve ter no máximo 5MB.')
            # Verifica o tipo do arquivo
            if not foto.content_type.startswith('image/'):
                raise ValidationError('O arquivo deve ser uma imagem.')
        return foto 

class MissaSearchForm(forms.Form):
    """Form para busca de missas por data"""
    mes_ano = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'type': 'month',
            'placeholder': 'Selecione o mês/ano'
        }),
        label="Mês/Ano"
    )
    
    def clean_mes_ano(self):
        mes_ano = self.cleaned_data.get('mes_ano')
        if mes_ano:
            try:
                # Converter string "YYYY-MM" para objeto date
                from datetime import datetime
                data = datetime.strptime(mes_ano + '-01', '%Y-%m-%d').date()
                return data
            except ValueError:
                raise ValidationError('Formato inválido. Use o formato MM/AAAA.')
        return None

class MissaForm(forms.ModelForm):
    """Form para missas"""
    class Meta:
        model = Missa
        fields = ['data', 'horario', 'descricao', 'celebrante', 'ativo']
        widgets = {
            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'horario': forms.Select(attrs={
                'class': 'form-control'
            }),
            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Descrição da missa (opcional)'
            }),
            'celebrante': forms.Select(attrs={
                'class': 'form-control'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'data': 'Data da Missa',
            'horario': 'Horário',
            'descricao': 'Descrição',
            'celebrante': 'Celebrante',
            'ativo': 'Ativo',
        }

class CalendarioMissaForm(forms.Form):
    """Form para seleção de mês/ano para criar calendário"""
    mes_ano = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'type': 'month',
            'required': True
        }),
        label="Selecione o Mês/Ano"
    )
    
    def clean_mes_ano(self):
        mes_ano = self.cleaned_data['mes_ano']
        try:
            # Converter string "YYYY-MM" para objeto date
            from datetime import datetime
            data = datetime.strptime(mes_ano + '-01', '%Y-%m-%d').date()
            return data
        except ValueError:
            raise ValidationError('Formato inválido. Use o formato MM/AAAA.') 

# HorarioCelebracaoForm removido - funcionalidade substituída pelos horários fixos da paróquia 

class ParoquiaHorariosForm(forms.ModelForm):
    """Formulário para gerenciar horários fixos da paróquia"""
    
    # Campos para cada dia da semana
    domingo_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 09:00, 18:00'
        }),
        required=False,
        label="Domingo",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    segunda_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 19:00'
        }),
        required=False,
        label="Segunda-feira",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    terca_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 19:00'
        }),
        required=False,
        label="Terça-feira",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    quarta_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 19:00'
        }),
        required=False,
        label="Quarta-feira",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    quinta_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 19:00'
        }),
        required=False,
        label="Quinta-feira",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    sexta_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 19:00'
        }),
        required=False,
        label="Sexta-feira",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    sabado_horarios = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 07:00, 18:00'
        }),
        required=False,
        label="Sábado",
        help_text="Horários separados por vírgula (HH:MM)"
    )
    
    class Meta:
        model = Paroquia
        fields = []  # Não usamos campos do modelo diretamente
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Carregar horários existentes
            horarios_fixos = self.instance.get_horarios_fixos()
            
            self.fields['domingo_horarios'].initial = ', '.join(horarios_fixos.get('domingo', []))
            self.fields['segunda_horarios'].initial = ', '.join(horarios_fixos.get('segunda', []))
            self.fields['terca_horarios'].initial = ', '.join(horarios_fixos.get('terca', []))
            self.fields['quarta_horarios'].initial = ', '.join(horarios_fixos.get('quarta', []))
            self.fields['quinta_horarios'].initial = ', '.join(horarios_fixos.get('quinta', []))
            self.fields['sexta_horarios'].initial = ', '.join(horarios_fixos.get('sexta', []))
            self.fields['sabado_horarios'].initial = ', '.join(horarios_fixos.get('sabado', []))
    
    def clean_horario_field(self, horarios_text, dia_nome):
        """Valida e processa horários de um campo específico"""
        if not horarios_text.strip():
            return []
        
        horarios_list = []
        for horario in horarios_text.split(','):
            horario = horario.strip()
            if horario:
                try:
                    from datetime import datetime
                    datetime.strptime(horario, '%H:%M')
                    horarios_list.append(horario)
                except ValueError:
                    raise ValidationError(f'Horário "{horario}" em {dia_nome} deve estar no formato HH:MM')
        
        return sorted(horarios_list)  # Ordenar horários
    
    def clean_domingo_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('domingo_horarios', ''), 'Domingo')
    
    def clean_segunda_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('segunda_horarios', ''), 'Segunda-feira')
    
    def clean_terca_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('terca_horarios', ''), 'Terça-feira')
    
    def clean_quarta_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('quarta_horarios', ''), 'Quarta-feira')
    
    def clean_quinta_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('quinta_horarios', ''), 'Quinta-feira')
    
    def clean_sexta_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('sexta_horarios', ''), 'Sexta-feira')
    
    def clean_sabado_horarios(self):
        return self.clean_horario_field(self.cleaned_data.get('sabado_horarios', ''), 'Sábado')
    
    def save(self, commit=True):
        # Coletar todos os horários
        horarios_fixos = {
            'domingo': self.cleaned_data.get('domingo_horarios', []),
            'segunda': self.cleaned_data.get('segunda_horarios', []),
            'terca': self.cleaned_data.get('terca_horarios', []),
            'quarta': self.cleaned_data.get('quarta_horarios', []),
            'quinta': self.cleaned_data.get('quinta_horarios', []),
            'sexta': self.cleaned_data.get('sexta_horarios', []),
            'sabado': self.cleaned_data.get('sabado_horarios', []),
        }
        
        # Salvar no modelo
        self.instance.set_horarios_fixos(horarios_fixos)
        
        if commit:
            self.instance.save()
        
        return self.instance 

class AgendaMensalForm(forms.Form):
    """Formulário para selecionar mês/ano da agenda"""
    MESES_CHOICES = [
        (1, 'Janeiro'), (2, 'Fevereiro'), (3, 'Março'), (4, 'Abril'),
        (5, 'Maio'), (6, 'Junho'), (7, 'Julho'), (8, 'Agosto'),
        (9, 'Setembro'), (10, 'Outubro'), (11, 'Novembro'), (12, 'Dezembro')
    ]
    
    mes = forms.ChoiceField(
        choices=MESES_CHOICES,
        label="Mês",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    ano = forms.IntegerField(
        label="Ano",
        min_value=2020,
        max_value=2030,
        initial=timezone.now().year,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

class AgendaMensalDescricaoForm(forms.ModelForm):
    """Formulário para editar descrição de missa na agenda"""
    
    class Meta:
        model = AgendaMensalMissa
        fields = ['descricao']
        widgets = {
            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Missa de domingo, Missa das crianças, etc.'
            })
        }


class DizimistaForm(forms.ModelForm):
    """Formulário para cadastro de dizimistas"""
    
    class Meta:
        from .models import Dizimista
        model = Dizimista
        fields = [
            'telefone', 'nome', 'email', 'data_nascimento', 'sexo',
            'cep', 'endereco', 'numero', 'complemento', 'bairro', 'cidade', 'estado', 
            'foto', 'cpf', 'valor', 'status'
        ]
        widgets = {
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000',
                'id': 'telefone'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do dizimista'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemplo.com'
            }),
            'data_nascimento': DateInputWidget(attrs={
                'class': 'form-control'
            }),
            'sexo': forms.Select(attrs={
                'class': 'form-control'
            }, choices=[
                ('', 'Selecione...'),
                ('M', 'Masculino'),
                ('F', 'Feminino'),
            ]),
            'cep': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '00000-000',
                'id': 'cep',
                'onblur': 'buscarCep()'
            }),
            'endereco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Endereço completo',
                'id': 'endereco'
            }),
            'numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número',
                'id': 'numero'
            }),
            'complemento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Complemento (casa, apto, sala, etc.)',
                'id': 'complemento'
            }),
            'bairro': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Bairro',
                'id': 'bairro'
            }),
            'cidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cidade',
                'id': 'cidade'
            }),
            'estado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'SP',
                'maxlength': '2',
                'id': 'estado'
            }),
            'foto': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewFoto(this)'
            }),
            'cpf': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '000.000.000-00',
                'id': 'cpf',
                'maxlength': '14'
            }),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0',
                'id': 'valor'
            }),
            'status': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'telefone': 'Telefone',
            'nome': 'Nome Completo',
            'email': 'E-mail',
            'data_nascimento': 'Data de Nascimento',
            'sexo': 'Sexo',
            'cep': 'CEP',
            'endereco': 'Endereço',
            'bairro': 'Bairro',
            'cidade': 'Cidade',
            'estado': 'Estado',
            'foto': 'Foto',
            'status': 'Ativo',
        }
    
    def clean_telefone(self):
        """Validação do telefone"""
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remove caracteres não numéricos
            telefone_limpo = ''.join(filter(str.isdigit, telefone))
            if len(telefone_limpo) < 10:
                raise ValidationError("Telefone deve ter pelo menos 10 dígitos")
        return telefone
    
    def clean_cep(self):
        """Validação do CEP"""
        cep = self.cleaned_data.get('cep')
        if cep:
            # Remove caracteres não numéricos
            cep_limpo = ''.join(filter(str.isdigit, cep))
            if len(cep_limpo) != 8:
                raise ValidationError("CEP deve ter 8 dígitos")
        return cep
    
    def clean_estado(self):
        """Validação do estado"""
        estado = self.cleaned_data.get('estado')
        if estado:
            estados_validos = [
                'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
                'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
                'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
            ]
            if estado.upper() not in estados_validos:
                raise ValidationError("Estado inválido")
            return estado.upper()
        return estado
    
    def clean_foto(self):
        """Validação da foto"""
        foto = self.cleaned_data.get('foto')
        if foto:
            # Verificar tamanho (máximo 5MB)
            if foto.size > 5 * 1024 * 1024:
                raise ValidationError("A foto deve ter no máximo 5MB")
            
            # Verificar extensão
            extensoes_validas = ['.jpg', '.jpeg', '.png', '.gif']
            import os
            nome_arquivo = foto.name.lower()
            if not any(nome_arquivo.endswith(ext) for ext in extensoes_validas):
                raise ValidationError("Formato de arquivo não suportado. Use JPG, PNG ou GIF")
        
        return foto
    
    def clean_cpf(self):
        """Validação do CPF"""
        cpf = self.cleaned_data.get('cpf')
        if cpf:
            # Remove caracteres não numéricos
            cpf_limpo = ''.join(filter(str.isdigit, str(cpf)))
            
            # Verifica se tem 11 dígitos
            if len(cpf_limpo) != 11:
                raise ValidationError("CPF deve ter 11 dígitos.")
            
            # Verifica se todos os dígitos são iguais
            if cpf_limpo == cpf_limpo[0] * 11:
                raise ValidationError("CPF inválido.")
            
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
            if cpf_limpo[-2:] != f"{digito1}{digito2}":
                raise ValidationError("CPF inválido.")
            
            # Retorna CPF formatado
            return f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
        
        return cpf 

class CelebracoesAgendadasForm(forms.ModelForm):
    """Formulário para celebrações agendadas via WhatsApp"""
    
    class Meta:
        from .models import CelebracoesAgendadas
        model = CelebracoesAgendadas
        fields = [
            'tipo_celebracao', 'data_celebracao', 'horario', 'local',
            'nome_solicitante', 'telefone', 'email', 'participantes', 'observacoes', 'status'
        ]
        widgets = {
            'tipo_celebracao': forms.Select(attrs={
                'class': 'form-control',
                'id': 'tipo_celebracao'
            }),
            'data_celebracao': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'id': 'data_celebracao'
            }),
            'horario': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'id': 'horario'
            }),
            'local': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Local da celebração',
                'value': 'Igreja'
            }),
            'nome_solicitante': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do solicitante'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000',
                'id': 'telefone'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemplo.com'
            }),
            'participantes': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Quantidade estimada',
                'min': '0'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '4',
                'placeholder': 'Informações adicionais, nome do falecido (para missa de 7º dia), etc.'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'tipo_celebracao': 'Tipo de Celebração',
            'data_celebracao': 'Data da Celebração',
            'horario': 'Horário',
            'local': 'Local',
            'nome_solicitante': 'Nome do Solicitante',
            'telefone': 'Telefone',
            'email': 'E-mail',
            'participantes': 'Número de Participantes',
            'observacoes': 'Observações',
            'status': 'Status',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Define data mínima como hoje
        from django.utils import timezone
        hoje = timezone.now().date()
        self.fields['data_celebracao'].widget.attrs['min'] = hoje.isoformat()
        
        # Define horário padrão como 19:00
        if not self.instance.pk:  # Apenas para novos registros
            self.fields['horario'].initial = '19:00'
    
    def clean_data_celebracao(self):
        """Validação da data da celebração"""
        from django.utils import timezone
        from django.core.exceptions import ValidationError
        
        data = self.cleaned_data.get('data_celebracao')
        if data:
            hoje = timezone.now().date()
            if data < hoje:
                raise ValidationError("A data da celebração não pode ser no passado")
        return data
    
    def clean_telefone(self):
        """Validação e formatação do telefone"""
        import re
        from django.core.exceptions import ValidationError
        
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remove caracteres não numéricos
            telefone_limpo = re.sub(r'[^0-9]', '', telefone)
            if len(telefone_limpo) < 10 or len(telefone_limpo) > 11:
                raise ValidationError('Telefone deve ter 10 ou 11 dígitos.')
            # Formata o telefone
            if len(telefone_limpo) == 11:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
            else:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        return telefone
    
    def clean_participantes(self):
        """Validação do número de participantes"""
        from django.core.exceptions import ValidationError
        
        participantes = self.cleaned_data.get('participantes')
        if participantes is not None and participantes < 0:
            raise ValidationError("Número de participantes não pode ser negativo")
        return participantes

class CelebracoesAgendadasSearchForm(forms.Form):
    """Form para busca de celebrações agendadas"""
    tipo = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os tipos')] + [
            ('Missa de 7º dia', 'Missa de 7º dia'),
            ('Missa de agradecimento', 'Missa de agradecimento'),
            ('Missa de louvor', 'Missa de louvor'),
            ('Missa de aniversário', 'Missa de aniversário'),
            ('Missa de casamento', 'Missa de casamento'),
            ('Missa de batizado', 'Missa de batizado'),
            ('Missa de primeira comunhão', 'Missa de primeira comunhão'),
            ('Missa de crisma', 'Missa de crisma'),
            ('Outro', 'Outro'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os status')] + [
            ('AGENDADA', 'Agendada'),
            ('CONFIRMADA', 'Confirmada'),
            ('REALIZADA', 'Realizada'),
            ('CANCELADA', 'Cancelada'),
            ('PENDENTE', 'Pendente'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    data_inicio = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    data_fim = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    nome_solicitante = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome do solicitante'
        })
    ) 



 

class CadPlanoForm(forms.ModelForm):
    """Formulário para cadastro de planos"""
    
    class Meta:
        from .models import CadPlano
        model = CadPlano
        fields = ['titulo_plano']
        widgets = {
            'titulo_plano': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Missa Dominical, Casamento, Batismo, etc.'
            }),
        }
        labels = {
            'titulo_plano': 'Título do Plano',
        }

class CadItemPlanoForm(forms.ModelForm):
    """Formulário para itens do plano"""
    
    class Meta:
        from .models import CadItemPlano
        model = CadItemPlano
        fields = ['itemacao', 'hora']
        widgets = {
            'itemacao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: ABERTURA, PRIMEIRA LEITURA, SALMO, etc.'
            }),
            'hora': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'placeholder': 'HH:MM'
            }),
        }
        labels = {
            'itemacao': 'Ação',
            'hora': 'Hora',
        }

class CadPlanoSearchForm(forms.Form):
    """Formulário para busca de planos"""
    titulo_plano = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por título do plano'
        })
    )


class FuncaoLiturgicaForm(forms.ModelForm):
    """Formulário para funções litúrgicas da agenda mensal"""
    
    class Meta:
        from .models import FuncaoLiturgica
        model = FuncaoLiturgica
        fields = ['funcao', 'membro', 'ordem']
        widgets = {
            'funcao': forms.Select(attrs={
                'class': 'form-control'
            }),
            'membro': forms.Select(attrs={
                'class': 'form-control'
            }),
            'ordem': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
        }
        labels = {
            'funcao': 'Função',
            'membro': 'Membro',
            'ordem': 'Ordem',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar apenas membros ativos
        from .models import Membro
        self.fields['membro'].queryset = Membro.objects.filter(membro_ativo=True).order_by('nome_completo') 

class DoacaoDizimoForm(forms.ModelForm):
    """Formulário para Doação/Dízimo"""
    
    class Meta:
        model = DoacaoDizimo
        fields = [
            'dizimista', 'tipo', 'valor', 'data_vencimento', 
            'data_recebimento', 'status', 'forma_pagamento', 'observacoes'
        ]
        widgets = {
            'dizimista': forms.Select(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'data_vencimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'data_recebimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'forma_pagamento': forms.Select(attrs={'class': 'form-control'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar apenas dizimistas ativos
        self.fields['dizimista'].queryset = Dizimista.objects.filter(status=True).order_by('nome')
        
        # Tornar campos opcionais baseado no status
        if self.instance and self.instance.pk:
            if self.instance.status == 'RECEBIDO':
                self.fields['data_recebimento'].required = True
                self.fields['forma_pagamento'].required = True
            else:
                self.fields['data_recebimento'].required = False
                self.fields['forma_pagamento'].required = False 

class ConfiguracaoVisualForm(forms.ModelForm):
    """Formulário para configurações visuais da paróquia"""
    
    class Meta:
        from .models import ConfiguracaoVisual
        model = ConfiguracaoVisual
        fields = ['foto_capa', 'foto_brasao', 'foto_padroeiro', 'imagem_principal', 'ativo']
        widgets = {
            'foto_capa': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewImage(this, "preview-capa")'
            }),
            'foto_brasao': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewImage(this, "preview-brasao")'
            }),
            'foto_padroeiro': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewImage(this, "preview-padroeiro")'
            }),
            'imagem_principal': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewImage(this, "preview-principal")'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'foto_capa': 'Foto de Capa (Igreja)',
            'foto_brasao': 'Foto do Brasão (Logo)',
            'foto_padroeiro': 'Foto do(a) Santo(a) Padroeiro(a)',
            'imagem_principal': 'Imagem Principal (Homepage)',
            'ativo': 'Configuração Ativa',
        }
        help_texts = {
            'foto_capa': 'Foto principal da igreja que aparece na página inicial',
            'foto_brasao': 'Logo ou brasão da paróquia',
            'foto_padroeiro': 'Imagem do santo padroeiro da paróquia',
            'imagem_principal': 'Imagem principal que aparece no topo da página inicial (dimensões recomendadas: 286x253px)',
            'ativo': 'Ativa ou desativa esta configuração visual',
        }
    
    def clean_foto_capa(self):
        foto = self.cleaned_data.get('foto_capa')
        if foto:
            if foto.size > 5 * 1024 * 1024:  # 5MB
                raise forms.ValidationError('A foto de capa deve ter no máximo 5MB.')
        return foto
    
    def clean_foto_brasao(self):
        foto = self.cleaned_data.get('foto_brasao')
        if foto:
            if foto.size > 2 * 1024 * 1024:  # 2MB
                raise forms.ValidationError('O brasão deve ter no máximo 2MB.')
        return foto
    
    def clean_foto_padroeiro(self):
        foto = self.cleaned_data.get('foto_padroeiro')
        if foto:
            if foto.size > 3 * 1024 * 1024:  # 3MB
                raise forms.ValidationError('A foto do padroeiro deve ter no máximo 3MB.')
        return foto 
    
    def clean_imagem_principal(self):
        foto = self.cleaned_data.get('imagem_principal')
        if foto:
            if foto.size > 5 * 1024 * 1024:  # 5MB
                raise forms.ValidationError('A imagem principal deve ter no máximo 5MB.')
        return foto

class CelebracoesAgendadasPublicoForm(forms.ModelForm):
    """Formulário público para celebrações agendadas (sem campo status)"""
    
    class Meta:
        from .models import CelebracoesAgendadas
        model = CelebracoesAgendadas
        fields = [
            'tipo_celebracao', 'data_celebracao', 'horario', 'local',
            'nome_solicitante', 'telefone', 'email', 'participantes', 'observacoes'
        ]
        widgets = {
            'tipo_celebracao': forms.Select(attrs={
                'class': 'form-control',
                'id': 'tipo_celebracao'
            }),
            'data_celebracao': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'id': 'data_celebracao'
            }),
            'horario': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'id': 'horario'
            }),
            'local': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Local da celebração',
                'value': 'Igreja'
            }),
            'nome_solicitante': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do solicitante'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000',
                'id': 'telefone'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemplo.com'
            }),
            'participantes': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Quantidade estimada',
                'min': '0'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '4',
                'placeholder': 'Informações adicionais, nome do falecido (para missa de 7º dia), etc.'
            }),
        }
        labels = {
            'tipo_celebracao': 'Tipo de Celebração',
            'data_celebracao': 'Data da Celebração',
            'horario': 'Horário',
            'local': 'Local',
            'nome_solicitante': 'Nome do Solicitante',
            'telefone': 'Telefone',
            'email': 'E-mail',
            'participantes': 'Número de Participantes',
            'observacoes': 'Observações',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Define data mínima como hoje
        from django.utils import timezone
        hoje = timezone.now().date()
        
        # Define horário padrão como 19:00
        if not self.instance.pk:  # Apenas para novos registros
            self.fields['horario'].initial = '19:00'
            # Define status padrão como AGENDADA
            self.instance.status = 'AGENDADA'
    
    def clean_data_celebracao(self):
        """Validação da data da celebração"""
        from django.utils import timezone
        from django.core.exceptions import ValidationError
        
        data = self.cleaned_data.get('data_celebracao')
        
        # Se já é um objeto date, usar diretamente
        if hasattr(data, 'day'):
            data_obj = data
        else:
            # Tentar converter string para date (formato YYYY-MM-DD do date picker)
            try:
                data_obj = timezone.datetime.strptime(str(data), '%Y-%m-%d').date()
            except ValueError:
                raise ValidationError("Data inválida. Selecione uma data válida.")
        
        # Temporariamente desabilitando validação de data no passado para debug
        # hoje = timezone.now().date()
        # if data_obj < hoje:
        #     raise ValidationError("A data da celebração não pode ser no passado")
        
        return data_obj
    
    def clean_telefone(self):
        """Validação e formatação do telefone"""
        import re
        from django.core.exceptions import ValidationError
        
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remover caracteres não numéricos
            telefone_limpo = re.sub(r'[^\d]', '', telefone)
            
            # Validar se tem 10 ou 11 dígitos
            if len(telefone_limpo) < 10 or len(telefone_limpo) > 11:
                raise ValidationError("Telefone deve ter 10 ou 11 dígitos")
            
            # Formatar telefone
            if len(telefone_limpo) == 11:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
            else:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        
        return telefone
    
    def clean_nome_solicitante(self):
        """Validação do nome do solicitante"""
        from django.core.exceptions import ValidationError
        
        nome = self.cleaned_data.get('nome_solicitante')
        if nome:
            nome = nome.strip()
            if len(nome) < 3:
                raise ValidationError("Nome deve ter pelo menos 3 caracteres")
        return nome
    
    def clean_horario(self):
        """Validação do horário"""
        from django.core.exceptions import ValidationError
        
        horario = self.cleaned_data.get('horario')
        if horario:
            # Se for string, converter para time
            if isinstance(horario, str):
                try:
                    from datetime import datetime
                    horario = datetime.strptime(horario, '%H:%M').time()
                except ValueError:
                    raise ValidationError("Horário inválido. Use o formato HH:MM")
        return horario
    
    def clean_participantes(self):
        """Validação do número de participantes"""
        from django.core.exceptions import ValidationError
        
        participantes = self.cleaned_data.get('participantes')
        if participantes is None:
            return 0
        if participantes < 0:
            raise ValidationError("Número de participantes não pode ser negativo")
        return participantes
    
    def save(self, commit=True):
        """Salvar com status padrão AGENDADA"""
        instance = super().save(commit=False)
        if not instance.pk:  # Novo registro
            instance.status = 'AGENDADA'
        if commit:
            instance.save()
        return instance


class EventoForm(forms.ModelForm):
    """Formulário para criação e edição de eventos"""
    
    class Meta:
        model = Evento
        fields = [
            'titulo', 'descricao', 'tipo',
            'data_inicio', 'hora_inicio', 'data_fim', 'hora_fim',
            'local', 'endereco', 'responsavel', 'celebrante', 'plano_acao',
            'participantes_esperados', 'participantes_confirmados',
            'recursos_necessarios', 'publico', 'repetir',
            'frequencia', 'fim_repeticao', 'ativo'
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título do evento'
            }),
            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Descrição do evento (máximo 255 caracteres)',
                'maxlength': '255'
            }),
            'tipo': forms.Select(attrs={
                'class': 'form-control'
            }),
            'data_inicio': DateInputWidget(attrs={
                'class': 'form-control',
                'id': 'data_inicio'
            }),
            'hora_inicio': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'id': 'hora_inicio'
            }),
            'data_fim': DateInputWidget(attrs={
                'class': 'form-control',
                'id': 'data_fim'
            }),
            'hora_fim': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'id': 'hora_fim'
            }),
            'local': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Local do evento',
                'value': 'Igreja'
            }),
            'endereco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Endereço completo (se diferente da igreja)'
            }),
            'responsavel': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do responsável pelo evento'
            }),
            'celebrante': forms.Select(attrs={
                'class': 'form-control'
            }),
            'plano_acao': forms.Select(attrs={
                'class': 'form-control',
                'id': 'plano_acao',
                'onchange': 'carregarAcoesPlano()'
            }),
            'participantes_esperados': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número estimado de participantes',
                'min': '0'
            }),
            'participantes_confirmados': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de participantes confirmados',
                'min': '0'
            }),
            'recursos_necessarios': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '3',
                'placeholder': 'Recursos necessários (equipamentos, materiais, etc.)'
            }),
            'publico': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'repetir': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'onchange': 'toggleFrequencia()'
            }),
            'frequencia': forms.Select(attrs={
                'class': 'form-control',
                'id': 'frequencia'
            }),
            'fim_repeticao': DateInputWidget(attrs={
                'class': 'form-control',
                'id': 'fim_repeticao'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'titulo': 'Título do Evento',
            'descricao': 'Descrição',
            'tipo': 'Tipo de Evento',
            'data_inicio': 'Data de Início',
            'hora_inicio': 'Hora de Início',
            'data_fim': 'Data de Fim',
            'hora_fim': 'Hora de Fim',
            'local': 'Local',
            'endereco': 'Endereço',
            'responsavel': 'Responsável',
            'celebrante': 'Celebrante',
            'plano_acao': 'Plano de Ação',
            'participantes_esperados': 'Participantes Esperados',
            'participantes_confirmados': 'Participantes Confirmados',
            'recursos_necessarios': 'Recursos Necessários',
            'publico': 'Evento Público',
            'repetir': 'Evento Recorrente',
            'frequencia': 'Frequência',
            'fim_repeticao': 'Fim da Repetição',
            'ativo': 'Ativo',
        }
        help_texts = {
            'publico': 'Se marcado, o evento aparecerá no calendário público',
            'repetir': 'Se marcado, o evento se repete conforme a frequência',
            'frequencia': 'Frequência de repetição do evento',
            'fim_repeticao': 'Data até quando o evento deve se repetir',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar apenas celebrantes ativos
        self.fields['celebrante'].queryset = Celebrante.objects.filter(ativo=True)
        
        # Filtrar apenas planos de ação ativos
        from .models import CadPlano
        self.fields['plano_acao'].queryset = CadPlano.objects.all().order_by('titulo_plano')
        
        # Definir choices para frequência
        self.fields['frequencia'].choices = [
            ('', 'Selecione...'),
            ('DIARIA', 'Diária'),
            ('SEMANAL', 'Semanal'),
            ('QUINZENAL', 'Quinzenal'),
            ('MENSAL', 'Mensal'),
            ('ANUAL', 'Anual'),
        ]
    
    def clean(self):
        """Validação personalizada do formulário"""
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        hora_inicio = cleaned_data.get('hora_inicio')
        hora_fim = cleaned_data.get('hora_fim')
        repetir = cleaned_data.get('repetir')
        frequencia = cleaned_data.get('frequencia')
        fim_repeticao = cleaned_data.get('fim_repeticao')
        
        # Verificar se data_fim não é anterior à data_inicio
        if data_fim and data_inicio and data_fim < data_inicio:
            raise ValidationError("A data de fim não pode ser anterior à data de início.")
        
        # Verificar se hora_fim não é anterior à hora_inicio (mesmo dia)
        if hora_inicio and hora_fim and data_inicio == data_fim:
            if hora_fim <= hora_inicio:
                raise ValidationError("A hora de fim deve ser posterior à hora de início.")
        
        # Verificar se fim_repeticao não é anterior à data_inicio
        if repetir and fim_repeticao and data_inicio and fim_repeticao < data_inicio:
            raise ValidationError("A data de fim da repetição não pode ser anterior à data de início.")
        
        # Verificar se frequência foi selecionada quando repetir está marcado
        if repetir and not frequencia:
            raise ValidationError("Selecione uma frequência para eventos recorrentes.")
        
        # Verificar se fim_repeticao foi informado quando repetir está marcado
        if repetir and not fim_repeticao:
            raise ValidationError("Informe a data de fim da repetição para eventos recorrentes.")
        
        return cleaned_data


class EventoSearchForm(forms.Form):
    """Formulário para busca de eventos"""
    titulo = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por título do evento'
        })
    )
    tipo = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os tipos')] + Evento.TIPO_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    data_inicio = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    data_fim = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    publico = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Todos'),
            ('True', 'Públicos'),
            ('False', 'Privados'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    ativo = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Todos'),
            ('True', 'Ativos'),
            ('False', 'Inativos'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    ) 

class AvisoForm(forms.ModelForm):
    """Formulário para cadastro de avisos"""
    
    class Meta:
        model = Aviso
        fields = ['data_realizar', 'titulo_aviso', 'texto_aviso', 'ativo']
        widgets = {
            'data_realizar': DateInputWidget(attrs={
                'class': 'form-control',
                'id': 'data_realizar'
            }),
            'titulo_aviso': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o título do aviso',
                'maxlength': '100'
            }),
            'texto_aviso': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o texto do aviso',
                'maxlength': '255'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'data_realizar': 'Data a Realizar',
            'titulo_aviso': 'Título do Aviso',
            'texto_aviso': 'Aviso',
            'ativo': 'Ativo',
        }
    
    def clean_data_realizar(self):
        """Validação da data a realizar"""
        data_realizar = self.cleaned_data.get('data_realizar')
        if data_realizar:
            from datetime import date
            hoje = date.today()
            if data_realizar < hoje:
                raise ValidationError("A data a realizar não pode ser no passado.")
        return data_realizar
    
    def clean_titulo_aviso(self):
        """Validação do título do aviso"""
        titulo = self.cleaned_data.get('titulo_aviso')
        if titulo and len(titulo.strip()) < 3:
            raise ValidationError("O título deve ter pelo menos 3 caracteres.")
        return titulo.strip()
    
    def clean_texto_aviso(self):
        """Validação do texto do aviso"""
        texto = self.cleaned_data.get('texto_aviso')
        if texto and len(texto.strip()) < 10:
            raise ValidationError("O texto do aviso deve ter pelo menos 10 caracteres.")
        return texto.strip()

class AvisoSearchForm(forms.Form):
    """Formulário para busca de avisos"""
    titulo = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por título do aviso'
        })
    )
    data_inicio = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    data_fim = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    ativo = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Todos'),
            ('True', 'Ativos'),
            ('False', 'Inativos'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

class MuralForm(forms.ModelForm):
    """Formulário para cadastro de mural"""
    
    class Meta:
        from .models import Mural
        model = Mural
        fields = [
            'data_mural', 'titulo_mural',
            'foto1_mural', 'foto2_mural', 'foto3_mural', 'foto4_mural', 'foto5_mural',
            'legenda1_mural', 'legenda2_mural', 'legenda3_mural', 'legenda4_mural', 'legenda5_mural',
            'ativo'
        ]
        widgets = {
            'data_mural': DateInputWidget(attrs={'class': 'form-control'}),
            'titulo_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título do mural'}),
            'foto1_mural': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'foto2_mural': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'foto3_mural': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'foto4_mural': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'foto5_mural': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'legenda1_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Legenda da foto 1'}),
            'legenda2_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Legenda da foto 2'}),
            'legenda3_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Legenda da foto 3'}),
            'legenda4_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Legenda da foto 4'}),
            'legenda5_mural': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Legenda da foto 5'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        data_mural = cleaned_data.get('data_mural')
        titulo_mural = cleaned_data.get('titulo_mural')
        
        if not data_mural:
            raise forms.ValidationError('Data do evento é obrigatória.')
        
        if not titulo_mural:
            raise forms.ValidationError('Título do mural é obrigatório.')
        
        # Verificar se pelo menos uma foto foi enviada
        fotos = [
            cleaned_data.get('foto1_mural'),
            cleaned_data.get('foto2_mural'),
            cleaned_data.get('foto3_mural'),
            cleaned_data.get('foto4_mural'),
            cleaned_data.get('foto5_mural')
        ]
        
        if not any(fotos):
            raise forms.ValidationError('Pelo menos uma foto deve ser enviada.')
        
        return cleaned_data

class MensagemWhatsAppForm(forms.ModelForm):
    # Seleção principal
    tipo_destinatario = forms.ChoiceField(
        choices=[('DIZIMISTAS', 'Dizimistas'), ('MEMBROS', 'Membros')],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input', 'onchange': 'toggleCamposDestinatario()'}),
        label="Mensagens para"
    )
    
    # Campos para Dizimistas
    dizimista_especifico = forms.ModelChoiceField(
        queryset=None, 
        required=False, 
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleFiltrosDizimista()'}),
        label="Dest. Dizimista"
    )
    filtrar_dizimista = forms.ChoiceField(
        choices=[('TODOS', 'Todos'), ('ATIVO', 'Ativo'), ('INATIVO', 'Inativo'), ('PENDENTES', 'Pendentes')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Filtrar Dizimista"
    )
    filtrar_dizimista_aniversario = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'onchange': 'toggleDatasDizimista()'}),
        label="Filtrar Dizimista por Dt. aniversário"
    )
    data_inicial_dizimista = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Dt.Inicial"
    )
    data_final_dizimista = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Dt.Final"
    )
    
    # Campos para Membros
    membro_especifico = forms.ModelChoiceField(
        queryset=None, 
        required=False, 
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleFiltrosMembro()'}),
        label="Dest. Membro"
    )
    filtrar_membro = forms.ChoiceField(
        choices=[('TODOS', 'Todos'), ('ATIVO', 'Ativo'), ('INATIVO', 'Inativo'), ('PENDENTES', 'Pendentes')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Filtrar Membro"
    )
    grupo_membro = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Grupo"
    )
    filtrar_membro_aniversario = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'onchange': 'toggleDatasMembro()'}),
        label="Filtrar Membros por Dt. aniversário"
    )
    data_inicial_membro = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Dt.Inicial"
    )
    data_final_membro = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Dt.Final"
    )
    
    # Campos condicionais para diferentes tipos de mídia
    url_imagem = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'https://exemplo.com/imagem.jpg',
            'id': 'url_imagem'
        }),
        label="URL da Imagem",
        help_text="Link direto para a imagem (JPG, PNG, GIF)"
    )
    
    # Campo para upload de imagem local
    arquivo_imagem = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
            'id': 'arquivo_imagem',
            'onchange': 'previewImagem(this)'
        }),
        label="Upload de Imagem Local",
        help_text="Selecione uma imagem do seu computador (JPG, PNG, GIF - Máx: 5MB)"
    )
    
    # Campos para Dizimistas
    dizimista_especifico = forms.ModelChoiceField(
        queryset=None, 
        required=False, 
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleFiltrosDizimista()'}),
        label="Dest. Dizimista"
    )
    
    # Filtros para Dizimistas
    filtrar_dizimista = forms.ChoiceField(
        required=False,
        choices=[('', 'Selecionar')] + [
            ('ATIVO', 'Ativo'),
            ('PENDENTE', 'Pendente'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'filtrar_dizimista'
        }),
        label="Status do Dizimista"
    )
    
    data_nascimento_dizimista_inicio = forms.DateField(
        required=False,
        widget=DateInputWidget(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'data_nascimento_dizimista_inicio'
        }),
        label="Data de Nascimento (Início)"
    )
    
    data_nascimento_dizimista_fim = forms.DateField(
        required=False,
        widget=DateInputWidget(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'data_nascimento_dizimista_fim'
        }),
        label="Data de Nascimento (Fim)"
    )
    
    # Campos para Membros
    membro_especifico = forms.ModelChoiceField(
        queryset=None, 
        required=False, 
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleFiltrosMembro()'}),
        label="Dest. Membro"
    )
    
    # Campos para Membros
    membro_especifico = forms.ModelChoiceField(
        queryset=None, 
        required=False, 
        empty_label="Selecionar",
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleFiltrosMembro()'}),
        label="Dest. Membro"
    )
    
    # Filtros para Membros
    filtrar_membro = forms.ChoiceField(
        required=False,
        choices=[('', 'Selecionar')] + [
            ('ATIVO', 'Ativo'),
            ('PENDENTE', 'Pendente'),
            ('INATIVO', 'Inativo'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'filtrar_membro'
        }),
        label="Status do Membro"
    )
    
    data_nascimento_membro_inicio = forms.DateField(
        required=False,
        widget=DateInputWidget(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'data_nascimento_membro_inicio'
        }),
        label="Data de Nascimento (Início)"
    )
    
    data_nascimento_membro_fim = forms.DateField(
        required=False,
        widget=DateInputWidget(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'data_nascimento_membro_fim'
        }),
        label="Data de Nascimento (Fim)"
    )
    
    grupo_membro = forms.ModelChoiceField(
        required=False,
        queryset=Grupos.objects.all(),
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'grupo_membro'
        }),
        label="Grupo"
    )
    
    legenda_imagem = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Legenda da imagem (opcional)',
            'id': 'legenda_imagem'
        }),
        label="Legenda da Imagem"
    )
    
    url_audio = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'https://exemplo.com/audio.mp3',
            'id': 'url_audio'
        }),
        label="URL do Áudio",
        help_text="Link direto para o arquivo de áudio (MP3, OGG, WAV)"
    )
    
    # Campo para upload de áudio local
    arquivo_audio = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'audio/*',
            'id': 'arquivo_audio',
            'onchange': 'previewAudio(this)'
        }),
        label="Upload de Áudio Local",
        help_text="Selecione um arquivo de áudio do seu computador (MP3, OGG, WAV - Máx: 16MB)"
    )
    
    url_video = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'https://exemplo.com/video.mp4',
            'id': 'url_video'
        }),
        label="URL do Vídeo",
        help_text="Link direto para o arquivo de vídeo (MP4, AVI, MOV)"
    )
    
    # Campo para upload de vídeo local
    arquivo_video = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'video/*',
            'id': 'arquivo_video',
            'onchange': 'previewVideo(this)'
        }),
        label="Upload de Vídeo Local",
        help_text="Selecione um arquivo de vídeo do seu computador (MP4, AVI, MOV - Máx: 16MB)"
    )
    
    legenda_video = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Legenda do vídeo (opcional)',
            'id': 'legenda_video'
        }),
        label="Legenda do Vídeo"
    )
    
    class Meta:
        model = MensagemWhatsApp
        fields = ['tipo_midia', 'texto']
        widgets = {
            'tipo_midia': forms.Select(attrs={'class': 'form-control', 'onchange': 'toggleCamposMidia()'}),
            'texto': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Digite sua mensagem aqui...'}),
        }
        labels = {
            'tipo_midia': 'Mídia',
            'texto': 'Mensagem',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Dizimista, Membro, Grupos
        
        # Configurar querysets
        self.fields['dizimista_especifico'].queryset = Dizimista.objects.all().order_by('nome')
        self.fields['membro_especifico'].queryset = Membro.objects.all().order_by('nome_completo')
        self.fields['grupo_membro'].queryset = Grupos.objects.filter(ativo=True).order_by('nome_grupo')
        
        # Configurar choices do tipo de mídia
        self.fields['tipo_midia'].choices = [
            ('TEXTO', 'Texto'), 
            ('IMAGEM', 'Imagem'), 
            ('AUDIO', 'Áudio'), 
            ('VIDEO', 'Vídeo')
        ]
        
        # Configurar querysets
        self.fields['dizimista_especifico'].queryset = Dizimista.objects.all().order_by('nome')
        self.fields['membro_especifico'].queryset = Membro.objects.all().order_by('nome_completo')
        self.fields['grupo_membro'].queryset = Grupos.objects.filter(ativo=True).order_by('nome_grupo')
    
    def clean(self):
        cleaned_data = super().clean()
        tipo_destinatario = cleaned_data.get('tipo_destinatario')
        tipo_midia = cleaned_data.get('tipo_midia')
        texto = cleaned_data.get('texto', '')
        
        if not tipo_destinatario:
            raise forms.ValidationError("Por favor, selecione um tipo de destinatário.")
        
        # Para mídias, o campo texto é opcional
        if tipo_midia in ['IMAGEM', 'AUDIO', 'VIDEO']:
            # Se não há texto, não é problema
            pass
        elif tipo_midia == 'TEXTO':
            # Para texto, o campo é obrigatório
            if not texto or not texto.strip():
                raise forms.ValidationError("Para mensagens de texto, o campo texto é obrigatório.")
        
        # Validar campos de mídia baseado no tipo selecionado
        if tipo_midia == 'IMAGEM':
            url_imagem = cleaned_data.get('url_imagem')
            arquivo_imagem = cleaned_data.get('arquivo_imagem')
            if not url_imagem and not arquivo_imagem:
                raise forms.ValidationError("Para imagem, forneça uma URL ou faça upload de um arquivo.")
            if url_imagem and not url_imagem.startswith(('http://', 'https://')):
                raise forms.ValidationError("A URL da imagem deve começar com http:// ou https://")
        
        elif tipo_midia == 'AUDIO':
            url_audio = cleaned_data.get('url_audio')
            arquivo_audio = cleaned_data.get('arquivo_audio')
            if not url_audio and not arquivo_audio:
                raise forms.ValidationError("Para áudio, forneça uma URL ou faça upload de um arquivo.")
            if url_audio and not url_audio.startswith(('http://', 'https://')):
                raise forms.ValidationError("A URL do áudio deve começar com http:// ou https://")
        
        elif tipo_midia == 'VIDEO':
            url_video = cleaned_data.get('url_video')
            arquivo_video = cleaned_data.get('arquivo_video')
            if not url_video and not arquivo_video:
                raise forms.ValidationError("Para vídeo, forneça uma URL ou faça upload de um arquivo.")
            if url_video and not url_video.startswith(('http://', 'https://')):
                raise forms.ValidationError("A URL do vídeo deve começar com http:// ou https://")
        
        elif tipo_destinatario == 'DIZIMISTAS':
            dizimista_especifico = cleaned_data.get('dizimista_especifico')
            filtrar_dizimista = cleaned_data.get('filtrar_dizimista')
            filtrar_aniversario = cleaned_data.get('filtrar_dizimista_aniversario')
            
            if not dizimista_especifico and not filtrar_dizimista:
                raise forms.ValidationError("Por favor, selecione um dizimista específico ou use os filtros.")
            
            if filtrar_aniversario:
                data_inicial = cleaned_data.get('data_inicial_dizimista')
                data_final = cleaned_data.get('data_final_dizimista')
                if not data_inicial or not data_final:
                    raise forms.ValidationError("Por favor, preencha as datas inicial e final para filtrar por aniversário.")
        
        elif tipo_destinatario == 'MEMBROS':
            membro_especifico = cleaned_data.get('membro_especifico')
            filtrar_membro = cleaned_data.get('filtrar_membro')
            filtrar_aniversario = cleaned_data.get('filtrar_membro_aniversario')
            
            if not membro_especifico and not filtrar_membro:
                raise forms.ValidationError("Por favor, selecione um membro específico ou use os filtros.")
            
            if filtrar_aniversario:
                data_inicial = cleaned_data.get('data_inicial_membro')
                data_final = cleaned_data.get('data_final_membro')
                if not data_inicial or not data_final:
                    raise forms.ValidationError("Por favor, preencha as datas inicial e final para filtrar por aniversário.")
        
        return cleaned_data
    
    def clean_arquivo_imagem(self):
        """Validar arquivo de imagem"""
        arquivo = self.files.get('arquivo_imagem')
        if arquivo:
            # Verificar tamanho (5MB)
            if arquivo.size > 5 * 1024 * 1024:
                raise forms.ValidationError("O arquivo de imagem deve ter no máximo 5MB")
            
            # Verificar tipo de arquivo
            extensoes_permitidas = ['.jpg', '.jpeg', '.png', '.gif']
            nome_arquivo = arquivo.name.lower()
            if not any(nome_arquivo.endswith(ext) for ext in extensoes_permitidas):
                raise forms.ValidationError("Formato de arquivo não suportado. Use JPG, PNG ou GIF")
        
        return arquivo
    
    def clean_arquivo_audio(self):
        """Validar arquivo de áudio"""
        arquivo = self.files.get('arquivo_audio')
        if arquivo:
            # Verificar tamanho (16MB)
            if arquivo.size > 16 * 1024 * 1024:
                raise forms.ValidationError("O arquivo de áudio deve ter no máximo 16MB")
            
            # Verificar tipo de arquivo
            extensoes_permitidas = ['.mp3', '.ogg', '.wav', '.m4a']
            nome_arquivo = arquivo.name.lower()
            if not any(nome_arquivo.endswith(ext) for ext in extensoes_permitidas):
                raise forms.ValidationError("Formato de arquivo não suportado. Use MP3, OGG, WAV ou M4A")
        
        return arquivo
    
    def clean_arquivo_video(self):
        """Validar arquivo de vídeo"""
        arquivo = self.files.get('arquivo_video')
        if arquivo:
            # Verificar tamanho (16MB)
            if arquivo.size > 16 * 1024 * 1024:
                raise forms.ValidationError("O arquivo de vídeo deve ter no máximo 16MB")
            
            # Verificar tipo de arquivo
            extensoes_permitidas = ['.mp4', '.avi', '.mov', '.mkv']
            nome_arquivo = arquivo.name.lower()
            if not any(nome_arquivo.endswith(ext) for ext in extensoes_permitidas):
                raise forms.ValidationError("Formato de arquivo não suportado. Use MP4, AVI, MOV ou MKV")
        
        return arquivo
    
    def limpar_telefone(self, telefone):
        """Remove máscaras e adiciona código 55 se necessário"""
        if not telefone:
            return telefone
        
        # Remove todos os caracteres não numéricos
        numero_limpo = ''.join(filter(str.isdigit, telefone))
        
        # Se tem 10 ou 11 dígitos (sem código do país), adiciona 55
        if len(numero_limpo) == 10 or len(numero_limpo) == 11:
            numero_limpo = '55' + numero_limpo
        
        # Se já tem 13 dígitos (com código do país), mantém como está
        elif len(numero_limpo) == 13:
            pass
        
        # Se tem outro tamanho, retorna erro
        else:
            raise forms.ValidationError("Número de telefone inválido. Deve ter 10 ou 11 dígitos.")
        
        return numero_limpo

class PedidoOracaoForm(forms.ModelForm):
    """Formulário para cadastro de pedidos de orações"""
    
    class Meta:
        model = PedidoOracao
        fields = ['nome_solicitante', 'telefone_pedinte', 'data_pedido', 'tipo_oracao', 'descricao', 'status']
        widgets = {
            'nome_solicitante': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do solicitante'
            }),
            'telefone_pedinte': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(00) 00000-0000',
                'id': 'telefone_pedinte'
            }),
            'data_pedido': DateInputWidget(attrs={
                'class': 'form-control',
                'id': 'data_pedido'
            }),
            'tipo_oracao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Agradecimento, Pedido pela saúde, etc.'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '4',
                'placeholder': 'Detalhes do pedido de oração'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'nome_solicitante': 'Nome do Solicitante',
            'telefone_pedinte': 'Telefone do Pedinte',
            'data_pedido': 'Data do Pedido',
            'tipo_oracao': 'Tipo de Oração',
            'descricao': 'Descrição',
            'status': 'Status',
        }
        help_texts = {
            'tipo_oracao': 'Ex: Agradecimento, Pedido pela saúde, etc.',
            'descricao': 'Detalhes do pedido de oração',
        }
    
    def __init__(self, *args, **kwargs):
        is_admin = kwargs.pop('is_admin', False)
        super().__init__(*args, **kwargs)
        
        # Se não for admin, tornar o campo status opcional e definir valor padrão
        if not is_admin:
            self.fields['status'].required = False
            if not self.instance.pk:  # Se é um novo pedido
                self.fields['status'].initial = 'PENDENTE'
    
    def clean_telefone_pedinte(self):
        """Validação do telefone"""
        telefone = self.cleaned_data.get('telefone_pedinte')
        if telefone:
            # Remove caracteres não numéricos
            telefone_limpo = re.sub(r'[^\d]', '', telefone)
            
            # Verifica se tem pelo menos 10 dígitos
            if len(telefone_limpo) < 10:
                raise ValidationError("Telefone deve ter pelo menos 10 dígitos.")
            
            # Verifica se tem no máximo 11 dígitos
            if len(telefone_limpo) > 11:
                raise ValidationError("Telefone deve ter no máximo 11 dígitos.")
            
            # Formata o telefone
            if len(telefone_limpo) == 11:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
            else:
                return f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        
        return telefone
    
    def clean_nome_solicitante(self):
        """Validação do nome do solicitante"""
        nome = self.cleaned_data.get('nome_solicitante')
        if nome:
            # Remove espaços extras
            nome = ' '.join(nome.split())
            
            # Verifica se tem pelo menos 3 caracteres
            if len(nome) < 3:
                raise ValidationError("Nome deve ter pelo menos 3 caracteres.")
            
            # Verifica se contém apenas letras, espaços e acentos
            if not re.match(r'^[a-zA-ZÀ-ÿ\s]+$', nome):
                raise ValidationError("Nome deve conter apenas letras.")
        
        return nome
    
    def clean_tipo_oracao(self):
        """Validação do tipo de oração"""
        tipo = self.cleaned_data.get('tipo_oracao')
        if tipo:
            # Remove espaços extras
            tipo = ' '.join(tipo.split())
            
            # Verifica se tem pelo menos 3 caracteres
            if len(tipo) < 3:
                raise ValidationError("Tipo de oração deve ter pelo menos 3 caracteres.")
        
        return tipo
    
    def clean_descricao(self):
        """Validação da descrição"""
        descricao = self.cleaned_data.get('descricao')
        if descricao:
            # Remove espaços extras
            descricao = ' '.join(descricao.split())
            
            # Verifica se tem pelo menos 10 caracteres
            if len(descricao) < 10:
                raise ValidationError("Descrição deve ter pelo menos 10 caracteres.")
        
        return descricao

class PedidoOracaoSearchForm(forms.Form):
    """Formulário para busca de pedidos de orações"""
    nome_solicitante = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome do solicitante'
        })
    )
    tipo_oracao = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por tipo de oração'
        })
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Todos os status')] + PedidoOracao.STATUS_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    data_inicio = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    data_fim = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )

class BannerForm(forms.ModelForm):
    """Formulário para banners de patrocinadores"""
    
    class Meta:
        model = Banner
        fields = ['titulo', 'descricao', 'imagem', 'link', 'telefone', 'endereco', 'ordem', 'ativo']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do patrocinador (ex: Ótica Visão)'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descrição do comercial/patrocinador...'
            }),
            'imagem': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'onchange': 'previewBanner(this)'
            }),
            'link': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.patrocinador.com.br'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(18) 99999-9999'
            }),
            'endereco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Rua Exemplo, 123 - Centro'
            }),
            'ordem': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'ativo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'titulo': 'Nome do Patrocinador',
            'descricao': 'Descrição do Comercial',
            'imagem': 'Imagem do Banner',
            'link': 'Link do Site',
            'telefone': 'Telefone',
            'endereco': 'Endereço',
            'ordem': 'Ordem de Exibição',
            'ativo': 'Banner Ativo',
        }
        help_texts = {
            'titulo': 'Nome que aparecerá no banner',
            'descricao': 'Texto descritivo do patrocinador',
            'imagem': 'Imagem que será exibida no banner',
            'link': 'Link para o site do patrocinador (opcional)',
            'telefone': 'Telefone para contato',
            'endereco': 'Endereço do estabelecimento',
            'ordem': 'Ordem de exibição (menor número aparece primeiro)',
            'ativo': 'Se o banner deve ser exibido',
        }
    
    def clean_telefone(self):
        """Validar formato do telefone"""
        telefone = self.cleaned_data.get('telefone')
        if telefone:
            # Remover caracteres não numéricos
            telefone_limpo = ''.join(filter(str.isdigit, telefone))
            if len(telefone_limpo) < 10:
                raise forms.ValidationError("Telefone deve ter pelo menos 10 dígitos")
        return telefone
    
    def clean_imagem(self):
        """Validar imagem do banner"""
        imagem = self.cleaned_data.get('imagem')
        if imagem:
            # Verificar tamanho (máximo 5MB)
            if imagem.size > 5 * 1024 * 1024:
                raise forms.ValidationError("A imagem deve ter no máximo 5MB")
            
            # Verificar formato
            extensoes_permitidas = ['.jpg', '.jpeg', '.png', '.gif']
            nome_arquivo = imagem.name.lower()
            if not any(nome_arquivo.endswith(ext) for ext in extensoes_permitidas):
                raise forms.ValidationError("Formato de arquivo não suportado. Use JPG, PNG ou GIF")
        
        return imagem