# Kalpé Finance

Application web multi-utilisateurs qui aide à comprendre où part son argent : import de
relevés Wave, Orange Money et bancaires simulés, catégorisation, apprentissage des
corrections, prévision du mois suivant, tableau de bord et alertes.

Auteur : DIAGNE Mohamadou Gueram

## Installation et lancement

Prérequis : Git et Docker Desktop démarré. Ports 8000 et 5433 libres.

```
git clone https://github.com/mgd23/kalpe-finance-diagne-mohamadougueram.git
cd kalpe-finance-diagne-mohamadougueram
cp .env.example .env
docker compose up --build
```

Remplacez les valeurs `changez-moi` du fichier `.env` (avant le premier lancement).
Ouvrez ensuite http://127.0.0.1:8000.

## Compte de démonstration

Nom : `demo`, mot de passe : `Kalpe-Demo-2026` (usage local uniquement). Il contient
des transactions fictives de janvier à mars 2026.

## Tests et modèles (en local)

Python 3.12, avec la base lancée (`docker compose up -d db`) :

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Pour refaire les fichiers de `predictions/`, décompressez `kalpe_datasets.zip` dans
`data/` (non versionné), puis :

```
python -m ml.entrainer
python -m ml.rejeu
python -m ml.prevision
```

## Organisation

- `comptes/` : inscription et connexion
- `transactions/` : import, cloisonnement, corrections, tableau de bord
- `ml/` : entraînement, modèle enregistré, rejeu et prévision
- `predictions/` : les trois fichiers demandés
- `docs/decisions.md` : traitement des anomalies

## Résultats mesurés

| Élément | Mesure | Résultat |
|---|---|---|
| Règles par mots-clés (point de départ) | F1 macro | 0,770 |
| TF-IDF et modèle linéaire, 5 plis par utilisateur | F1 macro | 0,900 |
| Rejeu des corrections | Taux d'apprentissage | 0,969 |
| Médiane de l'historique, avril à juin 2026 | WAPE | 0,580 |

## Limites

- La prévision n'anticipe ni les fêtes ni les achats exceptionnels.
- Un mois incomplet tire la prévision vers le bas.
- Deux commerces aux noms très proches peuvent être confondus.
- L'application tourne avec le serveur de développement de Django, en local.

## Outils d'IA

Claude (Anthropic) a été utilisé de façon importante : analyse des données, rédaction
de la majeure partie du code et des tests, proposition des choix techniques, rédaction
de ce README et création du tableau Trello. J'ai exécuté les commandes, vérifié les
résultats sur ma machine et publié le code.

## Vérification de l'installation

Le 31/12/2026, l'application a été lancée depuis un clone neuf du dépôt avec Docker Compose, puis le compte de démonstration et le tableau de bord ont été vérifiés.

## Améliorations

Signalement des catégories peu sûres (confiance sous 60 %) et comparaison des deux derniers mois sur le tableau de bord.

## Solutions pour le client

Préparer les fêtes (estimation), simulateur d'économies et vérification rapide des catégories douteuses. 25 tests automatisés.
