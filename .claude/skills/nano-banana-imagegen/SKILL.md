---
name: nano-banana-imagegen
description: Generate and QA storyboard frames using Nano Banana Pro (gemini-3-pro-image-preview). Use when a shot needs a first-frame or reference image before Veo video generation. Always pass style reference + character reference images as multi-modal input. Always run image QA after generation. Designed to be invokable by a subagent so per-shot generation + QA loops stay out of the main conversation.
license: MIT
compatibility: "Python 3.10+. Requires google-genai, pillow, python-dotenv. Auth: GEMINI_API_KEY or `gcloud auth application-default login` (Vertex AI). Model: gemini-3-pro-image-preview."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# nano-banana-imagegen

## Role in the pipeline

**Image quality is the single most impactful factor for video output.** A great frame rescues a mediocre video prompt; nothing rescues a bad frame. Frames produced here feed Veo as first-frame, last-frame, or ingredient references — image QA is not optional.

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

## Ingredients to image — multi-reference at frame generation

**Pass all visual ingredients at the image generation step, not at video generation.** Nano Banana handles multi-reference input (style + characters + locations) far better than Veo does. A frame built from rich ingredients produces a strong base image — and the base image is the single most significant factor for video quality. Trying to inject character consistency or style at the video step produces worse results.

### The ingredients

1. **Style reference image** — controls look and feel. Without one, outputs are generic and cartoony. Set `project.style_reference_image` in `shot_list.json` or override with `--style-ref <path>`.

2. **Character reference images** — controls identity. Without them, the model reinvents faces, builds, and clothing every frame. The script auto-resolves character refs from `character_bible` entries. Override with `--char-ref <path>`.

3. **Location reference images** — controls environment. Check `input/locations/` for user-provided location references. Use as `--style-ref` when the location matters more than the project-level style.

### Where ingredients come from

- **User-provided references** live in `input/characters/` and `input/locations/` — check these first
- **AI-generated character portraits** live in `work/frames/refs/` — generated once, reused everywhere
- **Previous approved frames** serve as style refs for scene continuity (image-1 rule)

## The correct generation order

This order is non-negotiable. Skipping steps causes downstream drift.

```
1. Generate character reference portraits (with style ref + input/characters/ refs)
   └── Identity anchors. Grey backdrop, full-body, neutral pose.
   └── Generated ONCE, then reused as input for all storyboard frames.

2. Generate storyboard frames (with ALL ingredients: style ref + character refs + location refs)
   └── Each frame receives every available ingredient for that shot.
   └── This is where consistency is locked — not at video generation.

3. Generate videos (with approved storyboard frame as Veo's reference)
   └── The frame carries style, composition, and identity into the video.
   └── Veo's job is motion, not identity or style.
```

## CLI reference

```bash
# Character reference portrait (style ref auto-loaded from project config)
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
    --character-id char_father \
    --shot-list work/shot_list.json \
    --out work/frames/refs/char_father.png

# Storyboard frame (style ref + character refs auto-loaded)
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/frames/shot_01_first.png

# Manual overrides
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --style-ref path/to/style.jpg \
    --char-ref work/frames/refs/char_father.png \
    --char-ref work/frames/refs/char_mother.png \
    --out work/frames/shot_01_first.png
```

## How to prompt Nano Banana

Descriptive, concrete prompts — sentences that describe a scene, not lists of adjectives. Prefer medium and full-body compositions — these generate the most consistent video downstream.

### The prompt pattern

```
[shot size and camera angle] of [locked subject description], [action/pose],
[context/environment], [style_ambiance including lighting and color].
[style bible visual_style from project config].
```

The script automatically prepends multi-modal instructions when reference images are provided:
- Style refs: "Match the visual style, texture, and rendering technique..."
- Character refs: "Preserve their face, build, skin tone, hair, and clothing exactly as shown..."

### What to include

- **Locked character description verbatim.** Copy-paste from `character_bible`. Even with character ref images, the text reinforces identity.
- **Specific nouns, not categories.** "Bulky 1980s beige computer with a green monochrome CRT" beats "old computer".
- **Light source + quality.** "Lit from above by cold fluorescents" beats "bright lighting".

### What to leave out

- Multiple conflicting styles. The style ref image IS the style — text reinforces it.
- Vague mood words alone without concrete visual cues.
- "Photoreal" or "photorealistic" — unless the project explicitly wants that.

## Scene background continuity (image−1 rule)

When generating sequential frames in the same scene, **pass the previous approved frame as `--style-ref`** so the background, lighting, and environment stay locked. The model treats the style ref as a visual anchor — same plaza, same towers, same crowd density.

**Rule:** If the new shot shares the same location and camera perspective as the previous shot, reuse image−1 (the frame just generated/approved for that scene) as `--style-ref`. This replaces the project-level style ref for that call.

**When to skip:** When the camera cuts to a different location or a fundamentally different perspective within the scene. Examples:
- Shot 03 (speaker at podium, wide) → Shot 04 (speaker close-up, same podium) → **reuse 03 as style-ref for 04** (same background, tighter crop)
- Shot 04 (speaker at podium) → Shot 05 (antagonist on rooftop above) → **don't reuse** (different location/perspective)
- Shot 06 (speaker falls, at podium) → Shot 07 (ally rescues speaker, same platform) → **reuse 06 as style-ref for 07** (same background)

**CLI example:**
```bash
# Shot 04 reuses shot 03's approved frame as style ref
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
    --shot-id shot_04 \
    --shot-list work/shot_list.json \
    --style-ref work/frames/shot_03_first.png \
    --char-ref work/frames/refs/char_speaker.jpg \
    --out work/frames/shot_04_first.png
```

## Generation flow (what the agent does)

1. **Check character refs exist.** If `work/frames/refs/` is empty or missing characters, generate character portraits first (step 1 in the generation order above).
2. Read the shot from `shot_list.json`.
3. **Determine style ref.** If this shot continues the same scene/location as the previous shot, use the previous approved frame as `--style-ref` (image−1 rule). Otherwise use the project-level style ref.
4. Run `.claude/skills/nano-banana-imagegen/scripts/generate_frame.py` with `--shot-id` (see CLI reference above). Character refs auto-resolve.
5. Run `.claude/skills/nano-banana-imagegen/scripts/qa_image.py` with `--image` and `--shot-id`.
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

