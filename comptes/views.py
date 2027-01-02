from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render

from .accueil import synthese


def inscription(request):
    """Crée un compte puis connecte l'utilisateur."""
    formulaire = UserCreationForm(request.POST or None)
    if request.method == "POST" and formulaire.is_valid():
        utilisateur = formulaire.save()  # le mot de passe est haché par Django
        login(request, utilisateur)
        return redirect("accueil")
    return render(request, "inscription.html", {"formulaire": formulaire})


@login_required
def accueil(request):
    """Page privée : un visiteur non connecté est renvoyé vers la connexion."""
    return render(request, "accueil.html", synthese(request.user))
