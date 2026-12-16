# Étape 1 — Mots-clés et requêtes bibliographiques

## Sujet du groupe

**Smart Document Explorer** : moteur intelligent de recherche et d’exploration d’articles selon leur thème et leur tonalité émotionnelle, avec classification des émotions et assistance par agent LLM.

Dans ce projet, « articles » désigne les textes/exemples du jeu de données, et non les articles scientifiques de l’état de l’art. Le corpus local correspond au jeu Hugging Face **JusteLeo/French-emotion** : les 14 000 paires texte-étiquette locales ont été comparées aux trois fichiers officiels (`train.csv`, `validation.csv`, `test.csv`) et correspondent toutes exactement. La fiche du dataset décrit 14 000 phrases en français, synthétiques, réparties entre les sept émotions ; elle indique une génération avec Google Gemini 2.5 Pro, suivie de curation et de raffinement assistés par LLM. Les étiquettes sont donc fournies par le jeu de données, mais ne constituent pas une annotation humaine indépendante.

**Attention à la structure locale et à l’évaluation :** les répertoires par émotion regroupent les exemples des trois partitions Hugging Face. Les partitions officielles (9 800 entraînement, 2 100 validation, 2 100 test) ne sont pas conservées comme telles dans cette copie. L’audit des partitions officielles a aussi trouvé trois textes dupliqués qui traversent des partitions : deux doublons texte-étiquette (train/validation et test/validation) et un texte présent avec deux étiquettes différentes (train/validation). Il faut donc traiter les doublons et l’étiquette contradictoire avant l’évaluation, pour éviter toute fuite entre entraînement et test et documenter la décision prise. La comparaison a été faite avec la révision Hugging Face `0ec6942f2d25b2986ca640c805cfa4cfd58ce9bb`.

## Axes et mots-clés

| Axe | Mots-clés anglais à tester | Synonymes et variantes utiles |
|---|---|---|
| Tâche : émotions dans le texte | `emotion classification`, `emotion detection`, `emotion recognition`, `emotion analysis` | `text emotion classification`, `emotion-aware text analysis`, `multi-class emotion classification`, `affect recognition` |
| Tâche : recherche documentaire | `document retrieval`, `information retrieval`, `document search`, `semantic search` | `emotion-aware information retrieval`, `emotion-based document retrieval`, `content-based retrieval`, `document exploration`, `similarity search` |
| Données | `text`, `text documents`, `text samples`, `document corpus` | `short text`, `text snippets`, `sentences`, `French text`, `French-language corpus`, `multilingual text`, `labeled text dataset` |
| Méthodes NLP et Text Mining | `TF-IDF`, `Word2Vec`, `Naive Bayes`, `text similarity` | `term weighting`, `word embeddings`, `supervised text classification`, `clustering`, `K-means`, `hierarchical clustering` |
| LLM et agent | `large language model`, `LLM agent`, `tool-using agent` | `retrieval-augmented generation`, `RAG`, `agentic retrieval`, `LLM-based information retrieval`, `local LLM` |
| Application | `intelligent search engine`, `document exploration system` | `emotion-aware search`, `emotion-based exploration`, `conversational search`, `explainable document retrieval` |

## Requête principale — recherche large

À adapter à la syntaxe de chaque base (Scopus, Web of Science, IEEE Xplore, ScienceDirect, SpringerLink, ACM Digital Library ou Google Scholar) :

```text
("emotion classification" OR "emotion detection" OR "emotion recognition" OR "emotion analysis")
AND
("text" OR "text document" OR "short text" OR "text sample" OR "document corpus")
AND
("document retrieval" OR "information retrieval" OR "semantic search" OR "document search" OR "document exploration")
```

Cette requête vise l’intersection entre l’analyse émotionnelle de textes et la recherche documentaire. Elle est le point de départ, pas un filtre définitif : si elle ramène trop peu de résultats, effectuer deux recherches complémentaires plutôt que d’ajouter tous les noms de méthodes avec `AND`.

## Requêtes complémentaires

### A. Classification émotionnelle de textes

```text
("emotion classification" OR "emotion detection" OR "emotion recognition")
AND
(text OR "short text" OR "text document" OR "text sample" OR sentence*)
AND
(classification OR NLP OR "natural language processing")
```

