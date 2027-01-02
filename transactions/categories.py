from ml.categorisation import predire

from .commerce import chercher, meme_commerce, nom_commerce
from .models import Correction, Transaction


def corrections_de(utilisateur):
    """Uniquement les corrections de cet utilisateur, les plus récentes en dernier."""
    return list(Correction.objects.filter(utilisateur=utilisateur).values_list(
        "commerce", "categorie_initiale", "categorie_corrigee"))


def categoriser(utilisateur, transactions):
    """Le modèle propose, puis les corrections de l'utilisateur passent avant."""
    transactions = list(transactions)
    if not transactions:
        return
    apprises = corrections_de(utilisateur)
    resultats = predire([t.libelle for t in transactions], [t.sens for t in transactions])
    for t, (categorie, confiance) in zip(transactions, resultats):
        t.categorie_modele, t.confiance = categorie, confiance
        t.categorie = chercher(t.libelle, categorie, apprises) or categorie
    Transaction.objects.bulk_update(transactions, ["categorie", "categorie_modele", "confiance"])


def corriger(transaction, categorie):
    """Retient la correction et l'applique aux opérations du même commerce."""
    initiale = transaction.categorie_modele or transaction.categorie
    nom = nom_commerce(transaction.libelle)
    Correction.objects.create(
        utilisateur=transaction.utilisateur, commerce=nom,
        categorie_initiale=initiale, categorie_corrigee=categorie)
    memes = [
        t for t in Transaction.objects.filter(
            utilisateur=transaction.utilisateur, categorie_modele=initiale)
        if meme_commerce(nom_commerce(t.libelle), nom)
    ]
    for t in memes:
        t.categorie, t.verifiee = categorie, True
    Transaction.objects.bulk_update(memes, ["categorie", "verifiee"])
    transaction.categorie, transaction.verifiee = categorie, True
    transaction.save(update_fields=["categorie", "verifiee"])
