---
name: generer-image
description: "Générer une image PNG (asset de jeu, icône, illustration, décor, variante d'un personnage) via l'API Gemini (Nano Banana), avec détourage et redimensionnement. À utiliser de soi-même quand une tâche a besoin d'un visuel qui n'existe pas encore dans le projet, ou quand l'utilisatrice demande une image. Payant à l'usage : toujours montrer le résultat avant de l'intégrer."
---

Génère une image via `generate_image.py` (dans le dossier de ce skill). Chaque
appel est **facturé** (crédits prépayés, sans renouvellement) : générer peu,
viser juste, et toujours faire valider.

## Quand l'utiliser

- Une tâche a besoin d'un visuel absent du projet (icône, illustration d'écran
  vide, objet de boutique, décor, variante d'un personnage) : le proposer, ou
  le générer directement si la tâche en dépend clairement.
- L'utilisatrice demande une image.
- Pas pour remplacer un asset existant sans qu'elle l'ait demandé.

## Processus

### 1. Préparer

- Lire la section « Images générées » du `CLAUDE.md`/`AGENTS.md` du projet :
  style graphique, images de référence, dossier de sortie. Sans section, déduire
  le style de 2 ou 3 assets existants (les lire) et le faire valider avant de
  générer.
- Choisir 1 à 3 images de **référence** parmi les assets existants : c'est ce
  qui garde la cohérence de style, bien plus que le texte.
- Rédiger le prompt **en anglais** (meilleur rendu) : sujet, pose, style du
  projet, cadrage. Pour un asset à détourer, demander « isolated on a plain
  white background, no shadow, no text » et passer `--remove-bg`.
- Géométrie précise (perspective, profondeur, élément à poser sur un décor
  existant) : le texte seul ne la fixe pas. Dessiner un croquis à plat
  (formes et couleurs unies, aux bonnes proportions), le passer en **premier**
  `--ref`, avant les références de style, et demander de le suivre fidèlement.

### 2. Générer

```bash
python "C:/Users/ebono/Desktop/CodePerso/ai-config/tooling/claude/skills/generer-image/generate_image.py" \
  --prompt "..." --out "<projet>/assets/images/<dossier>/<nom>.png" \
  --ref "<asset de référence>.png" --remove-bg --width 512
```

| Option | Rôle |
|---|---|
| `--ref` | Image de référence (répétable, 6 max) |
| `--model` | Voir tableau ci-dessous (défaut : Nano Banana 2) |
| `--aspect` | `1:1`, `16:9`, `9:16`, `3:4`… (fonds d'écran : celui de l'écran) |
| `--size` | `512` (Nano Banana 2 seulement, le moins cher), `1K`, `2K`, `4K` (modèles 3.x seulement) |
| `--remove-bg` | Détourage local (rembg) + recadrage sur le contenu |
| `--keep-canvas` | Avec `--remove-bg` : garder la toile entière (asset à superposer à un autre de même taille) |
| `--fill-holes` | Avec `--remove-bg` : rendre opaques les zones enfermées dans le sujet (reflet blanc devenu gris translucide) ; bouche aussi les vrais trous (anse, anneau), donc seulement si le sujet n'en a pas |
| `--width` | Largeur finale en px, proportions gardées |
| `--force` | Écraser un fichier existant (seulement si demandé) |

| Modèle | Usage | Coût indicatif (1K) |
|---|---|---|
| `gemini-3.1-flash-lite-image` | Brouillon, test de prompt (moins fidèle avec plusieurs références : 1 seule) | le moins cher |
| `gemini-3.1-flash-image` | Défaut | ~0,07 $ |
| `gemini-3-pro-image` | Image importante, texte dans l'image | ~0,13 $ et plus |

Le script lit la clé dans `GEMINI_API_KEY` (variable d'environnement
utilisateur). Il affiche un résumé JSON (chemin, taille, tokens consommés).

