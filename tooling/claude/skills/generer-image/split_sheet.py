"""Découpe une planche d'images générées (grille régulière) en fichiers séparés.

Générer plusieurs icônes sur une seule planche coûte moins cher et donne un
style plus homogène que des générations séparées. Ce script détoure la planche
entière, rattache chaque élément à la case qui contient son centre, puis
recadre, redimensionne et enregistre chaque case sous son nom.

Usage :
    python split_sheet.py --sheet planche.png --grid 3x3 \
        --names heart,coin,star,-,chest,... --out-dir assets/images/icons \
        [--max-side 512] [--fill-holes coin,star] [--no-remove-bg] [--force]

Un nom « - » ignore la case. Les débordements (élément qui empiète sur une
case voisine) et les cases vides sont signalés dans le résumé JSON : à
vérifier à l'œil avant d'intégrer.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import numpy as np
    from PIL import Image, UnidentifiedImageError
    from scipy import ndimage
except ImportError:
    # numpy et scipy arrivent avec rembg, déjà requis par le détourage.
    sys.exit('ERREUR : dépendances absentes : python -m pip install --user pillow "rembg[cpu]"')

import generate_image as gi

# ---

SKIP_NAME = "-"
# Part de la surface d'une case en dessous de laquelle un élément détaché est
# du bruit de détourage (les étincelles voulues sont bien plus grandes).
DEFAULT_MIN_AREA_RATIO = 0.0005
# Part de la surface d'un élément tolérée hors de sa case avant de signaler un
# débordement : l'anti-crénelage du contour dépasse souvent de quelques pixels.
OVERFLOW_TOLERANCE = 0.02


class SplitError(Exception):
    """Erreur présentable telle quelle à l'utilisateur (message en français)."""


