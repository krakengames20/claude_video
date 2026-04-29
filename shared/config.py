"""
config.py
---------
Production Lexicon / Index

Central registry of named style keywords, shot type templates, character
descriptions, location descriptions, and reference image paths. Both
Nano Banana (image) and Veo 3.1 (video) scripts import from here to
auto-augment prompts during generation.

HOW TO USE THIS FILE:
  Run the /setup skill to have Claude guide you through filling this in.
  Or edit manually: replace every TODO block with your project's content.
  The helper functions at the bottom are reusable — don't modify those.

Sections:
    STYLES          - named style keyword -> full description
    NEGATIVE_GLOBAL - terms appended to every negative prompt
    SHOT_TYPES      - camera/composition presets
    CHARACTERS      - canonical character descriptions + ref image paths
    LOCATIONS       - canonical location descriptions + ref image paths
"""

from pathlib import Path

# ── Project Defaults ─────────────────────────────────────────────────────────
# Change these once here — both Nano Banana and Veo scripts read from config.

ASPECT_RATIO = "16:9"   # "16:9" or "9:16"
RESOLUTION = "720p"     # "720p" or "1080p"

# ── Style Keywords ────────────────────────────────────────────────────────────
# Named style terms that expand to full descriptions when referenced in prompts.
# TODO: Replace with your project's visual style vocabulary.
# Each key maps to a phrase appended to every generated prompt.

STYLES = {
    "core_style": (
        # TODO: describe your rendering technique and aesthetic,
        # e.g. "oil painting, impasto texture, expressive brushwork"
        "TODO: your core art style description"
    ),
    "palette": (
        # TODO: describe your color palette,
        # e.g. "deep teals and warm ambers, high contrast, desaturated shadows"
        "TODO: your color palette description"
    ),
    "lighting": (
        # TODO: describe your lighting approach,
        # e.g. "soft directional daylight, long shadows, golden hour warmth"
        "TODO: your lighting description"
    ),
}

NEGATIVE_GLOBAL = (
    # TODO: list rendering styles you want to exclude from every image,
    # e.g. "photorealistic, CGI, cartoon, anime, watercolor"
    "TODO: global negative style terms"
)


# ── Shot Type Templates ───────────────────────────────────────────────────────
# Camera/composition presets. Add or remove entries to match your style guide.
# TODO: Replace with your project's shot types from STYLESHEET.md.

SHOT_TYPES = {
    "wide_establishing": {
        "angle": "eye level or slightly elevated",
        "lens": "35mm standard lens, natural human perspective",
        "composition": (
            "balanced framing at rule of thirds, human figures for scale, "
            "emphasize mood over technical accuracy"
        ),
        "purpose": "atmospheric establishing shots, narrative context",
    },
    "close_up": {
        "angle": "eye level",
        "lens": "85mm lens for compression",
        "composition": (
            "tight framing on face or key object, shallow depth of field, "
            "emotional intimacy"
        ),
        "purpose": "emotional beats, reactions, detail emphasis",
    },
    # TODO: add more shot types as needed
}


# ── Characters ────────────────────────────────────────────────────────────────
# Canonical character descriptions. "description" is the locked text used
# verbatim in prompts. "reference_image" is the generated portrait path
# under work/frames/refs/.
# TODO: Replace with your project's characters. Use one entry per character.

CHARACTERS = {
    # "char_hero": {
    #     "name": "Hero Name",
    #     "description": (
    #         "a [age]-year-old [build] with [skin tone], [hair], [eyes], "
    #         "wearing [signature outfit]"
    #     ),
    #     "accent_colors": "TODO: character's signature colors",
    #     "input_reference": "input/characters/HeroName/hero_reference.jpg",
    #     "reference_image": "work/frames/refs/char_hero.png",
    # },
}


# ── Locations ─────────────────────────────────────────────────────────────────
# Canonical location descriptions and reference images.
# TODO: Replace with your project's locations. Use one entry per location.

LOCATIONS = {
    # "location_main": {
    #     "name": "Location Name",
    #     "description": (
    #         "TODO: visual description of the location's architecture, "
    #         "atmosphere, and defining features"
    #     ),
    #     "accent_colors": "TODO: location's dominant colors",
    #     "reference_images": {
    #         "cinematic": "input/locations/LocationName/cinematic_001.jpg",
    #         "tactical": "input/locations/LocationName/tactical_001.jpg",
    #     },
    # },
}


# ── Helper Functions ──────────────────────────────────────────────────────────
# Reusable across projects. Do not modify.

def style_prompt(keys: list[str] | None = None) -> str:
    """Build a style prompt string from named style keys.

    If keys is None, returns all defined styles joined.
    Pass specific keys to pick only what you need.
    """
    if keys is None:
        keys = list(STYLES.keys())
    parts = [STYLES[k] for k in keys if k in STYLES]
    return ". ".join(parts)


def negative_prompt(shot_negative: str = "") -> str:
    """Merge a shot-level negative prompt with the global anti-drift terms."""
    parts = [p for p in [shot_negative, NEGATIVE_GLOBAL] if p]
    return ", ".join(parts)


def character(char_id: str) -> dict | None:
    """Look up a character by ID. Returns the full dict or None."""
    return CHARACTERS.get(char_id)


def location(loc_id: str) -> dict | None:
    """Look up a location by ID. Returns the full dict or None."""
    return LOCATIONS.get(loc_id)


def character_ref_image(char_id: str) -> Path | None:
    """Return the reference image Path for a character, or None."""
    ch = CHARACTERS.get(char_id)
    if ch and ch.get("reference_image"):
        p = Path(ch["reference_image"])
        return p if p.exists() else None
    return None


def location_ref_image(loc_id: str, view: str = "cinematic") -> Path | None:
    """Return the reference image Path for a location view, or None."""
    loc = LOCATIONS.get(loc_id)
    if loc and loc.get("reference_images"):
        path_str = loc["reference_images"].get(view)
        if path_str:
            p = Path(path_str)
            return p if p.exists() else None
    return None


def augment_prompt(prompt: str, style_keys: list[str] | None = None) -> str:
    """Auto-augment a prompt with style terms from the config.

    Skips augmentation if STYLES still contain TODO placeholders.
    """
    suffix = style_prompt(style_keys)
    if not suffix or "TODO" in suffix:
        return prompt
    first_style_key = list(STYLES.keys())[0] if STYLES else ""
    if first_style_key and STYLES.get(first_style_key, "")[:20].lower() in prompt.lower():
        return prompt
    return prompt.rstrip(".") + ". " + suffix + "."
