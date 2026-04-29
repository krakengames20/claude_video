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
        "sgraffito painterly, heavy impasto texture, textured brushwork "
        "with visible knife strokes, sci-fi noir illustration"
    ),
    "palette": (
        "rhodium silver and cold blue dominant, forge orange and violet "
        "accents, harsh artificial whites, deep iron shadows"
    ),
    "lighting": (
        "cold overhead institutional downlight, harsh fluorescent fill, "
        "metallic reflections from rhodium surfaces, deep shadows under "
        "brows and chins, no warm light sources"
    ),
}

NEGATIVE_GLOBAL = (
    "photorealistic, smooth digital rendering, cartoon, anime, "
    "warm sunlight, soft pastel colors"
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
    "char_kess": {
        "name": "Kess BravoSierra",
        "description": (
            "a 42-year-old athletic man with light olive skin, short dark hair "
            "graying at temples, warm green eyes, small scar on chin, wearing a "
            "dark blue Deployed Admin uniform with silver trim and duty belt"
        ),
        "accent_colors": "deep cobalt blue and steel gray",
        "input_reference": "input/characters/Kess_BravoSierra/Kess_BravoSierra_dramatic_sgraffito_looking_000.jpg",
        "reference_image": "work/frames/refs/char_kess.png",
    },
    "char_alnico": {
        "name": "Alnico",
        "description": (
            "a tall willowy woman in her 50s with pale shimmering skin, silver-white "
            "hair, unnaturally bright violet eyes, wearing flowing dark robes with "
            "geometric patterns and metallic threading, GraviMancer spiral insignia "
            "on shoulder"
        ),
        "accent_colors": "violet and silver shimmer",
        "input_reference": "input/characters/Alnico/Alnico_dramatic_sgraffito_looking_000.jpg",
        "reference_image": "work/frames/refs/char_alnico.png",
    },
    "char_tarus": {
        "name": "Tarus",
        "description": (
            "a 53-year-old stocky powerful man with dark brown skin embedded with "
            "metallic dust, calculating eyes, cybernetic left arm with rhodium-reinforced "
            "industrial plating, wearing a Miners Guild jacket with rhodium threading "
            "and heavy work boots"
        ),
        "accent_colors": "industrial iron and forge orange",
        "input_reference": "input/characters/Tarus/Tarus_dramatic_sgraffito_looking_000.jpg",
        "reference_image": "work/frames/refs/char_tarus.png",
    },
    "char_liliane": {
        "name": "Liliane FoxKilo",
        "description": (
            "a slender woman appearing 37 with pale skin, dark brown hair in strict "
            "bun, hazel eyes with warmth but weariness, FK-382 tattoo on wrist, wearing "
            "a gray bureaucratic Desk Admin jacket with Governor's rhodium insignia pin"
        ),
        "accent_colors": "rhodium silver and cold blue",
        "input_reference": "input/characters/Liliane_FoxKilo/Liliane_FoxKilo_dramatic_sgraffito_looking_000.jpg",
        "reference_image": "work/frames/refs/char_liliane.png",
    },
}


# ── Locations ───────────────────────────────────────────────────────────────
# Canonical location descriptions and reference images.
# TODO: Replace with your project's locations.

LOCATIONS = {
    "admin_hub": {
        "name": "Administrative Hub",
        "description": (
            "brutalist government buildings with rhodium accents, cold institutional "
            "aesthetic, metal walls with geometric precision, harsh artificial lighting, "
            "sterile controlled environment"
        ),
        "accent_colors": "rhodium silver and cold blue",
        "reference_images": {
            "cinematic": "input/locations/Admin_Hub/Admin_Hub_cinematic_001.jpg",
            "tactical": "input/locations/Admin_Hub/Admin_Hub_tactical_001.jpg",
            "wormseye": "input/locations/Admin_Hub/Admin_Hub_wormseye_001.jpg",
        },
    },
    "dust_desert": {
        "name": "Dust Desert",
        "description": (
            "vast arid desert landscape with metallic dust particles in the air, "
            "harsh sunlight, barren terrain"
        ),
        "accent_colors": "ochre and dust brown",
        "reference_images": {
            "cinematic": "input/locations/Dust_Desert/Dust_Desert_cinematic_001.jpg",
            "wormseye": "input/locations/Dust_Desert/Dust_Desert_wormseye_001.jpg",
        },
    },
    "the_scar": {
        "name": "The Scar",
        "description": (
            "massive geological formation, a deep rift or canyon with exposed mineral "
            "deposits, dangerous and remote terrain"
        ),
        "accent_colors": "rust red and dark iron",
        "reference_images": {
            "cinematic": "input/locations/The_Scar/The_Scar_cinematic_001.jpg",
            "tactical": "input/locations/The_Scar/The_Scar_tactical_001.jpg",
            "wormseye": "input/locations/The_Scar/The_Scar_wormseye_001.jpg",
        },
    },
    "trailblazer_camp": {
        "name": "TrailBlazer Camp",
        "description": (
            "frontier settlement with organic construction, contrast to brutalist "
            "Admin Hub, practical pioneering infrastructure"
        ),
        "accent_colors": "earth tones and worn metal",
        "reference_images": {
            "cinematic": "input/locations/TrailBlazer_Camp/TrailBlazer_Camp_cinematic_001.jpg",
            "tactical": "input/locations/TrailBlazer_Camp/TrailBlazer_Camp_tactical_001.jpg",
            "wormseye": "input/locations/TrailBlazer_Camp/TrailBlazer_Camp_wormseye_001.jpg",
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
