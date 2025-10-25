from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.contrib.auth import get_user_model




class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, blank=True, null=True, related_name='sous_categories'
    )

    def __str__(self):
        return self.nom


class Dossier(models.Model):
    nom = models.CharField(max_length=200)
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='sous_dossiers'
    )

    def __str__(self):
        # Affiche le chemin complet pour les sous-dossiers
        if self.parent:
            return f"{self.parent} > {self.nom}"
        return self.nom


class Document(models.Model):
    titre = models.CharField(max_length=200)
    fichier = models.FileField(upload_to='documents/', max_length=500)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    mots_cles = models.CharField(max_length=255, blank=True)
    date_upload = models.DateTimeField(auto_now_add=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    dossier = models.ForeignKey(Dossier, on_delete=models.SET_NULL, null=True, blank=True)  # <-- nouveau
    def __str__(self):
        return self.titre


class DocumentHistorique(models.Model): 
    ACTIONS = [
        ('Ajout', 'Ajout'),
        ('Modification', 'Modification'),
        ('Suppression', 'Suppression'),
    ]
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='historiques')
    action = models.CharField(max_length=50, choices=ACTIONS)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    date = models.DateTimeField(auto_now_add=True)


class Notification(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    date = models.DateTimeField(default=timezone.now)
    lu = models.BooleanField(default=False)  # True si l'utilisateur a vu la notification

    def __str__(self):
        return f"Notification pour {self.utilisateur.username}: {self.message}"


# documents/models.py


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('Éditeur', 'Éditeur'),
        ('Lecteur', 'Lecteur'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Lecteur')
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"{self.username} ({self.role})"


class LogAction(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} → {self.action} ({self.date})"


class DocumentAccess(models.Model):
    PERMISSIONS = [
        ('read', 'Lecture'),
        ('write', 'Modification'),
        ('delete', 'Suppression'),
    ]
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='access_rights')
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    permission = models.CharField(max_length=10, choices=PERMISSIONS)

    class Meta:
        unique_together = ('document', 'utilisateur', 'permission')

    def __str__(self):
        return f"{self.utilisateur.username} - {self.document.titre} ({self.get_permission_display()})"






class LogAction(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} → {self.action} ({self.date})"

