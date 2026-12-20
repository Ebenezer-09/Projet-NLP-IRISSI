# Lemmatisation française sur la validation

Nous avons comparé trois versions de TF-IDF avec Naïve Bayes multinomial sur les mêmes phrases. Le vocabulaire et les poids IDF ont été ajustés sur les 9 798 exemples d’entraînement. Les mesures portent sur les 2 098 exemples de validation. Le script utilise les deux partitions nécessaires à cette comparaison.

| Prétraitement | Vocabulaire | Corrects | Exactitude | F1 macro |
|---|---:|---:|---:|---:|
| Formes de surface, référence du projet | 11 572 | 1 628 | 77,60 % | 77,59 % |
| Formes de surface, tokenisation spaCy | 11 571 | 1 628 | 77,60 % | 77,60 % |
| Lemmes, tokenisation spaCy | 8 731 | 1 632 | 77,79 % | 77,82 % |

Le deuxième réglage contrôle l’effet de la tokenisation spaCy. Les deux variantes spaCy ont le même traitement préalable et la même tokenisation. La variante lemmatisée substitue les lemmes aux formes de surface et conserve la ponctuation retenue par le vectoriseur. Le pipeline français préentraîné utilise la morphologie pour déterminer les lemmes. Le classifieur, le lissage et les paramètres TF-IDF sont communs aux trois variantes. [Fiche du modèle](https://github.com/explosion/spacy-models/blob/master/meta/fr_core_news_sm-3.8.0.json)

À tokenisation identique, la lemmatisation réduit le vocabulaire de **24,5 %** et apporte **0,22 point de F1 macro**, avec un solde de quatre prédictions correctes supplémentaires sur la validation. Ce faible écart décrit le corpus synthétique étudié. Les performances du test précédemment publiées et le prototype se rapportent à la configuration figée avant cette étude. [Résultats sur le test](EVALUATION_FINALE.md)

## Reproduction

Versions utilisées : Python 3.14.4, scikit-learn 1.10.0, spaCy 3.8.21 et modèle français `fr_core_news_sm` 3.8.0.

```bash
python3 -m venv .local/venv-lemmatisation
.local/venv-lemmatisation/bin/python -m pip install -r requirements-lemmatisation.txt
.local/venv-lemmatisation/bin/python scripts/comparer_lemmatisation.py
```

Le fichier [lemmatisation_validation.json](lemmatisation_validation.json) contient l’empreinte du corpus, les paramètres, les mesures par classe et les matrices de confusion.
