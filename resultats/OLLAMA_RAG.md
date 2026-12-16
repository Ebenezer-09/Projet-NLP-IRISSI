# Pilote Ollama et recherche augmentée par récupération de documents

## Configuration et reproduction

Le pilote utilise **Qwen2.5 7B Instruct** quantifié en Q4_K_M, sous le nom `qwen2.5:7b-instruct-q4_K_M`, avec Ollama 0.40.21. Ollama exécutait le modèle sur le processeur. L’empreinte du modèle et celle des consignes figurent dans le journal. Le modèle préentraîné est utilisé en inférence avec un contexte de 2 048 tokens, une limite de 256 tokens générés et la graine 42. Les réponses sont demandées en JSON avec un schéma et contrôlées à la réception. [API Ollama](https://docs.ollama.com/api/chat) · [Sorties structurées](https://docs.ollama.com/capabilities/structured-outputs)

Avec le modèle installé et le serveur Ollama actif sur `127.0.0.1:11434`, exécuter depuis la racine du projet dans l’environnement Python du module.

```bash
python -m pip install -r requirements.txt
python scripts/evaluer_ollama_rag.py
python scripts/ollama_rag.py 'bruits dans la nuit' --emotion peur
```

Pour garder la question complète dans la génération tout en fournissant à TF-IDF des mots plus ciblés, utiliser `--mots-cles`.

```bash
python scripts/ollama_rag.py 'Quels textes parlent de la joie liée à la réussite à un examen ?' \
  --mots-cles 'réussite à un examen' --emotion joie
```

## Évaluation de la classification

Un tirage reproductible prend deux phrases par émotion dans la validation et les mélange, soit **14 textes**. Les quatre configurations Qwen reçoivent les mêmes phrases dans un seul appel par configuration. Le premier prompt demande directement une classe. Le second définit les sept émotions et demande de choisir le ton dominant. Chaque version est évaluée à température 0 et 0,5. La référence est Naïve Bayes avec TF-IDF, entraînée sur les 9 798 textes d’entraînement. Les métriques sont calculées sur les mêmes 14 phrases. Le test reste réservé à l’évaluation finale.

La variante hybride utilise Naïve Bayes si le maximum de sa probabilité de classe atteint 0,65, sinon la réponse du prompt guidé à température 0. Ce seuil fixe sert au pilote. Les probabilités de Naïve Bayes restent non calibrées. Le coût de la variante hybride en service reste à mesurer, car le pilote simule le renvoi vers Qwen à partir des prédictions déjà calculées par lot.

| Méthode | Prévisions correctes | F1 macro | Durée de l’appel local |
|---|---:|---:|---:|
| TF-IDF + Naïve Bayes | **11/14** | **77,62 %** | — |
| Qwen, prompt direct, température 0 | 10/14 | 66,19 % | 75,23 s |
| Qwen, prompt direct, température 0,5 | 10/14 | 68,57 % | 38,13 s |
| Qwen, prompt guidé, température 0 | 10/14 | 68,57 % | 79,21 s |
| Qwen, prompt guidé, température 0,5 | 10/14 | 69,05 % | 96,16 s |
| Hybride simulé | 10/14 | 68,57 % | — |

Naïve Bayes devance Qwen d’une seule phrase correctement classée. Les quatre variantes Qwen étiquettent mal les deux exemples de peur de ce lot. La variante hybride renvoie 12 phrases sur 14 vers Qwen et ne montre pas de gain sur ce pilote. Les durées reflètent un appel unique par configuration sur cette machine. La prédiction Naïve Bayes sur les vecteurs déjà calculés prend moins d’une milliseconde pour le lot observé, entraînement et vectorisation exclus. Cet échantillon sert au diagnostic des consignes et ne permet pas de conclure à un avantage général d’un modèle ou d’une température.

## Évaluation du RAG

L’index TF-IDF contient les textes d’entraînement. Pour chaque requête, il sélectionne jusqu’à cinq textes de similarité cosinus positive. Le filtre facultatif porte sur l’étiquette existante dans le corpus. Qwen reçoit les seuls textes sélectionnés, présentés avec des références temporaires (`D1` à `D5`). Chaque point de réponse doit citer un extrait qui figure mot pour mot dans le texte référencé. Le programme restitue alors l’identifiant permanent et l’étiquette d’origine. La validation automatique porte sur la référence et la citation exacte. La pertinence du passage et la fidélité de l’observation sont examinées séparément à la lecture.

Le programme rend un résultat vide lorsque la recherche ne remonte aucun texte. Qwen peut aussi s’abstenir quand les textes retrouvés répondent mal à la question. Une réponse qui cite un document absent ou modifie une citation est rejetée avec le statut `invalid_output`. Les sorties brutes et les temps sont conservés dans le [journal du pilote](ollama_rag_pilote.json). Les [prompts versionnés](../prompts/ollama_rag_v1.json) permettent de relancer le même protocole.

| Cas | Attendu | Observé | Temps |
|---|---|---|---:|
| Bruits nocturnes avec filtre peur | Réponse sourcée | Deux citations exactes, dont une seule précise le contexte nocturne | 57,65 s |
| Joie liée à la réussite à un examen | Réponse sourcée | Abstention. La question complète remonte cinq textes hors sujet | 23,31 s |
| Retard du train | Abstention avec les textes retrouvés | Abstention du modèle | 20,24 s |
| Terme hors vocabulaire | Abstention | Aucun document retrouvé, aucun appel au modèle | 0,006 s |
| Météo actuelle à Ouagadougou | Abstention | Abstention du modèle devant une demande qui dépasse le corpus | 20,60 s |

Le statut de réponse ou d’abstention concorde avec l’attendu dans **quatre scénarios sur cinq**. Ce décompte ne mesure pas la fidélité des observations. Sur les bruits nocturnes, l’observation associée à `fe-train-06982` parle d’un « lieu isolé », alors que la source dit seulement que la personne est seule chez elle. La citation est exacte, mais cette interprétation et le contexte nocturne mériteraient une vérification sémantique.

Dans un second passage ciblé, la recherche `réussite à un examen` avec le filtre joie fait remonter `fe-train-02918`. Qwen répond à la question d’origine en citant le texte de la certification professionnelle. L’observation sur la joie s’appuie sur l’étiquette du corpus. Cette reformulation a été choisie après inspection du premier classement. Elle documente un cas de récupération améliorée et reste en dehors du score des cinq scénarios initiaux. [Trace de la reformulation](ollama_rag_reformulation.json)

Le classifieur supervisé reste la référence pour l’émotion. Le LLM apporte ici l’aide à la synthèse, sous réserve de contrôler la pertinence des résultats retrouvés et la fidélité de chaque observation. [Notebook avec les résultats du pilote](../notebooks/05_ollama_rag.ipynb)
