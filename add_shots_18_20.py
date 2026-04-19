"""Add shots 18-20 (Alastair escape to dust desert) to shot_list.json."""
import json

with open("WORK/shot_list.json") as f:
    data = json.load(f)

data["shots"].extend([
    {
        "id": "shot_18",
        "beat_role": "rising_action",
        "scene_type": "action",
        "intent": "Alastair flees through the narrow alleys of New-Rhode, drone searchlights sweeping the sky behind him.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "medium shot",
            "camera_movement": "locked off",
            "angle": "eye level",
            "lens_focus": "medium depth of field",
        },
        "subject": (
            "a lean wiry man with weathered skin, sandy brown shoulder-length "
            "unkempt hair with gray streaks, wearing a gray-brown dusty cloak "
            "wrapped tightly around him"
        ),
        "action": (
            "Alastair moves quickly through a narrow metal alley between brutalist "
            "buildings, glancing back over his shoulder, searchlight beams cutting "
            "across the sky above the alley walls behind him"
        ),
        "context": (
            "a narrow alley in New-Rhode, tall brutalist metal buildings on both "
            "sides with ladders bolted to their facades, metallic ground underfoot, "
            "searchlight beams from drones visible sweeping the sky above, black "
            "sky with stars between the building tops"
        ),
        "style_ambiance": (
            "cold blue searchlight glow reflected off alley walls, deep shadow "
            "in the alley, warm oxidized amber on rusty metal surfaces, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: boots on metal, distant drone whine",
            "ambient": "Ambient: muffled city alarm, wind through alley",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_18_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_15, Alastair flees through the city",
        },
        "negative_prompt": "vegetation, blue sky, modern Earth city",
        "qa_expectations": {
            "must_show": ["cloaked man in alley", "metal buildings", "searchlights in sky"],
            "must_not_show": ["vegetation", "blue sky"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_19",
        "beat_role": "climax",
        "scene_type": "atmospheric",
        "intent": "Alastair reaches the city edge -- brutalist buildings give way to the raw metallic desert. He crosses the threshold from city to wilderness.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "wide shot",
            "camera_movement": "locked off",
            "angle": "slightly elevated",
            "lens_focus": "deep focus",
        },
        "subject": (
            "a lone cloaked figure at the edge of the city, silhouetted against "
            "the metallic desert beyond"
        ),
        "action": (
            "Alastair walks away from the last row of brutalist metal buildings "
            "toward the open metallic desert, his cloak billowing slightly, "
            "the city lights and drone searchlights behind him, the vast empty "
            "desert ahead"
        ),
        "context": (
            "the boundary where New-Rhode ends and the dust desert begins, "
            "brutalist metal buildings with ladders on the left edge of frame, "
            "vast metallic dust plain stretching into darkness on the right, "
            "black sky with stars and the gas giant Typhon low on the horizon"
        ),
        "style_ambiance": (
            "warm city light behind contrasting with cold dark desert ahead, "
            "metallic silver dust underfoot, the gas giant casting faint light, "
            "sgraffito industrial expressionism, cinematic illustration, "
            "hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "SFX: footsteps crunching on metallic dust",
            "ambient": "Ambient: city sounds fading, wind picking up, vast silence",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_19_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_18, Alastair reaches the city edge",
        },
        "negative_prompt": "vegetation, blue sky, sand dunes, Earth-like desert",
        "qa_expectations": {
            "must_show": ["cloaked figure at city edge", "buildings behind", "metallic desert ahead", "gas giant on horizon"],
            "must_not_show": ["vegetation", "blue sky", "sand dunes"],
            "dialogue_lip_sync_required": False,
        },
    },
    {
        "id": "shot_20",
        "beat_role": "resolution",
        "scene_type": "atmospheric",
        "intent": "Alastair alone in the dust desert -- a tiny figure dwarfed by the alien metallic landscape, gas giant looming. Isolation and escape.",
        "duration_s": 8,
        "cinematography": {
            "shot_size": "extreme wide shot",
            "camera_movement": "locked off",
            "angle": "worm's eye, extreme low angle looking upward",
            "lens_focus": "deep focus",
        },
        "subject": (
            "a tiny lone cloaked figure walking across the metallic dust desert"
        ),
        "action": (
            "Alastair walks alone across the vast metallic desert, a small "
            "solitary figure among towering metallic spires and crystalline "
            "formations rising from the desert floor"
        ),
        "context": (
            "the dust desert of TerraLuna, dramatic vertical metallic formations "
            "and crystalline outcroppings rising like spires, fine metallic dust "
            "covering the hard iron substrate, the gas giant Typhon dominating "
            "the horizon, black void sky with stars, no atmosphere, alien and hostile"
        ),
        "style_ambiance": (
            "metallic silver and rust tones on the formations, faint light from "
            "the gas giant, deep shadows, alien beauty, sgraffito industrial "
            "expressionism, cinematic illustration, hand-painted digital art style"
        ),
        "audio": {
            "dialogue": "",
            "sfx": "",
            "ambient": "Ambient: vast silence, faint metallic wind, footsteps on iron dust",
        },
        "continuity": {
            "workflow": "image_to_video",
            "first_frame_image": "WORK/FRAMES/shot_20_first.png",
            "last_frame_image": "",
            "reference_images": [],
            "links_to_prev": "follows shot_19, Alastair deep in the desert",
        },
        "negative_prompt": "vegetation, blue sky, sand dunes, Earth-like desert, city buildings",
        "qa_expectations": {
            "must_show": ["tiny figure in vast desert", "metallic formations", "gas giant on horizon", "black sky with stars"],
            "must_not_show": ["vegetation", "blue sky", "city buildings", "sand dunes"],
            "dialogue_lip_sync_required": False,
        },
    },
])

with open("WORK/shot_list.json", "w") as f:
    json.dump(data, f, indent=2)

print("Added shots 18-20")
