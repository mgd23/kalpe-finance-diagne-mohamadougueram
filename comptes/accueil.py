"""Chiffres clés de la page d'accueil."""
from django.utils import timezone

from transactions.budget import prevision
from transactions.models import Plafond, Transaction
from transactions.tableau import alertes, depenses_par_mois, resume


COULEURS = ["#34e6a4", "#ffb44c", "#ffe066", "#6aa8ff", "#ff6b7d", "#6f857b"]


def anneau(categories):
    """Cinq premiers postes et « Autres », avec le dégradé du graphique."""
    parts = categories[:5]
    reste = sum(montant for _, montant in categories[5:])
    if reste:
        parts = parts + [("Autres", reste)]
    total = sum(montant for _, montant in parts)
    tranches, legende, debut = [], [], 0
    for (code, montant), couleur in zip(parts, COULEURS):
        fin = debut + 100 * montant / total
        tranches.append(f"{couleur} {debut:.2f}% {fin:.2f}%")
        legende.append((code, montant, round(100 * montant / total), couleur))
        debut = fin
    return {"degrade": ", ".join(tranches), "legende": legende}


def revenus_par_mois(utilisateur):
    totaux = {}
    for date, montant in Transaction.objects.filter(
            utilisateur=utilisateur, categorie="REVENU", sens="credit"
    ).values_list("date_heure", "montant_fcfa"):
        mois = timezone.localtime(date).strftime("%Y-%m")
        totaux[mois] = totaux.get(mois, 0) + montant
    return totaux


def courbes(barres, revenus):
    """Points SVG des six derniers mois : dépenses et revenus."""
    mois = [m for m, _, _ in barres][-6:]
    depenses = {m: v for m, v, _ in barres}
    maximum = max([depenses[m] for m in mois] + [revenus.get(m, 0) for m in mois] + [1])
    pas = 560 / max(len(mois) - 1, 1)

    def points(valeurs):
        return " ".join(f"{20 + i * pas:.0f},{180 - 160 * valeurs.get(m, 0) / maximum:.0f}"
                        for i, m in enumerate(mois))

    survol = [
        (f"{20 + i * pas:.0f}", f"{180 - 160 * valeurs.get(m, 0) / maximum:.0f}",
         f"{libelle} {m[5:]}/{m[:4]} : {valeurs.get(m, 0)} FCFA")
        for libelle, valeurs in (("Dépenses", depenses), ("Revenus", revenus))
        for i, m in enumerate(mois)]

    return {"points": survol, "depenses": points(depenses), "revenus": points(revenus),
            "reperes": [(f"{20 + i * pas:.0f}", f"{m[5:]}/{m[2:4]}") for i, m in enumerate(mois)]}


def synthese(utilisateur):
    totaux = depenses_par_mois(utilisateur)
    if not totaux:
        return {"recentes": Transaction.objects.filter(utilisateur=utilisateur)[:5]}
    dernier = max(mois for mois, _ in totaux)
    barres, categories = resume(totaux, dernier, dernier)
    prevu = prevision(utilisateur)
    revenus = revenus_par_mois(utilisateur)
    tout, _ = resume(totaux, "", "")
    depense = barres[0][1]
    anterieurs = [v for m, v, _ in tout if m < dernier]
    evolution = round(100 * (depense - anterieurs[-1]) / anterieurs[-1]) if anterieurs else None
    depuis_categorie = dict(categories)
    plafonds = [
        (x.categorie, depuis_categorie.get(x.categorie, 0), x.montant_fcfa,
         min(100, round(100 * depuis_categorie.get(x.categorie, 0) / x.montant_fcfa)))
        for x in Plafond.objects.filter(utilisateur=utilisateur)
    ]
    return {
        "revenu": revenus.get(dernier, 0), "solde": revenus.get(dernier, 0) - depense,
        "evolution": evolution, "courbes": courbes(tout, revenus), "plafonds": plafonds,
        "mois": dernier, "depense": barres[0][1], "graphique": anneau(categories),
        "prevu": prevu[2], "mois_prevu": prevu[0], "alertes": alertes(utilisateur, totaux),
        "recentes": Transaction.objects.filter(utilisateur=utilisateur)[:5],
    }
