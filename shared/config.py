"""
config.py
---------
Metal Moon — Production Lexicon / Index

Central registry of named style keywords, shot type templates, character
descriptions, location descriptions, and reference image paths. Both
Nano Banana (image) and Veo 3.1 (video) scripts import from here to
auto-augment prompts during generation.

Sections:
    STYLES          - named style keyword -> full description
    NEGATIVE_GLOBAL - terms appended to every negative prompt
    SHOT_TYPES      - camera/composition presets from STYLESHEET.md
    CHARACTERS      - canonical character descriptions + ref image paths
    LOCATIONS       - canonical location descriptions + ref image paths
    ENVIRONMENT     - named environmental effects
    RENDER_MODES    - reference vs. dramatic rendering
    BACKGROUNDS     - default background treatments
    GEOLOGY         - special Metal Moon geological elements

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

STYLES = {
    "sgraffito": (
        "sgraffito industrial expressionism, thick impasto paint layers "
        "scraped away to reveal metallic textures, bold confident brushstrokes, "
        "high contrast graphic quality, strong silhouettes"
    ),
    "texture_metal": (
        "scratched metal with fine parallel lines, chipped paint revealing "
        "metal beneath, crystalline fractures, oxidized surfaces with rust "
        "blooms, Widmanstaetten meteoritic metal etching, pallasite olivine "
        "amber inclusions"
    ),
    "palette_industrial": (
        "industrial grays from charcoal to light steel, metallic undertones "
        "of rhodium silver iron gray and titanium white, deep near-black "
        "shadows, no bright saturated colors"
    ),
    "lighting_no_atmo": (
        "stark hard-edged shadows, no atmospheric diffusion, extreme contrast "
        "between illuminated and shadowed areas, black sky even during day, "
        "stars visible always"
    ),
    "mood_terraluna": (
        "dark gritty industrial oppressive yet beautiful, isolation and "
        "resilience in hostile environment"
    ),
}

# Terms appended to every negative prompt to prevent style drift.
NEGATIVE_GLOBAL = (
    "photorealistic, live-action, spoken dialogue, talking, soft gradients, "
    "atmospheric haze, vegetation, blue sky, smooth digital rendering"
)


# ── Shot Type Templates ─────────────────────────────────────────────────────
# Camera/composition presets extracted from STYLESHEET.md.

SHOT_TYPES = {
    "worms_eye": {
        "angle": "extreme low angle looking upward",
        "lens": "14mm ultra-wide angle lens effect",
        "composition": (
            "textured ground detail in foreground, human-scale elements "
            "in midground, towering vertical elements dominating frame, "
            "deep depth of field"
        ),
        "purpose": "scene entry, establishing shots, convey scale and oppression",
    },
    "cinematic": {
        "angle": "eye level or slightly elevated",
        "lens": "35mm standard lens, natural human perspective",
        "composition": (
            "balanced framing at rule of thirds, human figures for scale, "
            "strong silhouettes against dramatic sky, emphasize mood over "
            "technical accuracy"
        ),
        "purpose": "atmospheric establishing shots, narrative context",
    },
    "tactical": {
        "angle": "top-down or high isometric",
        "lens": "85mm lens for compression and clarity",
        "composition": (
            "clear spatial relationships, simplified detail for readability, "
            "grid-friendly layout, near-orthographic projection"
        ),
        "purpose": "battle maps, VTT maps, tactical planning",
    },
}


# ── Characters ──────────────────────────────────────────────────────────────
# Canonical character descriptions. "description" is the locked text to use
# verbatim in prompts. "accent_colors" from STYLESHEET.md color palette.
# "reference_image" is the path to the identity-anchor portrait.

CHARACTERS = {
    # -- Named world characters (from STYLESHEET.md) --
    # Descriptions are placeholders — fill in canonical text when available.
    "alastair_redhand": {
        "name": "Alastair Redhand",
        "description": (
            "a lean wiry man, 38 years old, 6'1\", with weathered sun-damaged skin, "
            "sandy brown shoulder-length unkempt hair with premature gray streaks, "
            "pale blue intense haunted eyes with dark circles, thin sharp features, "
            "wearing a dust-camouflage cloak over modified Deployed Admin armor with "
            "insignia removed, carrying a worn crossbow, burn scars on hands"
        ),
        "accent_colors": "dried blood red and rust orange",
        "reference_image": "WORK/FRAMES/REFS/alastair_redhand.jpg",
    },
    "liliane_foxkilo": {
        "name": "Liliane FoxKilo",
        "description": (
            "a slender woman appearing 37 with pale skin from indoor work, "
            "dark brown hair in a strict bun, hazel eyes with warmth but weariness, "
            "FK-382 tattoo visible on wrist, wearing a gray bureaucratic Desk Admin "
            "jacket with a Governor's rhodium insignia pin"
        ),
        "accent_colors": "rhodium silver and cold blue",
        "reference_image": "WORK/FRAMES/REFS/liliane_foxkilo.jpg",
    },
    "kess_brightshield": {
        "name": "Kess Brightshield",
        "description": (
            "an athletic man, 42 years old, with light olive skin, short dark "
            "hair graying at the temples, warm green eyes, a small scar on his "
            "chin, wearing a dark blue Deployed Admin uniform with silver trim "
            "and a duty belt with equipment"
        ),
        "accent_colors": "deep cobalt blue and steel gray",
        "reference_image": "WORK/FRAMES/REFS/kess_brightshield.jpg",
    },
    "elder_kora_dustborn": {
        "name": "Elder Kora Dustborn",
        "description": "",
        "accent_colors": "desert sand and oxidized copper",
        "reference_image": None,
    },
    "tarus_blackforge": {
        "name": "Tarus Blackforge",
        "description": "",
        "accent_colors": "industrial iron and forge orange",
        "reference_image": None,
    },
    "syl_voidwalker": {
        "name": "Syl Voidwalker",
        "description": "",
        "accent_colors": "violet and silver shimmer",
        "reference_image": None,
    },

    # -- Scene-specific characters (Gravity Event opening) --
    "char_father": {
        "name": "Father",
        "description": (
            "a stocky man in his mid-30s with close-cropped dark hair and "
            "light brown skin, wearing a worn gray utility jumpsuit with "
            "magnetic boot clips and a metal carabiner harness across his chest"
        ),
        "accent_colors": "",
        "reference_image": "WORK/FRAMES/REFS/char_father.png",
    },
    "char_mother": {
        "name": "Mother",
        "description": (
            "a lean woman in her early 30s with shoulder-length black hair "
            "tied back in a low ponytail, olive skin, wearing a practical "
            "dark-blue coverall with a climbing harness clipped at her waist"
        ),
        "accent_colors": "",
        "reference_image": "WORK/FRAMES/REFS/char_mother.png",
    },
    "char_child": {
        "name": "Child",
        "description": (
            "a young girl around 6 years old with curly dark hair and light "
            "brown skin, wearing an oversized gray children's jumpsuit with "
            "reflective safety strips on the arms and legs"
        ),
        "accent_colors": "",
        "reference_image": "WORK/FRAMES/REFS/char_child.png",
    },
    "char_falling_man": {
        "name": "Falling Man",
        "description": (
            "a thin man in his 40s with disheveled brown hair, wearing loose "
            "civilian clothing with no harness or safety gear, arms "
            "outstretched in panic"
        ),
        "accent_colors": "",
        "reference_image": "WORK/FRAMES/REFS/char_falling_man.png",
    },
}


# ── Locations ───────────────────────────────────────────────────────────────
# Canonical location descriptions and reference images.

LOCATIONS = {
    "the_scar": {
        "name": "The Scar",
        "description": (
            "a massive geological fracture in TerraLuna's metal surface, "
            "exposing layers of meteoritic iron and amber olivine crystal "
            "deposits, with precarious mining platforms spanning the gap"
        ),
        "accent_colors": "amber olivine and rust brown",
        "reference_images": {
            "cinematic": "Locations/The_Scar/The_Scar_cinematic_001.jpg",
            "tactical": "Locations/The_Scar/The_Scar_tactical_001.jpg",
            "worms_eye": "Locations/The_Scar/The_Scar_wormseye_001.jpg",
        },
    },
    "trailblazer_camp": {
        "name": "TrailBlazer Camp",
        "description": (
            "a rugged frontier settlement at the edge of explored territory, "
            "prefab metal shelters and supply caches clustered around a "
            "central dust-swept clearing, surrounded by raw metallic terrain"
        ),
        "accent_colors": "desert sand and oxidized copper",
        "reference_images": {
            "cinematic": "Locations/TrailBlazer_Camp/TrailBlazer_Camp_cinematic_001.jpg",
            "tactical": "Locations/TrailBlazer_Camp/TrailBlazer_Camp_tactical_001.jpg",
            "worms_eye": "Locations/TrailBlazer_Camp/TrailBlazer_Camp_wormseye_001.jpg",
        },
    },
    "dust_desert": {
        "name": "Dust Desert",
        "description": (
            "a vast expanse of metallic dust covering TerraLuna's iron "
            "substrate, silver-gray dunes under a black sky, punctuated by "
            "exposed meteoritic outcrops and rhodium veins"
        ),
        "accent_colors": "metallic silver and rust red",
        "reference_images": {
            "cinematic": "Locations/Dust_Desert/Dust_Desert_cinematic_001.jpg",
            "worms_eye": "Locations/Dust_Desert/Dust_Desert_wormseye_001.jpg",
        },
    },
    "admin_hub": {
        "name": "Administrative Hub",
        "description": (
            "the bureaucratic center of New-Rhode, a brutalist complex of "
            "polished rhodium-clad towers connected by enclosed walkways, "
            "cold clinical lighting reflecting off every surface"
        ),
        "accent_colors": "rhodium silver and cold blue",
        "reference_images": {
            "cinematic": "Locations/Admin_Hub/Admin_Hub_cinematic_001.jpg",
            "tactical": "Locations/Admin_Hub/Admin_Hub_tactical_001.jpg",
            "worms_eye": "Locations/Admin_Hub/Admin_Hub_wormseye_001.jpg",
        },
    },
    "new_rhode": {
        "name": "New-Rhode",
        "description": (
            "the primary city on TerraLuna, built on rhodium deposits, "
            "brutalist all-metal buildings with ladders bolted to every "
            "exterior facade, mining mechas operating between structures, "
            "metallic dust underfoot, black sky overhead"
        ),
        "accent_colors": "rhodium silver and industrial gray",
        "reference_images": {},
    },
}


# ── Environment Effects ─────────────────────────────────────────────────────
# Named environmental effects for TerraLuna. Use in context or style fields.

ENVIRONMENT = {
    "gravity_anomaly": (
        "objects suspended impossibly, dust swirling in wrong directions, "
        "hair and loose fabric drifting upward"
    ),
    "gravity_return": (
        "all floating objects crash downward suddenly, dust and debris "
        "plummeting, violent return to full gravity"
    ),
    "dust_storm": "metallic particles creating silver-gray veils",
    "cold": "frost patterns on metal surfaces, breath clouds in thin atmosphere",
    "vacuum": "no wind-blown hair, no atmospheric haze, hard vacuum conditions",
}


# ── Rendering Modes ─────────────────────────────────────────────────────────
# Character rendering presets from STYLESHEET.md.

RENDER_MODES = {
    "reference": {
        "treatment": (
            "softer sgraffito treatment, texture present but not obscuring, "
            "even lighting reveals facial details and scars clearly, "
            "front-facing centered bust portrait, direct eye contact, "
            "character distinctly separated from background"
        ),
        "purpose": "derivatives, VTT tokens, character identification",
    },
    "dramatic": {
        "treatment": (
            "full aggressive sgraffito technique, dramatic lighting with "
            "deep shadows, dynamic composition and viewing angles, character "
            "integrated with environment, maximum texture and expressionist "
            "energy, emotional atmosphere prioritized over clarity"
        ),
        "purpose": "publication, atmospheric storytelling, emotional impact",
    },
}


# ── Background Templates ────────────────────────────────────────────────────

BACKGROUNDS = {
    "character_default": (
        "oxidized meteoric iron surface, subtle geometric Widmanstaetten "
        "pattern etching, ambient warm glow from distant pallasite olivine "
        "clusters, dark atmospheric"
    ),
    "location_default": (
        "TerraLuna metal substrate visible, black void sky with stars, "
        "gas giant Typhon looming on horizon"
    ),
}


# ── Geological Elements ─────────────────────────────────────────────────────
# Special Metal Moon visual elements for texture descriptions.

GEOLOGY = {
    "widmanstaetten": (
        "cross-hatched octahedral crystal structure visible in meteoritic iron"
    ),
    "pallasite_olivine": (
        "amber-green crystalline inclusions in iron matrix"
    ),
    "rhodium": "silver-white metallic sheen, valuable status symbol",
    "rust_bloom": "iron oxide creating orange-brown surface discoloration",
}


# ── Helper Functions ────────────────────────────────────────────────────────

def style_prompt(keys: list[str] | None = None) -> str:
    """Build a style prompt string from named style keys.

    If keys is None, returns the core style trio: sgraffito + lighting + palette.
    Pass specific keys to pick only what you need.

    >>> style_prompt()
    'sgraffito industrial expressionism, ... stark hard-edged shadows, ...'
    >>> style_prompt(["sgraffito", "mood_terraluna"])
    'sgraffito industrial expressionism, ... dark gritty industrial ...'
    """
    if keys is None:
        keys = ["sgraffito", "lighting_no_atmo", "palette_industrial"]
    parts = [STYLES[k] for k in keys if k in STYLES]
    return ". ".join(parts)


def negative_prompt(shot_negative: str = "") -> str:
    """Merge a shot-level negative prompt with the global anti-drift terms.

    >>> negative_prompt("more than one child, extra children")
    'more than one child, extra children, photorealistic, live-action, ...'
    >>> negative_prompt()
    'photorealistic, live-action, spoken dialogue, ...'
    """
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
    Skips augmentation if core style terms (sgraffito) are already in the prompt.
    """
    lower = prompt.lower()
    if "sgraffito" in lower and "hard-edged shadows" in lower:
        return prompt  # already augmented
    suffix = style_prompt(style_keys)
    return prompt.rstrip(".") + ". " + suffix + "."
