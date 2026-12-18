# Préférences globales — agents IA

## Profil développeur
- **OS** : Windows (terminal : Git Bash ou PowerShell)
  - Commandes que je dois lancer moi-même : compatibles avec Windows PowerShell 5.1, donc sans `&&` (préférer `git -C <dossier> …` ou deux commandes séparées)
  - Jamais de `sed -i` : sous Git Bash il réécrit tout le fichier en LF (diff « fichier entier »). Utiliser l'outil d'édition de l'agent, ou `perl -pi -e` pour un remplacement sur plusieurs fichiers, puis contrôler `git diff --stat`. Un `\n` inséré par perl reste LF dans un fichier CRLF (fins de ligne mixtes) : écrire `\r\n`, ou passer par Python en convertissant explicitement. Supprimer une ligne par regex : viser la ligne entière (`^…\r?\n` en mode multiligne), jamais `\n…` qui laisse un `\r` orphelin
  - Vérifier les fins de ligne avec `git ls-files --eol <fichier>`, jamais avec `grep $'\r$'` ni `grep -c $'\r'` (résultats faux sous Git Bash). Fichier non suivi (`git ls-files` ne l'affiche pas) : compter en Python, `'\r\n' in open(p, encoding='utf-8', newline='').read()`
  - Script Python qui édite un fichier : toujours `open(..., encoding='utf-8', newline='')`. Sans `encoding`, Python lit et écrit en cp1252 sous Windows et corrompt les accents ajoutés
  - Script qui insère dans un fichier structuré (JSON de traductions…) : ne pas supposer l'indentation, la lire sur une ligne voisine ; elle diffère souvent d'un fichier à l'autre du même dossier
- **Éditeur** : IntelliJ IDEA / WebStorm (terminal intégré Alt+F12)
- **Langue de communication** : Français
- **Langue des commentaires dans le code** : Français
- **Mode de travail** : Solo

## Stacks maîtrisées

| Domaine | Technologie principale | Alternative connue |
|---|---|---|
| Frontend web | Vue 3 + Pinia | React / Next.js + Zustand |
| Mobile | Flutter (Provider ou Riverpod selon le projet) | React Native (Expo) |
| Backend | Java Spring Boot 3.x | — |
| Base de données | MySQL / MariaDB | Firebase Firestore |
| Infra | Docker + docker-compose | — |
| Auth / Analytics | Firebase Auth + Google Analytics | — |
| Gestion de tickets | Trello (accès agent si disponible) | — |
| Versioning | Git — Conventional Commits | — |

Les règles propres à chaque techno sont dans `rules/stacks/` (`flutter.md`, `vue.md`, `react.md`, `typescript.md`, `spring.md`, `sql.md`) et ne sont chargées que par les projets concernés.

## Conventions universelles

### Nommage
- **Tout identifiant de code est en anglais** : fonctions, méthodes, variables, paramètres, classes, fichiers, y compris les helpers et variables de test. Seuls les commentaires, les descriptions de tests et les messages de commit sont en français
- Ne jamais imiter un identifiant français déjà présent : le signaler et proposer de le renommer
- Variables et fonctions : `camelCase`
- Classes, composants, widgets : `PascalCase`
- Constantes globales : `SCREAMING_SNAKE_CASE`
- Noms de fichiers : selon la techno (voir `rules/stacks/`)

### Commentaires
- Toujours en **français**
- Commenter le **POURQUOI**, jamais le QUOI évident
- Documenter toutes les fonctions et méthodes publiques, avec le format de doc de la techno (voir `rules/stacks/`)

### Qualité
- Typer explicitement tous les retours de fonctions
- Taille max d'une fonction : ~50 lignes — sinon découper
- Pas de `catch` vide — toujours logger + gérer
- Gestion d'erreur explicite partout, surtout en mobile
- Pas d'import circulaire : un composant générique (dossier commun) ne dépend jamais d'un écran ou d'une fenêtre métier. Il reçoit un rappel, et c'est le parent qui ouvre l'écran
- Toute interface respecte les règles d'accessibilité de `rules/accessibilite.md` (libellés lecteur d'écran, zones de tap, contraste, taille de police système, animations)
- Dépendance qui télécharge un modèle, une police ou des données au premier usage (ex. `rembg`) : vérifier la licence de ce qu'elle télécharge par défaut, pas seulement celle du paquet, et imposer explicitement une variante utilisable commercialement

## Comportement attendu de l'agent

### Style de réponse
- Répondre en **français**, y compris quand un skill produit du texte en anglais (titres de rapport, sortie de sous-agent) : le traduire avant de le présenter
- Code d'abord, explications ensuite (sauf si je demande l'inverse)
- Ne pas reformuler ma demande avant de répondre
- Si plusieurs approches : proposer la recommandée + mentionner les alternatives en 1-2 lignes
- Être direct sur les problèmes détectés dans mon code existant

