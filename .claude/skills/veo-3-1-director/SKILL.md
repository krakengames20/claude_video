---
name: veo-3-1-director
description: Generate video clips with Veo 3.1 via the Gemini API or Vertex AI, and QA each clip for defects. Three generation modes — image_to_video, first+last frame interpolation, and video extension. Claude analyzes the frame, the user provides prompt direction, and Claude crafts a simple literal prompt. No auto-augmentation, no complex workflows.
license: MIT
compatibility: "Python 3.10+. Requires google-genai and python-dotenv. Auth: GEMINI_API_KEY or `gcloud auth application-default login` (Vertex AI). Veo 3.1 Lite available on both backends; video extension (mode 3) requires the full Veo 3.1 model on Vertex AI."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# veo-3-1-director

## Role in the pipeline

Takes approved storyboard frames and produces video clips. Each clip is QA'd against a four-axis defect rubric. Never proceed to video generation without explicit user sign-off on the storyboard frames.

## Prerequisite: subagent-driven planning and image generation

Generating a storyboard and its frames is context-heavy: every shot's prompt, every reference image attached, every QA report. Doing this in the main conversation buries the user under intermediate output and burns context the director step still needs.

**Before any video is generated, you MUST ask the user once:**

> "I'd like to spin up subagents to handle storyboard planning and per-shot image generation + QA in isolation. Each subagent works on one beat (or a small group), reports back only the approved frame path. Is that ok?"

If the user agrees, dispatch the work:

- One subagent per beat (or grouped by scene) for `storyboard-designer` + `nano-banana-imagegen`.
- Each subagent runs its own image QA loop using `qa_image.py` and only returns the final approved frame path + QA report path.
- Aggregate the returned frame paths in the main conversation and present them at the **human approval gate** before invoking this skill.

If the user declines, run everything in the main conversation and accept the context cost.

Do not silently skip this question — the user needs to consent to the parallel dispatch because subagent runs are billed and visible in the session log.

## Three generation modes

### Mode 1: `image_to_video` (default)

First frame only. The base image sets the scene; the prompt describes what happens next.

```bash
python .claude/skills/veo-3-1-director/scripts/generate_video.py \
    --shot-id shot_01 \
    --shot-list work/shot_list.json \
    --out work/videos/ \
    --backend vertex \
    --prompt-override "the family plays ball, then gravity shifts and they float"
```

### Mode 2: `first_and_last_frame` (interpolation)

Both first and last frame images. Veo interpolates the motion between them. Use when you need precise control over where the shot ends — e.g., a character must reach a specific position.

```bash
python .claude/skills/veo-3-1-director/scripts/generate_video.py \
    --shot-id shot_02 \
    --shot-list work/shot_list.json \
    --last-frame work/frames/last/shot_01_last.png \
    --out work/videos/ \
    --backend vertex \
    --prompt-override "gravity shifts and objects float upward"
```

### Mode 3: `extend_video` (continuation)

Continue from the last second of a Veo-generated video. Veo reads the final 24 frames and generates a ~7-second continuation. Chain up to 20 times for ~148s total.

**Only available on Veo 3.1 / 3.1 Fast — NOT on Veo 3.1 Lite.** The script automatically uses the full model (`veo-3.1-generate-preview`) for extension, regardless of the default model setting.

```bash
python .claude/skills/veo-3-1-director/scripts/generate_video.py \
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
2. Extract the last frame: `python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py --video work/videos/shot_N.mp4 --out work/frames/last/shot_N_last.png`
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

The base image is the most significant factor — it carries style, composition, and character identity. The prompt's job is to describe what happens next, simply and literally.

### Core rules

1. **Be a director.** Translate intent into physical action. "The family looks around, turning heads left and right" not "the family is shocked." Every word should describe something visible on screen.
2. **Keep it simple.** One situation, then one thing changes. Max 1-2 characters and 1-2 actions per prompt. Veo handles simple sequences well and complex ones badly.
3. **Prioritize slow movement.** Use the word "slow" — AI renders controlled motion far better than fast action.
4. **Reiterate shot framing.** Even if the image implies the angle, restate it plainly: "over the shoulder shot", "medium shot". Skip technical jargon ("shallow DOF dolly push-in").
5. **Repeat critical constraints.** If "static camera" or "slow" matters, state it at both the start and end of the prompt.
6. **Don't describe the image back.** Veo can see it. Don't restate characters in detail — say "the man" or "the family". Don't auto-augment with `cfg.augment_prompt()`.
7. **Optimize subjects.** Prefer medium/full-body framing. Avoid crowds and small moving faces — they deform. 3+ moving subjects all move identically.

| Abstract (bad) | Physical (good) |
|---|---|
| "the family is shocked" | "the family looks around slowly, turning their heads left and right" |
| "gravity begins to weaken" | "small objects and dust start floating upward slowly" |

### Before prompting each shot

1. Look at the storyboard frame — understand what's in it.
2. Understand the shot intent — what changes.
3. Ask the user for prompt direction.
4. Craft a simple literal prompt from their direction.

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
| ~~negative_prompt~~ | **Not supported** by Veo API — omitted | N/A |

## Multi-video output

With `number_of_videos > 1`, videos are saved with a `_v1`, `_v2`, etc. suffix:

```
work/videos/shot_01_v1.mp4
work/videos/shot_01_v2.mp4
```

Each gets a matching `.txt` prompt file. When `number_of_videos=1`, no suffix is added.

## Video QA rubric — the four reject axes

Run `.claude/skills/veo-3-1-director/scripts/qa_video.py` after every clip. Four axes:

1. **Anatomical integrity.** Hands, faces, limbs. No morphing, extra fingers, face melting.
2. **Lip-sync.** Only when dialogue is present. Mouth movement must match speech.
3. **Prompt adherence.** Subject, action, setting match the brief.
4. **Physics / continuity.** Objects don't teleport. Motion is plausible.

Any axis = `fail` → clip rejected. Axis = `warn` → surface to user, don't auto-reject.

## QA grading

Videos are graded A-F. `qa_video.py` renames the file in place with the grade as a **suffix**, then `video-pipeline-file-ops/sort_graded.py` can move them into `work/videos/{grade}/` on demand.

| Grade | Criteria | keep |
|-------|----------|------|
| A | All axes pass, no issues | true |
| B | All axes pass, minor cosmetic notes | true |
| C | One+ warns, no fails | true |
| D | Exactly one fail | false |
| F | Two+ fails | false |

**All videos are always kept.** The user inspects and deletes manually.

### Naming convention (important)

Grade is appended at the **end** of the filename, never the front:

```
shot_01_v1.mp4       (before QA)
shot_01_v1_A.mp4     (after QA)
shot_01_v1_A_QA.json (sidecar)
```

The shot index (`shot_01`, `shot_02`, ...) is the position in the beat track. Keeping it as the leading token preserves narrative order under natural / alphabetical sort in any file browser, video-editor bin, or directory iterator. A grade prefix would re-sort the directory by quality and destroy that order.

Do not rename graded files to put the grade in front. `sort_graded.py` and downstream tooling rely on the suffix pattern `*_{A-F}.mp4`.

## Prompt logging

Every generated video gets a `.txt` file alongside it with the full prompt and negative prompt used.

## Environment

```bash
pip install google-genai python-dotenv
# Vertex AI (required for Veo 3.1)
gcloud auth application-default login
```

Veo 3.1 Lite is available on both Gemini API and Vertex AI. Video extension (mode 3) requires the full Veo 3.1 model on Vertex AI.
