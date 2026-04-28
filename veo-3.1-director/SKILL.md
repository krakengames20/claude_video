---
name: veo-3.1-director
description: Generate video clips with Veo 3.1 via the Gemini API, and QA each clip for defects. Three generation modes — image_to_video, first+last frame interpolation, and video extension. Claude analyzes the frame, the user provides prompt direction, and Claude crafts a simple literal prompt. No auto-augmentation, no complex workflows.
---

# veo-3.1-director

## Role in the pipeline

Takes approved storyboard frames and produces video clips. Each clip is QA'd against a four-axis defect rubric. Never proceed to video generation without explicit user sign-off on the storyboard frames.

## Three generation modes

### Mode 1: `image_to_video` (default)

First frame only. The base image sets the scene; the prompt describes what happens next.

```bash
python scripts/generate_video.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/videos/ \
    --backend vertex \
    --prompt-override "the family plays ball, then gravity shifts and they float"
```

### Mode 2: `first_and_last_frame` (interpolation)

Both first and last frame images. Veo interpolates the motion between them. Use when you need precise control over where the shot ends — e.g., a character must reach a specific position.

```bash
python scripts/generate_video.py \
    --shot-id shot_02 \
    --shot-list work/shot_list.json \
    --last-frame WORK/FRAMES/LAST/shot_01_last.png \
    --out work/videos/ \
    --backend vertex \
    --prompt-override "gravity shifts and objects float upward"
```

### Mode 3: `extend_video` (continuation)

Continue from the last second of a Veo-generated video. Veo reads the final 24 frames and generates a ~7-second continuation. Chain up to 20 times for ~148s total.

**Only available on Veo 3.1 / 3.1 Fast — NOT on Veo 3.1 Lite.** The script automatically uses the full model (`veo-3.1-generate-preview`) for extension, regardless of the default model setting.

```bash
python scripts/generate_video.py \
    --shot-id shot_02 \
    --shot-list work/shot_list.json \
    --extend-video work/videos/shot_01.mp4 \
    --out work/videos/ \
    --backend vertex \
    --prompt-override "the politician continues speaking, gesturing with right hand"
```

### Continuity strategy: chaining shots via last-frame extraction

For seamless transitions on Veo 3.1 Lite (which lacks video extension), use the last-frame extraction workflow:

1. Generate shot N with `image_to_video`
2. Extract the last frame: `python shared/extract_last_frame.py --video work/videos/shot_N.mp4 --out work/frames/last/shot_N_last.png`
3. Use that extracted frame as the FIRST frame of shot N+1 (set `continuity.first_frame_image` in the shot list)
4. Optionally also provide a `--last-frame` for even tighter control

This gives visual continuity between shots — the next shot starts exactly where the previous one ended.

## Python API (importable functions)

```python
from generate_video import image_to_video, first_and_last_frame_to_video, extend_video

# Mode 1: first frame only
image_to_video(
    first_frame_path="work/frames/shot_01_first.png",
    prompt="the family plays ball",
    out_path=Path("work/videos/"),
    shot_id="shot_01",
    duration_s=8,
    number_of_videos=2,
)

# Mode 2: first + last frame
first_and_last_frame_to_video(
    first_frame_path="work/frames/shot_02_first.png",
    last_frame_path="work/frames/last/shot_01_last.png",
    prompt="gravity shifts and objects float upward",
    out_path=Path("work/videos/"),
    shot_id="shot_02",
    duration_s=8,
    number_of_videos=2,
)

# Mode 3: extend video (full Veo 3.1 only)
extend_video(
    video_path="work/videos/shot_01.mp4",
    prompt="the politician continues speaking",
    out_path=Path("work/videos/"),
    shot_id="shot_01_ext",
    number_of_videos=2,
)
```

All three return `list[Path]` — the saved video file paths.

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

### What NOT to do

- **Don't auto-augment.** No `cfg.augment_prompt()` for video. The style is in the image already.
- **Don't describe the image back to Veo.** It can see the image. Describe what happens next.
- **Don't stack multiple events.** "A happens, then B happens, then C happens" = bad.
- **Don't use cinematography jargon in prompts.** "Slow dolly push-in with shallow DOF" means nothing to Veo. Just say what moves.
- **Don't describe characters in detail.** The image carries their appearance. Say "the man" or "the family", not their full description.
- **Max 2 moving subjects per shot.** Veo renders 3+ subjects with identical motion — they all move the same direction or clump together.

### Claude's role before prompting

Before generating video for a shot, Claude must:

1. **Look at the storyboard frame** — read the image to understand composition, characters present, environment, lighting.
2. **Understand the shot intent** — what should change between start and end of the clip.
3. **Ask the user for prompt direction** — the user provides the key idea or action.
4. **Craft a simple literal prompt** — translate the user's direction into physical actions Veo can render.

## Parameter defaults

| Parameter | Value | Source |
|---|---|---|
| `model` | `veo-3.1-lite-generate-preview` | default (extension uses `veo-3.1-generate-preview`) |
| `image` | from `shot.continuity.first_frame_image` | **mandatory** for modes 1 & 2 |
| `last_frame` | from `--last-frame` arg | optional, mode 2 only |
| `video` | from `--extend-video` arg | mode 3 only |
| `aspect_ratio` | from `cfg.ASPECT_RATIO` | `shared/config.py` |
| `duration_seconds` | from `shot.duration_s` | default 8 (modes 1 & 2 only) |
| `resolution` | from `cfg.RESOLUTION` | `shared/config.py` |
| `number_of_videos` | 2 | `--number-of-videos`, range 1-4 |
| `negative_prompt` | merged from shot + global anti-drift | `cfg.negative_prompt()` |

## Multi-video output

With `number_of_videos > 1`, videos are saved with a `_v1`, `_v2`, etc. suffix:

```
work/videos/shot_01_v1.mp4
work/videos/shot_01_v2.mp4
```

Each gets a matching `.txt` prompt file. When `number_of_videos=1`, no suffix is added.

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

### `shared/extract_last_frame.py` — extract last frame for continuity

```bash
# Single video
py -3 shared/extract_last_frame.py --video work/videos/shot_01.mp4 --out work/frames/last/shot_01_last.png

# By shot ID (auto-finds video in WORK/VIDEOS/ tree)
py -3 shared/extract_last_frame.py --shot-id shot_01

# Batch: all videos in a directory
py -3 shared/extract_last_frame.py --video-dir work/videos --out-dir work/frames/last

# Step back N frames from the end (e.g., skip a distorted last frame)
py -3 shared/extract_last_frame.py --video work/videos/shot_01.mp4 --offset 2
```

### `shared/generate_audio.py` — ElevenLabs SFX and dialogue

Requires `ELEVENLABS_API_KEY` in `.env`.

```bash
py -3 shared/generate_audio.py sfx "metallic wind on a barren moon" --duration 8 --out WORK/AUDIO/ambient.mp3
py -3 shared/generate_audio.py tts "Send drones now." --voice "George" --out WORK/AUDIO/kess_line.mp3
py -3 shared/generate_audio.py voices   # list available voices
```

## Environment

```bash
pip install google-genai python-dotenv
# Vertex AI (required for Veo 3.1)
gcloud auth application-default login
```

Veo 3.1 Lite is available on both Gemini API and Vertex AI. Video extension (mode 3) requires the full Veo 3.1 model on Vertex AI.
