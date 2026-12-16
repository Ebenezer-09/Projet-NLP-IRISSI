# Synthèse préliminaire de l’état de l’art

## Statut de cette synthèse

Cette synthèse s’appuie sur la préselection de 20 articles de 2022–2025 enregistrée dans la grille d’extraction. Elle sert de base au travail de Bakouan et Freddy ; elle ne prétend pas remplacer la lecture intégrale des publications. Les métadonnées et DOI ont été recoupés, mais plusieurs tailles, scores et détails expérimentaux restent à compléter depuis les articles. Les résultats ne sont comparables que lorsque les corpus, labels et protocoles sont compatibles.

## 1. Les corpus et les étiquettes conditionnent la tâche

La littérature rassemble des données de sources différentes : tweets, commentaires Reddit, dialogues, textes déclenchés par des stimuli, phrases traduites et corpus de référence. La revue de Koufakou et Nieves analyse 30 corpus récents et décrit la variété des langues, sources, taxonomies, tailles et méthodes d’annotation. La revue de Chutia et Baruah synthétise 330 travaux et souligne l’importance du contexte, des représentations et des écarts entre langues. Ces constats invitent à traiter la description du jeu de données comme une partie centrale de l’étude, et non comme une simple étape de préparation.

Les étiquettes ne sont pas toujours obtenues de la même façon. Certaines études reposent sur des annotateurs humains, d’autres sur des emojis ou des étiquettes produites automatiquement. LEIA utilise notamment des textes auto-étiquetés à grande échelle ; Kastrati et al. appliquent une supervision distante fondée sur les emojis ; Malik et al. étudient des pseudo-étiquettes proposées par un LLM puis combinées à des annotations humaines. Ces stratégies augmentent la quantité de données, mais le signal appris peut refléter le mécanisme d’étiquetage autant que l’émotion réelle exprimée.

Le corpus du projet, JusteLeo/French-emotion, comporte 14 000 phrases synthétiques en français distribuées entre sept émotions. Selon sa fiche, les exemples ont été générés puis curés avec une assistance de LLM ; les labels fournis ne doivent donc pas être présentés comme des annotations humaines indépendantes. Cette provenance constitue à la fois un avantage pratique — une ressource homogène et en français — et une limite à mesurer : un modèle peut apprendre les régularités de génération du corpus sans bien généraliser à des textes spontanés.

## 2. Des méthodes classiques aux modèles contextualisés

Les méthodes multi-label classiques restent utiles comme points de comparaison. Liu et al. étudient des variantes de ML-kNN sur des textes courts ; les travaux multi-label rappellent que la prédiction peut autoriser plusieurs émotions simultanées. Ces approches rendent possible une comparaison avec des représentations telles que TF-IDF, mais leurs résultats dépendent fortement de la représentation, du choix des hyperparamètres et de la distribution des classes.

Les transformers sont devenus une famille centrale. Les articles retenus étudient BERT ou ses variantes, RoBERTa, XLNet et MPNet, parfois avec des réseaux récurrents, des mécanismes d’attention ou un contexte de dialogue. Genest et al. est particulièrement utile pour le français : le travail adapte des scripts de dialogues et utilise l’historique conversationnel pour prédire l’émotion. Ameer et al. et Cao et al. illustrent le transfert et l’association de représentations de langue à d’autres architectures. Les gains rapportés ne signifient pas qu’un modèle sera automatiquement meilleur sur le corpus du projet : chaque article utilise ses propres données et son propre protocole.

Les graphes constituent une autre piste. Ameer et al. comparent des graphes construits à partir de relations sémantiques et syntaxiques. Ils peuvent apporter une représentation explicite des relations entre mots, mais ajoutent une complexité de préparation qui doit être justifiée par une amélioration mesurée sur le même jeu de test.

## 3. Langue française, transfert et LLM

Les publications francophones de la sélection sont peu nombreuses. Genest et al. proposent une adaptation de dialogues en français, tandis que Malik et al. étudient des tweets français annotés pour huit émotions et le pseudo-étiquetage avec ChatGPT. Ces travaux sont proches de certains aspects du projet, mais leur domaine, leur style de texte et leurs classes ne coïncident pas avec les sept catégories de French-emotion. Ils ne permettent donc pas de transférer directement des scores.

Les études sur l’arabe et les dialogues montrent plusieurs usages des LLM : prompting, apprentissage en contexte, fine-tuning, génération de pseudo-labels ou ajout d’indices de contexte. Il faut distinguer ces usages. Un LLM qui attribue une classe à un texte est un classifieur ou une source de pseudo-étiquettes ; un agent qui appelle des outils, cherche dans une collection et explique les résultats est une composante d’interaction et d’orchestration. Dans le projet, le second rôle devrait s’appuyer sur les documents indexés et les sorties réelles du classifieur, afin que l’explication puisse être reliée à des résultats retrouvables.

