from django.urls import path
from . import views


urlpatterns = [
    # Authentification
    path("login/", views.custom_login, name="login"),
    path("logout/", views.custom_logout, name="logout"),
    path("register/", views.register, name="register"),

 
    # Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),

    # Documents
    path("documents/list/", views.document_list, name="document_list"),
    path("documents/dossier/<int:dossier_id>/", views.document_list, name="documents_par_dossier"),
    path("documents/upload/", views.upload_document, name="upload_document"),
    path("documents/edit/<int:pk>/", views.edit_document, name="edit_document"),
    path("documents/delete/<int:pk>/", views.delete_document, name="delete_document"),
    path("documents/history/<int:pk>/", views.document_history, name="document_history"),

    # Notifications
    path("notifications/read/<int:pk>/", views.mark_notification_as_read, name="mark_notification_as_read"),

    # Catégories
    path("categories/", views.categorie_list, name="categorie_list"),
    path("categories/add/", views.add_categorie, name="add_categorie"),
    path("categories/edit/<int:pk>/", views.edit_categorie, name="edit_categorie"),
    path("categories/delete/<int:pk>/", views.delete_categorie, name="delete_categorie"),

    # Gestion des utilisateurs (CustomUser)
    path("users/list/", views.customuser_list, name="customuser_list"),
    path("users/add/", views.customuser_add, name="customuser_add"),
    path("users/edit/<int:pk>/", views.customuser_edit, name="customuser_edit"),
    path("users/delete/<int:pk>/", views.customuser_delete, name="customuser_delete"),

    path('profile/', views.profile_view, name='profile'),
    

]




