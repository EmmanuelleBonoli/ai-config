"""Tests de generate_image.py — API simulée, aucun appel réseau ni payant.

Lancement (descriptions affichées avec -v) :
    python -m unittest discover -v -s tooling/claude/skills/generer-image
"""

from __future__ import annotations

import base64
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from PIL import Image

import generate_image as gi

# ---


def png_bytes(size: tuple[int, int] = (10, 10), color: tuple[int, ...] = (255, 0, 0, 255)) -> bytes:
    """Fabrique un PNG en mémoire."""
    buffer = io.BytesIO()
    Image.new("RGBA", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


def api_response_with_image(data: bytes) -> dict:
    """Réponse de l'API contenant une image."""
    encoded = base64.b64encode(data).decode("ascii")
    return {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": encoded}}]}}]}


def square_remover(position: tuple[int, int], noise_pixel: tuple[int, int] | None = None) -> gi.Remover:
    """Faux détoureur : un carré opaque 4x4 à `position`, plus un pixel de bruit optionnel."""
    def remove(image: Image.Image) -> Image.Image:
        result = Image.new("RGBA", image.size, (0, 0, 0, 0))
        result.paste(Image.new("RGBA", (4, 4), (0, 255, 0, 255)), position)
        if noise_pixel:
            result.putpixel(noise_pixel, (255, 255, 255, 12))
        return result
    return remove


def ring_remover(hole_alpha: int, open_to_edge: bool = False) -> gi.Remover:
    """Faux détoureur : anneau opaque 6x6 en (2, 2), centre 2x2 d'opacité `hole_alpha`.

    Avec `open_to_edge`, une brèche relie le centre à l'extérieur.
    """
    def remove(image: Image.Image) -> Image.Image:
        result = Image.new("RGBA", image.size, (0, 0, 0, 0))
        result.paste(Image.new("RGBA", (6, 6), (0, 0, 0, 255)), (2, 2))
        result.paste(Image.new("RGBA", (2, 2), (60, 60, 60, hole_alpha)), (4, 4))
        if open_to_edge:
            result.paste(Image.new("RGBA", (2, 2), (0, 0, 0, 0)), (4, 2))
        return result
    return remove


def http_error(code: int, message: str = "boom") -> urllib.error.HTTPError:
    """Erreur HTTP au format de l'API Gemini."""
    body = io.BytesIO(json.dumps({"error": {"message": message}}).encode())
    return urllib.error.HTTPError("url", code, "reason", {}, body)


class FakeHttpResponse(io.BytesIO):
    """Réponse de urlopen utilisable comme gestionnaire de contexte."""

    def __enter__(self) -> "FakeHttpResponse":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def json_response(data: object) -> FakeHttpResponse:
    """Réponse HTTP dont le corps est `data` en JSON."""
    return FakeHttpResponse(json.dumps(data).encode("utf-8"))


# ---


class BuildPayloadTest(unittest.TestCase):

    def test_places_references_before_text(self) -> None:
        """doit placer les images de référence avant le texte"""
        # Arrange
        with tempfile.TemporaryDirectory() as tmp:
            reference = Path(tmp) / "ref.png"
            reference.write_bytes(png_bytes())
            # Act
            payload = gi.build_payload("un renard", [reference], None, None)
        # Assert
        parts = payload["contents"][0]["parts"]
        self.assertEqual(parts[0]["inline_data"]["mime_type"], "image/png")
        self.assertEqual(parts[1], {"text": "un renard"})

    def test_omits_image_config_without_aspect_or_size(self) -> None:
        """doit omettre imageConfig sans format ni taille"""
        # Arrange / Act
        payload = gi.build_payload("x", [], None, None)
        # Assert
        self.assertNotIn("imageConfig", payload["generationConfig"])
        self.assertEqual(payload["generationConfig"]["responseModalities"], ["IMAGE"])

    def test_sends_aspect_and_size_when_requested(self) -> None:
        """doit transmettre format et taille s'ils sont demandés"""
        # Arrange / Act
        payload = gi.build_payload("x", [], "16:9", "2K")
        # Assert
        self.assertEqual(payload["generationConfig"]["imageConfig"],
                         {"aspectRatio": "16:9", "imageSize": "2K"})


class ExtractImageBytesTest(unittest.TestCase):

    def test_returns_first_image_bytes(self) -> None:
        """doit renvoyer les octets de la première image"""
        # Arrange
        data = png_bytes()
        # Act
        result = gi.extract_image_bytes(api_response_with_image(data))
        # Assert
        self.assertEqual(result, data)

    def test_reports_text_and_reason_without_image(self) -> None:
        """doit remonter le texte et la raison si aucune image n'est renvoyée"""
        # Arrange
        response = {"candidates": [{"finishReason": "SAFETY",
                                    "content": {"parts": [{"text": "je ne peux pas"}]}}]}
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "SAFETY.*je ne peux pas"):
            gi.extract_image_bytes(response)

    def test_reports_blocked_prompt(self) -> None:
        """doit signaler un prompt bloqué"""
        # Arrange
        response = {"promptFeedback": {"blockReason": "PROHIBITED_CONTENT"}}
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "PROHIBITED_CONTENT"):
            gi.extract_image_bytes(response)

    def test_rejects_invalid_base64(self) -> None:
        """doit lever une erreur lisible si l'image est mal encodée"""
        # Arrange
        response = {"candidates": [{"content": {"parts": [{"inlineData": {"data": "@@@"}}]}}]}
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "mal encodée"):
            gi.extract_image_bytes(response)


