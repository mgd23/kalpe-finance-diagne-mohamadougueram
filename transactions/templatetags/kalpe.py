"""Affichage des montants et des catégories."""
from django import template

register = template.Library()
NOMS = {"ALIM": "Alimentation", "RESTO": "Restauration", "TRANSP": "Transport", "FACTURE": "Factures",
        "TELECOM": "Téléphone et internet", "LOGEM": "Logement", "SANTE": "Santé", "EDUC": "Éducation",
        "LOISIR": "Loisirs", "HABILL": "Habillement et soins", "FAMILLE": "Famille et cérémonies",
        "FRAIS": "Frais financiers", "EPARGNE": "Épargne", "RETRAIT": "Retrait d’espèces",
        "REVENU": "Revenus"}


@register.filter
def nom(code):
    return NOMS.get(code, code)


@register.filter
def fcfa(montant):
    return f"{int(montant):,}".replace(",", "\xa0") + "\xa0FCFA"
