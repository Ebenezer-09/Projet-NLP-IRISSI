# Corpus expérimental French-emotion

La copie locale contient les mêmes **14 000 paires texte–étiquette** que les trois CSV officiels réunis, avec les mêmes répétitions. L’audit a relevé quatre groupes de textes répétés, dont trois entre partitions. Le corpus expérimental contient **13 995 textes** répartis selon les partitions officielles nettoyées. [Révision de référence sur Hugging Face](https://huggingface.co/datasets/JusteLeo/French-emotion/tree/0ec6942f2d25b2986ca640c805cfa4cfd58ce9bb)

## Résultats de l’audit

| Partition | Lignes officielles | Lignes conservées | Lignes exclues |
|---|---:|---:|---:|
| Entraînement | 9 800 | 9 798 | 2 |
| Validation | 2 100 | 2 098 | 2 |
| Test | 2 100 | 2 099 | 1 |
| **Total** | **14 000** | **13 995** | **5** |

L’audit a contrôlé l’encodage UTF-8, l’absence de textes vides et la présence d’une étiquette valide pour chaque ligne. La longueur médiane est de 65 caractères, avec un minimum de 3 et un maximum de 131. La clé de comparaison applique NFC, le repli de casse Unicode, l’unification des apostrophes droites et typographiques et la réduction des espaces. Elle sert uniquement à repérer les répétitions. Les textes exportés conservent leur forme d’origine.

| Cas | Décision appliquée |
|---|---|
| Doublon `neutre` entre entraînement et validation | Conserver `fe-validation-00347`. |
| Doublon `neutre` entre validation et test | Conserver `fe-test-00911`. |
| Doublon `neutre` à l’intérieur du test | Conserver la première occurrence, `fe-test-00529`. |
| Étiquettes `peur` et `colere` pour le même texte | Exclure les deux occurrences du corpus expérimental. |

En cas d’étiquette identique, la priorité donnée au test, puis à la validation, puis à l’entraînement préserve au mieux les ensembles d’évaluation. L’audit final compte **zéro texte répété selon la clé de comparaison**, y compris entre partitions. Les paraphrases et les formulations proches sur le plan sémantique restent hors du périmètre de ce contrôle.

## Fichiers produits

| Fichier | Contenu |
|---|---|
| [`corpus.csv`](corpus.csv) | Données expérimentales UTF-8 avec identifiant, texte, étiquette, partition et position dans le CSV officiel. |
| [`exclusions.csv`](exclusions.csv) | Cinq lignes écartées, motif, empreinte du groupe et identifiant de la ligne conservée, le cas échéant. |
| [`audit.json`](audit.json) | Effectifs par partition et par classe, contrôles, décisions et empreintes SHA-256 des trois CSV officiels. |
| [`01_audit_corpus.ipynb`](../../notebooks/01_audit_corpus.ipynb) | Synthèse des résultats de l’audit et tableau des effectifs avant et après nettoyage. |

`source_row` est la position de l’enregistrement dans le CSV officiel, à partir de 1 après l’en-tête. Les identifiants incorporent la partition et cette position. La procédure est déterministe et conserve les affectations officielles, ce qui dispense de générer une nouvelle partition aléatoire.

## Reproduction

Depuis la racine du projet, avec Python 3.9 ou supérieur et un accès à Hugging Face.

```bash
python3 scripts/preparer_corpus.py
```

Pour utiliser les trois CSV officiels déjà téléchargés, ajouter `--source-dir /chemin/vers/les/csv`. Le script vérifie leur empreinte avant de les lire. Pour les expériences à venir, ajuster le vocabulaire et les modèles sur `train`, sélectionner les réglages sur `validation` et réserver `test` à l’évaluation finale.
