"""Calculs du tableau de bord et des alertes."""
from collections import defaultdict

from django.utils import timezone

from ml.prevision import DEPENSES

from .budget import prevision
from .models import Plafond, Transaction
from .templatetags.kalpe import fcfa, nom

SEUIL_PROCHE = 0.8  # alerte à partir de 80 % du plafond


def depenses_par_mois(utilisateur):
    """{(« 2026-03 », « ALIM »): total dépensé}"""
    totaux = defaultdict(int)
    lignes = Transaction.objects.filter(
        utilisateur=utilisateur, sens="debit", categorie__in=DEPENSES
    ).values_list("date_heure", "categorie", "montant_fcfa")
    for date, categorie, montant in lignes:
        totaux[timezone.localtime(date).strftime("%Y-%m"), categorie] += montant
    return totaux


def resume(totaux, debut, fin):
    """Totaux par mois et par catégorie entre deux mois (inclus)."""
    par_mois, par_categorie = defaultdict(int), defaultdict(int)
    for (mois, categorie), montant in totaux.items():
        if (not debut or mois >= debut) and (not fin or mois <= fin):
            par_mois[mois] += montant
            par_categorie[categorie] += montant
    maximum = max(par_mois.values(), default=1)
    barres = [(m, v, round(100 * v / maximum)) for m, v in sorted(par_mois.items())]
    return barres, sorted(par_categorie.items(), key=lambda c: -c[1])


def alertes(utilisateur, totaux):
    """Dépassement ou approche sur le dernier mois, risque sur le mois suivant."""
    if not totaux:
        return []
    dernier = max(mois for mois, _ in totaux)
    resultat = prevision(utilisateur)
    prevus = dict(resultat[1]) if resultat else {}
    messages = []
    for p in Plafond.objects.filter(utilisateur=utilisateur).order_by("categorie"):
        depense = totaux.get((dernier, p.categorie), 0)
        libelle = nom(p.categorie)
        if depense > p.montant_fcfa:
            messages.append(f"{libelle} : plafond dépassé en {dernier} "
                            f"({fcfa(depense)} sur {fcfa(p.montant_fcfa)})")
        elif depense >= SEUIL_PROCHE * p.montant_fcfa:
            messages.append(f"{libelle} : plafond bientôt atteint en {dernier} "
                            f"({fcfa(depense)} sur {fcfa(p.montant_fcfa)})")
        if prevus.get(p.categorie, 0) > p.montant_fcfa:
            messages.append(f"{libelle} : dépassement prévu le mois suivant "
                            f"({fcfa(prevus[p.categorie])} prévus)")
    return messages


def evolution(totaux, debut, fin):
    """Compare les deux derniers mois de la période affichée."""
    choisis = {cle: v for cle, v in totaux.items()
               if (not debut or cle[0] >= debut) and (not fin or cle[0] <= fin)}
    mois = sorted({m for m, _ in choisis})
    if len(mois) < 2:
        return None
    avant, apres = mois[-2], mois[-1]
    ecarts = {c: choisis.get((apres, c), 0) - choisis.get((avant, c), 0) for c in DEPENSES}
    hausse = max(ecarts, key=ecarts.get)
    return {
        "avant": avant, "apres": apres, "ecart": sum(ecarts.values()),
        "categorie": hausse if ecarts[hausse] > 0 else None, "hausse": ecarts[hausse],
    }
