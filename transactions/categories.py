from ml.categorisation import predire


def categoriser(transactions):
    """Attribue une catégorie et un score de confiance."""
    transactions = list(transactions)
    if not transactions:
        return
    resultats = predire([t.libelle for t in transactions], [t.sens for t in transactions])
    for t, (categorie, confiance) in zip(transactions, resultats):
        t.categorie, t.confiance = categorie, confiance
    type(transactions[0]).objects.bulk_update(transactions, ["categorie", "confiance"])
