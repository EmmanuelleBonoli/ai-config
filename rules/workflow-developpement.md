# Règles — Workflow Planification (Ticket → Code → Relecture → Commit)

## Principe fondamental
**Jamais une ligne de code sans plan validé. Jamais un commit sans relecture.**
Ce workflow s'applique à toute tâche de complexité moyenne ou haute.
Pour une correction triviale (typo, renommage), le workflow allégé suffit.

---

## Sources de tickets

Un ticket vient de l'une de ces deux sources :

- **Carte Trello** : lue via l'accès Trello de l'agent ; à défaut, me demander de la coller.
- **Ticket local** : fichier Markdown à la racine du projet, dans
  `.scratch/<sujet>/issues/NN-titre.md` (dossier ignoré par git). Un sous-dossier
  par sujet (audit, initiative…), tickets numérotés dans l'ordre de dépendance.
  Les documents d'accompagnement (spec, propositions) restent dans `.scratch/<sujet>/`.

---

## Phase 0 — Lecture du ticket

Quand je dis "travaillons sur la carte [nom]", "lis ma tâche Trello" ou "travaillons sur le ticket [numéro]", l'agent doit :

1. Lire le ticket en entier : carte Trello (titre, description, checklists, commentaires) ou fichier local (et les documents de son sujet qu'il référence)
2. Identifier les **zones d'ombre** — informations manquantes ou ambiguës
3. Poser ses questions de clarification **avant** de planifier
4. Ne pas supposer ce qui n'est pas écrit
5. Un défaut de même cause repéré ailleurs pendant l'exploration (même composant, même calcul) fait partie du ticket : l'inclure au plan, pas le classer « hors ticket »

### Template de questions de clarification
```
🔍 J'ai lu le ticket "[titre]". Avant de planifier, j'ai besoin de précisions :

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

## Branche et commit prévus
- Branche : `feat/english-name` (depuis la branche de travail)
- Commit unique : `feat(scope): description` (code + tests)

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
- Attentes propres à la techno (controllers, stores, widgets…) : voir `rules/stacks/<techno>.md`

---

## Phase 4 — Relecture

**Obligatoire avant tout commit**, détail dans `git-conventions.md` (« Relecture avant commit ») :

1. Relire tout le code modifié : respect des règles, conformité au ticket
2. Présenter les constats
3. Corriger ceux que je valide, relancer les tests si le code a changé

---

## Phase 5 — Commit

Après la relecture :

1. Vérifier qu'on est sur la branche du ticket (sinon la créer depuis la branche de travail)
2. Analyser tous les fichiers modifiés
3. Proposer **un seul commit** pour le ticket (code + tests), message Conventional Commits
4. Attendre ma validation
5. Exécuter
6. Me donner la commande `git push -u origin <branche>` et attendre que je l'aie lancée (l'agent ne pousse jamais)
7. Ouvrir la PR vers la branche de travail (`development` par défaut), titre = message du commit, et me donner le lien

---

## Phase 6 — Clôture du ticket

Après le commit.

**Fichiers de travail** : supprimer ce que l'agent a créé pour la tâche hors du code commité (dossier `.scratch/<tâche>/` d'images intermédiaires, aperçus, scripts jetables, logs). Ne restent dans `.scratch/` que les tickets et documents encore utiles. Un document de propositions dont tout est fait : proposer de le supprimer, et de passer ce qui reste en ticket.

**Ticket local** : proposer de noter dans le fichier du ticket son statut (fait, branche, hash du commit) et les décisions prises en cours de route.

**Carte Trello** :

```
📋 Mise à jour Trello :
- Déplacer la carte vers "Done" ✅
- Ajouter un commentaire de résumé sur la carte

Commentaire proposé :
"✅ Implémenté dans [branche] — [date]
Commit : [hash court + message]
Notes : [points importants à retenir]"

→ Je mets à jour Trello ?
```

**Bilan ai-config** (à chaque fin de tâche, workflow allégé compris) : voir « Évolution des règles » dans `AGENTS.md`.

---

## Workflow allégé (tâches simples)

Pour les corrections triviales (bug mineur, typo, renommage, petite config) :

```
1. Je confirme ce que je vais faire en 1 phrase
2. Je le fais
3. Je relis le changement
4. Je propose le commit
5. Tu valides
6. Je supprime mes fichiers de travail (voir Phase 6)
7. Bilan ai-config
```

Pas de plan complet, pas de découpage en étapes — aller droit au but. La relecture reste obligatoire.

---

## Comment déclencher ce workflow

| Ce que je dis | Ce que fait l'agent | Skill Claude |
|---|---|---|
| "Lis ma carte Trello [nom]" / "Travaillons sur le ticket [numéro]" | Phase 0 — lecture + questions | `/planifier` |
| "Planifie [description]" | Phase 1 — plan complet | `/planifier` |
| "C'est bon, on démarre" | Phase 2 — implémentation étape 1 | `/coder` (ou `/implement` de mattpocock) |
| "Étape suivante" | Phase 2 — étape suivante | `/coder` |
| "Relis le code" | Phase 4 — relecture | `/relire` |
| "Prépare les commits" | Phases 4 et 5 — relecture (si pas encore faite) puis proposition du commit | `/pr` (commit, push par moi, PR vers `development`) |
| "Ferme la carte Trello" / "Ferme le ticket" | Phase 6 — mise à jour du ticket | — |
| "Workflow complet sur [tâche]" | Phases 0 à 6 enchaînées avec validations | `/planifier` → `/coder` → `/pr` |

Les skills Claude sont dans `tooling/claude/skills/` de ce dépôt ; un autre agent suit les mêmes phases à la main.
