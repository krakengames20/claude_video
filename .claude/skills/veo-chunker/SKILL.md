---
name: veo-chunker
description: Fit a storyboard to Veo 3.1's runtime constraints. Use after storyboard-designer has produced a shot list, before any video is generated. Picks the correct Veo workflow per shot (image-to-video, first-and-last-frame, or ingredients-to-video) and locks durations to 4, 6, or 8 seconds. Every workflow requires at least one reference image. Triggers include "chunk this for Veo", "prepare shots for video gen", or as an automatic step after storyboarding.
license: MIT
compatibility: "Python 3.10+. No external API calls. Reads storyboard output and produces shot intents consumable by nano-banana-imagegen and veo-3-1-director."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# veo-chunker

## Why this step exists

Veo 3.1 has hard constraints. Ignoring them wastes generations and produces incoherent output. This skill enforces them before a single API call is made.

## The constraints

- **Duration per clip:** exactly 4, 6, or 8 seconds. No other values.
- **Resolution:** 720p or 1080p.
- **Aspect ratio:** 16:9 or 9:16 only.
- **Audio:** Veo 3.1 generates synchronized audio from the prompt. Dialogue needs quotation marks; SFX and ambient are described in separate sentences.
- **Reference images:** up to 3 per shot (for ingredients-to-video).
- **Best duration heuristic:** 8s for atmospheric/sweeping shots, 4–6s for complex action (reduces artifact frequency).

## Input / transformation / output

**Input:** `shot_list.json` from `storyboard-designer` (with empty `continuity.workflow` fields).

**Transformation:** for each shot, pick the right Veo workflow and fill in `continuity` and `duration_s`.

**Output:** updated `shot_list.json` with every shot's `continuity.workflow` set and durations locked.

## Workflow selector

Decide per shot. This is the most important decision in the pipeline.

| If the shot needs... | Use workflow | Why |
|---|---|---|
| A specific starting composition locked down | `image_to_video` | Best prompt adherence; the frame anchors the scene |
| A specific camera move between two compositions | `first_and_last_frame` | Veo smoothly interpolates and generates audio |
| Character consistency across multiple shots | `ingredients_to_video` | Reference images lock character/style across clips |
| Style/product consistency across shots | `ingredients_to_video` | Same mechanism, different references |
| A camera transformation between two compositions | `first_and_last_frame` | Veo interpolates smoothly between frames |

### Decision rules

1. **If the shot has a named character from `character_bible` AND another shot also features that character**, set `continuity.workflow = "ingredients_to_video"` and add the character's `reference_image_path` to `continuity.reference_images`.

2. **If the shot's emotional beat includes a camera-revealed transformation** (e.g., push-in from wide to close-up, 180-degree arc, reveal), set `continuity.workflow = "first_and_last_frame"`. Generate both frames with Nano Banana.

3. **If the shot is a single composition that needs to look exactly right** (product shot, iconic frame, hero shot), set `continuity.workflow = "image_to_video"`. The base image is the most significant factor for video quality — invest in frame quality here.

4. **If the shot is atmospheric and standalone** (establishing, b-roll), use `image_to_video` with a storyboard frame to anchor the composition. Never generate without a reference image.

## Duration selector

Prefer slow, controlled movement at any duration. If fast action is required, use 4s — shorter clips produce fewer artifacts from complex motion.

| Shot nature | Pick |
|---|---|
| Atmospheric, sweeping, building tension | 8s |
| Dialogue exchange (single line) | 6s |
| Complex or fast action | 4s (longer raises artifact risk) |
| Reveal / reaction | 4–6s |
| Interpolation (first-and-last-frame) | 8s |

Record the chosen duration in `shot.duration_s`.

## Cross-shot continuity planning

Before saving, walk the shot list and enforce continuity:

- **Character continuity:** any character appearing in 2+ shots must have a locked `reference_image_path` in `character_bible` and be referenced via `ingredients_to_video` in those shots.
- **Style continuity:** every shot's `style_ambiance` must inherit from `project.style_bible`. If a shot deviates, it's a deliberate mood break — flag it in `continuity.links_to_prev`.

## Negative prompts

For any shot where the QA expectations include a `must_not_show`, convert into an affirmative negative prompt and write it to `shot.negative_prompt`.

**Right:** `"a quiet empty corridor with no other people and no signage"`
**Wrong:** `"no people, no signage"`

Veo responds better to descriptions of what's present than to direct negations.

## Output behavior

Write the updated `shot_list.json` back to the same path. Print a one-line summary:

> *Chunked N shots → M image-to-video, K first-and-last-frame, J ingredients-to-video. Total runtime: Ys. Handing to nano-banana-imagegen.*
