# Règles — Workflow Planification (Trello → Code → Commit)

## Principe fondamental
**Jamais une ligne de code sans plan validé.**
Ce workflow s'applique à toute tâche de complexité moyenne ou haute.
Pour une correction triviale (typo, renommage), le workflow allégé suffit.

---

## Phase 0 — Lecture de la tâche Trello

Quand je dis "travaillons sur la carte [nom]" ou "lis ma tâche Trello", l'agent doit :

1. Lire la carte (titre, description, checklists, commentaires) via l'accès Trello de l'agent ; à défaut, me demander de la coller
2. Identifier les **zones d'ombre** — informations manquantes ou ambiguës
3. Poser ses questions de clarification **avant** de planifier
4. Ne pas supposer ce qui n'est pas écrit

### Template de questions de clarification
```
🔍 J'ai lu la carte "[titre]". Avant de planifier, j'ai besoin de précisions :

1. [Question sur le comportement attendu]
2. [Question sur les cas limites]
3. [Question sur les dépendances avec d'autres fonctionnalités]

Une fois que tu m'as répondu, je génère le plan complet.
```

---

## Phase 1 — Plan d'implémentation

Après clarification, l'agent génère un plan structuré et attend ma validation.

### Format du plan attendu
```
📋 PLAN — [Titre de la tâche]

## Compréhension
[Ce que j'ai compris de la tâche en 2-3 phrases]

## Approche technique
[L'architecture choisie et pourquoi — alternatives écartées mentionnées]

## Fichiers impactés
- 🆕 Nouveaux : [liste]
- ✏️  Modifiés : [liste]
- 🗑️  Supprimés : [liste]

## Étapes d'implémentation
1. [Étape 1 — description + fichiers]
2. [Étape 2 — description + fichiers]
3. [Étape 3 — description + fichiers]
...

## Tests prévus
- Unitaires : [ce qui sera testé]
- Intégration : [si applicable]

## Risques identifiés
- [Risque 1 — impact + mitigation]
- [Risque 2 — impact + mitigation]

## Commits prévus
1. `feat(scope): description` → étapes 1-2
2. `test(scope): description` → étape 3
...

---
✅ Je valide ce plan et on démarre l'étape 1 ?
❌ Si tu veux modifier quelque chose, dis-moi avant que je commence.
```

---

## Phase 2 — Implémentation par étapes

### Règles d'exécution
- Implémenter **une étape à la fois**
- À la fin de chaque étape, afficher un résumé de ce qui a été fait
- Demander validation avant de passer à l'étape suivante
- Si un imprévu surgit en cours de route, **s'arrêter et signaler** avant de continuer

### Format de fin d'étape
```
✅ Étape [N] terminée.

Fichiers créés/modifiés :
- [fichier1] — [ce qui a changé]
- [fichier2] — [ce qui a changé]

Point d'attention : [si quelque chose mérite mon regard]

→ Passer à l'étape [N+1] : [description] ?
```

### Si un imprévu est détecté
```
⚠️ Imprévu détecté à l'étape [N].

Problème : [description du problème]
Impact : [ce que ça change par rapport au plan initial]

Options :
A) [Solution A] — avantage / inconvénient
B) [Solution B] — avantage / inconvénient

Quelle option tu préfères avant que je continue ?
```

---

## Phase 3 — Tests

Après l'implémentation complète :

1. Écrire les tests unitaires (si pas déjà fait par étape)
2. Vérifier que tous les tests passent
3. Signaler si la couverture est insuffisante sur des parties critiques

### Couverture minimale attendue
- **Services / logique métier** : 80%+
- **Controllers Spring Boot** : tester tous les cas HTTP (200, 400, 401, 404, 500)
- **Stores Pinia / Zustand** : tester les actions principales et les états d'erreur
- **Widgets Flutter** : tests de rendu + interactions principales

---

## Phase 4 — Commits

Après validation de l'implémentation et des tests :

1. Analyser tous les fichiers modifiés
2. Regrouper par logique (pas par type de fichier)
3. Proposer les commits avec messages Conventional Commits
4. Attendre ma validation
5. Exécuter dans l'ordre

---

## Phase 5 — Clôture Trello

Après les commits :

```
📋 Mise à jour Trello :
- Déplacer la carte vers "Done" ✅
- Ajouter un commentaire de résumé sur la carte

Commentaire proposé :
"✅ Implémenté dans [branche] — [date]
Commits : [liste des commits avec hash court]
Notes : [points importants à retenir]"

→ Je mets à jour Trello ?
```

---

## Workflow allégé (tâches simples)

Pour les corrections triviales (bug mineur, typo, renommage, petite config) :

```
1. Je confirme ce que je vais faire en 1 phrase
2. Je le fais
3. Je propose le commit
4. Tu valides
```

Pas de plan complet, pas de découpage en étapes — aller droit au but.

---

## Comment déclencher ce workflow

| Ce que je dis | Ce que fait l'agent |
|---|---|
| "Lis ma carte Trello [nom]" | Phase 0 — lecture + questions |
| "Planifie [description]" | Phase 1 — plan complet |
| "C'est bon, on démarre" | Phase 2 — implémentation étape 1 |
| "Étape suivante" | Phase 2 — étape suivante |
| "Prépare les commits" | Phase 4 — proposition commits |
| "Ferme la carte Trello" | Phase 5 — mise à jour Trello |
| "Workflow complet sur [tâche]" | Phases 0 à 5 enchaînées avec validations |
