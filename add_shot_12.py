"""One-off script to add shot 12 (Kess rescue) to shot_list.json."""
import json

with open("WORK/shot_list.json") as f:
    data = json.load(f)

# Add Kess to character bible
data["project"]["character_bible"].append({
    "id": "kess_brightshield",
    "name": "Kess Brightshield",
    "description": (
        "an athletic man, 42 years old, with light olive skin, short dark "
        "hair graying at the temples, warm green eyes, a small scar on his "
        "chin, wearing a dark blue Deployed Admin uniform with silver trim "
        "and a duty belt with equipment"
    ),
    "reference_image_path": "WORK/FRAMES/REFS/kess_brightshield.jpg",
})

data["shots"].append({
    "id": "shot_12",
    "beat_role": "resolution",
    "scene_type": "action",
    "intent": "Kess Brightshield rushes to FoxKilo's side on the platform, shielding her and taking command of the chaotic scene.",
    "duration_s": 8,
    "cinematography": {
        "shot_size": "medium shot",
        "camera_movement": "locked off",
        "angle": "slightly low angle",
        "lens_focus": "medium depth of field",
    },
    "subject": (
        "an athletic man, 42 years old, with light olive skin, short dark "
        "hair graying at the temples, warm green eyes, a small scar on his "
        "chin, wearing a dark blue Deployed Admin uniform with silver trim "
        "and a duty belt with equipment, kneeling beside a slender woman "
        "appearing 37 with pale skin, dark brown hair in a strict bun, "
        "wearing a gray bureaucratic Desk Admin jacket with a Governor's "
        "rhodium insignia pin"
    ),
    "action": (
        "Kess kneels beside the wounded FoxKilo on the platform, one arm "
        "bracing her shoulder to support her, his other hand raised signaling "
        "for help, his expression urgent and protective"
    ),
    "context": (
        "on the raised platform outside the Administrative Hub, the podium "
        "knocked aside, panicked crowd visible below, rhodium-clad towers "
        "behind, black sky with stars, a short crossbow bolt visible in "
        "FoxKilo's shoulder"
    ),
    "style_ambiance": (
        "warm oxidized amber and rust tones on metal surfaces, cold blue "
        "institutional lighting from the admin hub, deep cobalt blue of "
        "Kess's uniform contrasting with the gray of FoxKilo's jacket, "
        "sgraffito industrial expressionism, cinematic illustration, "
        "hand-painted digital art style, heavy painterly texture"
    ),
    "audio": {
        "dialogue": "",
        "sfx": "SFX: urgent shouts, boots on metal platform, crowd panic",
        "ambient": "Ambient: chaos subsiding, distant alarms",
    },
    "continuity": {
        "workflow": "image_to_video",
        "first_frame_image": "WORK/FRAMES/shot_12_first.png",
        "last_frame_image": "",
        "reference_images": [],
        "links_to_prev": "follows shot_11, Kess arrives at FoxKilo's side",
    },
    "negative_prompt": "graphic gore, excessive blood, vegetation, blue sky",
    "qa_expectations": {
        "must_show": [
            "man in blue uniform kneeling beside wounded woman",
            "crossbow bolt in shoulder",
            "raised platform with admin hub behind",
            "panicked crowd below",
        ],
        "must_not_show": ["graphic gore", "excessive blood", "vegetation"],
        "dialogue_lip_sync_required": False,
    },
})

with open("WORK/shot_list.json", "w") as f:
    json.dump(data, f, indent=2)

print("shot_list.json updated with shot_12")
