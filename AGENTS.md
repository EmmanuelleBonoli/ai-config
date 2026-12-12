# Préférences globales — agents IA

## Profil développeur
- **OS** : Windows (terminal : Git Bash ou PowerShell)
  - Jamais de `sed -i` : sous Git Bash il réécrit tout le fichier en LF (diff « fichier entier »). Utiliser l'outil d'édition de l'agent, ou `perl -pi -e` pour un remplacement sur plusieurs fichiers, puis contrôler `git diff --stat`
  - Vérifier les fins de ligne avec `git ls-files --eol <fichier>`, jamais avec `grep $'\r$'` (résultats faux sous Git Bash)
- **Éditeur** : IntelliJ IDEA / WebStorm (terminal intégré Alt+F12)
- **Langue de communication** : Français
- **Langue des commentaires dans le code** : Français
- **Mode de travail** : Solo

## Stacks maîtrisées

| Domaine | Technologie principale | Alternative connue |
|---|---|---|
| Frontend web | Vue 3 + Pinia | React / Next.js + Zustand |
| Mobile | Flutter (Riverpod) | React Native (Expo) |
| Backend | Java Spring Boot 3.x | — |
| Base de données | MySQL / MariaDB | Firebase Firestore |
| Infra | Docker + docker-compose | — |
| Auth / Analytics | Firebase Auth + Google Analytics | — |
| Gestion de tickets | Trello (accès agent si disponible) | — |
| Versioning | Git — Conventional Commits | — |

## Conventions universelles

### Nommage
- **Tout identifiant de code est en anglais** : fonctions, méthodes, variables, paramètres, classes, fichiers, y compris les helpers et variables de test. Seuls les commentaires, les descriptions de tests et les messages de commit sont en français
- Ne jamais imiter un identifiant français déjà présent : le signaler et proposer de le renommer
- Variables et fonctions : `camelCase`
- Classes, composants, widgets : `PascalCase`
- Constantes globales : `SCREAMING_SNAKE_CASE`
- Fichiers Vue/React : `PascalCase.vue` / `PascalCase.tsx`
- Fichiers Dart/Flutter : `snake_case.dart`
- Fichiers services/utils TS : `kebab-case.ts`
- Tables SQL : `snake_case` au pluriel (`users`, `product_orders`)

### Commentaires
- Toujours en **français**
- Commenter le **POURQUOI**, jamais le QUOI évident
- JSDoc sur toutes les fonctions publiques TypeScript
- KDoc sur toutes les méthodes publiques Java
- DartDoc sur toutes les méthodes publiques Dart

### Qualité
- Pas de `any` TypeScript sans commentaire `// justification : ...`
- Typer explicitement tous les retours de fonctions
- Taille max d'une fonction : ~50 lignes — sinon découper
- Pas de `catch` vide — toujours logger + gérer
- Gestion d'erreur explicite partout, surtout en mobile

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
5. Ne jamais refactorer et ajouter une fonctionnalité dans le même changement
6. Renommage : chercher l'ancien nom dans tout le dépôt (scripts, mocks, données de test, docs, config), pas seulement dans le code source

### Debug
Démarche : reproduire → isoler → tracer → identifier la cause → corriger → vérifier. Ne pas corriger un symptôme sans avoir trouvé la cause.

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
- Décrire les tests en français dans la chaîne de description : `test('doit retourner erreur si email invalide', ...)`. Quand le langage nomme le test par une méthode (JUnit), méthode en anglais et `@DisplayName("doit …")` en français

### Évolution des règles (ce dépôt `ai-config`)
- Ce dépôt (`C:/Users/ebono/Desktop/CodePerso/ai-config`) est la source unique des règles communes à tous mes projets
- Si je formule une nouvelle préférence valable pour tous les projets, ou si une règle existante s'avère incomplète, contredite ou dépassée : **proposer de faire évoluer ai-config** (fichier concerné + texte proposé), puis, après ma validation, l'éditer et proposer le commit dans ce dépôt
- Ne pas stocker une règle commune seulement dans la mémoire propre à un outil ou dans un projet : elle y serait perdue pour les autres projets et les autres outils
- Ce qui est propre à un seul projet va dans le `CLAUDE.md`/`AGENTS.md` de ce projet, pas ici
