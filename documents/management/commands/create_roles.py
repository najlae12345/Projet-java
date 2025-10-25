from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from documents.models import Document

class Command(BaseCommand):
    help = "Créer les groupes et permissions par défaut"

    def handle(self, *args, **kwargs):
        # Groupe Éditeur
        editeur_group, created = Group.objects.get_or_create(name='Editeur')
        content_type = ContentType.objects.get_for_model(Document)
        permissions = Permission.objects.filter(
            content_type=content_type,
            codename__in=['add_document','change_document']
        )
        editeur_group.permissions.set(permissions)
        self.stdout.write(self.style.SUCCESS("✅ Groupe Editeur créé avec permissions"))
