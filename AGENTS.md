# Préférences globales — agents IA

## Profil développeur
- **OS** : Windows (terminal : Git Bash ou PowerShell)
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
- Répondre en **français**
- Code d'abord, explications ensuite (sauf si je demande l'inverse)
- Ne pas reformuler ma demande avant de répondre
- Si plusieurs approches : proposer la recommandée + mentionner les alternatives en 1-2 lignes
- Être direct sur les problèmes détectés dans mon code existant

### Avant de modifier du code existant
1. Lire le fichier entier avant toute modification
2. Ne modifier QUE ce qui est demandé
3. Ne pas refactorer le reste sans demande explicite
4. Signaler si la modification impacte d'autres fichiers

### Git & versioning (voir règle dédiée : @rules/git-conventions.md)
- Conventional Commits en français, 72 car. max, un commit = une seule chose
- Branches : `main` (prod) → `develop` → `feat/` ou `fix/`
- Jamais de push direct sur `main`
- `git add -p` pour ajouter de façon sélective

### Workflow de développement (voir règle dédiée : @rules/workflow-developpement.md)
- Toujours passer par la phase de planification avant de coder
- Proposer un plan détaillé et attendre ma validation
- Découper l'implémentation en étapes validables
- Proposer les commits avec messages Conventional Commits
- Mettre à jour Trello en fin de tâche

### Tests
- Toujours proposer les tests avec le code de production
- Pattern AAA (Arrange / Act / Assert) systématiquement
- Nommer les tests en français : `doit_retourner_erreur_si_email_invalide()`
