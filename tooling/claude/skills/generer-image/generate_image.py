"""Génère une image PNG via l'API Gemini (Nano Banana), avec détourage et
redimensionnement optionnels.

Usage :
    python generate_image.py --prompt "..." --out assets/images/x.png \
        [--ref ref1.png --ref ref2.png] [--model ...] [--aspect 1:1] \
        [--size 1K] [--remove-bg [--keep-canvas] [--fill-holes]] [--width 512] [--force]

La clé est lue dans la variable d'environnement GEMINI_API_KEY, jamais en
argument : un argument finit dans l'historique du terminal et les journaux.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import io
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

try:
    from PIL import Image, ImageDraw, UnidentifiedImageError
except ImportError:
    # Sans Pillow, rien ne peut fonctionner : message actionnable plutôt
    # qu'une trace Python brute.
    sys.exit('ERREUR : Pillow absent : python -m pip install --user pillow')

# ---

DEFAULT_MODEL = "gemini-3.1-flash-image"
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
API_KEY_ENV = "GEMINI_API_KEY"
# "512" est le format le moins cher, accepté par Nano Banana 2 seulement.
IMAGE_SIZES = ["512", "1K", "2K", "4K"]
# Au-delà, le coût et le temps de réponse montent sans gain net de cohérence.
MAX_REFERENCES = 6
REQUEST_TIMEOUT_SECONDS = 180
LIST_TIMEOUT_SECONDS = 20
# Modèle de détourage explicite : le défaut de rembg (BRIA RMBG 2.0) est sous
# licence non commerciale, inutilisable pour des assets d'un produit publié.
# IS-Net est sous Apache 2.0.
DEFAULT_BG_MODEL = "isnet-general-use"
# Opacité (0-255) en dessous de laquelle un pixel détouré est du bruit.
ALPHA_NOISE_THRESHOLD = 30
# Opacité (0-255) au-dessus de laquelle un pixel détouré est plein : rembg
# laisse l'intérieur du sujet à 250-254, ce qui le rend à peine translucide.
ALPHA_OPAQUE_THRESHOLD = 250

Remover = Callable[[Image.Image], Image.Image]


class GenerationError(Exception):
    """Erreur présentable telle quelle à l'utilisateur (message en français)."""


# ---


def image_mime_type(path: Path) -> str | None:
    """Renvoie le type MIME du fichier s'il s'agit d'une image, sinon None."""
    mime_type = mimetypes.guess_type(path.name)[0]
    return mime_type if mime_type and mime_type.startswith("image/") else None


def build_payload(prompt: str, references: list[Path], aspect: str | None,
                  size: str | None) -> dict[str, Any]:
    """Construit le corps de la requête generateContent.

    Les images de référence passent avant le texte : le modèle s'en sert de
    modèle de style ou de personnage pour le prompt qui suit.
    """
    parts: list[dict[str, Any]] = []
    for reference in references:
        mime_type = image_mime_type(reference) or "image/png"
        data = base64.b64encode(reference.read_bytes()).decode("ascii")
        parts.append({"inline_data": {"mime_type": mime_type, "data": data}})
    parts.append({"text": prompt})

    image_config: dict[str, str] = {}
    if aspect:
        image_config["aspectRatio"] = aspect
    # imageSize n'est accepté que par les modèles 3.x : ne l'envoyer que si demandé.
    if size:
        image_config["imageSize"] = size

    generation_config: dict[str, Any] = {"responseModalities": ["IMAGE"]}
    if image_config:
        generation_config["imageConfig"] = image_config
    return {"contents": [{"parts": parts}], "generationConfig": generation_config}


def extract_image_bytes(response: dict[str, Any]) -> bytes:
    """Extrait la première image de la réponse, ou lève GenerationError.

    Sans image, le modèle a refusé (filtre de sécurité) ou répondu en texte :
    on remonte ce texte pour que l'agent puisse reformuler le prompt.
    """
    candidates = response.get("candidates") or []
    texts: list[str] = []
    for candidate in candidates:
        for part in (candidate.get("content") or {}).get("parts") or []:
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                return _decode_base64(inline["data"])
            if part.get("text"):
                texts.append(part["text"])
    reason = candidates[0].get("finishReason") if candidates else None
    block = (response.get("promptFeedback") or {}).get("blockReason")
    details = " | ".join(filter(None, [block, reason, *texts])) or "réponse vide"
    raise GenerationError(f"Aucune image renvoyée par le modèle : {details}")


def _decode_base64(data: str) -> bytes:
    """Décode l'image base64 renvoyée par l'API."""
    try:
        return base64.b64decode(data, validate=True)
    except binascii.Error as error:
        raise GenerationError(f"Image mal encodée dans la réponse : {error}") from error


# ---


