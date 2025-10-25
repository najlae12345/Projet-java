# documents/views.py
# vide pour l'instant ou juste un pass
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models import Q, Count
from .models import Document, Categorie, Notification, DocumentHistorique, CustomUser, Dossier
from .forms import DocumentForm, CustomUserCreationForm, CategorieForm, CustomUserUpdateForm
from .models import CustomUser
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .models import LogAction
from django.contrib.auth.decorators import user_passes_test
from django.contrib.contenttypes.models import ContentType
from datetime import datetime

from django.contrib.auth import update_session_auth_hash
from .forms import UserProfileForm, CustomPasswordChangeForm



User = get_user_model()  # Ton CustomUser

# --- UTILITAIRE : Historique ---
def log_document_action(document, user, action):
    DocumentHistorique.objects.create(
        document=document,
        utilisateur=user,
        action=action
    )

# --- LISTE DES DOCUMENTS ---


@login_required
def document_list(request, dossier_id=None):
    dossiers = Dossier.objects.all()  # Récupérer tous les dossiers pour l'affichage
    documents = Document.objects.all()
    dossier_actif = None

    # Si un dossier est sélectionné, filtrer uniquement ses documents
    if dossier_id:
        dossier_actif = get_object_or_404(Dossier, id=dossier_id)
        documents = documents.filter(dossier=dossier_actif)

    # Recherche par mot-clé, auteur, catégorie
    query = request.GET.get('q')
    if query:
        documents = documents.filter(
            Q(titre__icontains=query) |
            Q(mots_cles__icontains=query) |
            Q(auteur__username__icontains=query) |
            Q(categorie__nom__icontains=query)
        )

    # Recherche par date
    date_query = request.GET.get('date')
    if date_query:
        try:
            date_obj = datetime.strptime(date_query, "%Y-%m-%d").date()
            documents = documents.filter(date_upload__date=date_obj)
        except ValueError:
            pass  # ignore si la date est mal formée

    return render(request, "documents/document_list.html", {
        "documents": documents,
        "dossiers": dossiers,
        "dossier_actif": dossier_actif
    })
def can_edit_document(user):
    return user.role in ['Admin', 'Éditeur']

# --- UPLOAD DOCUMENT ---
@login_required
@user_passes_test(can_edit_document, login_url='dashboard')
def upload_document(request):
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.auteur = request.user
            doc.save()
            log_document_action(doc, request.user, 'Ajout')

            # Notification pour tous les autres utilisateurs
            for user in User.objects.exclude(id=request.user.id):
                Notification.objects.create(
                    utilisateur=user,
                    message=f"{request.user.username} a ajouté le document {doc.titre}"
                )

            # Notification aussi pour l'auteur
            Notification.objects.create(
                utilisateur=request.user,
                message=f"Vous avez ajouté le document {doc.titre}"
            )

            return redirect('document_list')
    else:
        form = DocumentForm()
    return render(request, 'documents/upload_document.html', {'form': form})


# --- MODIFICATION DOCUMENT ---
@login_required
@user_passes_test(can_edit_document, login_url='dashboard')
def edit_document(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES, instance=doc)
        if form.is_valid():
            form.save()
            log_document_action(doc, request.user, 'Modification')

            for user in User.objects.exclude(id=request.user.id):
                Notification.objects.create(
                    utilisateur=user,
                    message=f"{request.user.username} a modifié le document {doc.titre}"
                )

            # Notification pour l'auteur
            Notification.objects.create(
                utilisateur=request.user,
                message=f"Vous avez modifié le document {doc.titre}"
            )

            return redirect('document_list')
    else:
        form = DocumentForm(instance=doc)
    return render(request, 'documents/edit_document.html', {'form': form, 'document': doc})



@login_required
@user_passes_test(can_edit_document, login_url='dashboard')
def delete_document(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        titre = doc.titre  

        # 🔹 Log AVANT la suppression
        log_document_action(doc, request.user, 'Suppression')

        # 🔹 Puis suppression
        doc.delete()

        # 🔹 Notifications pour les autres utilisateurs
        for user in User.objects.exclude(id=request.user.id):
            Notification.objects.create(
                utilisateur=user,
                message=f"{request.user.username} a supprimé le document {titre}"
            )

        # 🔹 Notification pour l’auteur
        Notification.objects.create(
            utilisateur=request.user,
            message=f"Vous avez supprimé le document {titre}"
        )

        return redirect('document_list')

    return render(request, 'documents/delete_document.html', {'document': doc})


# --- DASHBOARD ---
@login_required
def dashboard(request):
    # Statistiques globales
    users_count = get_user_model().objects.count()
    documents_count = Document.objects.count()
    categories_count = Categorie.objects.count()
    unread_notifications = Notification.objects.filter(lu=False, utilisateur=request.user).count()

    # Répartition des documents par catégorie
    docs_by_category = (
        Document.objects.values("categorie__nom")
        .annotate(total=Count("id"))
    )
    docs_by_category_dict = {item["categorie__nom"]: item["total"] for item in docs_by_category}

    # Notifications (spécifiques à l’utilisateur)
    notifications = Notification.objects.filter(utilisateur=request.user).order_by("-date")[:5]

    # Documents récents
    documents = Document.objects.order_by("-date_upload")[:5]

    # Catégories
    categories = Categorie.objects.all()

    # Message personnalisé selon rôle
    user = request.user
    if user.role == "admin":
        message = "Bienvenue, Administrateur !"
    elif user.role == "Éditeur":
        message = "Bienvenue, Éditeur !"
    else:
        message = "Bienvenue, Lecteur !"

    return render(request, "documents/dashboard.html", {
        "users_count": users_count,
        "documents_count": documents_count,
        "categories_count": categories_count,
        "unread_notifications": unread_notifications,
        "docs_by_category": docs_by_category_dict,
        "notifications": notifications,
        "documents": documents,
        "categories": categories,
        "message": message,
    })


# --- MARQUER NOTIFICATION COMME LUE ---
@login_required
def mark_notification_as_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, utilisateur=request.user)
    notif.lu = True
    notif.save()
    return redirect('dashboard')