class CallApiTest(unittest.TestCase):

    def test_sends_key_in_header_not_in_url(self) -> None:
        """doit envoyer la clé en en-tête et jamais dans l'URL"""
        # Arrange
        with mock.patch("urllib.request.urlopen", return_value=json_response({"ok": True})) as urlopen:
            # Act
            result = gi.call_api("modele-x", {"a": 1}, "cle-secrete")
        # Assert
        request = urlopen.call_args.args[0]
        self.assertEqual(result, {"ok": True})
        self.assertEqual(request.get_header("X-goog-api-key"), "cle-secrete")
        self.assertNotIn("cle-secrete", request.full_url)
        self.assertIn("models/modele-x:generateContent", request.full_url)

    def test_translates_429_to_quota_message(self) -> None:
        """doit traduire une erreur 429 en message de quota ou de crédits"""
        # Arrange
        with mock.patch("urllib.request.urlopen", side_effect=http_error(429, "Resource exhausted")):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "HTTP 429.*crédits.*Resource exhausted"):
                gi.call_api("m", {}, "k")

    def test_lists_available_image_models_on_404(self) -> None:
        """doit lister les modèles d'image disponibles si le modèle est introuvable"""
        # Arrange
        models = {"models": [{"name": "models/gemini-9-image",
                              "supportedGenerationMethods": ["generateContent"]}]}
        responses = [http_error(404, "not found"), json_response(models)]
        with mock.patch("urllib.request.urlopen", side_effect=responses):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "(?s)HTTP 404.*introuvable.*gemini-9-image"):
                gi.call_api("ancien-modele", {}, "k")

    def test_keeps_404_error_when_listing_fails(self) -> None:
        """doit garder l'erreur 404 d'origine si la liste des modèles échoue"""
        # Arrange
        responses = [http_error(404, "not found"), urllib.error.URLError("réseau coupé")]
        with mock.patch("urllib.request.urlopen", side_effect=responses):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "(?s)HTTP 404.*liste indisponible"):
                gi.call_api("ancien-modele", {}, "k")

    def test_translates_timeout(self) -> None:
        """doit traduire un délai dépassé en message lisible"""
        # Arrange
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError()):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "Pas de réponse"):
                gi.call_api("m", {}, "k")

    def test_translates_unreadable_json(self) -> None:
        """doit traduire une réponse JSON illisible en message lisible"""
        # Arrange
        with mock.patch("urllib.request.urlopen", return_value=FakeHttpResponse(b"<html>")):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "illisible"):
                gi.call_api("m", {}, "k")


