from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import Group
from .models import CustomUser, Document, Categorie
from .models import Dossier
from django.contrib.auth.forms import PasswordChangeForm

# Formulaire d'inscription utilisateur
class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ("username", "email", "password1", "password2", "role")

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data["role"]
        user.role = role
        if commit:
            user.save()

            # Associer le user au groupe correspondant
            group, created = Group.objects.get_or_create(name=role)
            user.groups.add(group)

            # Si Admin → donner droits
            if role == "Admin":
                user.is_staff = True
                user.is_superuser = True
                user.save()
        return user


# Formulaire de modification utilisateur
class CustomUserUpdateForm(UserChangeForm):
    password = None  # On cache le champ mot de passe

    class Meta:
        model = CustomUser
        fields = ("username", "email", "role", "is_active")

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data["role"]
        user.role = role

        # Réassigner groupes
        user.groups.clear()
        group, created = Group.objects.get_or_create(name=role)
        user.groups.add(group)

        if role == "Admin":
            user.is_staff = True
            user.is_superuser = True
        else:
            user.is_staff = False
            user.is_superuser = False

        if commit:
            user.save()
        return user


# Formulaire d'upload de documents

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ("titre", "fichier", "categorie", "mots_cles", "dossier")  # <-- ajouter 'dossier'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Afficher tous les dossiers existants
        self.fields['dossier'].queryset = Dossier.objects.all()
        self.fields['dossier'].required = True  # Le choix du dossier devient obligatoire


# Formulaire catégories

class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'parent']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclure la catégorie elle-même de la liste des parents
        if self.instance.pk:
            self.fields['parent'].queryset = Categorie.objects.exclude(pk=self.instance.pk)
        else:
            self.fields['parent'].queryset = Categorie.objects.all()



class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'email']  # pas de last_name
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))