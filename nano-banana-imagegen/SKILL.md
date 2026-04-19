---
name: nano-banana-imagegen
description: Generate and QA storyboard frames using Nano Banana Pro (gemini-3-pro-image-preview). Use when a shot needs a first-frame or reference image before Veo video generation. Always pass style reference + character reference images as multi-modal input. Always run image QA after generation.
---

# nano-banana-imagegen

## Role in the pipeline

Frames produced here feed Veo as first-frame, last-frame, or ingredient references. If the frame is wrong, the video will be wrong — image QA is not optional.

## Input / transformation / output

**Input:** a single shot from `shot_list.json`, or a character entry from `character_bible`.

**Transformation:** construct an image prompt from the shot's five-part fields, attach style + character reference images, run `generate_frame.py`, then run `qa_image.py`.

**Output:** a PNG file under `work/frames/`, plus a `work/qa/<shot_id>_image.json` QA report. Pass = proceed. Fail = regenerate with amended prompt.

## Environment

```bash
pip install google-genai pillow python-dotenv
```

Requires either `GEMINI_API_KEY` in env or gcloud ADC with Vertex AI.

Model: `gemini-3-pro-image-preview` (Nano Banana Pro). Location for Vertex AI: `global`.

## The two pillars of visual consistency

### 1. Style reference image (controls look and feel)

**Always pass a style reference image.** Without one, outputs are generic and cartoony. The style ref image is the single most impactful lever for visual consistency — it anchors painterly quality, color grading, texture, and detail level.

Set `project.style_reference_image` in `shot_list.json`. The script reads it automatically. Override with `--style-ref <path>` on the CLI.

### 2. Character reference images (controls identity)

**Always pass character reference portraits when generating storyboard frames.** Without them, the model reinvents character faces, builds, and clothing in every frame, breaking consistency across shots.

The script auto-resolves character refs: it matches `character_bible` entries against the shot's `subject` field and includes any matching `reference_image_path` portraits. Override with `--char-ref <path>` on the CLI, or disable with `--no-auto-char-refs`.

## The correct generation order

This order is non-negotiable. Skipping steps causes downstream drift.

```
1. Generate character reference portraits (with style ref only)
   └── These are the identity anchors. Grey backdrop, full-body, neutral pose.
   └── Generated ONCE, then reused as input for all storyboard frames.

2. Generate storyboard frames (with style ref + character refs)
   └── Each frame receives: style ref image + character ref portraits for
       characters appearing in that shot + the text prompt.
   └── This ensures every frame has consistent characters AND consistent style.

3. Generate videos (with storyboard frame as Veo reference)
   └── The approved storyboard frame feeds Veo as a reference image,
       anchoring composition, physics, and visual style in the video.
```

## CLI reference

```bash
# Character reference portrait (style ref auto-loaded from project config)
python scripts/generate_frame.py \
    --character-id char_father \
    --shot-list work/shot_list.json \
    --out work/frames/refs/char_father.png

# Storyboard frame (style ref + character refs auto-loaded)
python scripts/generate_frame.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/frames/shot_01_first.png

# Manual overrides
python scripts/generate_frame.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --style-ref path/to/style.jpg \
    --char-ref work/frames/refs/char_father.png \
    --char-ref work/frames/refs/char_mother.png \
    --out work/frames/shot_01_first.png
```

## How to prompt Nano Banana

Nano Banana responds best to descriptive, concrete prompts. Not lists of adjectives — sentences that describe a scene.

### The prompt pattern

```
[shot size and camera angle] of [locked subject description], [action/pose],
[context/environment], [style_ambiance including lighting and color].
[style bible visual_style from project config].
```

The script automatically prepends multi-modal instructions when reference images are provided:
- Style refs: "Match the visual style, texture, and rendering technique..."
- Character refs: "Preserve their face, build, skin tone, hair, and clothing exactly as shown..."

### What to include in the text prompt

- **Locked character description verbatim.** Copy-paste from `character_bible`. Even with character ref images, the text reinforces identity.
- **Specific nouns, not categories.** "Bulky 1980s beige computer with a green monochrome CRT" beats "old computer".
- **Light source + quality.** "Lit from above by cold fluorescents" beats "bright lighting".
- **Style terms in text too.** Even with a style ref image, include "sgraffito", "heavy painterly texture", "impasto brushwork" to reinforce.

### What to leave out

- Multiple conflicting styles. The style ref image IS the style — text reinforces it.
- "Photoreal" or "photorealistic" — unless the project explicitly wants that.
- Vague mood words alone without concrete visual cues.
- Camera gear name-dropping beyond shot basics.

