from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from comptes import views
from transactions import solutions
from transactions import views as transactions_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("transactions/", transactions_views.liste, name="liste"),
    path("tableau/", transactions_views.tableau_de_bord, name="tableau"),
    path("fetes/", solutions.fetes, name="fetes"),
    path("simulateur/", solutions.simulateur, name="simulateur"),
    path("verification/", solutions.verification, name="verification"),
    path("prevision/", transactions_views.budget_prevu, name="prevision"),
    path("transactions/importer/", transactions_views.importation, name="importer"),
    path("transactions/<int:pk>/", transactions_views.detail, name="detail"),
    path("", views.accueil, name="accueil"),
    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", auth_views.LoginView.as_view(), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="logout"),
]
