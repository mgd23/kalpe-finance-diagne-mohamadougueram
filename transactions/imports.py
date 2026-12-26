"""Lecture des relevés Wave, Orange Money et bancaires."""
import csv
import hashlib
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.utils import timezone

from .categories import categoriser
from .models import Transaction


def decoder(contenu):
    """Orange Money est en cp1252, les autres en UTF-8 (avec ou sans BOM)."""
    try:
        return contenu.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenu.decode("cp1252")


def lire_montant(texte):
    """Accepte « -6000 », « 5 000 FCFA » et « 22 500,00 »."""
    propre = "".join(texte.replace("FCFA", "").split()).replace(",", ".")
    try:
        montant = Decimal(propre)
    except InvalidOperation:
        raise ValueError(f"montant illisible : « {texte} »")
    if not montant.is_finite() or montant == 0 or montant != int(montant):
        raise ValueError(f"montant non valide : « {texte} »")
    return int(montant)


def lire_date(texte, forme):
    try:
        date = datetime.strptime(texte.strip(), forme)
    except ValueError:
        raise ValueError(f"date illisible : « {texte} »")
    return timezone.make_aware(date)  # heure de Dakar = UTC


def ligne_wave(l):
    montant = lire_montant(l["Amount"])
    if l["Currency"] != "XOF":
        raise ValueError(f"devise non prise en charge : {l['Currency']}")
    return dict(
        source="Wave", reference=l["Transaction ID"],
        date_heure=lire_date(l["Timestamp"], "%Y-%m-%dT%H:%M:%SZ"),
        libelle=l["Description"], montant_fcfa=abs(montant),
        sens="debit" if montant < 0 else "credit",
    )


def ligne_orange(l):
    sens = {"Débit": "debit", "Crédit": "credit"}.get(l["Sens"])
    if sens is None:
        raise ValueError(f"sens inconnu : « {l['Sens']} »")
    return dict(
        source="Orange Money", reference=l["Référence"],
        date_heure=lire_date(l["Date"], "%d/%m/%Y %H:%M"),
        libelle=l["Libellé"], montant_fcfa=abs(lire_montant(l["Montant"])), sens=sens,
    )


def ligne_banque(l):
    debit, credit = l["Débit"].strip(), l["Crédit"].strip()
    if bool(debit) == bool(credit):
        raise ValueError("il faut un débit ou un crédit, pas les deux")
    return dict(
        source="Banque", reference="",
        date_heure=lire_date(l["Date opération"], "%d/%m/%Y"),
        libelle=l["Libellé"], montant_fcfa=abs(lire_montant(debit or credit)),
        sens="debit" if debit else "credit",
    )


# Début de la ligne de colonnes -> (séparateur, fonction de lecture)
FORMATS = {
    "Transaction ID,": (",", ligne_wave),
    "Référence;": (";", ligne_orange),
    "Date opération;": (";", ligne_banque),
}


def importer(utilisateur, contenu):
    """Importe un relevé. Renvoie (ajoutées, déjà présentes, rejets)."""
    lignes = decoder(contenu).splitlines()
    for debut, (separateur, lire) in FORMATS.items():
        positions = [i for i, ligne in enumerate(lignes) if ligne.startswith(debut)]
        if positions:
            entete = positions[0]
            break
    else:
        return 0, 0, [(1, "format de relevé non reconnu")]

    ajoutees, deja, rejets, vues = 0, 0, [], Counter()
    lecteur = csv.DictReader(lignes[entete:], delimiter=separateur)
    for numero, ligne in enumerate(lecteur, start=entete + 2):
        try:
            if None in ligne or None in ligne.values():
                raise ValueError("nombre de colonnes incorrect")
            champs = lire(ligne)
            champs["libelle"] = champs["libelle"].strip()[:200]
        except KeyError as erreur:
            rejets.append((numero, f"colonne absente : {erreur}"))
            continue
        except ValueError as erreur:
            rejets.append((numero, str(erreur)))
            continue
        if champs["source"] == "Banque":
            # Pas d'identifiant : on en fabrique un. Le rang distingue deux
            # opérations identiques d'un même relevé.
            cle = "|".join(str(champs[c]) for c in ("date_heure", "libelle", "montant_fcfa", "sens"))
            vues[cle] += 1
            champs["reference"] = hashlib.sha256(f"{cle}|{vues[cle]}".encode()).hexdigest()[:40]
        elif not champs["reference"]:
            rejets.append((numero, "référence manquante"))
            continue
        _, creee = Transaction.objects.get_or_create(
            utilisateur=utilisateur, source=champs.pop("source"),
            reference=champs.pop("reference"), defaults=champs,
        )
        ajoutees += creee
        deja += not creee
    categoriser(utilisateur, Transaction.objects.filter(utilisateur=utilisateur, categorie_modele=""))
    return ajoutees, deja, rejets
