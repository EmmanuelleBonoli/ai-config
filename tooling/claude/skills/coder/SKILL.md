---
name: coder
description: "Implémenter un plan validé (issu de /planifier) étape par étape, sur la branche du ticket, tests compris, puis relecture. Ne commite pas."
argument-hint: "[ticket, si le plan n'est pas dans la conversation]"
disable-model-invocation: true
---

Implémenter le plan validé, **une étape à la fois**, avec validation de l'utilisatrice entre chaque étape. Si aucun plan n'a été validé dans la conversation, demander de lancer `/planifier` d'abord.

## Processus

### 1. Se placer sur la branche du ticket

Un ticket = une branche : **jamais de code de ticket directement sur `development` ou `main`**.

```bash
git checkout development
git pull origin development
git checkout -b <branche>
```

- Nom : celui prévu par le plan ; sinon le construire depuis le titre du ticket, en **anglais kebab-case**, sans accents : `feat/feature-name`, `fix/bug-description`, `refactor/description`.
- Conflit pendant le pull : le signaler et le résoudre avant de créer la branche.
- Annoncer la branche créée.

### 2. Implémenter étape par étape

- Code et tests ensemble. Quand le skill `tdd` est disponible, l'appeler (outil Skill, « tdd ») aux points d'ancrage prévus par le plan ; sinon, écrire les tests à la main. Pour un bug : d'abord le test qui le reproduit et échoue.
- Lancer l'analyse statique et le fichier de test concerné régulièrement, pas seulement à la fin.
- **Ne pas commiter** : un ticket = un seul commit, fait par `/pr` après relecture.
- Imprévu : s'arrêter et présenter les options avant de continuer.

Fin de chaque étape :

```
✅ Étape [N] terminée.

Fichiers créés/modifiés :
- [fichier] — [ce qui a changé]

Point d'attention : [si quelque chose mérite ton regard]

→ Passer à l'étape [N+1] : [description] ?
```

**Attendre la validation explicite avant l'étape suivante.**

### 3. Analyse statique et suite de tests complète

| Projet | Commande |
|---|---|
| Flutter / Dart | `flutter analyze` |
| Node / Vue / React / TS | `npm run lint` (si le script existe) |
| Java / Spring Boot | `mvn checkstyle:check` (si configuré) |

Puis la suite de tests complète, avec la commande indiquée par le `CLAUDE.md`/`AGENTS.md` du projet. Corriger les erreurs et échecs avant de continuer ; si aucun outil n'existe, le dire.

### 4. Relire

Appeler le skill `relire` (outil Skill, « relire ») sur le travail de la branche. Corriger les constats que l'utilisatrice valide.

### 5. Vérification manuelle

```
⏸️ Implémentation terminée et relue.

👀 Vérifie le rendu dans l'application :
- [Cas fonctionnel issu du plan]
- [Cas limite identifié dans le plan]

✅ Une fois validé, lance `/pr` : commit unique, puis Pull Request.
❌ Si tu constates un problème, décris-le et on corrige.
```
