from django import forms
from .models import Entreprise, Utilisateur
from django.contrib.auth.forms import UserCreationForm as UserCrateForm


class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        fields = '__all__'

class InscriptionForm(UserCrateForm):
    class Meta(UserCrateForm.Meta):
        model = Utilisateur
        fields = ['username',"email", 'role', 'telephone']