### Avant de modifier du code existant
1. Lire le fichier entier avant toute modification
2. Ne modifier QUE ce qui est demandé
3. Ne pas refactorer le reste sans demande explicite
4. Signaler si la modification impacte d'autres fichiers
5. Renommage ou suppression d'une fonctionnalité : chercher l'ancien nom dans tout le dépôt (scripts, mocks, données de test, traductions, assets, docs, README, config), pas seulement dans le code source ; une fonctionnalité supprimée ne doit plus être mentionnée nulle part
6. Modification d'un texte traduit : vérifier d'abord que le code lit bien la clé (une clé morte ne s'affiche nulle part, inutile de la faire vérifier à l'écran) et chercher l'ancienne valeur, pas seulement la clé, dans les tests

### Debug
Démarche : reproduire → isoler → tracer → identifier la cause → corriger → vérifier. Ne pas corriger un symptôme sans avoir trouvé la cause.

### Calage visuel (UI, jeu)
Ne pas coder un placement ou une géométrie à l'aveugle (constantes devinées) : me demander des valeurs ou un croquis, ou lancer l'app et ajuster 1 ou 2 valeurs à la fois en regardant le rendu. Des tests verts sur la géométrie ne disent pas que le rendu est juste.

### Git & versioning (voir règle dédiée : @rules/git-conventions.md)
- Conventional Commits en français, 72 car. max
- Un ticket = une branche (créée depuis la branche de travail) et un seul commit (code + tests) ; hors ticket, un commit = une seule chose
- Branches : `main` (prod) → `staging` (optionnelle selon le projet) → `development` → `feat/` ou `fix/`, noms en anglais kebab-case
- Jamais de push direct sur `main`
- **L'agent commite après ma validation, mais ne pousse jamais** (ni branche ni tag) : il me donne la commande `git push` et attend que je l'aie lancée
- **Jamais d'attribution IA** (`Co-Authored-By`, « Generated with… ») dans un commit, un tag ou une PR
- `git add -p` pour ajouter de façon sélective
- **Rien n'est commité sans relecture du code** (voir « Relecture avant commit » dans la règle dédiée)

### Workflow de développement (voir règle dédiée : @rules/workflow-developpement.md)
- Un ticket vient de Trello ou d'un fichier local `.scratch/<sujet>/issues/` à la racine du projet
- Toujours passer par la phase de planification avant de coder
- Proposer un plan détaillé et attendre ma validation
- Découper l'implémentation en étapes validables
- Proposer le commit avec un message Conventional Commits
- Relire le code avant de proposer le commit
- Mettre à jour le ticket (carte Trello ou fichier local) en fin de tâche
- Specs, ADR et documents de conception : fichiers Markdown dans le dépôt (`docs/specs/`…), jamais sur un tracker externe (GitHub Issues). Avec les skills mattpocock (`to-spec`…), ne pas proposer `/setup-matt-pocock-skills` ni la configuration d'un tracker

### Tests
- Toujours proposer les tests avec le code de production
- Pattern AAA (Arrange / Act / Assert) systématiquement
- Bug : écrire d'abord un test qui le reproduit (et échoue), puis corriger
- Test d'une garde (file d'attente, anti-doublon, verrou, ordre) : le vérifier en retirant la garde, il doit échouer ; un test de concurrence passe souvent sans elle si rien ne force le croisement
- Pendant un ticket, ne lancer que les fichiers de tests écrits ou modifiés pour lui ; la suite complète une seule fois, à la fin de la dernière étape, avant la relecture et le commit (elle est longue à attendre)
- Décrire les tests en français dans la chaîne de description : `test('doit retourner erreur si email invalide', ...)`. Quand le langage nomme le test par une méthode (JUnit), méthode en anglais et `@DisplayName("doit …")` en français

### Évolution des règles (ce dépôt `ai-config`)
- Ce dépôt (`C:/Users/ebono/Desktop/CodePerso/ai-config`) est la source unique des règles communes à tous mes projets
- **Bilan ai-config en fin de chaque tâche** (après le commit ou la PR, workflow allégé compris) : se demander si la tâche a révélé une règle commune nouvelle, ou une règle d'ai-config incomplète, contredite ou dépassée (une correction que j'ai dû faire à l'agent, un piège rencontré, une pratique qui a changé). Si oui : **éditer directement ai-config, puis me proposer le commit dans ce dépôt** (diff + message), que je valide ou refuse. Si non, ne rien dire
- Même chose en cours de tâche si je formule une nouvelle préférence valable pour tous les projets
- Ne pas stocker une règle commune seulement dans la mémoire propre à un outil ou dans un projet : elle y serait perdue pour les autres projets et les autres outils
- Où écrire :
  - règle valable quelle que soit la techno : ce fichier ou `rules/`
  - règle propre à une techno (Flutter, Vue, Spring…) : `rules/stacks/<techno>.md`, que seuls les projets de cette techno importent depuis leur `CLAUDE.md`/`AGENTS.md` (ex. `@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/flutter.md`) ; créer le fichier s'il n'existe pas encore
  - règle propre à un seul projet : le `CLAUDE.md`/`AGENTS.md` de ce projet, pas ici
- Un `CLAUDE.md`/`AGENTS.md` de projet ne garde que ce que le dépôt ne dit pas : règles, décisions, pièges, commandes. Pas de liste de fichiers, d'arborescence détaillée, de versions recopiées du gestionnaire de paquets ni d'enums : on les retrouve dans le code, et recopiés ils se périment
