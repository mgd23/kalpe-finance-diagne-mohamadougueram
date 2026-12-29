\# Traitement des anomalies



| Anomalie | Nombre | Décision | Justification |

|---|---|---|---|

| Doublons exacts | 4 193 | Exclure la copie | Gonfleraient les dépenses |

| Sources mal écrites | 4 types | Corriger | Correspondance sans ambiguïté |

| Dates JJ/MM/AAAA | 12 579 | Convertir | Évite d'inverser jour et mois |

| Montants négatifs | 1 677 | Valeur absolue | La colonne sens donne déjà la direction |

| Libellés vides | 2 096 | Conserver | Le montant et la source restent valables |

| Catégories manquantes | 8 386 | Exclure de l'entraînement | Pas de réponse à apprendre ; gardées dans les totaux |

| Montants extrêmes (> 30 × la médiane) | 409 | Conserver et marquer | Erreur non prouvée ; effet sur la prévision mesuré dans le rapport |

