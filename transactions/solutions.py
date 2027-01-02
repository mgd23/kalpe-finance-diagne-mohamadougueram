"""Préparer les fêtes, simuler des économies, vérifier les catégories douteuses."""
from statistics import median

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from ml.prevision import DEPENSES

from .categories import corriger
from .models import CATEGORIES, SEUIL_CONFIANCE, Transaction
from .tableau import depenses_par_mois

# Extrait de calendrier_evenements.csv ; Tabaski et Korité 2027 estimées (calendrier lunaire)
EVENEMENTS = {
    "Tabaski": ["2025-06", "2026-05", "2027-05"], "Korité": ["2025-03", "2026-03", "2027-03"],
    "Magal de Touba": ["2024-08", "2025-08", "2026-08"], "Gamou": ["2024-09", "2025-09", "2026-08"],
    "Rentrée scolaire": ["2024-10", "2025-10", "2026-10"], "Noël": ["2024-12", "2025-12", "2026-12"],
}


def ecart_mois(debut, fin):
    return (int(fin[:4]) - int(debut[:4])) * 12 + int(fin[5:]) - int(debut[5:])


def preparer_fetes(totaux):
    """Surcoût moyen des mois de fête passés et épargne mensuelle conseillée."""
    par_mois = {}
    for (mois, _), montant in totaux.items():
        par_mois[mois] = par_mois.get(mois, 0) + montant
    if len(par_mois) < 6:
        return []
    habituel, dernier = median(par_mois.values()), max(par_mois)
    resultat = []
    for nom, dates in EVENEMENTS.items():
        passes = [par_mois[d] - habituel for d in dates if d in par_mois]
        futurs = [d for d in dates if d > dernier]
        if passes and futurs:
            surcout = round(sum(passes) / len(passes))
            if surcout > 0:
                reste = ecart_mois(dernier, futurs[0])
                resultat.append({"nom": nom, "mois": futurs[0], "surcout": surcout,
                                 "par_mois": round(surcout / reste), "reste": reste,
                                 "observations": len(passes)})
    return sorted(resultat, key=lambda f: f["mois"])


@login_required
def fetes(request):
    totaux = depenses_par_mois(request.user)
    return render(request, "solutions/fetes.html", {"fetes": preparer_fetes(totaux)})


@login_required
def simulateur(request):
    """Moyenne des trois derniers mois par catégorie ; le calcul se fait dans la page."""
    totaux = depenses_par_mois(request.user)
    mois = sorted({m for m, _ in totaux})[-3:]
    postes = [(c, round(sum(totaux.get((m, c), 0) for m in mois) / max(len(mois), 1))) for c in DEPENSES]
    postes = sorted([p for p in postes if p[1]], key=lambda p: -p[1])
    return render(request, "solutions/simulateur.html", {"postes": postes, "nombre": len(mois)})


@login_required
def verification(request):
    """Une opération douteuse à la fois, confirmée en un clic."""
    if request.method == "POST" and request.POST.get("categorie") in CATEGORIES:
        t = get_object_or_404(Transaction, pk=request.POST.get("pk"), utilisateur=request.user)
        corriger(t, request.POST["categorie"])
        messages.success(request, "C’est noté pour ce commerce.")
        return redirect("verification")
    douteuses = Transaction.objects.filter(
        utilisateur=request.user, verifiee=False, confiance__lt=SEUIL_CONFIANCE)
    return render(request, "solutions/verification.html", {
        "t": douteuses.first(), "reste": douteuses.count(), "categories": CATEGORIES})
