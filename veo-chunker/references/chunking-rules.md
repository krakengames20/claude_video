# Chunking rules

Hard-coded constraints for Veo 3.1 plus the heuristics that make multi-shot pieces work.

## Hard constraints (never violate)

- Duration: 4, 6, or 8 seconds only
- Aspect ratio: 16:9 or 9:16
- Resolution: 720p or 1080p
- Reference images: max 3 per shot
- One continuous take per clip. To change angle or location, cut to a new shot.

## Choosing the workflow: decision tree

```
Does this shot need a specific locked-down starting frame?
├── YES → Does the camera move between two distinct compositions?
│         ├── YES → first_and_last_frame
│         └── NO  → image_to_video
└── NO  → Does a character or style need to carry across shots?
          ├── YES → ingredients_to_video
          └── NO  → image_to_video (generate a storyboard frame first)
```

Every workflow requires at least one reference image. No text-only generation.

## Duration heuristics

| Pattern | Duration |
|---|---|
| Establishing / atmospheric | 8s |
| Single dialogue line | 6s |
| Reaction or reveal | 4–6s |
| Fast action | 4s |
| Transformation with camera move | 8s |
| Interpolation (first-and-last-frame) | 8s |

Longer is not always better. 4s of clean action beats 8s of drifting motion.

## Continuity strategy

**Use `ingredients_to_video` when:**
- Same character appears in shots 2+
- A product or logo must stay identical across shots
- A specific visual style must persist

**Use `first_and_last_frame` when:**
- Explicit camera transformation (push-in, arc, crane-up)
- POV change (front of subject → behind subject)
- Mood transition inside one shot (day → dusk)

**Use `image_to_video` when:**
- The hero image is the selling point (product shot, iconic composition)
- You need guaranteed composition fidelity on the first frame


## Character consistency recipe

1. Generate one high-quality reference image per character with Nano Banana.
2. Store it at a stable path in `work/frames/refs/char_<id>.png`.
3. Write the path to `character_bible[i].reference_image_path`.
4. For any shot featuring that character, set workflow to `ingredients_to_video` and add the reference path to `continuity.reference_images`.
5. In `subject`, copy the character's locked description verbatim.

## Screen direction rule

If a character moves frame-right-to-left in shot N, they should continue frame-right-to-left in shot N+1 — unless crossing the 180-degree line is *meaningful* (shift in power, reversal, rupture). Flag deliberate crosses in `continuity.links_to_prev`.

## Audio chunking

Dialogue splits across shots. A sentence that spans shots N and N+1 becomes unnatural — Veo generates each clip in isolation. Keep dialogue lines inside a single shot. If a speech is long, break it at a natural pause.

## Common traps

- **Trying to fit a 15s scene into one clip.** Veo caps at 8s. Chunk.
- **Using "no X" in a prompt.** Describe what IS there instead.
- **Leaving character descriptions vague.** Every shot needs the locked verbatim description.
- **Over-prompting at 4s.** Short clips need simple prompts; too much detail fragments the output.
- **Ignoring audio.** Silent shots feel dead. Even atmospheric shots should specify ambient.

## Source

- Veo 3.1 prompting guide constraints (Google Cloud, 2025)
