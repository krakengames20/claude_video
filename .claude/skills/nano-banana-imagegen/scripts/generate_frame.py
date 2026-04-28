"""
generate_frame.py
-----------------
Generate a single storyboard frame using Gemini 2.5 Flash Image (Nano Banana).

Usage:
    python generate_frame.py \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --out work/frames/shot_01_first.png

Or, for a character reference image (no shot context, just a character entry):
    python generate_frame.py \
        --character-id char_001 \
        --shot-list work/shot_list.json \
        --out work/frames/refs/char_001.png

Requires: GEMINI_API_KEY in the environment.
Install: pip install google-genai
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

_root = Path(__file__).resolve().parent
while not (_root / "CLAUDE.md").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root / "shared"))
import config as cfg

load_dotenv()

MODEL = "gemini-3-pro-image-preview"


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    project = os.environ.get("GCLOUD_PROJECT", "kraken-4aa67")
    location = os.environ.get("GCLOUD_LOCATION", "global")
    return genai.Client(vertexai=True, project=project, location=location)


def build_shot_prompt(shot: dict, style_bible: dict) -> str:
    """
    Assemble a prompt string from a shot JSON entry.
    Order: shot size + angle → subject → action → context → style/ambiance.
    Inherits style_bible fields for global consistency.
    """
    cine = shot.get("cinematography", {})
    shot_size = cine.get("shot_size", "medium shot")
    angle = cine.get("angle", "eye level")
    lens = cine.get("lens_focus", "")

    parts = [f"{shot_size} at {angle}"]
    if lens:
        parts[0] += f", {lens}"
    parts[0] += " of"

    parts.append(shot.get("subject", ""))
    parts.append(shot.get("action", ""))
    parts.append(shot.get("context", ""))

    # Style: prefer shot-level, fall back to global bible
    style = shot.get("style_ambiance") or ". ".join(
        v for v in [
            style_bible.get("lighting_rules", ""),
            style_bible.get("color_palette", ""),
            style_bible.get("visual_style", ""),
        ] if v
    )
    if style:
        parts.append(style)

    prompt = ". ".join(p for p in parts if p) + "."
    prompt += " " + style_bible.get("visual_style", "Cinematic illustration.")
    return prompt


def build_character_prompt(character: dict, style_bible: dict) -> str:
    """Portrait-style reference image for a character_bible entry."""
    desc = character.get("description", "")
    style = ". ".join(
        v for v in [
            style_bible.get("lighting_rules", ""),
            style_bible.get("visual_style", ""),
        ] if v
    )
    return (
        f"Full-body reference portrait, neutral standing pose, front-facing, eye level, "
        f"of {desc}. Plain grey studio backdrop. {style}. "
        f"Clear facial detail, sharp focus, even lighting for identity reference. "
        f"Cinematic illustration, hand-painted digital art style."
    )


def save_prompt(out_path: Path, prompt: str, mode: str) -> None:
    """Save the prompt to a .txt file alongside the output image."""
    txt_path = out_path.with_suffix(".txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"mode: {mode}\n")
        f.write(f"---\n")
        f.write(f"PROMPT:\n{prompt}\n")
    print(f"[nano-banana] prompt saved {txt_path}")


def generate(prompt: str, out_path: Path, reference_images: list[Path] | None = None,
             aspect_ratio: str = "16:9") -> None:
    """Call Nano Banana Pro and save the returned image.

    If reference_images are provided, they are sent as multi-modal input
    alongside the text prompt. This lets the model match the visual style
    and/or character appearance of the reference images.
    """
    client = get_client()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Build multi-modal content: reference images first, then text prompt
    parts = []
    if reference_images:
        for img_path in reference_images:
            mime = "image/png" if img_path.suffix.lower() == ".png" else "image/jpeg"
            parts.append(types.Part.from_bytes(data=img_path.read_bytes(), mime_type=mime))
    parts.append(types.Part.from_text(text=prompt))

    response = client.models.generate_content(
        model=MODEL,
        contents=[types.Content(role="user", parts=parts)],
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"],
            image_config=types.ImageConfig(aspect_ratio=aspect_ratio),
        ),
    )

    saved = False
    if not response.parts:
        sys.exit("ERROR: no response from Nano Banana (empty parts — may be a safety filter).")
    for part in response.parts:
        if part.text is not None:
            print(f"[nano-banana:text] {part.text}")
        elif part.inline_data is not None:
            img = part.as_image()
            img.save(str(out_path))
            print(f"[nano-banana] saved {out_path}")
            saved = True
            break

    if not saved:
        sys.exit("ERROR: no image returned from Nano Banana.")


def load_shot_list(path: Path) -> dict:
    with open(path) as f:
        return json.load(f)


def resolve_shot_character_refs(shot: dict, character_bible: list) -> list[Path]:
    """Find character reference image paths for characters appearing in a shot.

    Looks up character IDs referenced in the shot's subject field against the
    character_bible entries that have a reference_image_path.
    """
    refs = []
    subject = shot.get("subject", "").lower()
    for char in character_bible:
        ref_path = char.get("reference_image_path", "")
        if not ref_path:
            continue
        p = Path(ref_path)
        if not p.exists():
            continue
        # Match if the character's description appears in the shot subject
        desc_snippet = char.get("description", "")[:40].lower()
        if desc_snippet and desc_snippet in subject:
            refs.append(p)
    return refs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot-list", required=True, help="Path to shot_list.json")
    ap.add_argument("--shot-id", help="Shot ID to generate a frame for")
    ap.add_argument("--character-id", help="Character ID for a reference portrait")
    ap.add_argument("--out", required=True, help="Output PNG path")
    ap.add_argument("--prompt-override", help="Use this prompt verbatim (skip builder)")
    ap.add_argument("--style-ref", action="append", default=[],
                    help="Path to a style reference image (can be repeated)")
    ap.add_argument("--char-ref", action="append", default=[],
                    help="Path to a character reference image (can be repeated)")
    ap.add_argument("--no-auto-char-refs", action="store_true",
                    help="Disable automatic character ref resolution from shot subject")
    args = ap.parse_args()

    if not (args.shot_id or args.character_id or args.prompt_override):
        sys.exit("ERROR: pass one of --shot-id, --character-id, or --prompt-override.")

    data = load_shot_list(Path(args.shot_list))
    style_bible = data.get("project", {}).get("style_bible", {})
    character_bible = data.get("project", {}).get("character_bible", [])

    # Collect style reference images from CLI and/or project config
    ref_images = [Path(p) for p in args.style_ref]
    project_style_ref = data.get("project", {}).get("style_reference_image")
    if project_style_ref and not ref_images:
        ref_images = [Path(project_style_ref)]

    # Collect character reference images
    char_refs = [Path(p) for p in args.char_ref]

    if args.prompt_override:
        prompt = args.prompt_override
    elif args.character_id:
        character = next(
            (c for c in character_bible if c["id"] == args.character_id),
            None,
        )
        if not character:
            sys.exit(f"ERROR: character_id '{args.character_id}' not found.")
        prompt = build_character_prompt(character, style_bible)
    else:
        shot = next((s for s in data["shots"] if s["id"] == args.shot_id), None)
        if not shot:
            sys.exit(f"ERROR: shot_id '{args.shot_id}' not found.")
        prompt = build_shot_prompt(shot, style_bible)

        # Auto-resolve character refs from the shot's subject if not provided
        if not char_refs and not args.no_auto_char_refs:
            char_refs = resolve_shot_character_refs(shot, character_bible)

    # Build the prompt prefix based on what references we have
    if ref_images or char_refs:
        prefix_parts = []
        if ref_images:
            prefix_parts.append(
                "Match the visual style, texture, and rendering technique of the "
                "style reference image(s). Keep the same painterly quality, color "
                "grading, and level of detail."
            )
        if char_refs:
            prefix_parts.append(
                "The character reference image(s) show the exact appearance of the "
                "characters in this scene. Preserve their face, build, skin tone, "
                "hair, and clothing exactly as shown in the reference portraits."
            )
        prompt = " ".join(prefix_parts) + " " + prompt

    # Combine all reference images: style refs first, then character refs
    all_refs = ref_images + char_refs

    # Auto-augment with style terms from config.py
    prompt = cfg.augment_prompt(prompt)

    print(f"[nano-banana] prompt: {prompt}")
    if ref_images:
        print(f"[nano-banana] style refs: {[str(p) for p in ref_images]}")
    if char_refs:
        print(f"[nano-banana] char refs: {[str(p) for p in char_refs]}")

    out = Path(args.out)
    mode = "character" if args.character_id else "shot"
    generate(prompt, out, reference_images=all_refs if all_refs else None,
             aspect_ratio=cfg.ASPECT_RATIO)
    save_prompt(out, prompt, mode)


if __name__ == "__main__":
    main()
