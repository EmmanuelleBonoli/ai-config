"""Tests de split_sheet.py — planches synthétiques, aucun détourage réel.

Lancement (descriptions affichées avec -v) :
    python -m unittest discover -v -s tooling/claude/skills/generer-image
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

import split_sheet as ss

# ---

CELL = 100


def sheet_with(squares: list[tuple[int, int, int]], size: tuple[int, int] = (200, 200)) -> Image.Image:
    """Planche transparente portant des carrés opaques (x, y, côté)."""
    sheet = Image.new("RGBA", size, (0, 0, 0, 0))
    for x, y, side in squares:
        sheet.paste(Image.new("RGBA", (side, side), (200, 50, 50, 255)), (x, y))
    return sheet


def identity_remover(image: Image.Image) -> Image.Image:
    """Faux détoureur : la planche est déjà transparente."""
    return image


class GridTest(unittest.TestCase):

    def test_lit_une_grille_colonnes_x_lignes(self) -> None:
        # Arrange / Act
        grid = ss.parse_grid("4x3")
        # Assert
        self.assertEqual((grid.columns, grid.rows, grid.cell_count), (4, 3, 12))

    def test_refuse_une_grille_mal_formee(self) -> None:
        # Arrange / Act / Assert
        with self.assertRaises(ss.SplitError):
            ss.parse_grid("4 par 3")

    def test_numerote_les_cases_ligne_par_ligne(self) -> None:
        # Arrange
        grid = ss.Grid(2, 2)
        # Act
        cell = grid.cell_of(150, 50, (200, 200))
        # Assert
        self.assertEqual(cell, 1)


class SplitTest(unittest.TestCase):

    def test_doit_produire_une_image_recadree_par_case_nommee(self) -> None:
        # Arrange
        sheet = sheet_with([(10, 10, 40), (120, 20, 30), (20, 130, 50), (140, 140, 20)])
        # Act
        images, warnings = ss.split_sheet(sheet, ss.Grid(2, 2), ["a", "b", "c", "d"])
        # Assert
        self.assertEqual({name: image.size for name, image in images.items()},
                         {"a": (40, 40), "b": (30, 30), "c": (50, 50), "d": (20, 20)})
        self.assertEqual(warnings, [])

    def test_doit_ignorer_une_case_nommee_tiret(self) -> None:
        # Arrange
        sheet = sheet_with([(10, 10, 40), (120, 20, 30)], size=(200, 100))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "-"])
        # Assert
        self.assertEqual(list(images), ["a"])

    def test_doit_signaler_une_case_vide(self) -> None:
        # Arrange
        sheet = sheet_with([(10, 10, 40)], size=(200, 100))
        # Act
        images, warnings = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "b"])
        # Assert
        self.assertEqual(list(images), ["a"])
        self.assertEqual(warnings, ["b : case vide"])

    def test_doit_garder_entiere_une_icone_qui_deborde_et_le_signaler(self) -> None:
        # Arrange : carré de 60 px centré à x=80, dont 40 px dans la case de droite
        sheet = sheet_with([(50, 20, 60)], size=(200, 100))
        # Act
        images, warnings = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "b"])
        # Assert
        self.assertEqual(images["a"].size, (60, 60))
        self.assertEqual(len(warnings), 2)
        self.assertTrue(warnings[0].startswith("a : déborde"))

    def test_doit_rattacher_un_element_detache_a_la_case_de_son_centre(self) -> None:
        # Arrange : une icône et une étincelle séparée dans la même case
        sheet = sheet_with([(10, 40, 40), (70, 5, 10)], size=(200, 100))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "-"])
        # Assert : le recadrage englobe les deux
        self.assertEqual(images["a"].size, (70, 75))

    def test_doit_ignorer_le_bruit_de_detourage(self) -> None:
        # Arrange : un pixel isolé, sous le seuil de surface
        sheet = sheet_with([(10, 10, 40), (90, 90, 1)], size=(200, 100))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "-"])
        # Assert
        self.assertEqual(images["a"].size, (40, 40))

    def test_doit_effacer_le_voisin_qui_entre_dans_le_cadre(self) -> None:
        # Arrange : « a » = carré + étincelle (cadre x 10-70, y 10-90) ; la
        # barre bleue de « b » (centre x 107) entre dans ce cadre sans le toucher
        sheet = sheet_with([(10, 10, 20), (60, 80, 10)], size=(200, 100))
        sheet.paste(Image.new("RGBA", (125, 20), (0, 0, 255, 255)), (45, 40))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "b"])
        # Assert : aucun pixel bleu dans « a »
        self.assertEqual(images["a"].size, (60, 80))
        colors = {color for _, color in images["a"].getcolors() if color[3] > 0}
        self.assertEqual(colors, {(200, 50, 50, 255)})

    def test_doit_boucher_un_trou_avec_la_couleur_d_origine(self) -> None:
        # Arrange : anneau opaque dont le centre a été rendu translucide et
        # assombri par le détourage ; l'original y est blanc
        original = Image.new("RGBA", (200, 100), (255, 255, 255, 255))
        original.paste(Image.new("RGBA", (40, 40), (200, 50, 50, 255)), (10, 10))
        original.paste(Image.new("RGBA", (10, 10), (255, 255, 255, 255)), (25, 25))
        sheet = sheet_with([(10, 10, 40)], size=(200, 100))
        sheet.paste(Image.new("RGBA", (10, 10), (60, 60, 60, 120)), (25, 25))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "-"],
                                   fill_holes={"a"}, original=original)
        # Assert
        self.assertEqual(images["a"].getpixel((20, 20)), (255, 255, 255, 255))

    def test_doit_reduire_au_plus_grand_cote_demande(self) -> None:
        # Arrange
        sheet = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        sheet.paste(Image.new("RGBA", (80, 40), (0, 0, 0, 255)), (10, 30))
        # Act
        images, _ = ss.split_sheet(sheet, ss.Grid(2, 1), ["a", "-"], max_side=40)
        # Assert
        self.assertEqual(images["a"].size, (40, 20))

    def test_doit_refuser_un_nombre_de_noms_different_des_cases(self) -> None:
        # Arrange / Act / Assert
        with self.assertRaises(ss.SplitError):
            ss.split_sheet(sheet_with([]), ss.Grid(2, 2), ["a", "b", "c"])


class RunTest(unittest.TestCase):

    def setUp(self) -> None:
        self.directory = Path(tempfile.mkdtemp())
        self.sheet_path = self.directory / "planche.png"
        sheet_with([(10, 10, 40), (120, 20, 30)], size=(200, 100)).save(self.sheet_path)
        self.out_dir = self.directory / "out"

    def _args(self, *extra: str) -> list[str]:
        return ["--sheet", str(self.sheet_path), "--grid", "2x1", "--names", "a, b",
                "--out-dir", str(self.out_dir), *extra]

    def test_doit_ecrire_un_fichier_par_nom(self) -> None:
        # Arrange / Act
        summary = ss.run(self._args(), remover=identity_remover)
        # Assert
        self.assertEqual(summary["files"], {"a": [40, 40], "b": [30, 30]})
        self.assertTrue((self.out_dir / "a.png").is_file())
        self.assertTrue((self.out_dir / "b.png").is_file())

    def test_doit_refuser_d_ecraser_sans_force(self) -> None:
        # Arrange
        self.out_dir.mkdir()
        (self.out_dir / "a.png").write_bytes(b"ancien")
        # Act / Assert
        with self.assertRaises(ss.SplitError):
            ss.run(self._args(), remover=identity_remover)
        self.assertEqual((self.out_dir / "a.png").read_bytes(), b"ancien")

    def test_doit_ecraser_avec_force(self) -> None:
        # Arrange
        self.out_dir.mkdir()
        (self.out_dir / "a.png").write_bytes(b"ancien")
        # Act
        ss.run(self._args("--force"), remover=identity_remover)
        # Assert
        with Image.open(self.out_dir / "a.png") as written:
            self.assertEqual(written.size, (40, 40))

    def test_ne_doit_pas_detourer_avec_no_remove_bg(self) -> None:
        # Arrange
        def failing_remover(image: Image.Image) -> Image.Image:
            raise AssertionError("détourage appelé")
        # Act
        summary = ss.run(self._args("--no-remove-bg"), remover=failing_remover)
        # Assert
        self.assertEqual(len(summary["files"]), 2)


if __name__ == "__main__":
    unittest.main()
