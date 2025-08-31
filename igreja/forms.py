from django import forms
from django.contrib.auth.forms import UserCreationForm
from paroquia.models import CustomUser

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='Obrigatório. Digite um email válido.')

    class Meta:
        model = CustomUser
        fields = ['email', 'password1', 'password2'] 