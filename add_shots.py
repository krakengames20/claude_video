"""One-off script to add shots 08-11 (FoxKilo assassination) to shot_list.json."""
import json

with open("WORK/shot_list.json") as f:
    data = json.load(f)

# Add character bible entries
data["project"]["character_bible"].extend([
    {
        "id": "liliane_foxkilo",
        "name": "Liliane FoxKilo",
        "description": (
            "a slender woman appearing 37 with pale skin from indoor work, "
            "dark brown hair in a strict bun, hazel eyes with warmth but weariness, "
            "FK-382 tattoo visible on wrist, wearing a gray bureaucratic Desk Admin "
            "jacket with a Governor's rhodium insignia pin"
        ),
        "reference_image_path": "WORK/FRAMES/REFS/liliane_foxkilo.jpg",
    },
    {
        "id": "alastair_redhand",
        "name": "Alastair Redhand",
        "description": (
            "a lean wiry man, 38 years old, with weathered sun-damaged skin, "
            "sandy brown shoulder-length unkempt hair with premature gray streaks, "
            "pale blue intense haunted eyes with dark circles, thin sharp features, "
            "wearing a dust-camouflage cloak over modified Deployed Admin armor with "
            "insignia removed, carrying a worn crossbow, burn scars on hands"
        ),
        "reference_image_path": "WORK/FRAMES/REFS/alastair_redhand.jpg",
    },
])

