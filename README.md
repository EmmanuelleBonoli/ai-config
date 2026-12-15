# ai-config — socle commun pour les agents IA

Règles de travail et hooks de garde partagés par tous mes projets, rédigés
sans dépendre d'un outil d'IA. Si je change d'outil, je garde ce dépôt et je
ne refais que le branchement.

## Contenu

| Chemin | Rôle |
|---|---|
| `AGENTS.md` | Point d'entrée : profil, stacks, conventions, comportement attendu |
| `rules/git-conventions.md` | Conventional Commits, branches, relecture obligatoire, workflow de commit |
| `rules/workflow-developpement.md` | Workflow ticket (Trello ou `.scratch/`) → plan → code → relecture → commit |
| `rules/accessibilite.md` | Accessibilité de toute UI (lecteur d'écran, zones de tap, contraste, police, animations), vérifiée par la relecture |
| `rules/stacks/<techno>.md` | Règles propres à une techno (ex. `flutter.md`), importées seulement par les projets concernés pour ne pas tout charger partout |
| `templates/CLAUDE.md` | Modèle de `CLAUDE.md`/`AGENTS.md` pour un nouveau projet (imports de stacks, `staging` oui/non, sections à remplir) |
| `tooling/hooks/guard-commands.js` | Bloque `git push`, `sed -i` et l'attribution IA (règles passées en arguments) |
| `tooling/claude/skills/` | Skills Claude Code : `/planifier` (ticket → plan), `/coder` (plan → code + tests), `/relire` (relecture Règles + Ticket), `/pr` (commit unique → PR), `generer-image` (PNG via l'API Gemini, payant à l'usage, clé dans `GEMINI_API_KEY`) — spécifiques à Claude, rangés ici pour être versionnés |

Tests des hooks : `node --test tooling/hooks/guard-commands.test.js`

Tests du skill `generer-image` (API simulée) : `python -m unittest discover -v -s tooling/claude/skills/generer-image`

Ce qui est propre à un projet reste dans le dépôt du projet (son `CLAUDE.md`
ou `AGENTS.md`), pas ici.

## Branchement

Les outils ne lisent pas `AGENTS.md` au-dessus de la racine git d'un projet :
chaque outil se branche via son fichier de configuration global.

### Claude Code

- `~/.claude/CLAUDE.md` importe le socle :
  ```
  @C:/Users/ebono/Desktop/CodePerso/ai-config/AGENTS.md
  ```
  Les `@rules/...` d'`AGENTS.md` sont résolus relativement à ce fichier.
- Hooks `PreToolUse` (matcher `Bash|PowerShell`) :
  - global, `~/.claude/settings.json` (les trois règles valent pour tous les projets) :
    `node "C:/Users/ebono/Desktop/CodePerso/ai-config/tooling/hooks/guard-commands.js" no-ai-attribution no-push no-sed-inplace`
  - une règle propre à un projet s'active dans son `.claude/settings.local.json`,
    avec la même commande et seulement les règles en plus
- Skills : chaque dossier de `tooling/claude/skills/` est relié par une
  jonction Windows dans `~/.claude/skills/` (pas besoin de droits admin). Une
  jonction par skill, car `~/.claude/skills/` contient aussi des dossiers gérés
  par Claude (`synced/`, `.trash/`) :
  ```powershell
  foreach ($s in 'planifier','relire','coder','pr','generer-image') {
    New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\$s" -Target "C:\Users\ebono\Desktop\CodePerso\ai-config\tooling\claude\skills\$s"
  }
  ```
  Pour retirer une jonction sans toucher à la cible : `cmd /c rmdir <lien>`
  (jamais `Remove-Item -Recurse`, qui peut vider la cible).
- Vérifier après modification : nouvelle session, puis `/memory`.

### Autres outils (non branchés pour l'instant)

- **Codex** : `~/.codex/AGENTS.md` (lien symbolique ou copie de `AGENTS.md`).
  Les `@rules/...` n'y sont pas importés automatiquement : y référencer les
  fichiers ou les fusionner.
- **Autres agents** : chercher leur fichier d'instructions global et y faire
  pointer ce dépôt.

## Nouveau projet

Copier `templates/CLAUDE.md` à la racine du projet, garder les imports
`rules/stacks/` de sa techno, indiquer s'il a une branche `staging`, puis
remplir les sections.

## Ajouter une règle

- En fin de chaque tâche, les agents font un bilan : si une règle commune est
  apparue ou a changé, ils éditent ce dépôt et proposent le commit (voir
  « Évolution des règles » dans `AGENTS.md`).
- Règle de travail : l'écrire dans `AGENTS.md` ou dans `rules/`, en parlant de
  « l'agent », jamais d'un outil précis. Règle propre à une techno :
  `rules/stacks/<techno>.md`, à importer depuis le `CLAUDE.md`/`AGENTS.md` des
  projets de cette techno.
- Garde automatique : ajouter une entrée dans `RULES` de `guard-commands.js`
  et son cas de test, puis l'activer dans le fichier de réglages concerné.
