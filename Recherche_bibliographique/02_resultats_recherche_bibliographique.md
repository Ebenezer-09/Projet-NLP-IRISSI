# Résultats de la recherche bibliographique

## Objet et portée

Cette première passe documente les travaux utiles au projet **Smart Document Explorer** : classification d’émotions dans des textes, qualité des corpus et annotations, langues française et multilingues, puis recherche documentaire sensible aux émotions et usage des LLM. La fenêtre demandée est **2022–2026**. Les 20 candidats actuellement retenus dans la grille ont été publiés de 2022 à 2025 ; aucun article de 2026 n’a été ajouté à cette passe. La grille Excel contient les champs d’extraction par article.

Il s’agit d’une **recherche exploratoire multi-source**, pas d’une revue systématique PRISMA. Les nombres indiqués ci-dessous comptent les notices conservées pour extraction, pas tous les résultats remontés par chaque moteur. Les moteurs éditeurs ne fournissaient pas de décompte de résultats stable dans les pages consultées ; aucun total n’a été estimé.

## Sources et méthode

Les requêtes ont été adaptées aux moteurs et aux sites qui permettaient de rechercher ou vérifier les publications. Les titres et DOI ont ensuite été contrôlés à partir des notices éditeur et de Crossref. Le quartile a été vérifié dans SCImago Journal & Country Rank pour l’année de publication et dans une catégorie indiquée dans la grille.

| Source effectivement utilisée | Notices conservées pour extraction | Rôle et limites |
|---|---:|---|
| ScienceDirect | 6 | Recherche et vérification sur les pages d’articles Elsevier ; compteur global non communiqué. |
| SpringerLink / Springer Nature | 7 | Recherche et vérification des pages d’articles ; inclut l’article EPJ Data Science et l’article de Humanities and Social Sciences Communications. |
| IEEE Xplore | 2 | Deux articles de revue conservés ; les actes de conférence repérés n’ont pas été retenus. |
| MDPI et Frontiers | 4 | Recherche par titre et vérification des pages d’articles en accès ouvert. |
| ACM Digital Library | 0 | Passe exploratoire ; aucun candidat de revue assez directement pertinent n’a été conservé. |
| Dépôts institutionnels et copies auteur | 1 candidat supplémentaire | Une version ouverte a permis de vérifier l’article A18. Des copies de trois autres articles déjà recensés via leur source éditoriale ont aussi servi à lire des sections ou PDF : elles ne sont pas recomptées comme nouveaux articles. |
| Crossref | 20 DOI contrôlés | Vérification des métadonnées bibliographiques ; Crossref ne valide ni les résultats scientifiques ni les quartiles. |
| SCImago Journal & Country Rank | 20 vérifications annuelles/catégorie sur 16 revues distinctes | Vérification du quartile de la revue pour chaque article et son année de publication. Le quartile porte sur la revue, pas sur l’article. |

**Google Scholar :** six requêtes reproductibles et leurs liens sont consignés dans le classeur, mais l’interface et ses compteurs n’ont pas pu être consultés directement pendant cette passe. Les liens sont fournis pour une exécution manuelle ; aucune recherche exécutée ni aucun nombre de résultats Google Scholar n’est revendiqué.

**Scopus et Web of Science :** l’accès institutionnel des membres n’a pas été testé. Ces bases ne sont donc pas déclarées comme interrogées. Le document de mots-clés conserve ce point parmi les validations à faire auprès de l’établissement.

Les recherches ont privilégié la classification d’émotions textuelles et les études de corpus, puis complété avec les travaux qui rapprochent cette classification de la recherche documentaire, du français et des LLM. Les candidats de conférence, les travaux uniquement multimodaux sans composante textuelle pertinente et les études de sentiment sans tâche émotionnelle explicite n’ont pas été retenus dans cette sélection.

## Les 20 candidats de la grille

Les résumés ci-dessous indiquent pourquoi chaque publication est utile à la revue de littérature. Les chiffres de performance ne sont pas comparables d’une ligne à l’autre sans tenir compte des corpus, du nombre de classes, du caractère mono-label ou multi-label et des protocoles. Les détails disponibles, les scores manquants et les limites sont consignés dans [la grille d’extraction](Grille_extraction_20_articles.xlsx).

