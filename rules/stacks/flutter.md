# Règles — Flutter / Dart

Importé uniquement par les projets Flutter, depuis leur `CLAUDE.md`/`AGENTS.md` :
`@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/flutter.md`

## Conventions

- Fichiers : `snake_case.dart`
- DartDoc (`///`) sur toutes les méthodes publiques
- Un enfant qui déborde de son parent (`Stack` en `Clip.none`, `Positioned` négatif) est dessiné mais ne reçoit pas les taps hors des bornes du parent : réserver la place du débord dans le parent

## Tests

- Widgets : tests de rendu + interactions principales
- `tester.ensureSemantics()` : appeler `dispose()` sur le handle à la fin du corps du test, pas via `addTearDown` (la vérification des handles non libérés passe avant les tearDowns et fait échouer le test)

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
