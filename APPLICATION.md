# Smart Document Explorer — application locale

L’interface React s’organise en quatre vues. **Explorer** propose une recherche par mots-clés et par émotion ainsi qu’une fiche pour chaque texte. **Assistant** permet de classer un passage ou de demander au LLM local une synthèse qui cite les textes. **Résultats** présente les expériences déjà exécutées. **Tableau de bord** affiche des indicateurs de recherche et d’utilisation de l’agent.

Le design reprend la hiérarchie typographique, les surfaces larges et les appels à l’action courts de la référence donnée par Freddy. La palette associe le crème, le graphite et un vert foncé réservé aux actions. La mise en page s’adapte aux écrans étroits. [Référence visuelle Apple](https://www.apple.com/ma/iphone/)

## Lancement

Prérequis sur cette machine : Python dans un environnement isolé et Node.js 22.12 ou plus récent. Ollama et le modèle `qwen2.5:7b-instruct-q4_K_M` servent au parcours Assistant. La recherche classique et la classification utilisent les modèles déjà développés dans le projet.

Depuis la racine du projet, lancer l’application avec la commande suivante. Le script conserve l’environnement Python dans `.venv` et compile React si le bundle est absent. Activer Node.js dans le terminal pour la première compilation.

```bash
bash lancer_application.sh
```

Après un redémarrage de la machine, relancer la même commande. Pour reconstruire le bundle après une modification des sources React, utiliser `npm --prefix frontend run build`. Les commandes manuelles équivalentes sont disponibles ci-dessous, après activation des environnements Python et Node.

```bash
python -m pip install -r requirements-react.txt
npm --prefix frontend ci
npm --prefix frontend run build
python -m uvicorn webapp.api:app --host 127.0.0.1 --port 8000
```

Ouvrir [l’application locale](http://127.0.0.1:8000/). Le serveur FastAPI dessert le bundle React et les routes `/api` sur le même port. En développement, `npm --prefix frontend run dev` ouvre Vite sur le port 5173 et transmet les appels API au port 8000. [Guide Vite](https://vite.dev/guide/)

## Version Nebius

Le prototype peut aussi être utilisé sur la VM avec le modèle Ollama exécuté sur le GPU. Le lien HTTPS demande un identifiant et un mot de passe. Les services sont lancés par systemd au démarrage de la VM. [Guide du déploiement Nebius](deploy/nebius/README.md)

## Démonstration

1. Dans **Explorer**, chercher `bruit la nuit` avec le filtre **Peur**. Ouvrir un résultat pour afficher sa phrase complète, son identifiant, son étiquette du corpus et son score cosinus.
2. Dans **Assistant**, lancer la demande proposée sur les bruits nocturnes. Ouvrir **Outils appelés** pour consulter le déroulé. L’onglet **Classer un texte** prédit l’émotion d’un passage avec Naïve Bayes.
3. Dans **Résultats**, consulter les mesures de validation et la figure de regroupement des textes.
4. Dans **Tableau de bord**, utiliser **Activité locale** pour lire les événements de la démonstration en cours ou **Démonstration simulée** pour afficher un exemple de 42 recherches et 11 appels à l’agent.

## Données et indicateurs

La recherche et le classifieur utilisent les **9 798 textes d’entraînement**. Le tableau de bord expérimental conserve séparément les scores calculés sur la validation. La partition de test n’est pas indexée. Les thèmes, passages et réponses saisis dans React ne sont pas enregistrés dans le journal des événements.

SQLite stocke les dates UTC, des identifiants aléatoires de session et d’opération, les types d’événements et quelques mesures définies par le code : position du résultat consulté, filtre, outil, statut, durée et avis. La base locale `.local/analytics.sqlite3` est ignorée par Git. `SMART_DOCUMENT_DB` permet de choisir un autre fichier, par exemple pour une démonstration ou une vérification isolée.

- **Recherches avec clic** : part des recherches où au moins un résultat a été ouvert. Plusieurs clics sur une même liste ne comptent qu’une fois pour ce taux.
- **Sans résultat** : part des recherches qui ont renvoyé une liste vide.
- **Demandes abouties** : part des appels à l’agent ayant un statut technique de recherche, classification ou réponse. Ce taux décrit l’issue technique, tandis que les avis décrivent l’utilité ressentie.
- **Avis utiles** : part des retours positifs parmi les avis reçus.

Le segment **Activité locale** et le segment **Démonstration simulée** interrogent des cohortes distinctes. Les exemples simulés sont générés à la première consultation du segment et ne s’ajoutent qu’une fois par base.

## Organisation du code

- [`frontend/src/main.jsx`](frontend/src/main.jsx) et [`frontend/src/styles.css`](frontend/src/styles.css) contiennent les vues, interactions et règles de présentation.
- [`webapp/api.py`](webapp/api.py) fournit l’API locale.
- [`webapp/services.py`](webapp/services.py) relie l’API aux modules NLP et Ollama déjà développés.
- [`webapp/analytics.py`](webapp/analytics.py) gère le journal SQLite, les agrégats et les exemples simulés.