### B. Recherche documentaire sensible aux émotions

```text
("emotion-aware information retrieval" OR "emotion-based document retrieval" OR "emotion-aware search")
OR
(("emotion analysis" OR "emotion classification") AND ("semantic search" OR "document retrieval" OR "information retrieval"))
```

### C. Langue française et corpus multilingues

```text
("emotion classification" OR "emotion detection" OR "emotion analysis")
AND
(text OR "text document" OR "short text" OR "text sample" OR corpus)
AND
(French OR French-language OR multilingual)
```

### D. LLM, RAG et agents pour la recherche textuelle

```text
("large language model" OR LLM OR "LLM agent" OR "tool-using agent")
AND
("information retrieval" OR "document search" OR "document retrieval")
AND
(RAG OR "retrieval-augmented generation" OR tool* OR agent*)
```

## Filtres et exclusions

- Période prioritaire : **2022–2026**, conformément à l’énoncé ; élargir à **2017–2026** si 20 articles pertinents ne sont pas disponibles.
- Retenir les articles de revues dont le quartile est **Q1, Q2 ou Q3**, à vérifier pour la revue et l’année concernées dans SJR ou JCR.
- Privilégier les études sur des textes/documents. Écarter les travaux exclusivement sur les émotions vocales, faciales ou physiologiques, sauf s’ils comportent une composante textuelle pertinente.
- Ne pas imposer `French` à la requête principale : cela risquerait d’écarter des méthodes utiles. Utiliser la requête C pour identifier séparément les travaux en français ou multilingues.
- Éviter d’exiger simultanément `TF-IDF`, `Word2Vec`, `Naive Bayes`, `RAG` et `LLM` : cette combinaison serait trop restrictive. Rechercher les familles méthodologiques avec des requêtes complémentaires.

## Informations à consigner lors de la recherche

Pour chaque base et chaque requête : date de recherche, chaîne exacte, nombre de résultats, critères d’inclusion/exclusion et doublons retirés. Pour chaque article retenu : référence complète, revue, année, quartile vérifié, objectif, corpus, méthodes, métriques et résultats, innovation et limites.

## Résultat de la première passe bibliographique

Une préselection multi-source de 20 articles de revues publiés entre 2022 et 2025, avec quartiles Q1–Q3 consignés, est maintenant préparée dans la [grille Excel](Grille_extraction_20_articles.xlsx). La méthode, les canaux de recherche, les limites d’accès et les références sont décrits dans les [résultats de recherche](02_resultats_recherche_bibliographique.md), et une [synthèse préliminaire](03_synthese_preliminaire_etat_art.md) relie ces travaux au projet.

Cette préselection et la pré-extraction ont été faites avec l’accord explicite de Freddy. « Retenu » dans le classeur signifie candidat pour validation du groupe, pas approbation finale. Les références et DOI ont été croisés via Crossref et les quartiles par année via SCImago. Les lectures intégrales ne sont pas terminées : compléter les cases signalées et valider les 20 choix ensemble avant de rédiger la version finale.

Google Scholar n’a pas été directement consulté pendant cette passe ; des liens de requêtes reproductibles sont prêts dans le classeur. Scopus et Web of Science restent à tester via les accès institutionnels, qui ne sont pas confirmés. Le journal indique explicitement les sources utilisées et ne fabrique pas de compteurs de résultats.

## Points restant à valider

1. Confirmer les bases accessibles via l’établissement et, si possible, exécuter les requêtes Google Scholar, Scopus ou Web of Science ; consigner les dates et compteurs observés.
2. Bakouan et Freddy valident ou remplacent les 20 candidats, complètent les chiffres manquants depuis les textes intégraux et notent les références effectivement lues.
3. Nettoyer et traiter les trois cas de doublons inter-partitions du corpus, dont un texte avec deux étiquettes, puis définir une séparation sans fuite de données.

## Source du corpus local

- JusteLeo, **French-emotion** (2025), Hugging Face Datasets : <https://huggingface.co/datasets/JusteLeo/French-emotion>.
- Carte du dataset : <https://huggingface.co/datasets/JusteLeo/French-emotion/blob/main/README.md>.
- Licence annoncée sur la fiche : MIT.
- La fiche fournit également une référence BibTeX à intégrer et vérifier dans la bibliographie de l’article.