@dataclass(frozen=True)
class Grid:
    """Grille régulière de `columns` × `rows` cases."""

    columns: int
    rows: int

    @property
    def cell_count(self) -> int:
        """Nombre total de cases."""
        return self.columns * self.rows

    def cell_box(self, index: int, size: tuple[int, int]) -> tuple[int, int, int, int]:
        """Rectangle (gauche, haut, droite, bas) de la case `index`, lue ligne par ligne."""
        width, height = size
        column, row = index % self.columns, index // self.columns
        return (column * width // self.columns, row * height // self.rows,
                (column + 1) * width // self.columns, (row + 1) * height // self.rows)

    def cell_of(self, x: float, y: float, size: tuple[int, int]) -> int:
        """Index de la case qui contient le point (x, y)."""
        width, height = size
        column = min(self.columns - 1, int(x * self.columns / width))
        row = min(self.rows - 1, int(y * self.rows / height))
        return row * self.columns + column


def parse_grid(text: str) -> Grid:
    """Lit une grille au format « COLONNESxLIGNES » (ex. 4x3)."""
    try:
        columns, rows = (int(part) for part in text.lower().split("x"))
    except ValueError as error:
        raise SplitError(f"Grille invalide « {text} » (attendu : 4x3).") from error
    if columns <= 0 or rows <= 0:
        raise SplitError("La grille doit avoir au moins une case.")
    return Grid(columns, rows)


# ---


def split_sheet(sheet: Image.Image, grid: Grid, names: list[str],
                fill_holes: set[str] | None = None, max_side: int | None = None,
                min_area_ratio: float = DEFAULT_MIN_AREA_RATIO,
                original: Image.Image | None = None,
                ) -> tuple[dict[str, Image.Image], list[str]]:
    """Découpe une planche déjà détourée (canal alpha) en une image par case nommée.

    Renvoie les images par nom et la liste des avertissements (débordement,
    case vide). Un élément est rattaché à la case qui contient son centre de
    masse, pas découpé au bord de la case : une icône qui dépasse un peu
    reste entière. `original` (planche avant détourage) fournit la couleur
    des zones bouchées par `fill_holes`.
    """
    if len(names) != grid.cell_count:
        raise SplitError(f"{len(names)} noms pour {grid.cell_count} cases.")
    fill_holes = fill_holes or set()
    alpha = np.asarray(sheet.getchannel("A")) > 0
    labels, count = ndimage.label(alpha, structure=np.ones((3, 3), dtype=int))
    cell_area = sheet.width * sheet.height / grid.cell_count
    masks = [np.zeros_like(alpha) for _ in range(grid.cell_count)]
    warnings: list[str] = []

    for label, center in zip(range(1, count + 1),
                             ndimage.center_of_mass(alpha, labels, range(1, count + 1))):
        component = labels == label
        area = int(component.sum())
        if area < cell_area * min_area_ratio:
            continue
        cell = grid.cell_of(center[1], center[0], sheet.size)
        masks[cell] |= component
        outside = area - _area_inside(component, grid.cell_box(cell, sheet.size))
        if outside > area * OVERFLOW_TOLERANCE and names[cell] != SKIP_NAME:
            warnings.append(f"{names[cell]} : déborde sur une case voisine "
                            f"({outside * 100 // area} % hors de sa case)")

    images: dict[str, Image.Image] = {}
    for cell, name in enumerate(names):
        if name == SKIP_NAME:
            continue
        if not masks[cell].any():
            warnings.append(f"{name} : case vide")
            continue
        images[name] = _extract(sheet, masks[cell], max_side,
                                (original or sheet) if name in fill_holes else None)
    return images, warnings


def _area_inside(component: np.ndarray, box: tuple[int, int, int, int]) -> int:
    """Nombre de pixels de `component` situés dans le rectangle `box`."""
    left, top, right, bottom = box
    return int(component[top:bottom, left:right].sum())


def _extract(sheet: Image.Image, mask: np.ndarray, max_side: int | None,
             fill_source: Image.Image | None) -> Image.Image:
    """Isole les éléments de `mask`, recadre sur eux et redimensionne.

    Avec `fill_source`, les zones enfermées sont rendues opaques avec ses
    couleurs : celles de la planche détourée sont assombries par rembg (un
    reflet blanc y devient gris foncé).
    """
    image = sheet.copy()
    keep = Image.fromarray((mask * 255).astype(np.uint8), mode="L")
    # Efface les voisins qui débordent dans le rectangle de cette case.
    image.putalpha(Image.composite(sheet.getchannel("A"), Image.new("L", sheet.size, 0), keep))
    box = keep.getbbox()
    image = image.crop(box)
    if fill_source is not None:
        opaque = fill_source.crop(box).convert("RGBA")
        opaque.putalpha(255)
        image = Image.composite(opaque, image, gi._enclosed_mask(image))
    if max_side and max(image.size) > max_side:
        ratio = max_side / max(image.size)
        image = image.resize((max(1, round(image.width * ratio)),
                              max(1, round(image.height * ratio))), Image.LANCZOS)
    return image


# ---


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Lit les arguments de la ligne de commande."""
    parser = argparse.ArgumentParser(description="Découpe une planche d'images en fichiers.")
    parser.add_argument("--sheet", required=True, type=Path)
    parser.add_argument("--grid", required=True, help="COLONNESxLIGNES, ex. 4x3")
    parser.add_argument("--names", required=True,
                        help="noms séparés par des virgules, ligne par ligne ; « - » ignore la case")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--max-side", type=int, help="plus grand côté final, en px")
    parser.add_argument("--fill-holes", default="",
                        help="noms des images dont les zones enfermées sont rendues opaques")
    parser.add_argument("--no-remove-bg", action="store_true",
                        help="planche déjà transparente : ne pas détourer")
    parser.add_argument("--force", action="store_true",
                        help="écraser les fichiers existants")
    return parser.parse_args(argv)


def _split_names(text: str) -> list[str]:
    """Liste de noms séparés par des virgules, espaces retirés."""
    return [name.strip() for name in text.split(",") if name.strip()]


def run(argv: list[str], remover: gi.Remover | None = None) -> dict[str, Any]:
    """Enchaîne lecture, détourage, découpe et écriture ; renvoie le résumé."""
    args = parse_args(argv)
    grid = parse_grid(args.grid)
    names = _split_names(args.names)
    targets = [args.out_dir / f"{name}.png" for name in names if name != SKIP_NAME]
    # Vérifié avant le détourage, qui prend plusieurs secondes.
    existing = [str(path) for path in targets if path.exists()]
    if existing and not args.force:
        raise SplitError(f"Fichiers existants (ajouter --force) : {', '.join(existing)}")
    if args.max_side is not None and args.max_side <= 0:
        raise SplitError("--max-side doit être positif.")
    try:
        sheet = Image.open(args.sheet).convert("RGBA")
    except (OSError, UnidentifiedImageError) as error:
        raise SplitError(f"Planche illisible : {args.sheet} ({error})") from error
    original = sheet
    if not args.no_remove_bg:
        cutout = (remover or gi._default_remover)(sheet.copy())
        sheet = gi._clean_alpha(cutout, sheet, fill_holes=False)

    images, warnings = split_sheet(sheet, grid, names, set(_split_names(args.fill_holes)),
                                   args.max_side, original=original)
    try:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        for name, image in images.items():
            image.save(args.out_dir / f"{name}.png", format="PNG", optimize=True)
    except OSError as error:
        raise SplitError(f"Écriture impossible dans {args.out_dir} : {error}") from error
    return {
        "files": {name: list(image.size) for name, image in images.items()},
        "warnings": warnings,
    }


def main() -> int:
    """Point d'entrée : affiche un résumé JSON, ou l'erreur sur stderr."""
    try:
        summary = run(sys.argv[1:])
    except (SplitError, gi.GenerationError) as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
