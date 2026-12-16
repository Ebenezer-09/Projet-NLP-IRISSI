# Similarité documentaire et classification KNN

## Protocole

Le vocabulaire, les poids TF-IDF et les vecteurs Word2Vec sont appris sur les 9 798 textes d’entraînement. Les 2 098 textes de validation servent à comparer les configurations KNN. Le test reste réservé à l’évaluation finale. [Audit des partitions](../donnees/french_emotion/README.md)

| Représentation | Construction | Expériences |
|---|---|---|
| BoW | Comptage des tokens issus du prétraitement français précédent | KNN |
| TF-IDF | Pondération des mêmes tokens par leur fréquence dans le corpus, puis normalisation L2 | Recherche et KNN |
| Word2Vec | Skip-gram entraîné localement. Moyenne des vecteurs des tokens présents dans le vocabulaire | Recherche et KNN |

Word2Vec utilise une dimension de 100, une fenêtre de 5 tokens, une fréquence minimale de 2, 25 passes, la graine 42 et un seul fil de calcul pour l’apprentissage des vecteurs. KNN utilise la distance cosinus et un vote uniforme pour `k ∈ {3, 7, 15}`. [Paramètres Word2Vec](https://radimrehurek.com/gensim/models/word2vec.html) · [Documentation KNN](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html)

La recherche interroge les textes d’entraînement, classe les scores cosinus positifs et départage les ex æquo par identifiant. Le filtre s’appuie sur l’étiquette du corpus. Chaque résultat fournit l’identifiant, le texte, l’étiquette d’origine et le score. Cinq requêtes thématiques permettent une première inspection du classement. Une sixième contient un terme hors vocabulaire pour examiner le retour vide.

Les premiers résultats proposés par les deux méthodes sont réunis par requête et jugés selon le thème demandé. Les textes qui se contentent de reprendre un mot sans traiter le sujet sont considérés hors sujet. Les cotations sont établies par l’assistant et restent à relire par l’équipe. La métrique Precision@5 divise le nombre de résultats pertinents par cinq. La moyenne porte sur les cinq requêtes thématiques.

## Résultats de classification sur la validation

| Représentation | F1 macro, k = 3 | F1 macro, k = 7 | F1 macro, k = 15 | Exactitude au meilleur k |
|---|---:|---:|---:|---:|
| BoW | 60,16 % | **61,42 %** | 58,98 % | 61,73 % |
| TF-IDF | 68,62 % | 73,50 % | **75,03 %** | 75,12 % |
| Word2Vec | 61,76 % | 64,19 % | **64,86 %** | 65,40 % |

TF-IDF avec `k = 15` donne le meilleur résultat parmi les neuf configurations KNN. L’expérience précédente, TF-IDF avec Naïve Bayes, conserve la meilleure F1 macro sur la validation avec **77,59 %**, soit 2,56 points de plus. Les matrices de confusion et le détail par émotion figurent dans le fichier de résultats. [Scores de l’expérience précédente](README.md) · [Résultats KNN et classements](similarite_knn_validation.json)

## Résultats de recherche

| Requête | Filtre | TF-IDF, Precision@5 | Word2Vec, Precision@5 |
|---|---|---:|---:|
| Retard du train | Aucun | 0 % | 0 % |
| Réussite à un examen | Joie | 20 % | 20 % |
| Bruit la nuit | Peur | 60 % | 40 % |
| Réunion avec les collègues | Aucun | 20 % | 0 % |
| Attendre des résultats médicaux | Aucun | 0 % | 0 % |
| **Moyenne sur cinq requêtes** | | **20 %** | **12 %** |

Les deux méthodes retournent zéro résultat pour le terme hors vocabulaire. Sur les requêtes thématiques, l’ambiguïté des mots et la couverture du corpus compliquent le classement. Pour « retard du train », TF-IDF place au premier rang un texte sur le retard d’un reflet. La moyenne de vecteurs Word2Vec place en tête une phrase sur un garage. Ces exemples motivent la conservation de TF-IDF comme point de comparaison pour la recherche et une évaluation sur davantage de requêtes, idéalement annotées par plusieurs personnes. [Cotations par document](jugements_recherche.csv) · [Notebook avec résultats](../notebooks/03_similarite_knn.ipynb)

## Reproduction

Depuis la racine du projet avec Python 3.13 dans un environnement isolé. Gensim 4.4.0 a été installé sous Python 3.13 après un échec de compilation sous Python 3.14.

```bash
python -m pip install -r requirements-similarite.txt
PYTHONHASHSEED=42 python scripts/etudier_similarite.py
```

Pour lancer une recherche libre avec filtre émotionnel et obtenir jusqu’à cinq résultats par méthode.

```bash
PYTHONHASHSEED=42 python scripts/etudier_similarite.py --query 'bruit la nuit' --emotion peur
```
