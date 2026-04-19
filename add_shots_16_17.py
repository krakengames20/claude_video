"""Add shots 16-17 (drone activation) to shot_list.json."""
import json

with open("WORK/shot_list.json") as f:
    data = json.load(f)

data["shots"].extend([
    {
        "id": "shot_16",
        "beat_role": "rising_action",
        "scene_type": "action",
        "intent": "Kess activates security drones via his comm device while kneeling beside FoxKilo on the platform.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium close-up",
            "camera_movement": "locked off",
            "angle": "slightly low angle",
            "lens_focus": "shallow depth of field on Kess",
        },
        "subject": (
            "an athletic man, 42 years old, with light olive skin, short dark "
            "hair graying at the temples, warm green eyes, a small scar on his "
            "chin, wearing a dark blue Deployed Admin uniform with silver trim "
            "and a duty belt"
        ),
        "action": (
            "Kess holds a metal comm device to his mouth and speaks urgently into "
            "it, his other hand still supporting the collapsed woman beside him "
            "on the platform"
        ),
        "context": (
            "on the raised platform outside the Administrative Hub, rhodium-clad "
            "towers behind, panicked crowd visible in the background, black sky "
            "with stars"
        ),
        "style_ambiance": (
            "cold blue and rhodium silver highlights, deep cobalt blue of his "
            "uniform prominent, warm oxidized amber tones on metal surfaces, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: crackle of comm device, urgent voice",
            "ambient": "Ambient: crowd chaos, distant alarms",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_16_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_12, Kess calls for drone support",
        },
        "negative_prompt": "vegetation, blue sky",
        "qa_expectations": {
            "must_show": ["man in blue uniform with comm device", "platform with admin hub behind"],
            "must_not_show": ["vegetation", "blue sky"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_17",
        "beat_role": "climax",
        "scene_type": "atmospheric",
        "intent": "Security drones launch and sweep over the admin hub plaza, scanning the area with searchlights after the assassination attempt.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "wide shot",
            "camera_movement": "slow pan",
            "angle": "slightly elevated looking across the plaza",
            "lens_focus": "deep focus",
        },
        "subject": "security drones flying over the plaza outside the Administrative Hub",
        "action": (
            "multiple small angular metal drones rise from the rooftops of the "
            "admin hub buildings and fan out over the plaza, bright searchlight "
            "beams sweeping the ground and walkways above"
        ),
        "context": (
            "the plaza outside the Administrative Hub of New-Rhode, rhodium-clad "
            "brutalist towers, enclosed walkways connecting the towers above, "
            "scattered crowd below, metallic ground, black sky with bright stars"
        ),
        "style_ambiance": (
            "cold blue searchlight beams cutting through the dark, rhodium silver "
            "reflections on drone hulls, warm oxidized amber on building surfaces, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: high-pitched drone whine, searchlight hum",
            "ambient": "Ambient: distant screams fading, drone engines filling the air",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_17_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_16, drones respond to Kess's call",
        },
        "negative_prompt": "vegetation, blue sky, modern Earth city",
        "qa_expectations": {
            "must_show": ["drones flying", "searchlight beams", "admin hub buildings", "plaza"],
            "must_not_show": ["vegetation", "blue sky"],
            "dialogue_lip_sync_required": False,
        },
    },
])

with open("WORK/shot_list.json", "w") as f:
    json.dump(data, f, indent=2)

print("Added shots 16-17")
