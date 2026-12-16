# Plan complet de réalisation — Smart Document Explorer

**Projet de fin de module NLP & Web Analytics — IRSI 3, 2026–2027**  
**Équipe :** BAKOUAN Eben-Ezer et OUEDRAOGO Freddy  
**Objectif :** réaliser un moteur d’exploration de textes par thème et émotion, un agent LLM qui enchaîne des outils du projet, une application Web mesurée par Web Analytics et un article scientifique qui documente les choix et les résultats.

Ce document sert de feuille de route de A à Z. Les décisions expérimentales et scientifiques, la sélection des articles, l’extraction des résultats et la synthèse de la littérature restent à valider et à rédiger par les membres du groupe, conformément à l’énoncé.

---

## 1. Résultat final attendu

L’application doit permettre à un utilisateur de :

1. saisir un thème ou une requête en langage naturel ;
2. retrouver des textes proches par similarité ;
3. filtrer ou classer les résultats selon les sept émotions ;
4. consulter le texte et son étiquette en distinguant clairement l’étiquette du corpus de la prédiction du modèle ;
5. demander à un agent une fiche de synthèse avec les textes sources identifiés ;
6. consulter des indicateurs d’usage anonymisés dans un tableau de bord.

Le projet doit également comparer les méthodes NLP et Text Mining, évaluer l’approche LLM et l’agent, documenter l’état de l’art et présenter les limites du corpus synthétique.

## 2. Faits établis sur le corpus

