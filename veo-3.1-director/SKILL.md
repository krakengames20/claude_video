---
name: veo-3.1-director
description: Generate video clips with Veo 3.1 via the Gemini API, and QA each clip for defects. Always uses image_to_video — every generation requires a base image. Claude analyzes the frame, the user provides prompt direction, and Claude crafts a simple literal prompt. No auto-augmentation, no complex workflows.
---

# veo-3.1-director

## Role in the pipeline

Takes approved storyboard frames and produces video clips. Each clip is QA'd against a four-axis defect rubric. Never proceed to video generation without explicit user sign-off on the storyboard frames.

## The one workflow: image_to_video

Every Veo generation attaches a base image. No exceptions. The code errors out if no image is provided. There is no `ingredients_to_video`, no `first_and_last_frame` — just image + simple text prompt.

## How to prompt Veo 3.1

**Veo is literal.** It does not interpret abstract intent — it renders physical actions. The prompt must describe what is visibly happening on screen, not what the audience should feel.

### The core rule: translate intent into physical action

Before writing a prompt, ask yourself:

> "What is the physical manifestation of this scene's intent? How do I translate the idea into something a literal video model will understand?"

| Intent | Bad prompt (abstract) | Good prompt (physical) |
|--------|----------------------|----------------------|
| Characters are surprised | "the family is shocked by the gravity event" | "the family looks around repeatedly, turning their heads left and right, trying to understand what is happening" |
| City is peaceful | "a peaceful industrial city" | "robots and drones move about peacefully. The robots with drills move forward around the city while drones fly about" |
| Gravity is failing | "gravity begins to weaken" | "small objects and dust start floating upward slowly, as if in outer space" |
| A moment of joy | "the child feels happy" | "the child laughs and reaches toward a ball floating past her face" |

### Prompt structure: situation THEN event

Every prompt has at most two parts:

1. **Starting situation** — what is happening at the start
2. **New event** — one thing that changes

Never pack more than one situation + one event into a single prompt. Veo handles simple sequences well and complex ones badly.

### Examples from production

**Shot 01** (family setup → gravity shift):
> "the family is playing ball. At some point there is a gravity shift, and the family starts to float in the air, looking amused."

**Shot 04** (on the ladder during gravity event):
> "the characters hold on to the ladder and look at each other and around while debris floats slowly upward around them (as if in outer space)."

**Shot 06** (cityscape with mining robots):
> "robots and drones move about peacefully. The robots with the drills move forward around the city while drones fly about."

Note how shot 06 uses "peacefully" to counteract a dusty image that could be misread as destruction. When the image could be misinterpreted, add a word that steers Veo's reading of it.

### What NOT to do

- **Don't auto-augment.** No `cfg.augment_prompt()` for video. The style is in the image already.
- **Don't describe the image back to Veo.** It can see the image. Describe what happens next.
- **Don't stack multiple events.** "A happens, then B happens, then C happens" = bad.
- **Don't use cinematography jargon in prompts.** "Slow dolly push-in with shallow DOF" means nothing to Veo. Just say what moves.
- **Don't describe characters in detail.** The image carries their appearance. Say "the man" or "the family", not their full description.
- **Max 2 moving subjects per shot.** Veo renders 3+ subjects with identical motion — they all move the same direction or clump together. Design frames and prompts around 1–2 subjects. If the scene needs a swarm/crowd, either focus on 1–2 and leave the rest in the background, or split into multiple shots.

### Claude's role before prompting

Before generating video for a shot, Claude must:

1. **Look at the storyboard frame** — read the image to understand composition, characters present, environment, lighting.
2. **Understand the shot intent** — what should change between start and end of the clip.
3. **Ask the user for prompt direction** — the user provides the key idea or action.
4. **Craft a simple literal prompt** — translate the user's direction into physical actions Veo can render.

## CLI reference

```bash
# With prompt override (primary usage)
python scripts/generate_video.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/videos/shot_01.mp4 \
    --backend vertex \
    --prompt-override "the family plays ball, then gravity shifts and they float"

# With video_prompt field in shot_list.json
python scripts/generate_video.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/videos/shot_01.mp4 \
    --backend vertex
```

The script reads `shot.video_prompt` from the JSON if `--prompt-override` is not given. One of the two must exist or the script errors out.

## Environment

```bash
pip install google-genai python-dotenv
# Vertex AI (required for Veo 3.1)
gcloud auth application-default login
```

Veo 3.1 (`veo-3.1-generate-001`) is only available on Vertex AI (`us-central1`). Always use `--backend vertex`.

## Parameter defaults

| Parameter | Value | Source |
|---|---|---|
| `model` | `veo-3.1-generate-001` | fixed |
| `image` | from `shot.continuity.first_frame_image` | **mandatory** |
| `aspect_ratio` | from `cfg.ASPECT_RATIO` | `shared/config.py` |
| `duration_seconds` | from `shot.duration_s` | default 8 |
| `resolution` | from `cfg.RESOLUTION` | `shared/config.py` |
| `negative_prompt` | merged from shot + global anti-drift | `cfg.negative_prompt()` |

## Video QA rubric — the four reject axes

Run `qa_video.py` after every clip. Four axes:

1. **Anatomical integrity.** Hands, faces, limbs. No morphing, extra fingers, face melting.
2. **Lip-sync.** Only when dialogue is present. Mouth movement must match speech.
3. **Prompt adherence.** Subject, action, setting match the brief.
4. **Physics / continuity.** Objects don't teleport. Motion is plausible.

Any axis = `fail` → clip rejected. Axis = `warn` → surface to user, don't auto-reject.

## QA grading

Videos are graded A-F and copied to `WORK/VIDEOS/{grade}/`:

| Grade | Criteria | keep |
|-------|----------|------|
| A | All axes pass, no issues | true |
| B | All axes pass, minor cosmetic notes | true |
| C | One+ warns, no fails | true |
| D | Exactly one fail | false |
| F | Two+ fails | false |

**All videos are always kept.** The user inspects and deletes manually.

## Prompt logging

Every generated video gets a `.txt` file alongside it with the full prompt and negative prompt used.

## Post-production utilities

### `shared/video_utils.py` — edit keeper clips

```bash
py -3 shared/video_utils.py chunk  <video> <start> <end>                    # extract time range
py -3 shared/video_utils.py stitch <video1> <video2> [...]                  # concatenate in order
py -3 shared/video_utils.py fade   <video> --fade-in 1.0 --fade-out 2.0    # fade to/from black
py -3 shared/video_utils.py audio-overlay <video> <audio> [--volume 0.5] [--offset 1.5]  # mix audio onto video
```

All commands accept `--out` for a custom output path. Default naming is auto-generated.

### `shared/generate_audio.py` — ElevenLabs SFX and dialogue

Requires `ELEVENLABS_API_KEY` in `.env`.

```bash
py -3 shared/generate_audio.py sfx "metallic wind on a barren moon" --duration 8 --out WORK/AUDIO/ambient.mp3
py -3 shared/generate_audio.py tts "Send drones now." --voice "George" --out WORK/AUDIO/kess_line.mp3
py -3 shared/generate_audio.py voices   # list available voices
```
