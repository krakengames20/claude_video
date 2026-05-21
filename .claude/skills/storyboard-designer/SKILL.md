---
name: storyboard-designer
description: Turn a brainstorm into a structured shot list. Use when the user has a video premise and needs it broken into beats and shot intents before frames or videos are generated. Triggers include "storyboard this", "plan shots for", "break my idea into scenes", or any handoff from a brainstorming conversation to concrete production.
license: MIT
compatibility: "Python 3.10+. No external API calls. Part of the Veo storyboard skill pack — outputs feed veo-chunker, nano-banana-imagegen, and veo-3-1-director."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# storyboard-designer

## Input / transformation / output

**Input:** a user brainstorm (free-form text, transcript, or conversation). Optionally a target duration and aspect ratio.

**Transformation:** extract the dramatic question, identify beats using proven screenwriting frameworks (see `.claude/skills/storyboard-designer/references/beat-frameworks.md`), then assign each beat a shot intent using scene-composition logic (see `.claude/skills/storyboard-designer/references/scene-composition.md`).

**Output:** per-beat JSON files under `work/beats/` plus a `work/project.json` with shared style/character config. Each beat file contains `cinematography`, `subject`, `action`, `context`, `style_ambiance`. `continuity.workflow` is left empty — that's `veo-chunker`'s job.

## How to run it

### Step 1 — Find the dramatic question

Every piece has one. "What changes in this scene?" (per McKee). "Does the hero get/lose the thing they want?" (per Snyder). Ask the user if unclear. One question only:

> What changes between the start and end of this piece?

Write the answer into `project.dramatic_question`.

### Step 2 — Pick a beat framework

Match the user's scope:

| Target length | Framework | Beats |
|---|---|---|
| Under 30s (social, teaser) | Nutshell Crisis-Resolution (Chamberlain) | setup → catalyst → crisis → resolution |
| 30s–2min (ad, short) | Save the Cat micro-arc (Snyder) | opening image → catalyst → midpoint → finale → final image |
| 2min+ (scene, short film) | McKee scene structure | inciting incident → progressive complications → crisis → climax → resolution |

Default to Nutshell unless the user gives you more than 60s of content.

### Step 3 — Generate shot intents

For every beat, write one shot with:

- `beat_role` — which beat this shot serves
- `scene_type` — dialogue / action / reveal_suspense / atmospheric / transformation. Drives composition priorities.
- `intent` — one sentence: what this shot must accomplish.
- `cinematography` — chosen per scene_type using `.claude/skills/storyboard-designer/references/scene-composition.md`. Prefer medium and full-body shots — AI generates these most consistently. Use close-ups for emotional beats, wide shots for establishing.
- `subject`, `action`, `context`, `style_ambiance` — the four narrative fields. Inherit `style_ambiance` defaults from `project.style_bible`.

**AI-friendly shot design (check before locking every shot):**
- Max 1-2 moving subjects per shot. Avoid crowds and groups of small faces — they deform in generation.
- Plan for slow, controlled motion. Fast complex action degrades in video generation — split into multiple shorter shots if needed.
- One action per shot, or at most a simple two-step sequence. Don't stack events.

### Step 4 — Set global style bible

**Before writing the bible, check `input/` for user-provided references.** The `input/characters/` folder may contain character reference photos/art, and `input/locations/` may contain location references. Use these to ground character descriptions and inform visual style.

Populate `project.style_bible` (visual style, color palette, lighting rules, mood) and `project.character_bible` (locked character descriptions). For each character, set `reference_image_path` to the user-provided image in `input/characters/` if one exists. These are inherited into every shot to keep visual continuity across frames and clips.

**Rule:** character descriptions must be locked verbatim. If the protagonist is "a freckled woman in her 30s with a messy brown ponytail and a leather satchel", that exact string appears in every shot's `subject` field. Veo and Nano Banana drift without locked descriptors.

### Step 5 — Audio planning

For each shot, fill `audio.dialogue`, `audio.sfx`, `audio.ambient` as separate sentences. Use quotation marks for dialogue. If no audio, leave empty — Veo 3.1 will still generate plausible ambient sound.

### Step 6 — QA expectations

For each shot, write `qa_expectations.must_show` (2–4 items) and `qa_expectations.must_not_show` (1–2 items). Set `dialogue_lip_sync_required` true if the shot has spoken dialogue. This is the contract the video QA pass will check against.

## Questions to ask if information is missing

Ask only the minimum. Max one question per turn.

- Dramatic question (if no change is implied in the brief)
- Protagonist's want + obstacle (if no character is named)
- Tone/genre (if ambiguous)
- Aspect ratio (16:9 vs 9:16)
- Target duration (if unstated)
- Whether dialogue is involved

Do not ask about: lighting, camera moves, color grade. Those are your job to propose. The user can correct.

## Output format example

```json
{
  "project": {
    "title": "Late Shift",
    "premise": "A tired programmer discovers a message from the future on his 1980s terminal.",
    "dramatic_question": "Does he believe it?",
    "target_duration_s": 24,
    "aspect_ratio": "16:9",
    "resolution": "1080p",
    "style_bible": {
      "visual_style": "photoreal cinematic, 1980s color film, slightly grainy",
      "color_palette": "green monitor glow against harsh fluorescent white",
      "lighting_rules": "key light from the monitor, overhead fluorescent fill, no daylight",
      "mood": "claustrophobic, uncanny"
    },
    "character_bible": [
      {
        "id": "char_001",
        "name": "Marcus",
        "description": "a tired corporate worker in his late 30s, rumpled white shirt, loosened tie, dark circles under his eyes",
        "reference_image_path": ""
      }
    ]
  },
  "shots": [
    {
      "id": "shot_01",
      "beat_role": "setup",
      "scene_type": "atmospheric",
      "intent": "Establish the oppressive late-night office and the protagonist's exhaustion.",
      "duration_s": 4,
      "cinematography": {
        "shot_size": "wide shot",
        "camera_movement": "locked off",
        "angle": "slightly high angle",
        "lens_focus": "deep focus"
      },
      "subject": "a tired corporate worker in his late 30s, rumpled white shirt, loosened tie, dark circles under his eyes",
      "action": "sits hunched at a bulky 1980s computer, rubbing his temples",
      "context": "cluttered office late at night, rows of empty cubicles visible in background",
      "style_ambiance": "harsh fluorescent overhead lights, green monitor glow, 1980s color film, slightly grainy",
      "audio": {
        "dialogue": "",
        "sfx": "SFX: the distant hum of a refrigerator",
        "ambient": "Ambient: the low buzz of fluorescent tubes"
      },
      "qa_expectations": {
        "must_show": ["single figure at desk", "1980s computer monitor glowing green", "empty surrounding cubicles"],
        "must_not_show": ["daylight", "other people"],
        "dialogue_lip_sync_required": false
      }
    }
  ]
}
```

## Handoff

When done, write `shot_list.json` to `work/shot_list.json` and announce: *"Storyboard ready — N shots, target duration Ms. Handing to veo-chunker."*
