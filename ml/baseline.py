import unicodedata
import pandas as pd
from sklearn.metrics import f1_score

# Mots-clés par catégorie : l'ordre compte, la première règle trouvée gagne
REGLES = [
    ("FRAIS", ["frais", "agios", "commission", "tenue de compte", "cotisation carte"]),
    ("RETRAIT", ["retrait"]),
    ("FACTURE", ["woyofal", "senelec", "seneau", "kwh"]),
    ("TELECOM", ["pass ", "credit", "forfait", "fibre", "internet"]),
    ("REVENU", ["salaire", "recu", "depot", "paiement client"]),
    ("LOGEM", ["loyer", "syndic", "caution", "bailleur", "location"]),
    ("EPARGNE", ["epargne", "tontine", "natt"]),
    ("EDUC", ["ecole", "scolarite", "formation", "inscription", "cours particuliers"]),
    ("SANTE", ["pharmacie", "clinique", "labo", "opticien", "consultation"]),
    ("RESTO", ["restaurant", "pizzeria", "tangana", "cafe", "dibiterie", "fast food"]),
    ("TRANSP", ["taxi", "bus", "station", "vtc", "clando", "garage", "carburant"]),
    ("LOISIR", ["cinema", "streaming", "concert", "plage", "sport", "match"]),
    ("HABILL", ["tailleur", "tissu", "coiffure", "tresses", "chaussures", "cosmetiques"]),
    ("FAMILLE", ["mariage", "bapteme", "tabaski", "maman", "famille", "deuil", "cadeau"]),
    ("ALIM", ["boucherie", "market", "marche", "boutique", "superette", "boulangerie"]),
]


def normaliser(texte):
    """Minuscules et sans accents."""
    texte = unicodedata.normalize("NFKD", str(texte).lower())
    return texte.encode("ascii", "ignore").decode()


def predire(libelle):
    texte = normaliser(libelle)
    for categorie, mots in REGLES:
        if any(mot in texte for mot in mots):
            return categorie
    return "ALIM"  # catégorie la plus fréquente


df = pd.read_csv("data/kalpe_datasets/transactions_train.csv")
df = df.drop_duplicates().dropna(subset=["categorie"])
prediction = df["libelle"].fillna("").map(predire)
print("F1 macro (règles) :", round(f1_score(df["categorie"], prediction, average="macro"), 3))
