# Évaluation finale de la classification

## Protocole fixé avant le premier calcul sur le test

Le corpus de référence est le `corpus.csv` nettoyé, d’empreinte SHA-256 `4369385a89705b0abc1ab0443c852322e8215fdeadc4c32c197a18dac69f95b1`. Le vocabulaire et les paramètres de représentation sont ajustés sur les 9 798 textes de `train`. Les deux configurations retenues ont été choisies à partir des résultats déjà obtenus sur les 2 098 textes de `validation`. Les métriques finales sont calculées sur les 2 099 textes de `test`, sans nouvel ajustement. [Audit des partitions](../donnees/french_emotion/README.md) · [Naïve Bayes sur validation](README.md) · [KNN sur validation](SIMILARITE_KNN.md)

| Configuration figée | Paramètres | F1 macro sur validation |
|---|---|---:|
| TF-IDF + Naïve Bayes multinomial | `alpha=1` | 77,59 % |
| TF-IDF + KNN | `k=15`, cosinus, vote uniforme | 75,03 % |

Les deux modèles reçoivent les mêmes vecteurs TF-IDF d’unigrammes, normalisés en L2 et avec IDF lissée. La F1 macro est la mesure principale. Les résultats incluent l’exactitude, la F1 pondérée, la précision, le rappel et la F1 pour chacune des sept émotions ainsi que les matrices de confusion. Chaque ligne d’une matrice correspond à la classe attendue et chaque colonne à la classe prédite.

## Résultats sur les 2 099 textes de test

| Modèle | Prédictions correctes | Exactitude | F1 macro | F1 pondérée |
|---|---:|---:|---:|---:|
| TF-IDF + Naïve Bayes | **1 621** | **77,23 %** | **77,20 %** | **77,20 %** |
| TF-IDF + KNN (`k=15`) | 1 543 | 73,51 % | 73,48 % | 73,48 % |

| Émotion | Effectif | F1 Naïve Bayes | F1 KNN |
|---|---:|---:|---:|
| Colère | 300 | 78,09 % | 74,00 % |
| Dégoût | 300 | 78,93 % | 78,28 % |
| Joie | 300 | 83,44 % | 80,20 % |
| Neutre | 299 | 78,18 % | 74,75 % |
| Peur | 300 | 73,99 % | 68,16 % |
| Surprise | 300 | 73,99 % | 70,31 % |
| Tristesse | 300 | 73,82 % | 68,69 % |

Naïve Bayes devance KNN de **3,72 points de F1 macro** sur ce test. La joie obtient la meilleure F1 pour les deux modèles. Naïve Bayes prédit la colère pour 27 textes étiquetés dégoût et la peur pour 21 textes étiquetés tristesse. KNN prédit la peur pour 33 textes étiquetés tristesse. Ces observations concernent les étiquettes et les phrases synthétiques de ce corpus. Les évaluations exploratoires de Qwen, de l’hybride et de l’agent utilisent d’autres ensembles et sont documentées dans leurs rapports respectifs.

## Reproduction

Avec l’environnement Python du projet activé, depuis la racine :

```bash
python scripts/evaluer_classification_finale.py
```

Le script produit les [métriques et matrices](classification_test.json) et les [prédictions par identifiant](predictions_test.csv).
