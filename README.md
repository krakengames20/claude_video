# Veo Storyboard Pack

A set of Claude Code skills for turning a brainstorm into Veo 3.1 video clips via a storyboard-first workflow with quality gates at every step.

## Skills

| Slash command | What it does |
|---|---|
| `/storyboard-designer` | Brainstorm → beats → shot intents. Writes per-beat JSON files + `work/project.json`. |
| `/veo-chunker` | Fits shot intents to Veo's 4/6/8s constraints. Picks generation mode per shot. |
| `/nano-banana-imagegen` | Generates storyboard frames with Nano Banana Pro + runs image QA. |
| `/veo-3.1-director` | Generates video clips with Veo 3.1 + runs video QA (grade A-F). |
| `/file-ops` | Sort graded videos, extract last frames for continuity. |

## The pipeline

```
brainstorm → storyboard → chunk for Veo → generate frames → image QA
→ human approval → generate videos → video QA → deliver
```

Each beat is a standalone JSON file under `work/beats/`. Project-wide config (style bible, character bible) lives in `work/project.json`.

The orchestrator (`CLAUDE.md`) drives the pipeline automatically after you describe a video idea. You can also invoke any skill manually via its slash command.

## Repository structure

```
.claude/
  skills/
    storyboard-designer/   SKILL.md + references/
    veo-chunker/           SKILL.md + references/
    nano-banana-imagegen/  SKILL.md + scripts/ + references/
    veo-3.1-director/      SKILL.md + scripts/ + references/
    file-ops/              SKILL.md + scripts/
input/                     user-provided reference material
  characters/              character reference photos/art
  locations/               location reference photos/art
shared/
  config.py                style keywords, characters, locations (customize per project)
  STYLESHEET.md            visual style guide template (customize per project)
  pipeline_flow_simple.mmd full pipeline as a Mermaid diagram
work/                      all generated outputs (pre-initialized)
  project.json             project-wide config (style bible, character bible)
  beats/                   per-beat JSON files (image + video fields)
  frames/                  storyboard frames: beat_<name>_first.png + .txt prompt log
    refs/                  AI-generated character portraits: char_<id>.png
    last/                  extracted last frames: beat_<name>_last.png
  videos/                  Veo outputs: beat_<name>.mp4 + .txt prompt log
    A/ B/ C/ D/ F/         QA grade folders (sorted on demand, all kept)
  qa/                      QA reports: beat_<name>_image.json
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

## Customizing for your project

1. **`shared/config.py`** — Replace placeholder characters, locations, and style keywords with your project's content. Keep the helper functions unchanged.
2. **`shared/STYLESHEET.md`** — Fill in your art style, color palette, lighting approach, and rendering modes.
3. Place style reference images in the project directory and set `style_reference_image` in your `work/project.json`.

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
  --project work/project.json \
  --out work/frames/refs/char_001.png

# Generate a storyboard frame
python .claude/skills/nano-banana-imagegen/scripts/generate_frame.py \
  --beat work/beats/beat_admin_lockdown.json \
  --project work/project.json \
  --out work/frames/beat_admin_lockdown_first.png

# QA a frame
python .claude/skills/nano-banana-imagegen/scripts/qa_image.py \
  --image work/frames/beat_admin_lockdown_first.png \
  --beat work/beats/beat_admin_lockdown.json \
  --project work/project.json \
  --out work/qa/beat_admin_lockdown_image.json

# Generate a video clip
python .claude/skills/veo-3.1-director/scripts/generate_video.py \
  --beat work/beats/beat_admin_lockdown.json \
  --out work/videos/

# QA a video clip (grades A-F, renames with grade prefix)
python .claude/skills/veo-3.1-director/scripts/qa_video.py \
  --video work/videos/beat_admin_lockdown.mp4 \
  --beat work/beats/beat_admin_lockdown.json

# Sort graded videos into subfolders
python .claude/skills/file-ops/scripts/sort_graded.py work/videos/
```