class ListImageModelsTest(unittest.TestCase):

    def test_keeps_only_generate_content_image_models(self) -> None:
        """doit ne garder que les modèles d'image compatibles generateContent"""
        # Arrange : Imagen contient « image » mais passe par une autre méthode
        models = {"models": [
            {"name": "models/gemini-3.1-flash-image", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/imagen-4.0-generate", "supportedGenerationMethods": ["predict"]},
            {"name": "models/gemini-3-pro", "supportedGenerationMethods": ["generateContent"]},
        ]}
        with mock.patch("urllib.request.urlopen", return_value=json_response(models)):
            # Act
            names = gi.list_image_models("k")
        # Assert
        self.assertEqual(names, ["gemini-3.1-flash-image"])


class PostProcessTest(unittest.TestCase):

    def test_crops_to_opaque_area_after_removal(self) -> None:
        """doit recadrer sur la zone opaque après détourage"""
        # Arrange / Act
        image = gi.post_process(png_bytes((10, 10)), True, None, remover=square_remover((3, 3)))
        # Assert
        self.assertEqual(image.size, (4, 4))

    def test_keeps_canvas_when_requested(self) -> None:
        """doit garder la toile entière avec keep_canvas"""
        # Arrange / Act
        image = gi.post_process(png_bytes((10, 10)), True, None, keep_canvas=True,
                                remover=square_remover((3, 3)))
        # Assert
        self.assertEqual(image.size, (10, 10))

    def test_ignores_near_transparent_residue(self) -> None:
        """doit ignorer les résidus quasi transparents du détourage"""
        # Arrange : rembg laisse des pixels presque invisibles loin du sujet
        remover = square_remover((5, 5), noise_pixel=(0, 0))
        # Act
        image = gi.post_process(png_bytes((10, 10)), True, None, remover=remover)
        # Assert
        self.assertEqual(image.size, (4, 4))

    def test_restores_original_color_of_near_opaque_pixels(self) -> None:
        """doit rendre opaques les pixels presque pleins avec leur couleur d'origine"""
        # Arrange : rembg laisse l'intérieur à 252 et assombrit sa couleur
        def remover(image: Image.Image) -> Image.Image:
            return Image.new("RGBA", image.size, (40, 0, 0, 252))
        # Act
        image = gi.post_process(png_bytes((4, 4), (255, 0, 0, 255)), True, None,
                                remover=remover)
        # Assert
        self.assertEqual(image.getpixel((1, 1)), (255, 0, 0, 255))

    def test_fills_enclosed_transparent_area_when_requested(self) -> None:
        """doit rendre opaque une zone translucide enfermée avec fill_holes"""
        # Arrange : reflet blanc rendu translucide et grisé par rembg
        source = png_bytes((10, 10), (255, 255, 255, 255))
        # Act
        image = gi.post_process(source, True, None, keep_canvas=True, fill_holes=True,
                                remover=ring_remover(hole_alpha=120))
        # Assert
        self.assertEqual(image.getpixel((4, 4)), (255, 255, 255, 255))

    def test_keeps_enclosed_transparent_area_by_default(self) -> None:
        """ne doit pas boucher une zone enfermée sans fill_holes"""
        # Arrange / Act
        image = gi.post_process(png_bytes((10, 10)), True, None, keep_canvas=True,
                                remover=ring_remover(hole_alpha=120))
        # Assert
        self.assertEqual(image.getpixel((4, 4))[3], 120)

    def test_keeps_area_open_to_outside_with_fill_holes(self) -> None:
        """ne doit pas boucher une zone reliée à l'extérieur avec fill_holes"""
        # Arrange / Act
        image = gi.post_process(png_bytes((10, 10)), True, None, keep_canvas=True,
                                fill_holes=True,
                                remover=ring_remover(hole_alpha=120, open_to_edge=True))
        # Assert
        self.assertEqual(image.getpixel((4, 4))[3], 120)

    def test_uses_commercially_licensed_model(self) -> None:
        """doit détourer avec le modèle sous licence commerciale"""
        # Arrange : le défaut de rembg (BRIA) est non commercial
        with mock.patch.object(gi, "_remove_background",
                               side_effect=lambda image, model: image) as remove:
            # Act
            gi.post_process(png_bytes(), True, None)
        # Assert
        self.assertEqual(remove.call_args.args[1], "isnet-general-use")

    def test_resizes_keeping_proportions(self) -> None:
        """doit redimensionner en gardant les proportions"""
        # Arrange / Act
        image = gi.post_process(png_bytes((200, 100)), False, 50)
        # Assert
        self.assertEqual(image.size, (50, 25))

    def test_does_not_remove_background_without_option(self) -> None:
        """ne doit pas détourer sans l'option"""
        # Arrange
        remover = mock.Mock()
        # Act
        gi.post_process(png_bytes(), False, None, remover=remover)
        # Assert
        remover.assert_not_called()

    def test_rejects_non_image_bytes(self) -> None:
        """doit lever une erreur lisible si l'API renvoie autre chose qu'une image"""
        # Arrange / Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "pas une image"):
            gi.post_process(b"pas une image", False, None)


class ReadApiKeyTest(unittest.TestCase):

    def test_fails_without_key(self) -> None:
        """doit refuser si la clé est absente"""
        # Arrange
        with mock.patch.dict(os.environ, {gi.API_KEY_ENV: "  "}):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, gi.API_KEY_ENV):
                gi.read_api_key()

    def test_returns_trimmed_key(self) -> None:
        """doit renvoyer la clé sans espaces"""
        # Arrange
        with mock.patch.dict(os.environ, {gi.API_KEY_ENV: " k \n"}):
            # Act
            api_key = gi.read_api_key()
        # Assert
        self.assertEqual(api_key, "k")