Variable absente (nouvelle machine) : demander la clé à l'utilisatrice par un
moyen sécurisé, jamais dans le chat, puis la poser au niveau utilisateur :
`[Environment]::SetEnvironmentVariable('GEMINI_API_KEY', '<clé>', 'User')`
(PowerShell). Les terminaux déjà ouverts ne la voient pas : la relire avec
`[Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')`.

### Plusieurs images d'un même style : une planche

Plusieurs icônes ou objets d'une même série se génèrent **ensemble sur une
planche** : un seul appel au lieu de N, et un style plus homogène.

- Prompt : grille régulière (ex. « a 4x3 grid of separate icons »), une
  image par case, centrée, grande marge entre les cases, fond blanc uni,
  aucun texte ni numéro ; puis le contenu case par case, ligne par ligne
  (« row 1, left: … »). `--aspect` à la forme de la grille, `--size 2K`
  (une case de 3 × 3 en 2K fait environ 680 px).
- Proposer **deux variantes** de planche (prompts différents : formes,
  couleurs, volume), pas une seule : l'utilisatrice veut choisir, image par
  image si besoin (« le cœur de a, la pièce de b »). Viser un rendu vif
  (contour épais, volume, couleurs franches) : une version pâle et plate,
  même dans le bon style, paraît fade.
- Générer la planche **sans** `--remove-bg`, la montrer et la faire valider.
- Découper avec `split_sheet.py` (même dossier) :

```bash
python "C:/Users/ebono/Desktop/CodePerso/ai-config/tooling/claude/skills/generer-image/split_sheet.py" \
  --sheet planche.png --grid 4x3 --names heart,coin,-,star,... \
  --out-dir "<projet>/assets/images/icons" --max-side 512 [--fill-holes coin] [--force]
```

  Un nom `-` ignore la case ; si la liste commence par `-`, écrire
  `--names=-,…` (sinon pris pour une option). `--fill-holes` pour les
  reflets blancs devenus translucides, jamais pour une icône à vrai trou
  (anse, panneau d'interdiction). Le résumé JSON liste les fichiers et les
  avertissements (case vide, icône qui déborde sur sa voisine) : relire les
  images concernées.
- Une image ratée sur une planche validée : la régénérer seule, avec la
  planche en `--ref`, plutôt que de refaire la planche.

### 3. Montrer et faire valider

- Lire l'image générée pour la vérifier soi-même (style, détourage propre,
  pas de texte parasite), puis l'afficher à l'utilisatrice avec son chemin.
- **Ne rien intégrer au code avant sa validation.** Image refusée : la
  supprimer.
- Un asset binaire ajouté ou remplacé impose un arrêt complet de l'app puis
  une relance (le rechargement à chaud ne relit pas toujours le fichier) : le
  dire.

## Garde-fous

- **3 générations au plus par demande** sans redemander (essais ratés
  compris). Au-delà, montrer où on en est et demander s'il faut continuer.
- Jamais de génération en boucle, en lot ou « pour voir » sans besoin réel.
- Ne jamais afficher, journaliser ni passer la clé en argument.
- Erreurs :
  - `HTTP 429` : quota ou crédits épuisés → s'arrêter et prévenir, ne pas
    réessayer ;
  - `HTTP 403` : clé invalide ou API non activée → prévenir ;
  - « Aucune image renvoyée » (filtre de sécurité) : reformuler une fois, puis
    prévenir ;
  - `HTTP 404` (modèle introuvable, les noms changent) : le message liste
    les modèles d'image disponibles ; relancer une fois avec l'équivalent le
    plus proche et le signaler à l'utilisatrice.
- Dépendances : `python -m pip install --user pillow "rembg[cpu]"` (le
  premier détourage télécharge un modèle d'environ 170 Mo).
- Détourage : le script impose IS-Net (Apache 2.0). Ne jamais revenir au
  modèle par défaut de rembg (BRIA RMBG 2.0, licence non commerciale).