## 4. Le lien entre émotion et recherche documentaire reste peu évalué

La majorité des articles évaluent une tâche de classification, pas la qualité d’un moteur de recherche. Chiorrini et al. décrivent un moteur sensible aux émotions, ce qui rapproche directement la littérature de Smart Document Explorer. Toutefois, leur étude rapporte surtout des performances de classification émotionnelle ; une accuracy ou une F1 ne mesurent pas si les documents pertinents arrivent en tête des résultats.

Le projet doit donc séparer deux questions expérimentales : « le système identifie-t-il correctement une émotion ? » et « le moteur retrouve-t-il et classe-t-il les documents utiles à la requête ? ». Pour la première, rapporter au minimum macro-F1, F1 pondérée, précision/rappel par classe et matrice de confusion. Pour la seconde, construire un petit jeu de requêtes avec des documents pertinents jugés et rapporter des métriques de classement adaptées, par exemple Precision@k ou nDCG@k. Ces résultats ne doivent pas être fusionnés en un score unique sans justification.

## 5. Conséquences pour le protocole du projet

Les comparaisons de la littérature sont rendues fragiles par la diversité des classes et des partitions. Des travaux sont mono-label, d’autres multi-label ; certains regroupent les émotions ou ajoutent une classe neutre. Les tailles varient de quelques centaines de textes à plusieurs millions, et des ensembles traduits, synthétiques ou étiquetés automatiquement n’ont pas le même niveau de bruit. Une accuracy très élevée sur un petit corpus ne se compare pas à une macro-F1 sur un corpus plus grand.

Pour le projet, il faut figer une séparation sans fuite avant d’évaluer les modèles. L’audit local a repéré trois textes identiques entre partitions officielles : deux portent la même étiquette et un apparaît avec deux étiquettes différentes. Il faut réconcilier ces cas, documenter la règle de déduplication et conserver chaque groupe de doublons dans une seule partition. Les résultats ne seront interprétables qu’après cette étape. Les partitions officielles devraient sinon être restaurées et utilisées telles quelles, sous réserve du traitement documenté des collisions.

Une comparaison pédagogique et défendable peut ensuite suivre cet ordre :

1. établir une baseline simple (majorité, puis TF-IDF avec un classifieur classique) ;
2. comparer les modèles sur exactement la même partition nettoyée ;
3. mesurer macro-F1, F1 pondérée, précision/rappel par émotion, matrice de confusion et temps d’inférence ;
4. rapporter les erreurs fréquentes et vérifier si elles proviennent d’ambiguïtés de labels, de formulations synthétiques ou de classes proches ;
5. évaluer séparément la recherche documentaire et les scénarios de l’agent.

La synthèse ne justifie pas de choisir un modèle uniquement parce qu’il est récent ou volumineux. Le modèle final doit être retenu sur les résultats du jeu de données du projet, les contraintes de calcul local et la qualité de ses erreurs. L’agent LLM pourra ensuite aider à reformuler les requêtes et présenter des réponses sourcées, sans se substituer au protocole d’évaluation du classifieur.

## Conclusion provisoire

Les travaux récents confirment la richesse des méthodes de classification émotionnelle, mais aussi la dépendance des résultats à la langue, aux labels, au corpus et à l’annotation. L’originalité pratique de Smart Document Explorer se situe dans l’assemblage d’un corpus synthétique francophone à sept émotions, d’une recherche de documents selon le thème et la tonalité, et d’une interface agentique. La littérature retenue fournit des repères pour la classification et les corpus ; elle révèle aussi que l’évaluation du classement documentaire émotionnel est moins couverte. Le projet peut apporter une réponse pédagogique à cette lacune s’il sépare clairement les métriques de classification, de recherche et d’interaction.

### Références pivots

- Koufakou & Nieves (2025), [10.1007/s10579-025-09828-1](https://doi.org/10.1007/s10579-025-09828-1).
- Chutia & Baruah (2024), [10.1007/s10462-024-10831-1](https://doi.org/10.1007/s10462-024-10831-1).
- Genest et al. (2022), [10.1016/j.datak.2022.102099](https://doi.org/10.1016/j.datak.2022.102099).
- Malik et al. (2024), [10.1109/ACCESS.2024.3354705](https://doi.org/10.1109/ACCESS.2024.3354705).
- Chiorrini et al. (2023), [10.1504/IJCAT.2023.134757](https://doi.org/10.1504/IJCAT.2023.134757).
