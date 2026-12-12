# Règles — Git & Conventions de versioning

## Conventional Commits

### Format
```
type(scope): description courte en français

[corps optionnel — explication du POURQUOI si non évident]

[footer optionnel — références : Closes #123, Breaking change, etc.]
```

### Types disponibles
| Type | Quand l'utiliser | Exemple |
|---|---|---|
| `feat` | Nouvelle fonctionnalité visible | `feat(auth): ajout connexion Google Firebase` |
| `fix` | Correction de bug | `fix(mobile): crash au démarrage sur iOS 17` |
| `refactor` | Réécriture sans changer le comportement | `refactor(user): extraction service en couche dédiée` |
| `test` | Ajout ou modification de tests | `test(commandes): tests intégration endpoint POST` |
| `docs` | Documentation uniquement | `docs(readme): mise à jour prérequis installation` |
| `chore` | Config, dépendances, CI, outillage | `chore(docker): mise à jour vers MySQL 8.2` |
| `perf` | Amélioration de performance | `perf(api): ajout index sur colonne user_id` |
| `style` | Formatage, indentation (aucune logique) | `style(composants): reformatage prettier` |
| `ci` | Pipelines CI/CD | `ci(github): ajout workflow de build automatique` |

### Scopes recommandés selon la stack
```
# Backend Spring Boot
auth, user, commande, produit, api, db, config, security

# Frontend Vue / Next.js
auth, layout, composants, store, router, api

# Mobile Flutter / React Native
auth, navigation, notifications, ui, firebase

# Infra
docker, env, deps
```

### Règles strictes
- Description en **minuscules**, en français, sans point final
- Maximum **72 caractères** sur la première ligne
- Un ticket = **un seul commit** (code + tests ensemble)
- Hors ticket, un commit = **une seule chose** — pas de "fix bug + refactor + add feature"
- Si le commit corrige un ticket Trello, ajouter en footer : `Refs: TRELLO-[id]`

---

## Stratégie de branches (solo, simple)

```
main                  ← production, toujours stable et déployable
  └── (staging)       ← optionnelle selon le projet : recette avant prod
        └── development ← branche de travail principale, intégration
              ├── feat/feature-name       ← une feature = une branche
              ├── fix/bug-description     ← un bug = une branche
              └── release/x.y.z           ← préparation livraison store
```

### Règles de branches
- `main` : **jamais de push direct** — toujours via merge depuis `development` (ou depuis `staging` si le projet en a une)
- `staging` : présente seulement dans certains projets (voir le `CLAUDE.md`/`AGENTS.md` du projet) ; reçoit `development` pour recette, puis part vers `main`
- `development` : branche de travail du quotidien
- Un ticket = une branche, créée depuis `development` avant tout commit (jamais de commit de ticket directement sur `development`)
- Nommer les branches en anglais, en `kebab-case` : `feat/google-authentication`
- Supprimer les branches après merge : garder le repo propre
- Une branche de `release` par version soumise sur les stores (mobile)

### Commandes Git à utiliser (l'agent les propose automatiquement)
```bash
# 1. Agent — créer la branche du ticket depuis development
git checkout development && git pull
git checkout -b feat/feature-name

# 2. Agent — après relecture et validation du message
git add -p                            # Ajouter de façon sélective (patch mode)
git commit -m "feat(scope): description"

# 3. Moi — pousser la branche
git push -u origin feat/feature-name

# 4. Agent — ouvrir la PR vers development (skill `pr`)
gh pr create --base development --title "feat(scope): description"

# 5. Moi — merger la PR sur GitHub, puis nettoyer en local
git checkout development && git pull
git branch -d feat/feature-name

# Tag pour une release mobile : l'agent crée le tag, je le pousse
git tag -a v1.2.0 -m "release: version 1.2.0 — description"
git push origin v1.2.0                # Moi
```

L'intégration passe par une **PR GitHub**, jamais par un merge local sur `development` ou `main`.

---

## Workflow commit assisté par l'agent

Quand je dis "prépare les commits", l'agent doit :

1. **Analyser** les fichiers modifiés (`git diff --staged` ou `git status`)
2. **Relire** le code (voir « Relecture avant commit » ci-dessous) et corriger ce que je valide
3. **Regrouper** les modifications par logique métier (pas par fichier)
4. **Proposer** les commits avec messages Conventional Commits (un seul s'il s'agit d'un ticket)
5. **Attendre ma validation** avant d'exécuter
6. **Exécuter** les commits dans l'ordre proposé
7. **Confirmer** avec le résumé de ce qui a été commité

### Relecture avant commit (obligatoire)

**Rien n'est commité tant qu'une relecture n'a pas été faite**, y compris en workflow allégé.

- Outil : le skill perso `relire` (Claude, `tooling/claude/skills/relire/`) ; alternative : `code-review` (mattpocock). Sans ces outils, faire une relecture équivalente à la main.
- La relecture couvre deux axes :
  - **Règles** : le code respecte-t-il les conventions de ce fichier, d'`AGENTS.md` et du projet (identifiants en anglais, commentaires en français, tests, gestion d'erreur…) ?
  - **Ticket** : le code fait-il ce que demande le ticket, ni plus ni moins ?
- Classer les constats par gravité : **Critique** (bug, faille, perte de données — bloque le commit), **Important** (à corriger), **Suggestion** (amélioration facultative).
- Vérifier aussi la sécurité : aucun secret en dur ni commité, entrées externes validées, pas d'injection (SQL, commande, HTML).
- Présenter les constats, corriger ceux que je valide, puis seulement proposer le commit.

### Exemple de proposition attendue (hors ticket, plusieurs changements indépendants)
```
📦 Je propose les commits suivants :

1. feat(auth): ajout du service d'authentification Google Firebase
   Fichiers : src/services/auth.ts, src/stores/useAuthStore.ts

2. test(auth): tests unitaires du service d'authentification
   Fichiers : src/services/__tests__/auth.spec.ts

3. chore(deps): ajout dépendance firebase-auth 10.x
   Fichiers : package.json, package-lock.json

✅ Je valide et commite ? (dis-moi si tu veux modifier quelque chose)
```

---

## .gitignore global Windows + stack complète

```gitignore
# ===== SECRETS & ENVIRONNEMENT =====
.env
.env.local
.env.*.local
*.env

# ===== CLÉS ET CERTIFICATS =====
*.keystore
*.jks
key.properties
google-services.json
GoogleService-Info.plist
firebase_options.dart
*.p12
*.p8
*.pem

# ===== JAVA / SPRING BOOT =====
target/
*.class
*.jar
*.war
*.ear
.mvn/wrapper/maven-wrapper.jar
hs_err_pid*

# ===== NODE.JS / FRONTEND =====
node_modules/
dist/
.next/
.nuxt/
.output/
npm-debug.log*
yarn-error.log*

# ===== FLUTTER / DART =====
build/
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.pub-cache/
.pub/
*.g.dart        # sauf si générés intentionnellement
*.freezed.dart  # sauf si générés intentionnellement

# ===== INTELLIJ / WEBSTORM =====
.idea/
*.iml
*.iws
*.ipr
out/

# ===== DOCKER =====
.docker/

# ===== OS WINDOWS =====
Thumbs.db
ehthumbs.db
Desktop.ini
$RECYCLE.BIN/

# ===== DIVERS =====
*.log
*.tmp
*.bak
.DS_Store
```
