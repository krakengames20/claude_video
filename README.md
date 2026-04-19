# Veo Storyboard Pack

A set of Claude Code skills for turning a brainstorm into flawless Veo 3.1 video clips, via a storyboard-first workflow with quality gates at every step.

## What's inside

```
veo-storyboard-pack/
├── CLAUDE.md                    # orchestrator: tone rules + pipeline sequence
├── shared/
│   └── shot-list-schema.json    # the data contract every skill reads/writes
├── storyboard-designer/         # brainstorm → beats → shot intents
├── veo-chunker/                 # shot intents → Veo-compatible chunks
├── nano-banana-imagegen/        # generate frames + image QA
└── veo-3.1-director/            # generate video + video QA
```

## The pipeline

```mermaid
flowchart TD
    A[User brainstorm] --> B[CLAUDE.md: scene design consult]
    B --> C[storyboard-designer<br/>beats + shot intents]
    C --> D[veo-chunker<br/>fit to 4/6/8s, pick workflows]
    D --> E[nano-banana-imagegen<br/>generate frames]
    E --> F[Image QA gate<br/>gemini-2.5-flash vision]
    F -->|fail| E
    F -->|pass| G[veo-3.1-director<br/>generate clips]
    G --> H[Video QA gate<br/>gemini-2.5-flash video]
    H -->|fail / warn| I[Re-prompt or abandon]
    H -->|pass| J[work/keepers.json<br/>ship]
```

Each step reads and writes the same `shot_list.json`. That's the source of truth.

## Dependency map (input / transformation / output)

| Skill | Input | Transformation | Output |
|---|---|---|---|
| `storyboard-designer` | brainstorm text | apply beat framework + scene composition logic | `shot_list.json` with populated intents |
| `veo-chunker` | `shot_list.json` | pick workflow + duration per shot, enforce continuity | `shot_list.json` with `continuity` filled |
| `nano-banana-imagegen` | one shot or character entry | build prompt + call Nano Banana + QA | `work/frames/*.png`, `work/qa/*_image.json` |
| `veo-3.1-director` | one shot + frames | build Veo prompt + submit + poll + QA | `work/videos/*.mp4`, `work/qa/*_video.json`, `keepers.json` |

## Install

Drop the pack into your `.claude/skills/` directory, or point your Claude Code configuration at this folder. `CLAUDE.md` at the root is picked up automatically as the project-level orchestrator.

## Setup

One environment variable. Everything uses the Gemini API.

```bash
export GEMINI_API_KEY="..."
pip install google-genai pillow
```

No Vertex AI auth, no GCS bucket, no service accounts.

## Running the pipeline

The agent runs this automatically after you describe a video idea. But if you want to invoke any step manually:

```bash
# 1. Generate a character reference frame
python nano-banana-imagegen/scripts/generate_frame.py \
  --character-id char_001 \
  --shot-list work/shot_list.json \
  --out work/frames/refs/char_001.png

# 2. Generate a shot's first frame
python nano-banana-imagegen/scripts/generate_frame.py \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --out work/frames/shot_01_first.png

# 3. QA the frame
python nano-banana-imagegen/scripts/qa_image.py \
  --image work/frames/shot_01_first.png \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --report work/qa/shot_01_image.json

# 4. Generate the clip
python veo-3.1-director/scripts/generate_video.py \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --out work/videos/shot_01.mp4

# 5. QA the clip
python veo-3.1-director/scripts/qa_video.py \
  --video work/videos/shot_01.mp4 \
  --shot-id shot_01 \
  --shot-list work/shot_list.json \
  --report work/qa/shot_01_video.json
```

## Models used

| Purpose | Model ID |
|---|---|
| Frame generation | `gemini-2.5-flash-image-preview` |
| Image QA (vision) | `gemini-2.5-flash` |
| Video generation | `veo-3.1-generate-preview` |
| Video QA (video understanding) | `gemini-2.5-flash` |

## Key concepts (for learning)

**Data contract.** Every skill reads and writes the same JSON structure. This is what lets them compose without re-asking the user at every step. The schema in `shared/shot-list-schema.json` is the single source of truth — if you change it there, every skill updates.

**Workflow selection.** Veo 3.1 has five ways to generate a clip. Picking the right one is more important than having a clever prompt. The decision tree is in `veo-chunker/references/chunking-rules.md`.

**Character lock.** Characters drift across shots unless you reuse the exact same description string and (for multi-shot scenes) a reference image. The `character_bible` in the shot list enforces both.

**Long-running operations.** Veo returns an "operation handle", not a video. The helper script polls until done (typically 30–120 seconds). This is a common pattern for heavyweight AI APIs.

**QA as a gate, not a suggestion.** Nothing moves to the next step without passing QA. This is the difference between "I got a clip" and "I got a usable clip".

## Files you'll actually touch

Most of the time, none. The agent does it. If you want to read or tweak:

- `CLAUDE.md` — change tone rules, pipeline sequence
- `*/SKILL.md` — change what a skill does
- `*/references/*.md` — the knowledge each skill leans on
- `*/scripts/*.py` — the code that calls the APIs

## Sources

- [Ultimate prompting guide for Veo 3.1 — Google Cloud Blog](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- [Generate videos with Veo 3.1 in Gemini API](https://ai.google.dev/gemini-api/docs/video)
- [Veo on Vertex AI video generation API](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/veo-video-generation) (reference only; this pack uses the Gemini API)
- Screenwriting frameworks distilled in `storyboard-designer/references/beat-frameworks.md`: McKee, Snyder, Chamberlain, Alessandra
- Scene composition distilled from the project's uploaded composition map in `storyboard-designer/references/scene-composition.md`
