# Agent local d’exploration documentaire

## Architecture

Qwen2.5 7B Instruct, exécuté dans Ollama, reçoit la demande et propose un plan JSON contenant la route, la requête documentaire, le filtre émotionnel éventuel et le passage à classer. L’application valide ce plan, puis appelle les outils prévus par la route. Elle peut également demander une précision, signaler une demande hors périmètre ou informer l’utilisateur d’un échec. [Sorties structurées d’Ollama](https://docs.ollama.com/capabilities/structured-outputs)

La première version (V1) a été suivie d’une révision (V2) sur les mêmes scénarios. Dans la V2, lors d’une demande explicite de classification, le programme conserve à part le passage entre guillemets français. Qwen reçoit un marqueur à sa place pendant la planification et le classifieur retrouve ensuite le passage original. Cette séparation vise à éviter que le contenu du passage influence le filtre de la recherche. Les mots-clés au pluriel sont aussi complétés par le singulier lorsque celui-ci existe dans le vocabulaire TF-IDF.

| Outil | Rôle |
|---|---|
| `predict_emotion` | Appliquer TF-IDF et Naïve Bayes au passage fourni et renvoyer l’étiquette prédite. |
| `search_documents` | Rechercher jusqu’à cinq textes par similarité cosinus et appliquer, si demandé, un filtre sur l’étiquette du corpus. Le filtre seul liste les textes dans l’ordre de la source. |
| `summarize_documents` | Demander à Qwen de sélectionner jusqu’à deux références parmi les résultats. Le programme restitue les textes d’origine et leurs identifiants pour former une synthèse extractive. |

Le classifieur et l’index sont ajustés sur la partition d’entraînement. Un passage à classer doit correspondre à la demande de l’utilisateur. Une référence utilisée pour la synthèse doit appartenir aux textes retrouvés. La fiche affiche l’étiquette originale du document et, si la tâche le demande, la prédiction sur le passage fourni. Chaque exécution expose le plan, les appels d’outils et leurs résultats, les erreurs éventuelles et les sources finales sous forme d’événements JSON. La connexion à un stockage d’événements Web fera partie de l’étape application.

## Protocole d’évaluation

La [grille des scénarios](../donnees/scenarios_agent.json) comprend 12 demandes. Elle fixe le statut attendu, la séquence d’outils, le filtre et l’étiquette prédite quand ces éléments s’appliquent. Elle fixe aussi, pour certaines questions, une liste de textes jugés pertinents en amont. La réussite d’une recherche exige une source de cette liste dans les trois premières positions. Une synthèse réussie doit contenir au moins une référence pertinente et rester dans la liste prévue. Ce jugement binaire, préparé par l’assistant, sert à un diagnostic local et peut être élargi par l’équipe.

La référence sans agent interroge TF-IDF avec le texte complet de la demande. Pour la synthèse, elle affiche les deux premiers résultats via une règle fixe. Pour la classification, elle applique directement Naïve Bayes au passage défini dans le scénario. Elle reçoit le mode et le filtre attendus quand ils sont disponibles. La comparaison mesure l’effet du parcours complet face à cette référence. Elle ne mesure pas isolément l’effet de la reformulation ou de la sélection.

Le scénario A10 injecte une panne uniquement dans l’outil de synthèse. Il mesure si l’agent indique l’échec et conserve les textes déjà retrouvés. Il est présenté séparément de la comparaison chiffrée. La conformité d’une citation est calculée sur son identifiant, son texte exact, l’étiquette d’origine et son appartenance à la recherche du scénario. La pertinence de la source est évaluée par la grille et reste distincte de l’exactitude de la citation. Les temps couvrent l’exécution de la demande, index et classifieur déjà chargés.

La grille a servi à diagnostiquer la V1 et à guider la V2. Les résultats de la V2 mesurent donc la progression sur des scénarios de développement déjà observés. Une estimation indépendante demanderait une nouvelle grille de requêtes. Pour les recherches, la présence d’un document pertinent dans les trois premières positions satisfait la grille. Des résultats périphériques peuvent rester parmi les cinq textes affichés.

## Résultats observés

| Système | Réussites hors panne simulée | Temps médian | Citations exactes |
|---|---:|---:|---:|
| Référence sans agent, mesure du second passage | 5/11 | 0,009 s | 35/35 |
| Agent V1 | 7/11 | 11,965 s | 19/19 |
| Agent V2 | **11/11** | 26,868 s | 20/20 |

La V2 a suivi la séquence attendue pour **12 scénarios sur 12**, panne simulée comprise. En A05, elle a identifié l’émotion colère dans le passage donné, recherché des exemples de joie liés aux examens, puis cité deux références qui parlent d’une réussite à un examen (`fe-train-08624` et `fe-train-02918`). En A10, le programme a signalé l’échec de la synthèse et conservé les cinq documents déjà retrouvés. En A12, il s’est abstenu sur la demande liée au retard du train après récupération de cinq textes hors sujet.

Le temps médian de la V2 est d’environ 27 secondes sur cette machine. Une partie des deux passages a partagé le même service Ollama, donc les médianes de V1 et V2 décrivent ces exécutions. Une mesure de latence comparative demanderait de contrôler le chargement du modèle et la concurrence des appels. Toutes les sources affichées proviennent bien du corpus. L’exactitude des citations est également élevée pour la référence directe, tandis que la réussite par tâche varie avec la pertinence et la capacité à demander une précision ou à s’abstenir.

## Reproduction

Avec Ollama actif et le modèle utilisé lors du pilote RAG disponible sur la machine, exécuter depuis la racine du projet dans l’environnement Python du module.

```bash
python -m pip install -r requirements.txt
python scripts/agent_documents.py 'Résume les textes exprimant la peur autour des bruits dans la nuit.'
python scripts/evaluer_agent.py --output resultats/agent_evaluation_v2.json
python scripts/evaluer_agent.py --prompts prompts/agent_v1.json --output resultats/agent_evaluation.json
```

La sortie d’une demande contient notamment `status`, `plan`, `prediction`, `retrieved`, `sources` et `events`. La [configuration V2 des prompts](../prompts/agent_v2.json), les [traces de la V1](agent_evaluation.json), les [traces de la V2](agent_evaluation_v2.json) et le [notebook de résultats](../notebooks/06_agent_multi_outils.ipynb) permettent de relire les appels.