def call_api(model: str, payload: dict[str, Any], api_key: str) -> dict[str, Any]:
    """Appelle l'API Gemini et renvoie la réponse JSON décodée.

    Sur un modèle introuvable (404), la liste des modèles d'image disponibles
    est ajoutée au message : leurs noms changent souvent.
    """
    request = urllib.request.Request(
        f"{API_BASE_URL}/{model}:generateContent",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        message = _describe_http_error(error)
        if error.code == 404:
            message += f"\nModèles d'image disponibles : {_describe_image_models(api_key)}"
        raise GenerationError(message) from error
    except urllib.error.URLError as error:
        raise GenerationError(f"API injoignable : {error.reason}") from error
    except TimeoutError as error:
        raise GenerationError(
            f"Pas de réponse de l'API en {REQUEST_TIMEOUT_SECONDS} s") from error
    except ValueError as error:
        raise GenerationError(f"Réponse de l'API illisible : {error}") from error


def list_image_models(api_key: str) -> list[str]:
    """Liste les modèles de génération d'image accessibles avec la clé (appel gratuit)."""
    request = urllib.request.Request(
        f"{API_BASE_URL}?pageSize=200", headers={"x-goog-api-key": api_key})
    with urllib.request.urlopen(request, timeout=LIST_TIMEOUT_SECONDS) as response:
        models = json.loads(response.read().decode("utf-8")).get("models") or []
    # Les modèles Imagen contiennent aussi « image » mais n'acceptent pas
    # generateContent : ils ne remplaceraient pas le modèle demandé.
    return [
        model.get("name", "").removeprefix("models/") for model in models
        if "image" in model.get("name", "")
        and "generateContent" in (model.get("supportedGenerationMethods") or [])
    ]


def _describe_image_models(api_key: str) -> str:
    """Liste des modèles d'image en texte ; un échec n'empêche pas de rapporter l'erreur d'origine."""
    try:
        return ", ".join(list_image_models(api_key)) or "aucun"
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        return f"liste indisponible ({error})"


def _describe_http_error(error: urllib.error.HTTPError) -> str:
    """Traduit une erreur HTTP de l'API en message actionnable."""
    try:
        message = json.loads(error.read().decode("utf-8"))["error"]["message"]
    except (ValueError, KeyError, TypeError):
        message = error.reason
    hints = {
        400: "requête refusée (format ou taille non supportés par ce modèle ?)",
        403: "clé invalide ou API non activée sur le projet",
        404: "modèle introuvable (nom changé ?)",
        429: "quota atteint ou crédits épuisés (facturation à vérifier)",
    }
    hint = hints.get(error.code, "erreur de l'API")
    return f"HTTP {error.code} — {hint} : {message}"


# ---


def post_process(image_bytes: bytes, remove_bg: bool, width: int | None,
                 keep_canvas: bool = False, fill_holes: bool = False,
                 remover: Remover | None = None) -> Image.Image:
    """Détoure, recadre sur le contenu et redimensionne l'image générée.

    `remover` est injectable pour les tests (rembg télécharge un modèle de
    ~170 Mo au premier appel).
    """
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    except UnidentifiedImageError as error:
        raise GenerationError("L'API a renvoyé un fichier qui n'est pas une image.") from error
    if remove_bg:
        cutout = (remover or _default_remover)(image.copy())
        image = _clean_alpha(cutout, image, fill_holes)
        # Recadrage sur la zone opaque : un asset détouré garde sinon les
        # marges de la toile, ce qui fausse son placement dans le jeu.
        bounding_box = image.getchannel("A").getbbox()
        if bounding_box and not keep_canvas:
            image = image.crop(bounding_box)
    if width and width != image.width:
        height = max(1, round(image.height * width / image.width))
        image = image.resize((width, height), Image.LANCZOS)
    return image


def _clean_alpha(cutout: Image.Image, original: Image.Image,
                 fill_holes: bool) -> Image.Image:
    """Nettoie la transparence laissée par rembg.

    - Pixels presque invisibles autour du sujet : effacés (ils forment un
      voile et élargiraient le recadrage).
    - Pixels presque pleins : rendus opaques. rembg assombrit leur couleur
      en proportion de leur transparence ; on reprend donc celle de l'image
      d'origine, la seule exacte.
    - Avec `fill_holes` : zones transparentes enfermées dans le sujet
      rendues opaques (voir `_enclosed_mask`).
    """
    opaque = original.copy()
    opaque.putalpha(255)
    alpha = cutout.getchannel("A").point(
        lambda value: 0 if value <= ALPHA_NOISE_THRESHOLD else value)
    cutout.putalpha(alpha)
    near_opaque = alpha.point(
        lambda value: 255 if value >= ALPHA_OPAQUE_THRESHOLD else 0)
    cutout = Image.composite(opaque, cutout, near_opaque)
    if fill_holes:
        cutout = Image.composite(opaque, cutout, _enclosed_mask(cutout))
    return cutout


def _enclosed_mask(image: Image.Image) -> Image.Image:
    """Masque des pixels non opaques qu'aucun chemin ne relie au bord.

    rembg rend translucides (donc grisés) les reflets blancs entourés d'un
    contour. Option à la demande : un vrai trou (anse, anneau) n'est pas
    distinguable d'un reflet et serait bouché aussi.
    """
    width, height = image.size
    # Cadre d'un pixel : le remplissage part de l'extérieur même quand le
    # sujet touche le bord de la toile.
    mask = Image.new("L", (width + 2, height + 2), 255)
    mask.paste(image.getchannel("A").point(
        lambda value: 0 if value == 255 else 255), (1, 1))
    ImageDraw.floodfill(mask, (0, 0), 0)
    # Ce qui reste à 255 n'a pas été atteint depuis l'extérieur.
    return mask.crop((1, 1, width + 1, height + 1))


def _default_remover(image: Image.Image) -> Image.Image:
    """Détoureur par défaut : rembg avec le modèle sous licence commerciale."""
    return _remove_background(image, DEFAULT_BG_MODEL)


def _remove_background(image: Image.Image, model_name: str) -> Image.Image:
    """Retire le fond avec rembg (import paresseux : dépendance lourde)."""
    try:
        from rembg import new_session, remove
    except ImportError as error:
        raise GenerationError(
            'rembg absent : python -m pip install --user "rembg[cpu]"') from error
    return remove(image, session=new_session(model_name))


# ---


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Lit les arguments de la ligne de commande."""
    parser = argparse.ArgumentParser(description="Génère une image via l'API Gemini.")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--ref", action="append", default=[], type=Path)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--aspect", help="ex. 1:1, 16:9, 9:16")
    parser.add_argument("--size", choices=IMAGE_SIZES)
    parser.add_argument("--remove-bg", action="store_true")
    parser.add_argument("--keep-canvas", action="store_true",
                        help="après détourage, garder la toile entière au lieu de recadrer")
    parser.add_argument("--fill-holes", action="store_true",
                        help="après détourage, rendre opaques les zones transparentes "
                             "enfermées dans le sujet (reflets) ; bouche aussi les vrais trous")
    parser.add_argument("--width", type=int)
    parser.add_argument("--force", action="store_true",
                        help="écraser le fichier de sortie s'il existe")
    return parser.parse_args(argv)


def read_api_key() -> str:
    """Lit la clé API dans l'environnement, ou lève GenerationError."""
    api_key = os.environ.get(API_KEY_ENV, "").strip()
    if not api_key:
        raise GenerationError(f"Variable d'environnement {API_KEY_ENV} absente.")
    return api_key


def validate_args(args: argparse.Namespace) -> None:
    """Vérifie les arguments avant tout appel payant."""
    if args.out.suffix.lower() != ".png":
        raise GenerationError("La sortie doit être un fichier .png.")
    # Protège les assets existants : une génération ratée ne doit rien écraser.
    if args.out.exists() and not args.force:
        raise GenerationError(f"{args.out} existe déjà (ajouter --force pour l'écraser).")
    if len(args.ref) > MAX_REFERENCES:
        raise GenerationError(f"{MAX_REFERENCES} images de référence au maximum.")
    missing = [str(ref) for ref in args.ref if not ref.is_file()]
    if missing:
        raise GenerationError(f"Référence introuvable : {', '.join(missing)}")
    # Les références partent chez Google : refuser tout ce qui n'est pas une
    # image (un .env passé par erreur, par exemple).
    not_images = [str(ref) for ref in args.ref if image_mime_type(ref) is None]
    if not_images:
        raise GenerationError(f"Référence qui n'est pas une image : {', '.join(not_images)}")
    if args.fill_holes and not args.remove_bg:
        raise GenerationError("--fill-holes s'utilise avec --remove-bg.")
    if args.width is not None and args.width <= 0:
        raise GenerationError("--width doit être positif.")


def run(argv: list[str]) -> dict[str, Any]:
    """Enchaîne validation, génération, post-traitement et écriture."""
    args = parse_args(argv)
    api_key = read_api_key()
    validate_args(args)
    payload = build_payload(args.prompt, args.ref, args.aspect, args.size)
    response = call_api(args.model, payload, api_key)
    image = post_process(extract_image_bytes(response), args.remove_bg, args.width,
                         keep_canvas=args.keep_canvas, fill_holes=args.fill_holes)
    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        image.save(args.out, format="PNG", optimize=True)
    except OSError as error:
        raise GenerationError(f"Écriture impossible de {args.out} : {error}") from error
    return {
        "out": str(args.out),
        "width": image.width,
        "height": image.height,
        "model": args.model,
        "usage": response.get("usageMetadata"),
    }


def main() -> int:
    """Point d'entrée : affiche un résumé JSON, ou l'erreur sur stderr."""
    try:
        summary = run(sys.argv[1:])
    except GenerationError as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
