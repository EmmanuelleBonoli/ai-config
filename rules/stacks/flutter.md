# Règles — Flutter / Dart

Importé uniquement par les projets Flutter, depuis leur `CLAUDE.md`/`AGENTS.md` :
`@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/flutter.md`

## Conventions

- Fichiers : `snake_case.dart`
- DartDoc (`///`) sur toutes les méthodes publiques
- Ne pas lancer `dart format` sur un fichier modifié si le dépôt n'est pas déjà formaté : il reformate aussi les lignes sans rapport et noie le diff ; formater à la main les lignes touchées
- Un enfant qui déborde de son parent (`Stack` en `Clip.none`, `Positioned` négatif) est dessiné mais ne reçoit pas les taps hors des bornes du parent : réserver la place du débord dans le parent
- Condition de plateforme : `defaultTargetPlatform` (+ `kIsWeb`) plutôt que `dart:io Platform` : un test peut la simuler avec `debugDefaultTargetPlatformOverride` (à remettre à `null` en `tearDown`), pas `Platform`

## Accessibilité

Moyens Flutter des règles de `rules/accessibilite.md` :

- Libellé : `tooltip` sur `IconButton` (lu par le lecteur d'écran), sinon `Semantics(label: …, button: true)` ; décoratif : `ExcludeSemantics` ou `excludeFromSemantics: true` sur `Image`/`GestureDetector`
- Regrouper une information en plusieurs widgets (icône + nombre) : `MergeSemantics`, ou `Semantics(label: …)` + `ExcludeSemantics` sur les enfants
- Zone de tap : `materialTapTargetSize: MaterialTapTargetSize.padded` (défaut), ne pas le passer à `shrinkWrap` ; un `GestureDetector` sur une petite forme reçoit un `SizedBox`/`Padding` d'au moins 48 × 48
- Taille de police : ne pas forcer `textScaler: TextScaler.noScaling` ; borner si besoin avec `MediaQuery.textScalerOf(context).clamp(...)`, et éviter les `SizedBox` de hauteur fixe autour d'un texte
- Animations : couper ou raccourcir les animations infinies ou décoratives si `MediaQuery.disableAnimationsOf(context)` est vrai

## Tests

- Widgets : tests de rendu + interactions principales
- `tester.ensureSemantics()` : appeler `dispose()` sur le handle à la fin du corps du test, pas via `addTearDown` (la vérification des handles non libérés passe avant les tearDowns et fait échouer le test)
- `tester.tap()` sur un widget recouvert n'émet qu'un avertissement (« would not hit test ») et le test peut passer sans rien avoir touché : lire ces avertissements, et appeler le rappel directement si le recouvrement est voulu
- Un `Future` créé hors de la zone fake-async (dans `setUp`, `setUpAll` ou au niveau du fichier, par exemple la file d'attente d'un service) ne progresse jamais avec `pump()` et le test reste bloqué : préparer ce service dans le corps de `testWidgets`
- Flame en test de widgets : les images se chargent hors du temps simulé, `pump()` ne les fait jamais aboutir. Vider `Flame.images.clearCache()` au début du test (un chargement lancé par un test précédent resterait en attente pour toujours), puis attendre par petits pas `tester.runAsync(() => Future.delayed(20 ms))` + `pump()` jusqu'à ce que les composants soient chargés
- Fermer une fenêtre (`showDialog`, bottom sheet) : `pump()` puis `pump(durée de l'animation)` ; un seul `pump(durée)` ne démonte pas la fenêtre

## Lancer et vérifier

- **Assets binaires** (images, polices, fichiers de `assets/`) : le hot reload et le hot restart ne relisent pas toujours le fichier (cache par chemin). Dès qu'une modification touche un asset binaire, me prévenir dans la même réponse qu'il faut **arrêter complètement l'app puis relancer `flutter run`**, avant que je teste.
- **Vérifier sur le web** : `flutter run -d chrome --release`. En debug, le chargeur DDC demande des milliers de scripts à la fois : Chrome en refuse (`ERR_INSUFFICIENT_RESOURCES`), d'où des `Library not defined` et un `main()` qui plante, sans rapport avec le code ; une erreur absente de cette console ne prouve donc rien
- **Vérification visuelle par l'agent** (calage, parcours d'écran) : la faire soi-même plutôt que de me demander des captures. Lancer `flutter run -d web-server --release --web-port <port libre>` en arrière-plan et ouvrir la page dans le navigateur d'aperçu partagé, au format téléphone (ex. Pixel 7) : je vois ce que l'agent fait.
  - L'arbre d'accessibilité de Flutter web est vide : taper par coordonnées lues sur la capture.
  - Release = pas de hot reload : arrêter et relancer le serveur après chaque modification. L'arrêt de la tâche ne tue pas toujours le `dartvm` qui tient le port : vérifier le port et arrêter le processus.
  - Pour arriver directement sur l'écran à vérifier : un `--dart-define` temporaire lu dans `main()`, retiré avant le commit.
  - En fin de vérification : arrêter le serveur et fermer l'onglet.
- **APK Android release** : avant de le diffuser, l'installer sur un émulateur (`adb install -r`) et lancer l'app. La réduction R8, active seulement en release, casse parfois une dépendance native au démarrage, alors que `flutter run` en debug et `flutter test` passent. Crash : lire `adb logcat -d -b crash`, puis `build/app/outputs/mapping/release/usage.txt` (ce que R8 a supprimé). Correctif : une règle `-keep` dans `android/app/proguard-rules.pro`, que Flutter lit automatiquement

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
