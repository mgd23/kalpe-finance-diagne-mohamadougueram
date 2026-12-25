import unicodedata

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import SGDClassifier

def normaliser(texte):
    """Minuscules et sans accents."""
    texte = unicodedata.normalize("NFKD", str(texte).lower())
    return texte.encode("ascii", "ignore").decode()


df = pd.read_csv("data/kalpe_datasets/transactions_train.csv")
df = df.drop_duplicates().dropna(subset=["categorie"])
df["texte"] = df["libelle"].fillna("").map(normaliser)

# Entrées du modèle : morceaux de mots du libellé + type d'opération + sens
entrees = ColumnTransformer([
    ("libelle", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=5), "texte"),
    ("operation", OneHotEncoder(handle_unknown="ignore"), ["type_operation", "sens"]),
])
modele = Pipeline([("entrees", entrees), ("classifieur", SGDClassifier(alpha=1e-6, random_state=42, n_jobs=-1))])

X = df[["texte", "type_operation", "sens"]]
y = df["categorie"]

# Validation par utilisateur : aucun utilisateur à la fois en apprentissage et en test
scores = []
decoupage = GroupKFold(n_splits=5).split(X, y, groups=df["user_id"])
for numero, (app, val) in enumerate(decoupage, start=1):
    modele.fit(X.iloc[app], y.iloc[app])
    score = f1_score(y.iloc[val], modele.predict(X.iloc[val]), average="macro")
    scores.append(score)
    print(f"Pli {numero} : F1 macro = {score:.3f}", flush=True)

print(f"Moyenne : {sum(scores) / len(scores):.3f}")