new_shots = [
    {
        "id": "shot_08",
        "beat_role": "setup",
        "scene_type": "atmospheric",
        "intent": "Establish FoxKilo giving a public speech outside the Administrative Hub, crowd gathered, the seat of power visible behind her.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "wide shot",
            "camera_movement": "locked off",
            "angle": "slightly low angle",
            "lens_focus": "deep focus",
        },
        "subject": (
            "a slender woman appearing 37 with pale skin from indoor work, "
            "dark brown hair in a strict bun, hazel eyes with warmth but weariness, "
            "FK-382 tattoo visible on wrist, wearing a gray bureaucratic Desk Admin "
            "jacket with a Governor's rhodium insignia pin, standing on a raised "
            "metal platform addressing a gathered crowd"
        ),
        "action": (
            "FoxKilo stands at a metal podium on a raised platform, one hand "
            "gesturing outward to the crowd, the other resting on the podium, "
            "a crowd of workers and citizens gathered below facing her"
        ),
        "context": (
            "the plaza outside the Administrative Hub of New-Rhode, brutalist "
            "rhodium-clad towers rising behind her connected by enclosed walkways, "
            "cold clinical lighting from the buildings mixing with starlight, "
            "metallic ground underfoot, black sky with bright stars overhead"
        ),
        "style_ambiance": (
            "cold rhodium silver light from the admin hub reflecting off every "
            "metal surface, bright stars in a living sky, institutional authority, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: murmur of a crowd, metallic echo of voice across the plaza",
            "ambient": "Ambient: hum of the admin hub machinery, distant mining sounds",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_08_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "",
        },
        "negative_prompt": "vegetation, blue sky, wooden buildings, Earth-like environment",
        "qa_expectations": {
            "must_show": [
                "woman at podium on raised platform",
                "crowd gathered below",
                "brutalist rhodium buildings behind",
                "black sky with stars",
            ],
            "must_not_show": ["vegetation", "blue sky", "wooden structures"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_09",
        "beat_role": "rising_action",
        "scene_type": "dramatic",
        "intent": "Close on FoxKilo mid-speech -- dignified, earnest, the weight of leadership visible in her expression.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium close-up",
            "camera_movement": "locked off",
            "angle": "slightly low angle",
            "lens_focus": "shallow depth of field on FoxKilo",
        },
        "subject": (
            "a slender woman appearing 37 with pale skin from indoor work, "
            "dark brown hair in a strict bun, hazel eyes with warmth but weariness, "
            "FK-382 tattoo visible on wrist, wearing a gray bureaucratic Desk Admin "
            "jacket with a Governor's rhodium insignia pin"
        ),
        "action": (
            "FoxKilo speaks with conviction, one hand raised in a measured gesture, "
            "her rhodium insignia pin catching the light, her expression dignified but tired"
        ),
        "context": (
            "at the podium outside the Administrative Hub, blurred crowd in the "
            "background, rhodium-clad tower facade behind her, cold institutional lighting"
        ),
        "style_ambiance": (
            "cold blue and rhodium silver highlights on her face and jacket, "
            "stark contrast between lit and shadowed areas, sgraffito industrial "
            "expressionism, cinematic illustration, hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "",
            "ambient": "Ambient: crowd murmur, metallic resonance",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_09_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "continues from shot_08, closer framing on FoxKilo",
        },
        "negative_prompt": "vegetation, blue sky, smiling broadly, casual clothing",
        "qa_expectations": {
            "must_show": [
                "FoxKilo medium close-up",
                "rhodium insignia pin",
                "gray bureaucratic jacket",
                "dignified expression",
            ],
            "must_not_show": ["vegetation", "blue sky"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_10",
        "beat_role": "climax",
        "scene_type": "suspense",
        "intent": "Reveal Alastair in an elevated position, crossbow raised, targeting FoxKilo -- the assassin moments before the shot.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium shot",
            "camera_movement": "locked off",
            "angle": "eye level",
            "lens_focus": "shallow depth of field on Alastair",
        },
        "subject": (
            "a lean wiry man, 38 years old, with weathered sun-damaged skin, "
            "sandy brown shoulder-length unkempt hair with premature gray streaks, "
            "pale blue intense haunted eyes with dark circles, thin sharp features, "
            "wearing a dust-camouflage cloak over modified Deployed Admin armor with "
            "insignia removed, carrying a worn crossbow, burn scars on hands"
        ),
        "action": (
            "Alastair crouches on an elevated metal walkway overlooking the plaza, "
            "crossbow raised and aimed downward toward the podium, his pale blue "
            "eyes locked on the target, cloak pulled tight around him"
        ),
        "context": (
            "on an enclosed walkway connecting two rhodium-clad admin hub towers, "
            "looking down at the plaza and crowd below, cold blue light from the "
            "building interior behind him, black sky visible through gaps in the structure"
        ),
        "style_ambiance": (
            "dried blood red and rust orange accent tones on his cloak and scars "
            "contrasting with the cold blue institutional surroundings, dramatic "
            "shadow on his face, sgraffito industrial expressionism, cinematic "
            "illustration, hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: the creak of crossbow string drawn taut",
            "ambient": "Ambient: muffled crowd noise from below, wind through the walkway",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_10_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "intercuts with shot_09, reveals the threat above",
        },
        "negative_prompt": "vegetation, blue sky, modern firearms, guns",
        "qa_expectations": {
            "must_show": [
                "man with crossbow on elevated position",
                "aiming downward",
                "dust-camouflage cloak",
                "walkway between buildings",
            ],
            "must_not_show": ["vegetation", "blue sky", "modern weapons"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_11",
        "beat_role": "resolution",
        "scene_type": "action",
        "intent": "The crossbow bolt strikes FoxKilo -- she staggers, the crowd erupts in chaos.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium shot",
            "camera_movement": "locked off",
            "angle": "eye level",
            "lens_focus": "medium depth of field",
        },
        "subject": (
            "a slender woman appearing 37 with pale skin from indoor work, "
            "dark brown hair in a strict bun, wearing a gray bureaucratic Desk Admin "
            "jacket with a Governor's rhodium insignia pin, at a metal podium"
        ),
        "action": (
            "FoxKilo staggers backward from the podium, a crossbow bolt embedded "
            "in her shoulder, her hand reaching for the wound, the crowd below "
            "scattering in panic"
        ),
        "context": (
            "the raised platform outside the Administrative Hub, rhodium towers "
            "behind, the crowd breaking apart in shock and confusion, metallic "
            "ground, black sky"
        ),
        "style_ambiance": (
            "sudden desaturated cold tones, motion blur on the staggering figure "
            "and scattering crowd, sgraffito industrial expressionism, cinematic "
            "illustration, hand-painted digital art style, dried blood red accent "
            "where the bolt strikes"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: the thud of the bolt impact, gasps from the crowd, metallic footsteps scattering",
            "ambient": "Ambient: screams, chaos, metal surfaces ringing",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_11_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_10, the result of the crossbow shot",
        },
        "negative_prompt": "graphic gore, excessive blood, vegetation, blue sky",
        "qa_expectations": {
            "must_show": [
                "FoxKilo staggering at podium",
                "crossbow bolt visible",
                "crowd reacting in panic",
            ],
            "must_not_show": ["graphic gore", "excessive blood", "vegetation"],
            "dialogue_lip_sync_required": False,
        },
    },
]

data["shots"].extend(new_shots)

with open("WORK/shot_list.json", "w") as f:
    json.dump(data, f, indent=2)

print("shot_list.json updated with shots 08-11 and new character bible entries")
