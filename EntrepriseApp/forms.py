from django import forms
from .models import Entreprise, Utilisateur
from django.contrib.auth.forms import UserCreationForm as UserCrateForm


class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        exclude = ['gerant']

class InscriptionForm(UserCrateForm):
    class Meta(UserCrateForm.Meta):
        model = Utilisateur
        fields = ['username',"email", 'role', 'telephone']


class ProfilForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone']
