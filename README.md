# Veo Storyboard Pack

A set of Claude Code skills for turning a brainstorm into Veo 3.1 video clips via a storyboard-first workflow with quality gates at every step. Designed as a **skill pack** — the six skills compose into one pipeline orchestrated by `CLAUDE.md`, but each is also usable on its own.

## Skills

| Slash command | What it does |
|---|---|
| `/video-project-setup` | Scaffolds directories + collects style/character/location bibles into `work/project.json`. Runs automatically on a fresh repo. |
| `/storyboard-designer` | Brainstorm → beats → shot intents. Writes per-beat JSON files. |
| `/veo-chunker` | Fits shot intents to Veo's 4/6/8s constraints. Picks generation mode per shot. |
| `/nano-banana-imagegen` | Generates storyboard frames with Nano Banana Pro + runs image QA. |
| `/veo-3-1-director` | Generates video clips with Veo 3.1 + runs video QA (grades A–F). |
| `/video-pipeline-file-ops` | Sorts graded videos into per-grade folders, extracts last frames for continuity chaining. |

## The pipeline (with human-in-the-loop gates)

```
brainstorm
   │
   ▼
[GATE 0] subagent dispatch consent — ask once: spin subagents for planning + image gen?
   │
   ▼
storyboard-designer  →  veo-chunker  →  nano-banana-imagegen
                                            │
                                            ▼
                                  image QA (qa_image.py, automated)
                                            │
                                            ▼
[GATE 1] human frame approval — user reviews every frame in the dashboard, must explicitly approve before any video is generated
                                            │
                                            ▼
                                  veo-3-1-director (generates 2 variants per shot)
                                            │
                                            ▼
                                  video QA (qa_video.py, automated A–F grading)
                                            │
                                            ▼
[GATE 2] manual video inspection — user watches keepers (A/B/C), inspects rejects (D/F), deletes what they don't want
                                            │
                                            ▼
                                          deliver
```

**Two gates that cannot be skipped:**

1. **Image approval (GATE 1).** No video is generated until the user has reviewed every frame and explicitly says "approved" (or requests regenerations). Frames flow through automated image QA first, then to the user.
2. **Video inspection (GATE 2).** Automated A–F grading is a triage — a `B` is not necessarily a keeper, and an `F` can still hold useful seconds. The user watches each clip and prunes manually. All clips are kept on disk by default.

**Subagent dispatch (GATE 0).** Before storyboarding, the orchestrator asks once whether to spin one subagent per beat for planning + image gen + image QA. This keeps the per-shot generation loops out of the main conversation. Subagents return only the approved frame path, then control returns here for GATE 1.

Each beat is a standalone JSON file under `work/beats/`. Project-wide config (style bible, character bible) lives in `work/project.json`.

## Repository structure

```
.claude/
  skills/
    video-project-setup/      SKILL.md + scripts/
    storyboard-designer/      SKILL.md + references/
    veo-chunker/              SKILL.md + references/
    nano-banana-imagegen/     SKILL.md + scripts/ + references/
    veo-3-1-director/         SKILL.md + scripts/ + references/
    video-pipeline-file-ops/  SKILL.md + scripts/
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
  videos/                  Veo outputs: shot_<id>_v<n>_<grade>.mp4 + .txt + _QA.json
    A/ B/ C/ D/ F/         QA grade folders (sorted on demand, all kept)
  qa/                      image QA reports: beat_<name>_image.json
CLAUDE.md                  orchestrator: tone rules + pipeline sequence
```

## File naming convention

Generated videos use the shot index as the **leading** token and the QA grade as the **trailing** token:

```
shot_01_v1_A.mp4        shot_01_v1_A_QA.json
shot_01_v2_B.mp4        shot_01_v2_B_QA.json
shot_02_v1_A.mp4        ...
```

Suffix grading (not prefix) is deliberate: it keeps natural / alphabetical sort order aligned with scene order. A grade prefix would re-sort the directory by quality and destroy the narrative timeline.

## Setup

```bash
pip install -r requirements.txt

# Option A: Gemini API key
export GEMINI_API_KEY="..."

# Option B: Vertex AI via gcloud ADC
gcloud auth application-default login
```

## Installing the skills

### Claude Code

Clone the repo. The skills under `.claude/skills/` are picked up automatically.

### Claude.ai

1. Zip each skill folder you want individually (e.g., `cd .claude/skills && zip -r veo-3-1-director.zip veo-3-1-director/`).
2. In Claude.ai, open **Settings → Capabilities → Skills → Upload skill** and select the `.zip`.
3. Repeat per skill. Note that this pack is designed to compose — uploading the whole set gets you the full pipeline; uploading just one (e.g., `veo-chunker`) lets you use it standalone but the orchestrator behavior in `CLAUDE.md` will not be present.

## Testing a skill locally

The fastest loop is in Claude Code:

```bash
# 1. From the repo root, start Claude Code
claude

# 2. Verify the skill is registered
> "List all skills you can see and quote each description."

# 3. Triggering test — ask the orchestrator a question that should trigger your skill
> "Storyboard a 30-second piece about a robot learning to dance."
# Expect: storyboard-designer fires automatically

# 4. Should-not-trigger test
> "What's the weather in San Francisco?"
# Expect: no skill activation

# 5. Functional smoke test for a script-backed skill
python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/ --dry-run
```

For multi-skill pipeline runs, follow the orchestrator in `CLAUDE.md` end-to-end and watch where it pauses — GATE 1 (image approval) and GATE 2 (video inspection) must both produce a user prompt, never run through silently.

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
python .claude/skills/veo-3-1-director/scripts/generate_video.py \
  --beat work/beats/beat_admin_lockdown.json \
  --out work/videos/

# QA a video clip (grades A-F, renames with grade suffix → shot_xx_v1_A.mp4)
python .claude/skills/veo-3-1-director/scripts/qa_video.py \
  --video work/videos/shot_01_v1.mp4 \
  --beat work/beats/beat_admin_lockdown.json

# Sort graded videos into subfolders
python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/
```

## License

MIT — see [LICENSE](LICENSE).
