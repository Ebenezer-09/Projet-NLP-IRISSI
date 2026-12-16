# Premières expériences de classification émotionnelle

Les modèles et les représentations sont ajustés sur **9 798 textes d’entraînement**. Les scores ci-dessous sont calculés sur **2 098 textes de validation**. Les résultats sur les 2 099 textes de test figurent dans un document distinct. [Audit des données](../donnees/french_emotion/README.md) · [Évaluation finale](EVALUATION_FINALE.md)

## Protocole

Le modèle de référence prédit systématiquement une des classes de fréquence maximale dans l’entraînement. Pour les deux modèles Naïve Bayes multinomiaux (`alpha=1`), le texte est normalisé en Unicode NFC, mis en minuscules et découpé en mots. Les accents et les marqueurs `!` et `?` sont conservés. BoW compte les occurrences des tokens. TF-IDF pondère ces mêmes tokens, puis normalise chaque vecteur en norme L2. Le vocabulaire de 11 572 tokens et les poids TF-IDF sont appris sur l’entraînement. [Documentation de Naïve Bayes multinomial](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html) · [Documentation de TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)

## Résultats sur la validation

| Configuration | Exactitude | F1 macro |
|---|---:|---:|
| Classe majoritaire | 14,25 % | 3,56 % |
| BoW + Naïve Bayes | 77,41 % | 77,33 % |
| TF-IDF + Naïve Bayes | **77,60 %** | **77,59 %** |

TF-IDF obtient 0,26 point de F1 macro de plus que BoW sur cette validation. L’écart reste faible. Avec TF-IDF, la joie atteint 82,96 % de F1 et la surprise 72,91 %. Parmi les confusions les plus fréquentes, le modèle prédit la joie pour 25 textes de surprise, la peur pour 25 textes de tristesse et la colère pour 25 textes de dégoût. Ces résultats décrivent les performances sur les phrases synthétiques de ce corpus.

Les fichiers de résultats donnent la précision, le rappel, la F1 et les effectifs pour chaque classe, ainsi que les matrices de confusion. Les lignes de chaque matrice représentent les classes attendues et les colonnes les classes prédites. [Résultats JSON](baselines_validation.json) · [Notebook](../notebooks/02_classification_baseline.ipynb)

## Reproduction

Depuis la racine du projet, dans un environnement Python isolé. L’exécution de référence utilisait Python 3.14.4 et scikit-learn 1.10.0.

```bash
python -m pip install -r requirements.txt
python scripts/comparer_baselines.py
```
