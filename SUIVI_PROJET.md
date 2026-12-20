# Suivi d’avancement — Smart Document Explorer

Ce fichier suit les actions et les livrables à partir de la feuille de route [`PLAN_COMPLET_PROJET.md`](PLAN_COMPLET_PROJET.md).

## Étape en cours — Relecture avant remise et soutenance

Le corpus expérimental est prêt. L’audit a confirmé trois groupes de doublons entre partitions et relevé un groupe supplémentaire dans le jeu de test. Le nettoyage conserve 13 995 textes, dont 9 798 pour l’entraînement, 2 098 pour la validation et 2 099 pour le test. La règle de sélection, les exclusions et les effectifs par classe figurent dans le [dossier d’audit](donnees/french_emotion/README.md).

Les expériences de validation ont retenu TF-IDF avec Naïve Bayes ou KNN à 15 voisins. L’évaluation finale sur 2 099 textes de test donne respectivement **77,20 %** et **73,48 %** de F1 macro. La recherche compare TF-IDF et Word2Vec sur cinq requêtes thématiques, pour des précisions moyennes à cinq de 20 % et 12 %. [Naïve Bayes sur validation](resultats/README.md) · [Recherche et KNN](resultats/SIMILARITE_KNN.md) · [Classification sur le test](resultats/EVALUATION_FINALE.md)

K-means et la CAH de Ward ont été comparés sur 2 100 textes d’entraînement, pour 5, 7 et 9 groupes. La meilleure silhouette est de 0,0642 et l’ARI reste inférieur à 0,04. Les groupes recoupent donc peu les émotions du corpus dans ce protocole. [Protocole et résultats du clustering](resultats/CLUSTERING.md)

Qwen2.5 7B a été exécuté localement avec Ollama, sur 14 phrases de validation et cinq scénarios RAG. La référence Naïve Bayes reste en tête sur ce lot avec 77,62 % de F1 macro. Le RAG a produit des citations exactes. Une observation dépasse son extrait et une question a reçu une réponse après reformulation de la recherche. [Pilote Ollama et RAG](resultats/OLLAMA_RAG.md)

L’agent enchaîne classification, recherche et synthèse extractive. Après une révision sur les scénarios de développement, la V2 réussit 11/11 demandes comparables contre 5/11 pour la référence directe. Elle récupère aussi les documents déjà trouvés lors de la panne de synthèse simulée. [Agent, grille et traces](resultats/AGENT.md)

L’application React propose la recherche filtrée, les fiches sources, la classification, l’assistant Ollama et les résultats des expériences. FastAPI dessert l’interface et les routes locales. SQLite fournit des indicateurs en distinguant l’activité locale de la démonstration simulée. [Guide de lancement et de démonstration](APPLICATION.md)

L’article scientifique en anglais est rédigé et cite les 20 articles retenus. Les deux classifieurs ont été relancés à partir du corpus figé. Les prédictions et métriques exportées reproduisent les fichiers de référence à l’identique. [Article scientifique](article/article.pdf) · [Grille bibliographique](Recherche_bibliographique/Grille_extraction_20_articles.xlsx)

L’essai de lemmatisation apporte 0,22 point de F1 macro sur la validation à tokenisation identique, avec 24,5 % de termes en moins dans le vocabulaire. Le résultat figure dans l’article. Les diapositives sont prêtes et le parcours a été répété dans Chrome, de la recherche filtrée jusqu’à la synthèse sourcée et au tableau de bord. [Lemmatisation](resultats/LEMMATISATION.md) · [Diaporama](soutenance/Smart_Document_Explorer_Soutenance.pptx) · [Déroulé de la démonstration](soutenance/DEMONSTRATION.md)

### Accès institutionnels : statut