## Scene background continuity (image−1 rule)

When generating sequential frames in the same scene, **pass the previous approved frame as `--style-ref`** so the background, lighting, and environment stay locked. The model treats the style ref as a visual anchor — same plaza, same towers, same crowd density.

**Rule:** If the new shot shares the same location and camera perspective as the previous shot, reuse image−1 (the frame just generated/approved for that scene) as `--style-ref`. This replaces the project-level style ref for that call.

**When to skip:** When the camera cuts to a different location or a fundamentally different perspective within the scene. Examples:
- Shot 08 (FoxKilo at podium, wide) → Shot 09 (FoxKilo close-up, same podium) → **reuse 08 as style-ref for 09** (same background, tighter crop)
- Shot 09 (FoxKilo at podium) → Shot 10 (Alastair on walkway above) → **don't reuse** (different location/perspective)
- Shot 11 (FoxKilo hit, at podium) → Shot 12 (Kess rescues FoxKilo, same platform) → **reuse 11 as style-ref for 12** (same background)

**CLI example:**
```bash
# Shot 09 reuses shot 08's approved frame as style ref
python scripts/generate_frame.py \
    --shot-id shot_09 \
    --shot-list work/shot_list.json \
    --style-ref work/frames/shot_08_first.png \
    --char-ref work/frames/refs/liliane_foxkilo.jpg \
    --out work/frames/shot_09_first.png
```

## Generation flow (what the agent does)

1. **Check character refs exist.** If `work/frames/refs/` is empty or missing characters, generate character portraits first (step 1 in the generation order above).
2. Read the shot from `shot_list.json`.
3. **Determine style ref.** If this shot continues the same scene/location as the previous shot, use the previous approved frame as `--style-ref` (image−1 rule). Otherwise use the project-level style ref.
4. Run `generate_frame.py` with `--shot-id` (see CLI reference above). Character refs auto-resolve.
5. Run `qa_image.py` with `--image` and `--shot-id`.
6. If QA fails, read the report, amend the prompt, re-run step 4. Max 3 retries.

## Rate limits

Nano Banana Pro on Vertex AI has strict rate limits. When generating multiple frames:
- Run at most 2 parallel requests
- If you hit 429 RESOURCE_EXHAUSTED, wait 30s and retry sequentially

## Image QA rubric

The QA pass uses Gemini 2.5 Flash as a vision model. It checks:

1. **Intent match.** Does the image match `shot.intent`?
2. **Must-show presence.** Every item in `shot.qa_expectations.must_show` visible?
3. **Must-not-show absence.** Every item in `shot.qa_expectations.must_not_show` absent?
4. **Composition discipline.** Does the shot size / angle / depth match `shot.cinematography`?
5. **Character lock.** Do characters match their `character_bible` descriptions?
6. **Style consistency.** Does the frame match `project.style_bible`?

## When to regenerate vs. accept a warn

- `fail` on intent, must-show, must-not-show, or character_lock → regenerate.
- `warn` on composition or style_consistency → show user, ask whether to accept or regenerate.

## Human approval gate

After all frames pass QA, present them to the user for review before proceeding to video generation. **Never hand off to Veo without explicit user sign-off on the frames.** The user may request prompt adjustments, composition changes, or character corrections that automated QA cannot catch.

## Config system (`shared/config.py`)

`generate_frame.py` imports from `shared/config.py`, the central lexicon of named style keywords, characters, locations, and reference images.

### What config.py provides for image generation

- **`cfg.augment_prompt(prompt)`** — auto-appends sgraffito + lighting + palette style terms if not already present in the prompt
- **`cfg.character(id)`** — look up canonical character description and reference image path
- **`cfg.location(id)`** — look up canonical location description and reference images by view type
- **`cfg.style_prompt(keys)`** — expand named style keys into prompt text
- **`cfg.STYLES`** — the full dictionary of named style keywords

### Prompt logging

Every generated frame gets a `.txt` file saved alongside it (e.g., `shot_01_first.txt` next to `shot_01_first.png`). Contains the full prompt used. This lets you track what created each frame.

### Core descriptions to inject

When creating **new content** for a character or location, always inject the canonical description from `config.py`:

```python
from shared import config as cfg

# Get the locked character description
father = cfg.character("char_father")
desc = father["description"]  # use verbatim in prompts

# Get location with reference image
scar = cfg.location("the_scar")
ref = cfg.location_ref_image("the_scar", view="cinematic")
```

