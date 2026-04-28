"""
config.py
---------
Production Lexicon / Index

Central registry of named style keywords, shot type templates, character
descriptions, location descriptions, and reference image paths. Both
Nano Banana (image) and Veo 3.1 (video) scripts import from here to
auto-augment prompts during generation.

Customize the dictionaries below for your project. The helper functions
at the bottom are reusable across projects — don't modify those.

Sections:
    STYLES          - named style keyword -> full description
    NEGATIVE_GLOBAL - terms appended to every negative prompt
    SHOT_TYPES      - camera/composition presets from STYLESHEET.md
    CHARACTERS      - canonical character descriptions + ref image paths
    LOCATIONS       - canonical location descriptions + ref image paths

Helper functions:
    style_prompt()      - expand style keys into prompt text
    negative_prompt()   - merge shot negative with global negative
    character()         - look up character by ID
    location()          - look up location by ID
    augment_prompt()    - full auto-augmentation pipeline
"""

from pathlib import Path

# ── Project Defaults ────────────────────────────────────────────────────────
# Change these once here — both Nano Banana and Veo scripts read from config.

ASPECT_RATIO = "16:9"   # "16:9" or "9:16"
RESOLUTION = "720p"     # "720p" or "1080p"

# ── Style Keywords ──────────────────────────────────────────────────────────
# Named style terms that expand to full descriptions when referenced in prompts.
# TODO: Replace with your project's visual style vocabulary.

STYLES = {
    "core_style": (
        "your core art style description here — technique, texture, "
        "brushwork, contrast, silhouette quality"
    ),
    "palette": (
        "your color palette description here — base colors, accent "
        "colors, shadow treatment, metallic tones"
    ),
    "lighting": (
        "your lighting approach here — light sources, shadow quality, "
        "atmospheric effects, contrast level"
    ),
}

# Terms appended to every negative prompt to prevent style drift.
# TODO: List styles/elements you want to actively prevent.
NEGATIVE_GLOBAL = (
    "photorealistic, smooth digital rendering"
)


# ── Shot Type Templates ─────────────────────────────────────────────────────
# Camera/composition presets extracted from STYLESHEET.md.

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
}


# ── Characters ──────────────────────────────────────────────────────────────
# Canonical character descriptions. "description" is the locked text to use
# verbatim in prompts. "reference_image" is the path to the identity-anchor
# portrait under work/frames/refs/.
# TODO: Replace with your project's characters.

CHARACTERS = {
    "char_protagonist": {
        "name": "Protagonist",
        "description": (
            "a [age] [build] [gender] with [hair], [skin], wearing [clothing], "
            "[distinguishing features]"
        ),
        "accent_colors": "",
        "input_reference": "input/characters/protagonist.png",
        "reference_image": "work/frames/refs/char_protagonist.png",
    },
    "char_antagonist": {
        "name": "Antagonist",
        "description": (
            "a [age] [build] [gender] with [hair], [skin], wearing [clothing], "
            "[distinguishing features]"
        ),
        "accent_colors": "",
        "input_reference": "input/characters/antagonist.png",
        "reference_image": "work/frames/refs/char_antagonist.png",
    },
}


# ── Locations ───────────────────────────────────────────────────────────────
# Canonical location descriptions and reference images.
# TODO: Replace with your project's locations.

LOCATIONS = {
    "location_main": {
        "name": "Main Location",
        "description": (
            "describe the primary setting — architecture, materials, "
            "lighting conditions, atmosphere, scale"
        ),
        "accent_colors": "",
        "reference_images": {
            "cinematic": "input/locations/main_cinematic.png",
        },
    },
}


# ── Helper Functions ────────────────────────────────────────────────────────
# These are reusable across projects. No need to modify.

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

    Appends the style suffix to the end of the prompt if not already present.
    Skips augmentation if core style terms are already in the prompt.
    """
    suffix = style_prompt(style_keys)
    first_style_key = list(STYLES.keys())[0] if STYLES else ""
    if first_style_key and first_style_key in prompt.lower():
        return prompt
    return prompt.rstrip(".") + ". " + suffix + "."