- Source : [JusteLeo/French-emotion sur Hugging Face](https://huggingface.co/datasets/JusteLeo/French-emotion).
- Vérification effectuée : les 14 000 paires texte-étiquette de la copie locale correspondent exactement aux enregistrements réunis des fichiers `train.csv`, `validation.csv` et `test.csv` de la révision `0ec6942f2d25b2986ca640c805cfa4cfd58ce9bb`.
- Langue et forme : 14 000 phrases en français.
- Classes : `colere`, `degout`, `joie`, `neutre`, `peur`, `surprise`, `tristesse`, 2 000 exemples par classe dans la copie locale.
- La carte du jeu de données indique une génération synthétique avec Google Gemini 2.5 Pro, suivie de curation et de raffinement assistés par LLM. Ce n’est pas un corpus de témoignages humains authentifiés.
- Le dépôt annonce les partitions officielles suivantes : train 9 800, validation 2 100, test 2 100, soit 1 400 / 300 / 300 par émotion.
- La copie locale en dossiers par émotion a fusionné les trois partitions : les noms des fichiers locaux ne permettent pas à eux seuls de retrouver la partition originale.
- L’audit reproductible a confirmé trois textes identiques présents dans plusieurs partitions, dont un associé à *peur* et *colère*, et relevé un doublon supplémentaire dans le test. Les partitions officielles nettoyées conservent 13 995 textes et ne partagent aucun texte selon la clé de comparaison. Les cinq lignes écartées et les règles appliquées sont consignées dans le [dossier d’audit](donnees/french_emotion/README.md).
- La fiche du dépôt annonce une licence MIT ; conserver la référence à la source et vérifier le texte de licence au moment de préparer la distribution du projet.

**Conséquence scientifique :** les résultats mesurent d’abord la capacité à classer des phrases synthétiques créées et filtrées par LLM. Ils ne démontrent pas automatiquement une performance équivalente sur des textes rédigés spontanément par des personnes.

---

## 3. Phase A — Cadrer le problème et les critères de réussite

### Tâches

- Reformuler le problème : recherche thématique et exploration de textes annotés par émotion.
- Définir les utilisateurs visés et les parcours prioritaires.
- Délimiter ce que l’application fait et ne fait pas : elle explore un corpus, elle ne diagnostique pas l’émotion réelle d’une personne.
- Fixer les questions expérimentales, par exemple :
  - Quelle représentation fournit les meilleurs résultats de classification avec Naïve Bayes et KNN ?
  - La similarité TF-IDF ou Word2Vec retourne-t-elle des textes pertinents pour une requête ?
  - Les clusters reflètent-ils des groupes thématiques ou émotionnels interprétables ?
  - L’agent choisit-il les bons outils et produit-il une synthèse fidèle aux documents retrouvés ?
- Définir les critères de réussite avant les expériences : métriques, temps de réponse acceptable, qualité des résultats, taux de réussite de l’agent et indicateurs d’usage.
- Tenir un journal de décisions : question, décision, justification, auteur, date et effet sur les résultats.

### Livrables

- Problématique et objectifs validés par les deux membres.
- Liste des questions de recherche et des métriques.
- Schéma simple de l’architecture prévue.

### Point de contrôle

Chaque fonctionnalité de l’application doit servir un objectif du projet et avoir un moyen d’évaluation défini.

---

## 4. Phase B — Décrire et sécuriser le corpus

### Tâches

- Référencer le jeu de données Hugging Face et sa révision exacte dans la documentation.
- Décrire source, langue, champs, nombre de textes, distribution des classes, type de génération et limites.
- Télécharger ou relire les trois fichiers officiels de la révision fixée pour reconstituer l’affectation train/validation/test.
- Comparer les textes indépendamment des noms de fichiers locaux ; conserver un identifiant stable pour chaque enregistrement.
- Faire un audit reproductible : textes vides, encodage, doublons exacts, doublons normalisés, étiquettes manquantes ou incohérentes, longueurs et fréquence des classes.
- Traiter les doublons :
  - pour un texte répété avec la même étiquette, ne garder qu’un exemplaire dans l’évaluation ;
  - pour un texte identique associé à deux émotions, ne pas choisir une étiquette arbitrairement : documenter l’ambiguïté et retirer ce texte de l’évaluation supervisée, sauf décision justifiée par le groupe ;
  - garantir qu’un même texte normalisé n’apparaît jamais dans deux partitions différentes.
- Préserver les partitions officielles nettoyées si elles permettent une comparaison sans fuite. Sinon, créer une nouvelle séparation stratifiée et groupée par texte, fixer la graine aléatoire et documenter la méthode.
- Enregistrer les statistiques avant et après nettoyage pour rendre les retraits visibles.

### Livrables

- Notebook d’audit du corpus.
- Fichier tabulaire propre avec identifiants, textes, labels et partition.
- Tableau de description et décision écrite sur chaque anomalie.

### Point de contrôle

Aucun doublon de texte n’est réparti entre entraînement, validation et test ; toute observation exclue est comptabilisée et justifiée.

---

## 5. Phase C — Recherche bibliographique et état de l’art

L’énoncé demande 20 articles pertinents publiés dans des revues Q1, Q2 ou Q3, de préférence entre 2022 et 2026. Étendre à 2017–2026 si nécessaire et expliquer cette extension.

### Tâches

- Valider les mots-clés et requêtes dans `Recherche_bibliographique/01_mots_cles_et_requetes.md`.
- Vérifier les bases accessibles par l’établissement ; commencer au besoin avec Google Scholar et les sources bibliographiques disponibles.
- Tenir un journal pour chaque base : date, requête exacte, filtres, nombre de résultats et doublons retirés.
- Définir des critères d’inclusion/exclusion : tâche textuelle pertinente, méthode décrite, résultats accessibles, revue et quartile vérifiables.
- Sélectionner les 20 articles et vérifier pour chacun le quartile de la revue pour l’année retenue avec SJR ou JCR. Ne pas confondre quartile d’une revue et classement d’un article.
- Gérer les références dans Zotero et conserver DOI/URL et métadonnées vérifiables.
- Compléter la grille d’extraction : référence, revue, quartile, année, objectif, corpus, langue/taille/classes, prétraitement, représentations, algorithmes, métriques et valeurs, innovation et limites.
- Comparer les articles par familles de méthodes, corpus, résultats et limites. Le texte final doit synthétiser et comparer, pas aligner vingt résumés individuels.
- Identifier la lacune scientifique à laquelle le projet répond, sans prétendre que l’application résout les limites générales de la littérature.

### Livrables

- Requête de recherche et journal des recherches.
- Bibliothèque Zotero.
- Grille d’extraction de 20 articles.
- Tableau comparatif et synthèse critique pour l’article.

### Point de contrôle

Chaque article retenu est réellement pertinent et sa référence, son quartile, ses résultats et ses limites ont été vérifiés par le groupe dans la source originale.

---

## 6. Phase D — Construire le pipeline NLP reproductible

### Prétraitement

- Lire et normaliser l’UTF-8, espaces, ponctuation et valeurs manquantes.
- Conserver une copie du texte brut ; créer séparément le texte prétraité.
- Comparer avec prudence les choix de casse, ponctuation, stop words et lemmatisation/stemming en français. Une suppression excessive peut effacer les marqueurs émotionnels.
- Documenter les outils, versions, paramètres et exemples avant/après.
- Ajuster les transformateurs uniquement sur l’ensemble d’entraînement pour éviter les fuites.

### Représentations

- Construire Bag of Words et TF-IDF.
- Entraîner Word2Vec sur les textes d’entraînement ou justifier explicitement toute autre stratégie ; représenter un texte par une méthode documentée (par exemple moyenne des vecteurs de mots).
- Comparer les dimensions, paramètres, coût, interprétabilité et performance.
- Sauvegarder les objets et paramètres d’entraînement nécessaires à l’application.

### Recherche par similarité

- Implémenter une recherche par similarité avec TF-IDF/cosinus et une variante Word2Vec.
- Tester les requêtes sur un jeu de requêtes défini à l’avance ; documenter la pertinence des premiers résultats (par exemple Precision@k ou jugement manuel avec protocole explicite).
- Afficher les identifiants et textes sources des documents retournés.

### Livrables

- Notebook NLP commenté et exécuté.
- Pipeline réutilisable pour prétraitement, vectorisation et recherche.
- Tableau comparatif des représentations et résultats de similarité.

---

## 7. Phase E — Text Mining : classification et clustering

### Classification supervisée

- Mettre en œuvre Naïve Bayes, méthode explicitement affectée à votre groupe.
- Ajouter KNN pour couvrir l’exigence commune du cahier des charges, ou faire valider explicitement une adaptation par l’enseignante.
- Comparer BoW et TF-IDF pour les modèles ; n’utiliser que les données d’entraînement pour apprendre le vocabulaire et les paramètres.
- Évaluer sur la partition tenue à l’écart : accuracy, précision, rappel, F1 macro et par classe, matrice de confusion.
- Puisque les classes brutes sont équilibrées, rapporter aussi les distributions après nettoyage et les performances par classe ; ne pas conclure qu’il n’existe aucun biais sur la seule base des effectifs.
- Comparer les erreurs et analyser les classes confondues, notamment la proximité entre émotions ou les étiquettes ambiguës.

### Apprentissage non supervisé

- Appliquer K-means et CAH sur des représentations textuelles documentées.
- Utiliser un échantillon représentatif si la CAH complète est trop coûteuse.
- Choisir et justifier le nombre de groupes ; visualiser les données avec une méthode de réduction de dimension clairement présentée.
- Évaluer la cohésion (par exemple silhouette) et, puisque des labels existent, comparer prudemment les clusters aux émotions (ARI/NMI ou analyse descriptive).
- Interpréter des exemples représentatifs par cluster ; ne pas présenter une visualisation comme preuve suffisante de qualité.

### Livrables

- Notebook Text Mining commenté.
- Matrices de confusion, visualisations, métriques et tableaux comparatifs.
- Interprétation des erreurs et clusters.

---

## 8. Phase F — Expérimenter le LLM local et le RAG

### Tâches

- Choisir un modèle compatible avec Ollama selon les ressources disponibles et consigner son nom/version. Qwen peut être évalué comme candidat ; Ollama exécute le modèle et ne signifie pas qu’on le fine-tune.
- Créer un assistant spécialisé avec consignes précises, limites et format de sortie structuré.
- Comparer des variantes de prompts et températures, comme demandé dans le cahier commun.
- Comparer le LLM à la classification classique sur le même sous-ensemble tenu à l’écart et avec les mêmes labels attendus ; consigner coût/temps et erreurs.
- Mettre en place le RAG sur le corpus local si utile : retrouver les textes, fournir au LLM uniquement les résultats, demander des références d’identifiants et vérifier que chaque affirmation est appuyée par les textes récupérés.
- Évaluer les réponses : fidélité aux sources, classification, exactitude des citations, abstention quand aucune preuve n’est trouvée et temps de réponse.

### Garde-fous

- Distinguer étiquette fournie par le corpus et prédiction d’un modèle.
- Ne pas inférer un état psychologique réel chez une personne ; le système classe uniquement des textes du corpus.
- Refuser les demandes hors périmètre et ne pas fabriquer de texte source ou de référence.

### Livrables

- Configuration Ollama, prompts versionnés et protocole comparatif.
- Tableau de comparaison modèle classique / LLM / hybride.
- Traces d’exemples et limites constatées.

---

## 9. Phase G — Concevoir et évaluer l’agent LLM

L’agent exécute une tâche en plusieurs étapes. Il ne s’agit pas seulement d’un chatbot qui reformule une réponse.

### Outils minimaux proposés

1. `search_documents(query, emotion, top_k)` : recherche par similarité avec filtres.
2. `predict_emotion(text)` : appelle le classifieur entraîné.
3. `summarize_documents(document_ids)` : produit une synthèse à partir des documents retournés.

L’agent doit utiliser au moins deux outils du projet et journaliser plan, choix d’outil, arguments, résultats et réponse finale.

### Flux type

1. vérifier que la demande relève de l’exploration du corpus ;
2. extraire sujet, émotion éventuelle et contraintes ;
3. décider des outils et de leur ordre ;
4. rechercher des documents et/ou prédire les émotions ;
5. vérifier que les éléments retournés répondent à la demande ;
6. rédiger une fiche concise avec identifiants/textes sources ou signaler l’absence de résultats.

### Évaluation requise

- Définir au moins 10 scénarios couvrant demande simple, émotion explicite, thème, combinaison thème/émotion, absence de résultat, ambiguïté, faute de frappe, formulation hors périmètre et échec d’outil.
- Comparer l’agent à une réponse sans agent sur les mêmes scénarios.
- Mesurer réussite de la tâche, justesse du choix des outils, fidélité des sources, temps d’exécution et erreurs.
- Inclure les lancements, appels d’outils et retours d’évaluation parmi les événements Analytics.

### Livrables

- Code agent, prompts, outils et journal d’exécution.
- Grille d’au moins 10 scénarios, résultats et comparaison avec le baseline.

---

## 10. Phase H — Construire l’application Web

Une application Streamlit est proposée par le cours et convient à un prototype de module.

### Écrans/fonctions

- **Recherche :** requête libre, filtre émotion, nombre de résultats, résultats ordonnés par similarité.
- **Détail :** texte, identifiant source, score de similarité et, selon la vue, label fourni ou émotion prédite clairement identifiés.
- **Analyse :** indicateurs de classification et de clustering avec explications.
- **Assistant/agent :** demande, fiche de synthèse sourcée, déroulé synthétique des outils appelés.
- **Tableau de bord :** indicateurs d’utilisation anonymisés.

### Qualité produit

- Interface en français, messages d’erreur utiles, états chargement/vide/échec.
- Aucune référence inventée : chaque résultat de recherche et synthèse renvoie aux identifiants du corpus.
- Séparer le code interface, traitement NLP, modèles, agent, stockage et analytics.
- Fournir un fichier d’environnement ou instructions d’installation reproductibles ; ne pas inclure secrets ni données personnelles.

### Livrables

- Code source fonctionnel, dépendances documentées et instructions de lancement.
- Démonstration d’un parcours de recherche puis d’un parcours agent.

---

## 11. Phase I — Web Analytics et tableau de bord

### Événements à collecter

- `search_submitted`, `result_clicked`, `no_results`, `emotion_filter_used`, `agent_run`, `tool_called`, `feedback_submitted`.
- Enregistrer seulement les champs nécessaires à l’analyse : horodatage, identifiant de session anonyme, type d’événement, paramètres non sensibles et durée.
- Ne pas conserver de nom, email, adresse IP complète ou texte personnel saisi par un utilisateur réel. Pour la démonstration, privilégier des données de test anonymes/simulées comme le prévoit l’énoncé.

### KPI possibles

- recherches lancées et recherches sans résultat ;
- taux de clic sur résultats (CTR@k) ;
- émotions les plus filtrées ;
- fonctions et outils les plus utilisés ;
- taux de feedback positif/satisfaction ;
- taux de réussite et durée des tâches agent.

### Principes d’interprétation

- Séparer les statistiques intrinsèques du corpus (nombre de textes par émotion) des statistiques d’utilisation de l’application.
- Signaler les faibles volumes d’événements et les données simulées.
- Ne pas présenter un KPI comme mesure de satisfaction réelle si aucun utilisateur n’a donné de retour.

### Livrables

- Stockage d’événements (SQLite proposé), calcul KPI, tableau de bord (Plotly proposé) et exemples d’événements.

---

## 12. Phase J — Rédiger l’article scientifique

Format indicatif du cours : 6 à 12 pages, idéalement en anglais.

1. **Title, Abstract, Keywords** — problème, méthode, résultats principaux, mots-clés.
2. **1. Introduction** — contexte, problématique, motivation, objectifs, contributions et organisation.
3. **2. State of the Art** — synthèse comparative des 20 articles Q1–Q3, tableau et lacunes.
4. **3. Experimental Study** — source/structure corpus, audit, prétraitement, BoW/TF-IDF/Word2Vec, NB/KNN, CAH/K-means, Ollama/prompts/températures, RAG/agent, application, Analytics, protocoles et métriques.
5. **4. Results and Discussion** — résultats comparés, matrices de confusion, clusters, évaluation agent, KPI, interprétation, comparaison littérature et limites.
6. **5. Conclusion and Perspectives** — bilan, apports, limites, suite.
7. **References** — sources citées, dont les 20 articles et la référence du dataset.

### Règles de rédaction

- Toute affirmation chiffrée doit provenir d’une expérience consignée ou d’une source vérifiable.
- Séparer résultats observés, interprétation et hypothèses.
- Documenter l’usage de l’IA conformément à la politique du module.
- Référencer la source du corpus : [French-emotion, JusteLeo, Hugging Face](https://huggingface.co/datasets/JusteLeo/French-emotion).

---

## 13. Phase K — Préparer les notebooks, la comparaison et les livrables

- Exécuter tous les notebooks dans l’ordre, du corpus propre aux résultats finaux.
- Ajouter titres, objectifs, explications, paramètres, sorties lisibles et conclusions courtes.
- Vérifier qu’un membre du groupe peut relancer le projet depuis un environnement propre en suivant les instructions.
- Regrouper résultats quantitatifs dans un tableau comparatif unique : représentation, modèle, split, métriques, temps et limites.
- Vérifier cohérence des chiffres entre notebooks, application, article, tableau de bord et présentation.
- Archiver les prompts, journaux agent, scénario-évaluations et requêtes bibliographiques dans un dossier de livrables.

---

## 14. Phase L — Présentation et démonstration

### Présentation proposée

1. problème, utilisateurs et objectif ;
2. corpus et source, synthétique et limites ;
3. état de l’art et lacune ;
4. pipeline NLP et modèles comparés ;
5. résultats et erreurs ;
6. agent, ses outils et son évaluation ;
7. application et KPI ;
8. limites, apports et perspectives.

### Démonstration

- Recherche d’un thème avec filtre émotionnel.
- Consultation d’un résultat et de son score/source.
- Demande à l’agent d’une fiche de synthèse sourcée.
- Affichage des outils appelés et du journal.
- Consultation du tableau Analytics.
- Prévoir une capture vidéo ou des captures d’écran de secours si Ollama ou le réseau échoue en direct.

---

## 15. Calendrier indicatif sur cinq semaines

À ajuster à la date de rendu et aux consignes de l’enseignante.

| Semaine | Priorités | Porte de sortie |
|---|---|---|
| 1 | Cadrage, source/corpus, nettoyage des doublons, mots-clés, requêtes et démarrage de la littérature | Corpus documenté et protocole de recherche fixé |
| 2 | Prétraitement, BoW/TF-IDF/Word2Vec, similarité, NB/KNN et premières métriques | Pipeline de base reproductible |
| 3 | CAH/K-means, extraction/synthèse littérature, expérimentation Ollama/RAG et architecture agent | Résultats intermédiaires et agent prototype |
| 4 | Évaluation des 10 scénarios, application Web, journalisation des événements et KPI | Parcours fonctionnels et Analytics collectés |
| 5 | Résultats/discussion, article, tableau de bord, présentation, répétition de démonstration | Livrables cohérents et démonstration prête |

**Priorité de dépendance :** figer le protocole et la séparation sans fuite avant de comparer des modèles ou d’inscrire des scores dans l’article.

---

## 16. Répartition du travail à deux

Répartir les tâches sans cloisonner les décisions scientifiques. Chaque livrable important doit être relu par les deux membres.

- **Responsabilité partagée :** problématique, critères d’inclusion des articles, choix final des sources, extraction et synthèse, décisions sur labels/doublons, interprétation des résultats et rédaction finale.
- **Pistes de partage technique :** un membre pilote l’audit/NLP/expériences ; l’autre pilote le prototype Web/Analytics/agent. Chacun relit les notebooks et le code de l’autre.
- Tenir un journal de contribution et déclarer l’aide IA selon les règles du module.

---

## 17. Risques et réponses prévues

| Risque | Réponse |
|---|---|
| Corpus synthétique : performance irréaliste sur des textes naturels | Limiter les conclusions au corpus et signaler l’absence de validation externe humaine |
| Doublons ou étiquettes contradictoires entre partitions | Audit exact, décision écrite, déduplication/groupement avant évaluation |
| Fuite du vocabulaire ou des exemples de test dans l’entraînement | Ajuster vectoriseurs sur train seulement ; fixer les partitions avant calcul des scores |
| Requête bibliographique trop restrictive | Recherche par axes complémentaires et journal des variantes |
| Quartile de revue mal attribué | Vérifier le titre de revue et l’année dans SJR/JCR ; conserver preuve/date |
| LLM lent, indisponible ou hallucine | Modèle local vérifié tôt, sorties structurées, réponses fondées sur outils, baseline classique et démo de secours |
| Application qui collecte trop de données | Événements minimaux, identifiants anonymes, données simulées pour la démonstration |
| Résultats incohérents entre artefacts | Source unique des chiffres finaux, tableaux générés depuis les résultats enregistrés, relecture croisée |

---

## 18. Liste de validation finale

### Corpus et méthode

- [ ] Source Hugging Face, révision, licence, langue, champs et génération documentés.
- [ ] Partition utilisée et traitement des doublons/labels contradictoires documentés.
- [ ] Prétraitement et vectoriseurs ajustés sans fuite.
- [ ] BoW, TF-IDF, Word2Vec, similarité, NB, KNN, CAH et K-means couverts ou adaptation approuvée.
- [ ] Métriques adaptées et résultats par classe présentés.

### Agent et application

- [ ] Ollama et version du modèle consignés ; fine-tuning non requis sauf justification/validation spécifique.
- [ ] Agent appelle au moins deux outils, exécute plusieurs étapes et journalise ses actions.
- [ ] Au moins 10 scénarios évalués et comparés à un baseline sans agent.
- [ ] Réponses de l’agent reliées aux textes source ; garde-fous testés.
- [ ] Application exploitable ; Analytics anonymisés et tableau de bord séparé des statistiques corpus.

### Recherche et rendu

- [ ] 20 articles pertinents, quartiles et années vérifiés, grille d’extraction complète.
- [ ] Synthèse critique et tableau comparatif intégrés à l’article.
- [ ] Article de 6–12 pages, figures/tableaux/références cohérents.
- [ ] Notebooks exécutés/commentés, application, agent, prompts, logs et comparaison livrés.
- [ ] Présentation et démonstration répétées ; limites du corpus synthétique explicitement annoncées.
- [ ] Usage IA et contributions déclarés selon la politique du cours.

---

## 19. Ordre immédiat de mise en œuvre

1. Créer un inventaire des livrables et confirmer les accès aux bases bibliographiques.
2. Récupérer les partitions Hugging Face à la révision fixée et refaire l’audit des doublons/labels.
3. Figer la partition expérimentale propre et les métriques avant entraînement.
4. Compléter et faire valider les requêtes bibliographiques ; commencer le journal des recherches.
5. Construire les notebooks de prétraitement, représentation, similarité et classification.
6. Élargir aux clusters, LLM/RAG, agent, application et Web Analytics selon les dépendances ci-dessus.
/home/freddy-ouedraogo/Téléchargements/Projet_NLP/Projet-NLP-IRISSI/PLAN_COMPLET_PROJET.md
