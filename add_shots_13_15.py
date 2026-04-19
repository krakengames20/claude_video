"""Add shots 13-15 (scene filler) to shot_list.json."""
import json

with open("WORK/shot_list.json") as f:
    data = json.load(f)

new_shots = [
    {
        "id": "shot_13",
        "beat_role": "rising_action",
        "scene_type": "atmospheric",
        "intent": "The crowd listens to FoxKilo's speech — attentive faces, workers invested in her words. The calm before the storm.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium shot",
            "camera_movement": "slow pan across faces",
            "angle": "eye level",
            "lens_focus": "shallow depth of field",
        },
        "subject": "a crowd of workers and citizens in gray utility jumpsuits and coveralls",
        "action": (
            "workers stand shoulder to shoulder listening intently, some nodding, "
            "some with arms crossed, faces lit by the cold blue light from the "
            "admin hub behind them, watching the podium"
        ),
        "context": (
            "the plaza outside the Administrative Hub, crowd gathered facing the "
            "raised platform, rhodium-clad brutalist towers in the background, "
            "black sky with bright stars overhead"
        ),
        "style_ambiance": (
            "cold rhodium silver light on workers' faces, warm oxidized amber "
            "tones on metal surfaces, sgraffito industrial expressionism, "
            "cinematic illustration, hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "",
            "ambient": "Ambient: crowd murmur, attentive silence",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_13_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "reverse angle from shot_09, showing the crowd FoxKilo addresses",
        },
        "negative_prompt": "vegetation, blue sky, wooden buildings",
        "qa_expectations": {
            "must_show": ["crowd of workers listening", "attentive faces", "admin hub buildings"],
            "must_not_show": ["vegetation", "blue sky", "panic"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_14",
        "beat_role": "climax",
        "scene_type": "action",
        "intent": "Ground-level crowd panic after FoxKilo collapses — people scattering, shoving, the moment of chaos.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium wide shot",
            "camera_movement": "locked off",
            "angle": "eye level from within the crowd",
            "lens_focus": "medium depth of field",
        },
        "subject": "workers and citizens in gray utility jumpsuits scattering in panic",
        "action": (
            "people shove past each other running away from the platform, some "
            "look back over their shoulders, some crouch low, the crowd breaks "
            "apart in all directions across the metal plaza"
        ),
        "context": (
            "the plaza outside the Administrative Hub at ground level, the raised "
            "platform visible in the background, rhodium-clad towers behind, "
            "metallic ground underfoot, black sky"
        ),
        "style_ambiance": (
            "cold desaturated tones, harsh shadows, motion energy in the crowd, "
            "warm oxidized amber on metal surfaces, sgraffito industrial "
            "expressionism, cinematic illustration, hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: screams, boots on metal, shoving",
            "ambient": "Ambient: chaos, distant alarms",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_14_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_11, ground-level perspective of the panic",
        },
        "negative_prompt": "vegetation, blue sky, calm crowd",
        "qa_expectations": {
            "must_show": ["people running/scattering", "panic on faces", "metal plaza"],
            "must_not_show": ["vegetation", "blue sky", "calm standing crowd"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_15",
        "beat_role": "resolution",
        "scene_type": "suspense",
        "intent": "Alastair withdraws into the shadows of the walkway after the shot — his arc closes with ambiguity. Did he succeed? Will he escape?",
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
            "wearing a dust-camouflage cloak over modified Deployed Admin armor"
        ),
        "action": (
            "Alastair steps back from the railing of the walkway into the darker "
            "interior of the enclosed passage, lowering the crossbow to his side, "
            "his face half in shadow, expression unreadable"
        ),
        "context": (
            "on the enclosed walkway between two rhodium-clad admin hub towers, "
            "the bright plaza visible through the railing behind him growing "
            "smaller as he retreats into the dark corridor, cold blue light "
            "from the building interior"
        ),
        "style_ambiance": (
            "dramatic half-shadow on his face, dried blood red and rust orange "
            "accent tones on his cloak contrasting with cold blue walkway light, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: distant screams from the plaza below, his footsteps on metal grating",
            "ambient": "Ambient: muffled chaos fading as he retreats",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_15_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "returns to Alastair's position from shot_10, he withdraws after the act",
        },
        "negative_prompt": "vegetation, blue sky, modern firearms",
        "qa_expectations": {
            "must_show": ["man retreating into shadow", "walkway corridor", "crossbow lowered"],
            "must_not_show": ["vegetation", "blue sky", "modern weapons"],
            "dialogue_lip_sync_required": False,
        },
    },
]

data["shots"].extend(new_shots)

with open("WORK/shot_list.json", "w") as f:
    json.dump(data, f, indent=2)

print("Added shots 13-15")