| ID | Référence, quartile de la revue et apport pour le projet |
|---|---|
| A01 | Chutia & Baruah (2024), [“A review on emotion detection by using deep learning techniques”](https://doi.org/10.1007/s10462-024-10831-1), *Artificial Intelligence Review*, Q1 (2024). Revue de 330 travaux sur les corpus, méthodes, applications et limites de la détection émotionnelle textuelle. |
| A02 | Pereira, Moniz & Carvalho (2025), [“Deep emotion recognition in textual conversations: a survey”](https://doi.org/10.1007/s10462-024-11010-y), *Artificial Intelligence Review*, Q1 (2025). Synthèse des émotions en dialogue et du rôle du contexte conversationnel. |
| A03 | Koufakou & Nieves (2025), [“Review of recent emotion-annotated text corpora and resources”](https://doi.org/10.1007/s10579-025-09828-1), *Language Resources and Evaluation*, Q1 (2025). Analyse de 30 corpus récents, notamment leurs sources, langues, taxonomies et annotations. |
| A04 | Genest et al. (2022), [“French translation of a dialogue dataset and text-based emotion detection”](https://doi.org/10.1016/j.datak.2022.102099), *Data & Knowledge Engineering*, Q2 (2022). Corpus français obtenu par alignement de scripts et classification BERT tenant compte de l’historique du dialogue. |
| A05 | Aroyehun et al. (2023), [“LEIA: Linguistic Embeddings for the Identification of Affect”](https://doi.org/10.1140/epjds/s13688-023-00427-0), *EPJ Data Science*, Q1 (2023). Étudie les représentations émotionnelles sur de très grands volumes de textes auto-étiquetés et leur transfert entre corpus. |
| A06 | Liu et al. (2023), [“Emotion classification for short texts: an improved multi-label method”](https://doi.org/10.1057/s41599-023-01816-6), *Humanities and Social Sciences Communications*, Q1 (2023). Compare des variantes de k plus proches voisins pour la classification multi-label de textes courts. |
| A07 | Kumar & Raman (2022), [“A BERT based dual-channel explainable text emotion recognition system”](https://doi.org/10.1016/j.neunet.2022.03.017), *Neural Networks*, Q1 (2022). Combine BERT, canaux neuronaux et explications sur plusieurs corpus d’émotions. |
| A08 | Ameer et al. (2023), [“Multi-label emotion classification in texts using transfer learning”](https://doi.org/10.1016/j.eswa.2022.118534), *Expert Systems with Applications*, Q1 (2023). Étudie le transfert de modèles sur des benchmarks anglais et chinois. |
| A09 | Tahir et al. (2023), [“On the Effect of Emotion Identification from Limited Translated Text Samples Using Computational Intelligence”](https://doi.org/10.1007/s44196-023-00234-5), *International Journal of Computational Intelligence Systems*, Q2 (2023). Étudie une petite collection traduite en plusieurs langues ; la taille réduite appelle à interpréter prudemment les fortes accuracies. |
| A10 | Lin et al. (2022), [“Multi-label emotion classification based on adversarial multi-task learning”](https://doi.org/10.1016/j.ipm.2022.103097), *Information Processing & Management*, Q1 (2022). Compare un modèle multi-tâche sur des textes chinois, anglais et indonésiens. |
| A11 | Maazallahi, Asadpour & Bazmi (2025), [“Advancing emotion recognition in social media: A novel integration of heterogeneous neural networks with fine-tuned language models”](https://doi.org/10.1016/j.ipm.2024.103974), *Information Processing & Management*, Q1 (2025). Combine modèles de langue ajustés et réseaux neuronaux hétérogènes sur des corpus sociaux. |
| A12 | Malik et al. (2024), [“Pseudo-Labeling With Large Language Models for Multi-Label Emotion Classification of French Tweets”](https://doi.org/10.1109/ACCESS.2024.3354705), *IEEE Access*, Q1 (2024). Travaille sur des tweets français et examine l’apport de pseudo-étiquettes générées par ChatGPT. |
| A13 | Bashynska, Sarafanov & Manikaeva (2024), [“Research and Development of a Modern Deep Learning Model for Emotional Analysis Management of Text Data”](https://doi.org/10.3390/app14051952), *Applied Sciences*, Q2 (2024). Expérimente sur GoEmotions, un corpus Reddit à 27 émotions. |
| A14 | Nfaoui & Elfaik (2024), [“Evaluating Arabic Emotion Recognition Task Using ChatGPT Models: A Comparative Analysis between Emotional Stimuli Prompt, Fine-Tuning, and In-Context Learning”](https://doi.org/10.3390/jtaer19020058), *Journal of Theoretical and Applied Electronic Commerce Research*, Q1 (2024). Compare prompting, apprentissage en contexte et fine-tuning pour des textes arabes. |
| A15 | Ni & Ni (2024), [“A multi-label text sentiment analysis model based on sentiment correlation modeling”](https://doi.org/10.3389/fpsyg.2024.1490796), *Frontiers in Psychology*, Q2 (2024). Modélise les corrélations entre labels sur GoEmotions et NLPCC2014 ; les langues et données diffèrent de celles du projet. |
| A16 | Kastrati et al. (2024), [“Leveraging distant supervision and deep learning for twitter sentiment and emotion classification”](https://doi.org/10.1007/s10844-024-00845-0), *Journal of Intelligent Information Systems*, Q2 (2024). Étudie de grands volumes de tweets étiquetés par supervision distante à partir d’emojis. |
| A17 | Cao et al. (2024), [“Textual emotion classification using MPNet and cascading broad learning”](https://doi.org/10.1016/j.neunet.2024.106582), *Neural Networks*, Q1 (2024). Évalue une représentation MPNet couplée à un apprentissage en cascade sur deux benchmarks. |
| A18 | Chiorrini et al. (2023), [“An emotion-aware search engine for multimedia content based on deep learning algorithms”](https://doi.org/10.1504/IJCAT.2023.134757), *International Journal of Computer Applications in Technology*, Q3 (2023). Publication la plus directement liée à un moteur de recherche sensible aux émotions ; son évaluation porte surtout sur la classification, pas sur des mesures de pertinence documentaire. |
| A19 | Castro, Calvo & Kolesnikova (2025), [“Emotion and Intention Detection in a Large Language Model”](https://doi.org/10.3390/math13233768), *Mathematics*, Q2 (2025). Examine la détection d’émotions et d’intentions dans des dialogues avec un LLM et des indices contextuels. |
| A20 | Ameer et al. (2023), [“Emotion Classification in Texts Over Graph Neural Networks: Semantic Representation is Better Than Syntactic”](https://doi.org/10.1109/ACCESS.2023.3281544), *IEEE Access*, Q1 (2023). Compare des graphes sémantiques et syntaxiques pour classifier les émotions dans des textes anglais. |

## Lecture des résultats et limites de la sélection

Les 20 lignes constituent une **préselection assistée par IA à la demande de Freddy**, et non une approbation finale de Bakouan et Freddy. La référence et le DOI ont été croisés via Crossref, mais cela ne remplace pas une vérification par lecture. La colonne « Texte intégral lu ? » est marquée « Partiel » : les résumés et certaines sections ou copies ouvertes ont été examinés, mais la lecture intégrale des 20 publications n’est pas terminée. Les champs incomplets signalent les tailles, scores ou détails de protocole à relever dans les textes intégraux.

La sélection est diversifiée pour comparer corpus et méthodes, mais elle est déséquilibrée vers la classification et les publications anglophones. Un seul article traite directement d’un moteur de recherche émotionnel, et les recherches Scopus/Web of Science ainsi qu’une exécution directe de Google Scholar restent à faire si l’établissement donne accès à ces ressources. Les 20 quartiles doivent être validés à nouveau avant citation finale si l’enseignant exige JCR plutôt que SJR.

### Décisions à consigner avant le dépôt

1. Bakouan et Freddy valident ou remplacent les 20 candidats et renseignent la colonne « Analysé par » après lecture.
2. Compléter les champs chiffrés manquants depuis les tableaux des articles ; ne pas comparer directement des scores issus de corpus et protocoles différents.
3. Confirmer quelles bases institutionnelles sont réellement accessibles et exécuter les requêtes reproduisibles, si nécessaire.
4. Ajouter les références validées à Zotero et harmoniser le style bibliographique de l’article.
5. Citer l’aide IA selon les consignes du cours, puisque la préselection et la pré-extraction ont été faites avec son accord explicite.
