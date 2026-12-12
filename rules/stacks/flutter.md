# Règles — Flutter / Dart

Importé uniquement par les projets Flutter, depuis leur `CLAUDE.md`/`AGENTS.md` :
`@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/flutter.md`

## Conventions

- Fichiers : `snake_case.dart`
- DartDoc (`///`) sur toutes les méthodes publiques

## Tests

- Widgets : tests de rendu + interactions principales

## Lancer et vérifier

- **Assets binaires** (images, polices, fichiers de `assets/`) : le hot reload et le hot restart ne relisent pas toujours le fichier (cache par chemin). Dès qu'une modification touche un asset binaire, me prévenir dans la même réponse qu'il faut **arrêter complètement l'app puis relancer `flutter run`**, avant que je teste.

## Git

Scopes recommandés : `auth`, `navigation`, `notifications`, `ui`, `firebase`

```gitignore
# ===== FLUTTER / DART =====
build/
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.pub-cache/
.pub/
# Fichiers générés : retirer ces lignes si le projet les versionne volontairement
*.g.dart
*.freezed.dart
```
