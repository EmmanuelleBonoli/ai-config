---
name: pr
description: "Finaliser un ticket : relecture si pas encore faite, commit unique, push par l'utilisatrice, puis Pull Request vers la branche de travail."
disable-model-invocation: true
---

Finaliser le travail de la branche courante. Trois règles fixes :

- **Rien n'est commité sans relecture.**
- **Un ticket = un seul commit** (code + tests).
- **L'agent ne pousse jamais** : c'est l'utilisatrice qui pousse.

## Processus

### 1. Vérifier le contexte

- Branche courante : `git branch --show-current`. Si c'est `development` ou `main` : **s'arrêter**, proposer un nom de branche en anglais kebab-case (`feat/feature-name`, `fix/bug-description`) et la créer avant de continuer.
- Changements : `git status --short` et `git diff --stat`. Signaler les fichiers hors sujet (générés, `build/`, `.dart_tool/`, secrets) et ne pas les inclure.

### 2. Relire

Si la relecture (`relire`) a déjà été faite dans la session et que rien n'a changé depuis, le dire et passer à la suite. Sinon, appeler le skill `relire` (outil Skill, « relire »), faire corriger les constats validés, relancer analyse et tests si le code a changé.

### 3. Proposer le commit

Message Conventional Commits en français, minuscules, 72 caractères max, sans point final, **sans aucune attribution IA**.

```
📦 Commit proposé :

`type(scope): résumé court en français`

Fichiers inclus :
- [fichier]

✅ Je valide et on continue ?
❌ Dis-moi si tu veux modifier le message ou exclure des fichiers.
```

**Attendre la validation explicite.**

### 4. Commiter

```bash
git add <fichiers validés>
git commit -m "type(scope): résumé court en français"
```

### 5. Faire pousser

Demander à l'utilisatrice de lancer :

```
! git push -u origin <branche>
```

Attendre sa confirmation.

### 6. Créer la Pull Request

Base = la branche de travail du projet (`development` par défaut, voir le `CLAUDE.md`/`AGENTS.md` du projet ; jamais `main`). Titre identique au message de commit, pas de body :

```bash
gh pr create --title "type(scope): résumé court en français" --base development
```

Si `gh` échoue (non authentifié, etc.) : afficher l'erreur et proposer des pistes.

### 7. Partager le lien

```
✅ Pull Request créée !

🔗 [URL de la PR]

→ Tu peux la consulter et merger quand tu es prête.
```

### 8. Bilan ai-config

Faire le bilan prévu dans « Évolution des règles » (`AGENTS.md` d'ai-config) : si la tâche a révélé une règle commune nouvelle ou une règle à mettre à jour, éditer ai-config et proposer le commit dans ce dépôt. Sinon, ne rien dire.
