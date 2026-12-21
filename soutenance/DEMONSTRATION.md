# Soutenance de Smart Document Explorer

[Diaporama PowerPoint Morph](Smart_Document_Explorer_Soutenance_Morph.pptx) · [PDF de projection](Smart_Document_Explorer_Soutenance_Morph.pdf) · [Article scientifique](../article/article.pdf)

## Répartition proposée · 8 à 10 minutes

| Intervenant | Séquence |
|---|---|
| BAKOUAN Eben-Ezer | Diapositives 1 à 7. Introduire le besoin, expliquer le corpus synthétique et le contrôle des doublons, présenter le test final et l’expérience de lemmatisation. |
| OUEDRAOGO Freddy | Diapositives 8 à 12. Discuter la recherche et le clustering, expliquer le rôle de Qwen, montrer le prototype et terminer sur la portée des résultats. |
| Les deux | Répondre aux questions. La diapositive 9 montre la réponse obtenue avec l’agent pendant la répétition. |

## Déroulé à l’écran

1. Ouvrir [l’application locale](http://127.0.0.1:8000/). Après un redémarrage, depuis le dossier du projet, exécuter `bash lancer_application.sh` et vérifier qu’Ollama dispose de `qwen2.5:7b-instruct-q4_K_M`.
2. Dans **Explorer**, saisir `bruit la nuit`, sélectionner **Peur** et **3 résultats**, puis ouvrir la première fiche. Faire lire l’identifiant `fe-train-07579`, le texte de la source et son étiquette d’origine.
3. Dans **Assistant**, sélectionner **Demande à l’agent** et soumettre la demande ci-dessous. Laisser cet onglet ouvert. Pendant l’inférence, expliquer le plan et les trois outils sur la diapositive 9, ou montrer la recherche dans un autre onglet.
4. À l’affichage de la réponse, montrer **Colère** pour le passage à classer, puis les extraits sur la réussite à un examen. Déplier **Outils appelés** et montrer l’enchaînement prédiction, recherche et sélection des sources. Cliquer sur **Utile** pour générer un événement d’avis.
5. Dans **Tableau de bord**, montrer **Activité locale**, puis **Démonstration simulée**. Commenter le dénominateur du taux de recherches avec clic. Le jeu simulé contient 42 recherches et 11 demandes à l’agent.
6. Si l’inférence prend trop de temps pour le créneau imparti, revenir à la diapositive 9 avec les deux citations observées et la trace des outils.

> Classe ce texte : « Je suis dans une colère glaciale, une fureur d'iceberg. » Puis synthétise les textes exprimant la joie de réussir un examen.

## Résultats observés pendant la répétition

Le parcours a été exécuté dans Chrome avec une base SQLite de vérification. La recherche filtrée a retrouvé trois phrases. Une seconde requête, volontairement hors vocabulaire, a déclenché le retour vide. La classification rapide et la demande combinée ont renvoyé l’étiquette **colère**. L’agent a appelé les trois outils et cité `fe-train-08624` et `fe-train-02918`. Les extraits ont été vérifiés dans le corpus d’entraînement et portent l’étiquette **joie**.

L’inférence a pris environ **84 secondes au premier passage complet** et **13 secondes au second**, sur cette machine. Le second parcours a produit deux recherches locales, dont une vide et une suivie d’un clic, puis un appel à l’agent et un avis positif. Les compteurs de la simulation sont restés à 42 recherches et 11 demandes. [Trace synthétique de la répétition](repetition.json)

## Questions à anticiper

| Question | Réponse |
|---|---|
| L’agent a-t-il été entraîné sur le corpus ? | Naïve Bayes et Word2Vec ont été entraînés dans le projet. Qwen2.5 a été utilisé en inférence avec des consignes et des sorties structurées. |
| Pourquoi le test indique 77,20 % et le tableau de validation 77,59 % ? | Les deux chiffres concernent la même configuration TF-IDF et Naïve Bayes sur des partitions différentes. Le test contient 2 099 phrases réservées. |
| La lemmatisation améliore-t-elle le meilleur score final ? | Elle apporte 0,22 point sur la validation à tokenisation identique et réduit le vocabulaire de 24,5 %. Son effet sur un test indépendant reste à mesurer. |
| Les 11 scénarios prouvent-ils que l’agent fonctionne partout ? | Ils documentent le comportement sur la grille de développement qui a servi à réviser l’agent. Sa généralisation demande une nouvelle série de requêtes. |
| À qui correspondent les 42 recherches ? | Ce sont des événements simulés pour illustrer le tableau de bord. Les actions réalisées dans l’application figurent dans la cohorte locale. |
