# Regroupement des textes par K-means et CAH

## Protocole

Les deux algorithmes ont reçu le même échantillon aléatoire de **2 100 textes** tirés sans remise de l’entraînement avec la graine 42. Aucun label n’intervient dans le tirage ni dans l’ajustement des représentations et des modèles. Après le tirage, les sept émotions sont présentes avec 282 à 312 exemples chacune. Cet effectif commun limite le coût des calculs de distances de la CAH et permet une comparaison directe.

Le vocabulaire TF-IDF est appris sur les **9 798 textes** d’entraînement. Une décomposition en valeurs singulières tronquée (SVD) ajuste une représentation de 50 dimensions sur cette même partition, puis les vecteurs de l’échantillon sont normalisés en norme L2. K-means utilise la distance euclidienne et dix initialisations. La CAH utilise la méthode de Ward. Les deux méthodes sont comparées à `k = 5`, `7` et `9`. Sept constitue le point de référence lié aux sept émotions disponibles. Les deux valeurs voisines permettent de mesurer l’effet du nombre de groupes. [Documentation K-means](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html) · [Documentation CAH](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.AgglomerativeClustering.html)

La **silhouette** mesure à quel point les textes d’un groupe sont proches entre eux et éloignés des autres groupes dans l’espace utilisé par le modèle. Les métriques **ARI** et **NMI** comparent ensuite les groupes aux étiquettes d’origine. L’ARI corrige l’accord attendu par hasard. La NMI mesure l’information partagée entre les deux partitions. [Documentation de la silhouette](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html)

## Résultats sur l’échantillon d’entraînement

| Méthode | Groupes | Silhouette | ARI | NMI | Taille min–max |
|---|---:|---:|---:|---:|---:|
| K-means | 5 | 0,0505 | 0,0190 | 0,0453 | 173–914 |
| K-means | 7 | 0,0619 | **0,0376** | 0,0572 | 170–469 |
| K-means | 9 | **0,0642** | 0,0371 | **0,0678** | 147–369 |
| CAH de Ward | 5 | 0,0419 | 0,0151 | 0,0470 | 104–1 400 |
| CAH de Ward | 7 | 0,0319 | 0,0177 | 0,0597 | 80–956 |
| CAH de Ward | 9 | 0,0308 | 0,0219 | 0,0643 | 64–613 |

**Les groupes sont peu séparés dans cette représentation.** K-means à neuf groupes obtient la meilleure silhouette parmi les configurations essayées, avec un faible écart par rapport à sept groupes (0,0023). L’ARI reste inférieur à 0,04 dans toutes les configurations. Dans cette expérience, la structure des groupes ne restitue donc que faiblement les catégories émotionnelles. La CAH à sept groupes concentre 956 textes sur 2 100 dans un seul groupe, soit près de 46 % de l’échantillon.

## Lecture des partitions à sept groupes

Voici quelques exemples tirés des textes les plus proches du centre de leur groupe dans les 50 dimensions. Les groupes sont numérotés de 1 à 7 dans cette section et dans la figure. Les fichiers bruts utilisent les indices de 0 à 6.

| Groupe | Observation et exemples traçables |
|---|---|
| K-means G1 | Une tournure à la première personne se retrouve dans des textes de tonalités différentes. `fe-train-03404` évoque l’envie de pleurer et `fe-train-01441` l’obtention d’un diplôme. |
| K-means G4 | Deux exemples proches reprennent « La façon dont… » à propos du traitement des victimes et de l’exploitation des livreurs (`fe-train-05693`, `fe-train-02994`). Les émotions les plus fréquentes dans ce groupe restent à égalité, avec 35 textes de dégoût et 35 de peur sur 170. |
| CAH G6 | 58 textes sur 80 portent l’étiquette surprise. Parmi les exemples proches du centre figurent une question de surprise (`fe-train-03437`) et une question de colère (`fe-train-06940`). La forme interrogative traverse plusieurs émotions. |

La figure utilise une projection **PCA** en deux dimensions commune aux deux méthodes. Ces axes représentent ensemble 9,73 % de la variance de l’espace utilisé pour le regroupement. Le nuage sert à explorer le résultat. Les conclusions sur la séparation s’appuient sur la silhouette calculée dans les 50 dimensions et sur les effectifs. [Figure des groupes et composition émotionnelle](clustering_k7.png)

La comparaison porte sur un seul échantillon et une seule représentation de phrases synthétiques. Les 50 composantes de la SVD préservent 14,80 % de la variance du TF-IDF sur l’entraînement. Le résultat décrit donc le regroupement dans cet espace réduit. Pour le projet, les groupes peuvent servir à explorer des formulations récurrentes. Le classifieur supervisé reste la référence pour attribuer une émotion à un texte. [Résultats de classification](README.md)

## Reproduction et livrables

Depuis la racine du projet, dans un environnement Python isolé. L’exécution de référence utilisait Python 3.14.4, scikit-learn 1.10.0 et Matplotlib 3.11.0.

```bash
python -m pip install -r requirements-clustering.txt
python scripts/comparer_clustering.py
```

- [Notebook de clustering](../notebooks/04_clustering.ipynb)
- [Métriques, effectifs et exemples par groupe](clustering_train.json)
- [Affectations des 2 100 textes pour les six configurations](affectations_clustering.csv)
