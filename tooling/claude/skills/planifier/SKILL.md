---
name: planifier
description: "Planifier un ticket (local .scratch ou carte Trello) : lecture, questions de clarification, puis plan d'implémentation à valider. N'écrit aucun code."
argument-hint: "<ticket : numéro, chemin .scratch, titre ou id de carte Trello>"
disable-model-invocation: true
---

Transformer le ticket « $ARGUMENTS » en plan validé. **Aucune ligne de code avant la validation** : un plan coûte peu à corriger, du code écrit sur une mauvaise compréhension coûte cher.

## Processus

### 1. Lire le ticket en entier

- **Ticket local** : si l'argument est un numéro, un chemin ou un titre présent dans `.scratch/<sujet>/issues/NN-titre.md` à la racine du projet, lire ce fichier en entier, plus les documents de son sujet qu'il référence (spec, propositions dans `.scratch/<sujet>/`). Même numéro dans plusieurs sujets : demander lequel.
- **Carte Trello** (sinon), via le MCP Trello :
  - id de carte → `get_card_history` ou recherche dans `get_my_cards` ;
  - nom ou titre partiel → chercher dans les listes du board actif (`get_lists` puis `get_cards_by_list_id`) ;
  - lire titre, description, checklists et commentaires.
  - Sans accès Trello : demander de coller la carte.

Annoncer le titre du ticket avant de continuer.

### 2. Lever les zones d'ombre

Lister ce qui manque ou reste ambigu (comportement attendu, cas limites, dépendances) et **poser les questions avant de planifier**. Ne pas supposer ce qui n'est pas écrit.

### 3. Explorer le projet

- Fichiers existants liés à la tâche.
- Patterns en place (nommage, architecture, conventions du `CLAUDE.md`/`AGENTS.md` du projet).
- Dépendances avec d'autres parties du code, points d'ancrage où des tests pourront s'écrire (utiles à `coder` et au skill `tdd`).

### 4. Produire le plan

```
📋 PLAN — [Titre du ticket]

## Compréhension
[Ce que j'ai compris de la tâche en 2-3 phrases]

## Approche technique
[L'approche choisie et pourquoi — alternatives écartées en 1-2 lignes]

## Fichiers impactés
- 🆕 Nouveaux : [liste]
- ✏️  Modifiés : [liste]
- 🗑️  Supprimés : [liste]

## Étapes de développement
1. [Étape 1 — description + fichiers concernés]
2. [Étape 2 — description + fichiers concernés]
...

## Tests prévus
- Unitaires : [ce qui sera testé, points d'ancrage]
- Intégration : [si applicable]

## Points d'attention
- [Risque ou cas limite — impact + parade]

## Branche et commit prévus
- Branche : `feat/english-name` (depuis la branche de travail)
- Commit unique : `feat(scope): description` (code + tests)

---
✅ Je valide ce plan et on démarre l'étape 1 ?
❌ Si tu veux modifier quelque chose, dis-moi avant que je commence.
```

### 5. S'arrêter

Attendre la validation. Une fois le plan validé, l'implémentation se lance avec `/coder` (ou `/implement`).
