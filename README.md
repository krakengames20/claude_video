# Veo Storyboard Pack

A set of Claude Code skills for turning a brainstorm into Veo 3.1 video clips via a storyboard-first workflow with quality gates at every step.

## Skills

| Slash command | What it does |
|---|---|
| `/storyboard-designer` | Brainstorm → beats → shot intents. Writes `work/shot_list.json`. |
| `/veo-chunker` | Fits shot intents to Veo's 4/6/8s constraints. Picks generation mode per shot. |
| `/nano-banana-imagegen` | Generates storyboard frames with Nano Banana Pro + runs image QA. |
| `/veo-3.1-director` | Generates video clips with Veo 3.1 + runs video QA (grade A-F). |

## The pipeline

```
brainstorm → storyboard → chunk for Veo → generate frames → image QA
→ human approval → generate videos → video QA → deliver
```

Each step reads and writes `work/shot_list.json` — that's the single source of truth. See `shared/shot-list-schema.json` for the data contract.

The orchestrator (`CLAUDE.md`) drives the pipeline automatically after you describe a video idea. You can also invoke any skill manually via its slash command.

## Repository structure

```
.claude/
  skills/
    storyboard-designer/   SKILL.md + references/
    veo-chunker/           SKILL.md + references/
    nano-banana-imagegen/  SKILL.md + scripts/ + references/
    veo-3.1-director/      SKILL.md + scripts/ + references/
input/                     user-provided reference material
  characters/              character reference photos/art
  locations/               location reference photos/art
shared/
  config.py                style keywords, characters, locations (customize per project)
  STYLESHEET.md            visual style guide template (customize per project)
  shot-list-schema.json    the data contract every skill reads/writes
  extract_last_frame.py    continuity: extract last frame from a video
  video_utils.py           post-production: chunk, stitch, fade, audio-overlay
  generate_audio.py        ElevenLabs SFX and TTS
  pipeline_flow_simple.mmd full pipeline as a Mermaid diagram
work/                      all generated outputs (pre-initialized)
  frames/                  storyboard frames: shot_XX_first.png + .txt prompt log
    refs/                  AI-generated character portraits: char_<id>.png
    last/                  extracted last frames: shot_XX_last.png
  videos/                  Veo outputs: shot_XX_v1.mp4 + .txt prompt log
    A/ B/ C/ D/ F/         QA grade folders (all kept, user deletes manually)
  qa/                      QA reports: shot_XX_image.json, shot_XX_video.json
  audio/                   ElevenLabs SFX and dialogue
CLAUDE.md                  orchestrator: tone rules + pipeline sequence
```

## Setup

```bash
pip install google-genai pillow python-dotenv

# Option A: Gemini API key
export GEMINI_API_KEY="..."

# Option B: Vertex AI via gcloud ADC
gcloud auth application-default login
```

For audio generation (optional): set `ELEVENLABS_API_KEY` in `.env`.

## Customizing for your project

1. **`shared/config.py`** — Replace placeholder characters, locations, and style keywords with your project's content. Keep the helper functions unchanged.
2. **`shared/STYLESHEET.md`** — Fill in your art style, color palette, lighting approach, and rendering modes.
3. Place style reference images in the project directory and set `project.style_reference_image` in your shot list.

## Models used

| Purpose | Model ID |
|---|---|
| Frame generation | `gemini-3-pro-image-preview` |
| Image QA | `gemini-2.5-flash` |
| Video generation | `veo-3.1-lite-generate-preview` (default) |
| Video QA | `gemini-2.5-flash` |

## Running manually

```bash
# Generate a character reference portrait
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
  --character-id char_001 \
  --shot-list work/shot_list.json \
  --out work/frames/refs/char_001.png

# Generate a storyboard frame
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --out work/frames/shot_01_first.png

# QA a frame
python .claude/skills/nano-banana-imagegen/scripts/qa_image.py \
  --image work/frames/shot_01_first.png \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --report work/qa/shot_01_image.json

# Generate a video clip
python .claude/skills/veo-3.1-director/scripts/generate_video.py \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --out work/videos/

# QA a video clip
python .claude/skills/veo-3.1-director/scripts/qa_video.py \
  --video work/videos/shot_01.mp4 \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --report work/qa/shot_01_video.json
```
