from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render

from .imports import importer
from ml.prevision import DEPENSES

from .budget import prevision
from .categories import corriger
from .models import CATEGORIES, SEUIL_CONFIANCE, Plafond, Transaction
from .tableau import alertes, depenses_par_mois, evolution, resume


@login_required
def liste(request):
    """Seulement les transactions de l'utilisateur connecté."""
    transactions = Transaction.objects.filter(utilisateur=request.user)
    seulement_douteuses = request.GET.get("a_verifier") == "1"
    if seulement_douteuses:
        transactions = transactions.filter(
            confiance__lt=SEUIL_CONFIANCE, categorie=F("categorie_modele"))
    return render(request, "transactions/liste.html", {
        "transactions": transactions[:100], "seulement_douteuses": seulement_douteuses})


@login_required
def detail(request, pk):
    """La transaction d'un autre utilisateur donne une erreur 404."""
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == "POST" and request.POST.get("categorie") in CATEGORIES:
        corriger(transaction, request.POST["categorie"])
        return redirect("detail", pk=pk)
    return render(request, "transactions/detail.html",
                  {"t": transaction, "categories": CATEGORIES})


@login_required
def importation(request):
    """Importe un ou plusieurs relevés pour l'utilisateur connecté."""
    resultats = []
    if request.method == "POST":
        for fichier in request.FILES.getlist("releves"):
            if fichier.size > 2_000_000:
                resultats.append((fichier.name, 0, 0, [(0, "fichier de plus de 2 Mo")]))
                continue
            resultats.append((fichier.name, *importer(request.user, fichier.read())))
    return render(request, "transactions/import.html", {"resultats": resultats})


@login_required
def budget_prevu(request):
    return render(request, "transactions/prevision.html", {"resultat": prevision(request.user)})


@login_required
def tableau_de_bord(request):
    if request.method == "POST":
        categorie = request.POST.get("categorie")
        montant = request.POST.get("montant", "")
        if categorie in DEPENSES and montant.isdecimal() and 0 < int(montant) <= 100_000_000:
            Plafond.objects.update_or_create(
                utilisateur=request.user, categorie=categorie,
                defaults={"montant_fcfa": int(montant)})
        return redirect("tableau")
    debut, fin = request.GET.get("debut", ""), request.GET.get("fin", "")
    totaux = depenses_par_mois(request.user)
    par_mois, par_categorie = resume(totaux, debut, fin)
    return render(request, "transactions/tableau.html", {
        "debut": debut, "fin": fin, "par_mois": par_mois, "par_categorie": par_categorie,
        "alertes": alertes(request.user, totaux),
        "evolution": evolution(totaux, debut, fin), "categories": DEPENSES,
        "plafonds": Plafond.objects.filter(utilisateur=request.user).order_by("categorie"),
    })