- La page de la [bibliothèque de la FLSH de l’Université Cadi Ayyad](https://flsh.uca.ma/bibliotheque/) indique un accès campus à Scopus et ScienceDirect pour cette faculté. Elle ne confirme pas le périmètre d’accès de la FST de Marrakech.
- Les pages de ressources et d’accès distant de l’IMIST utilisées lors de la recherche précédente n’étaient pas accessibles pendant le dernier contrôle web ; les conditions de compte et l’éligibilité institutionnelle restent donc à reconfirmer auprès de l’établissement.

**Statut : accès non confirmé pour les deux membres.** L’adresse fournie par Freddy utilise le domaine de 2iE ; les sources publiques consultées ne confirment pas que ce domaine donne droit à un compte IMIST. Si Freddy est aussi affilié à l’UCA, essayer son adresse institutionnelle UCA ; sinon, demander à la bibliothèque de la FST ou au support IMIST si une autre affiliation est admissible. La confirmation nécessite d’ouvrir effectivement les bases depuis le portail ou le réseau de l’établissement. Ne pas indiquer dans l’article que l’accès est confirmé avant ce test.

### Actions de cette étape

- [x] Inventorier les livrables requis dans le plan complet.
- [x] Préparer un premier document de mots-clés et requêtes bibliographiques : [`Recherche_bibliographique/01_mots_cles_et_requetes.md`](Recherche_bibliographique/01_mots_cles_et_requetes.md).
- [x] Vérifier la source et les caractéristiques du corpus Hugging Face.
- [x] Préparer une préselection de 20 articles de revues, de 2022–2025, avec DOI recoupés et quartiles SJR consignés : [`Recherche_bibliographique/Grille_extraction_20_articles.xlsx`](Recherche_bibliographique/Grille_extraction_20_articles.xlsx).
- [x] Consigner les canaux consultés et les limites de compteurs/accessibilité sans inventer de résultats : [`Recherche_bibliographique/02_resultats_recherche_bibliographique.md`](Recherche_bibliographique/02_resultats_recherche_bibliographique.md).
- [x] Rédiger une synthèse préliminaire de l’état de l’art : [`Recherche_bibliographique/03_synthese_preliminaire_etat_art.md`](Recherche_bibliographique/03_synthese_preliminaire_etat_art.md).
- [x] Produire le rapport général d’avancement en LaTeX et PDF : [`RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.pdf`](RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.pdf) et sa source [`RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.tex`](RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.tex).
- [ ] Tester séparément l’accès institutionnel d’Eben-Ezer et Freddy à Scopus/Web of Science/ScienceDirect ou au portail IMIST.
- [ ] Si l’accès est disponible, exécuter Google Scholar, Scopus/Web of Science depuis l’établissement et consigner les compteurs observés.
- [x] Rédiger l’article scientifique et compléter les informations accessibles pour l’état de l’art. [Sources vérifiées et limites d’accès](Recherche_bibliographique/04_verification_articles.md)
- [x] Mesurer la lemmatisation sur la validation et intégrer le résultat à l’article. [Protocole et résultats](resultats/LEMMATISATION.md)
- [x] Préparer le diaporama et vérifier le parcours de bout en bout. [Compte rendu de répétition](soutenance/DEMONSTRATION.md)
- [ ] Consigner la relecture et la validation des deux auteurs avant remise.
- [x] Nettoyer les quatre groupes de textes répétés et figer les partitions officielles nettoyées. L’audit final compte zéro doublon selon la clé de normalisation, y compris entre partitions.
- [x] Mesurer la classe majoritaire, BoW et TF-IDF avec Naïve Bayes sur la validation. [Notebook de classification](notebooks/02_classification_baseline.ipynb)
- [x] Entraîner Word2Vec, comparer neuf configurations KNN et évaluer les premiers classements de recherche. [Notebook de similarité et KNN](notebooks/03_similarite_knn.ipynb)
- [x] Comparer K-means et la CAH de Ward, visualiser les groupes et examiner les exemples centraux. [Notebook de clustering](notebooks/04_clustering.ipynb)
- [x] Exécuter le pilote Qwen/Ollama, comparer prompts et températures, et documenter les citations et abstentions RAG. [Notebook Ollama et RAG](notebooks/05_ollama_rag.ipynb)
- [x] Implémenter l’agent multi-outils, comparer deux versions et mesurer les résultats sur douze scénarios. [Notebook de l’agent](notebooks/06_agent_multi_outils.ipynb)
- [x] Construire l’interface React, raccorder les outils documentaires à l’API et fournir le tableau de bord des événements. [Application](APPLICATION.md)
- [x] Figer les configurations Naïve Bayes et KNN d’après la validation et évaluer les deux modèles sur la partition de test. [Résultats finaux de classification](resultats/EVALUATION_FINALE.md)

## Inventaire des livrables

| Livrable | État | Emplacement / prochaine action |
|---|---|---|
| Plan de A à Z | Préparé | [`PLAN_COMPLET_PROJET.md`](PLAN_COMPLET_PROJET.md) |
| Mots-clés et requêtes booléennes | Préparés | [`Recherche_bibliographique/01_mots_cles_et_requetes.md`](Recherche_bibliographique/01_mots_cles_et_requetes.md) ; accès institutionnel et validation du groupe à poursuivre |
| Référence et description du corpus | Source vérifiée | Hugging Face `JusteLeo/French-emotion`; ajouter référence finale dans l’article |
| Audit et fichier propre avec partition | Réalisés | [`corpus.csv`](donnees/french_emotion/corpus.csv), [journal d’audit](donnees/french_emotion/audit.json), [notebook](notebooks/01_audit_corpus.ipynb) et [script](scripts/preparer_corpus.py) |
| Journal des recherches bibliographiques | Première passe consignée | Onglet `Journal_recherche` du classeur ; compléter après les recherches institutionnelles éventuelles |
| 20 articles Q1–Q3 et bibliographie importable | 20 articles cités, validation des auteurs en attente | [Références BibTeX](article/references.bib) · [Journal de recherche](Recherche_bibliographique/02_resultats_recherche_bibliographique.md) |
| Grille d’extraction des 20 articles | Complétée à partir des sources accessibles | [`Recherche_bibliographique/Grille_extraction_20_articles.xlsx`](Recherche_bibliographique/Grille_extraction_20_articles.xlsx) ; compléter les champs signalés et valider les décisions |
| Synthèse bibliographique | Synthèse intégrée à l’article | [`Recherche_bibliographique/03_synthese_preliminaire_etat_art.md`](Recherche_bibliographique/03_synthese_preliminaire_etat_art.md) ; réviser après lecture intégrale et validation des références |
| Rapport général d’avancement | Bilan antérieur au nettoyage du corpus | [`RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.pdf`](RAPPORT_AVANCEMENT_SMART_DOCUMENT_EXPLORER.pdf) |
| Notebooks NLP exécutés et commentés | Premières expériences documentées | [Prétraitement, BoW et TF-IDF](notebooks/02_classification_baseline.ipynb) et [Word2Vec et similarité](notebooks/03_similarite_knn.ipynb) |
| Notebooks Text Mining et comparaison des modèles | Premières expériences supervisées et non supervisées terminées | [Naïve Bayes](resultats/baselines_validation.json), [KNN](resultats/similarite_knn_validation.json), [K-means et CAH](resultats/CLUSTERING.md) |
| Études Ollama/LLM/RAG et agent | Pilote RAG et agent local évalués | [Pilote Ollama et RAG](resultats/OLLAMA_RAG.md) et [agent avec douze scénarios](resultats/AGENT.md) |
| Code de l’application Web | Prototype React compilé et servi localement | [Installation et démonstration](APPLICATION.md) |
| Événements, KPI et tableau de bord | Implémentés dans le prototype | [Collecte SQLite et indicateurs](APPLICATION.md#données-et-indicateurs) |
| Article scientifique | Rédigé et compilé en anglais | [PDF](article/article.pdf) · [Source LaTeX](article/article.tex) · [Bibliographie](article/references.bib) |
| Tableau comparatif final des performances | Classification supervisée sur test disponible | [Résultats finaux de classification](resultats/EVALUATION_FINALE.md). Comparaisons avec Qwen et l’hybride issues du pilote de validation |
| Présentation et démonstration | Diaporama préparé, parcours répété dans Chrome | [PowerPoint](soutenance/Smart_Document_Explorer_Soutenance.pptx) · [PDF](soutenance/Smart_Document_Explorer_Soutenance.pdf) · [Déroulé](soutenance/DEMONSTRATION.md) |

## Règles de suivi

- Mettre à jour l’état d’un livrable seulement sur preuve (fichier, résultat reproductible, accès effectivement testé).
- Consigner les dates, paramètres, versions et décisions importantes.
- Les choix scientifiques, la sélection/extraction des articles et la synthèse finale sont validés par les deux membres du groupe.