class ValidateArgsTest(unittest.TestCase):

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.out = str(self.dir / "a.png")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def reference(self, name: str = "r.png") -> str:
        """Crée un fichier de référence et renvoie son chemin."""
        path = self.dir / name
        path.write_bytes(png_bytes())
        return str(path)

    def test_refuses_to_overwrite_without_force(self) -> None:
        """doit refuser d'écraser un fichier existant sans --force"""
        # Arrange
        Path(self.out).write_bytes(png_bytes())
        args = gi.parse_args(["--prompt", "x", "--out", self.out])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "--force"):
            gi.validate_args(args)

    def test_allows_overwrite_with_force(self) -> None:
        """doit accepter d'écraser avec --force"""
        # Arrange
        Path(self.out).write_bytes(png_bytes())
        args = gi.parse_args(["--prompt", "x", "--out", self.out, "--force"])
        # Act / Assert : aucune exception
        gi.validate_args(args)

    def test_refuses_non_png_output(self) -> None:
        """doit refuser une sortie qui n'est pas un .png"""
        # Arrange
        args = gi.parse_args(["--prompt", "x", "--out", str(self.dir / "a.jpg")])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, ".png"):
            gi.validate_args(args)

    def test_refuses_fill_holes_without_remove_bg(self) -> None:
        """doit refuser --fill-holes sans --remove-bg"""
        # Arrange
        args = gi.parse_args(["--prompt", "x", "--out", self.out, "--fill-holes"])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "--remove-bg"):
            gi.validate_args(args)

    def test_refuses_too_many_references(self) -> None:
        """doit refuser plus de références que le maximum"""
        # Arrange
        ref = self.reference()
        refs = [arg for _ in range(gi.MAX_REFERENCES + 1) for arg in ("--ref", ref)]
        args = gi.parse_args(["--prompt", "x", "--out", self.out, *refs])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "au maximum"):
            gi.validate_args(args)

    def test_refuses_missing_reference(self) -> None:
        """doit refuser une référence introuvable"""
        # Arrange
        args = gi.parse_args(["--prompt", "x", "--out", self.out,
                              "--ref", str(self.dir / "absente.png")])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "introuvable"):
            gi.validate_args(args)

    def test_refuses_non_image_reference(self) -> None:
        """doit refuser une référence qui n'est pas une image (elle part chez Google)"""
        # Arrange
        secret = self.dir / ".env"
        secret.write_text("API_KEY=secret", encoding="utf-8")
        args = gi.parse_args(["--prompt", "x", "--out", self.out, "--ref", str(secret)])
        # Act / Assert
        with self.assertRaisesRegex(gi.GenerationError, "pas une image"):
            gi.validate_args(args)

    def test_accepts_smallest_size(self) -> None:
        """doit accepter la taille 512, la moins chère"""
        # Arrange / Act
        args = gi.parse_args(["--prompt", "x", "--out", self.out, "--size", "512"])
        # Assert
        self.assertEqual(args.size, "512")


class RunTest(unittest.TestCase):

    def test_writes_png_and_returns_summary(self) -> None:
        """doit écrire le PNG et renvoyer un résumé"""
        # Arrange
        response = api_response_with_image(png_bytes((40, 20)))
        response["usageMetadata"] = {"totalTokenCount": 1300}
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {gi.API_KEY_ENV: "k"}), \
                mock.patch.object(gi, "call_api", return_value=response):
            out = Path(tmp) / "sous" / "dossier" / "a.png"
            # Act
            summary = gi.run(["--prompt", "x", "--out", str(out), "--width", "20"])
            # Assert
            self.assertTrue(out.is_file())
            self.assertEqual((summary["width"], summary["height"]), (20, 10))
            self.assertEqual(summary["usage"], {"totalTokenCount": 1300})

    def test_does_not_call_api_when_validation_fails(self) -> None:
        """ne doit pas appeler l'API si la validation échoue"""
        # Arrange : garde du coût — aucune requête payante sur des arguments invalides
        with mock.patch.dict(os.environ, {gi.API_KEY_ENV: "k"}), \
                mock.patch.object(gi, "call_api") as call_api:
            # Act / Assert
            with self.assertRaises(gi.GenerationError):
                gi.run(["--prompt", "x", "--out", "a.jpg"])
            call_api.assert_not_called()

    def test_translates_write_failure(self) -> None:
        """doit traduire un échec d'écriture en message lisible"""
        # Arrange
        response = api_response_with_image(png_bytes())
        with mock.patch.dict(os.environ, {gi.API_KEY_ENV: "k"}), \
                mock.patch.object(gi, "call_api", return_value=response), \
                mock.patch.object(Image.Image, "save", side_effect=PermissionError("refusé")):
            # Act / Assert
            with self.assertRaisesRegex(gi.GenerationError, "Écriture impossible"):
                gi.run(["--prompt", "x", "--out", str(Path(tempfile.gettempdir()) / "wr_absent.png")])


if __name__ == "__main__":
    unittest.main()