# --- DÉCORATEUR POUR ÉDITEUR ---
def editeur_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.groups.filter(name='Editeur').exists() or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        return redirect('document_list')
    return wrapper

# --- DÉCORATEUR POUR LECTEUR ---
def lecteur_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.groups.filter(name='Lecteur').exists() or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        return redirect('document_list')
    return wrapper

# --- INSCRIPTION UTILISATEUR ---
@login_required
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            role_name = form.cleaned_data['role']
            group, created = Group.objects.get_or_create(name=role_name)
            user.groups.add(group)
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'documents/register.html', {'form': form})



@login_required 
def categorie_list(request):
    categories = Categorie.objects.filter(parent__isnull=True)  # afficher seulement les catégories racines
    return render(request, 'documents/categorie.html', {'categories': categories})


# --- AJOUT CATÉGORIE ---
@login_required
@user_passes_test(lambda u: u.role in ['Admin', 'Éditeur'])
def add_categorie(request):
    if request.method == "POST":
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('categorie_list')
    else:
        form = CategorieForm()
    return render(request, 'documents/add_category.html', {'form': form})

@login_required
def document_history(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    historiques = doc.historiques.order_by('-date')
    return render(request, 'documents/document_history.html', {
        'document': doc,
        'historiques': historiques
    })


# Modifier une catégorie
@login_required
@permission_required('documents.change_categorie', raise_exception=True)
def edit_categorie(request, pk):
    category = get_object_or_404(Categorie, pk=pk)
    if request.method == 'POST':
        form = CategorieForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('categorie_list')  # retourne à la liste après modification
    else:
        form = CategorieForm(instance=category)
    return render(request, 'documents/edit_category.html', {'form': form})
# Supprimer une catégorie
@login_required
@permission_required('documents.delete_categorie', raise_exception=True)
def delete_categorie(request, pk):
    category = get_object_or_404(Categorie, pk=pk)
    if request.method == 'POST':
        category.delete()
        return redirect('categorie_list')  # retourne à la liste après suppression
    return render(request, 'documents/delete_category.html', {'category': category})



   
@login_required
def update_user_role(request, user_id):
    user = User.objects.get(id=user_id)

    if request.method == "POST":
        form = UserRoleUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect("user_management")
    else:
        form = UserRoleUpdateForm(instance=user)

    return render(request, "documents/update_user_role.html", {"form": form, "user": user})


@login_required
def delete_user(request, user_id):
    user = User.objects.get(id=user_id)
    if request.method == "POST":
        user.delete()
        return redirect("user_management")
    return render(request, "documents/delete_user.html", {"user": user})



# --- Connexion ---

def custom_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")  # 🔹 change "dashboard" par le nom de ta page principale
        else:
            messages.error(request, "Nom d’utilisateur ou mot de passe incorrect.")
            return redirect("login")

    return render(request, "documents/login.html")

def custom_logout(request):
    logout(request)
    return redirect("login")


# Ajouter un utilisateur
@login_required
def customuser_add(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur ajouté avec succès.")
            return redirect("customuser_list")
        else:
            messages.error(request, "Erreur, veuillez vérifier les informations.")
    else:
        form = CustomUserCreationForm()
    return render(request, "documents/customuser_form.html", {"form": form})


# Éditer un utilisateur
@login_required
def customuser_edit(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == "POST":
        form = CustomUserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur mis à jour.")
            return redirect("customuser_list")
    else:
        form = CustomUserUpdateForm(instance=user)
    return render(request, "documents/customuser_form.html", {"form": form})

# Supprimer un utilisateur
@login_required
def customuser_delete(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == "POST":
        user.delete()
        messages.success(request, "Utilisateur supprimé.")
        return redirect("customuser_list")
    return render(request, "documents/customuser_confirm_delete.html", {"user": user})








def is_admin(user):
    return user.role == 'Admin'  # Respecte bien la casse dans models.py

@login_required
@user_passes_test(is_admin, login_url='dashboard')
def customuser_list(request):
    users = CustomUser.objects.all()
    return render(request, "documents/customuser_list.html", {"users": users})




@login_required
def profile_view(request):
    if request.method == 'POST':
        profile_form = UserProfileForm(request.POST, instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        
        if 'update_profile' in request.POST:
            if profile_form.is_valid():
                profile_form.save()
                return redirect('profile')
        elif 'change_password' in request.POST:
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)  # rester connecté après changement mdp
                return redirect('profile')
    else:
        profile_form = UserProfileForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)

    return render(request, 'documents/profile.html', {
        'profile_form': profile_form,
        'password_form': password_form
    })

