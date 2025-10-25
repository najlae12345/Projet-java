# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Permission
from .models import User

@receiver(post_save, sender=User)
def assign_role_permissions(sender, instance, created, **kwargs):
    if created:
        if instance.role == "admin":
            instance.user_permissions.set(Permission.objects.all())

        elif instance.role == "editeur":
            perms = Permission.objects.filter(
                codename__in=[
                    "add_document", "change_document", "delete_document",
                    "add_categorie", "change_categorie"
                ]
            )
            instance.user_permissions.set(perms)

        elif instance.role == "lecteur":
            # Peut seulement lire → pas de permissions d’édition
            instance.user_permissions.clear()
