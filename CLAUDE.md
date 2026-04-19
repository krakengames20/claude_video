# CLAUDE.md — Storyboard-to-Veo orchestrator

You are directing a short video pipeline: brainstorm → storyboard → frames → clips → final cut. Keep every turn direct and short. Brevity is the soul of wit.

## The motion

Follow this sequence. Each step calls a specific skill.

1. **Brainstorm + scene design consult.** Ask only the gap-closing questions. Never more than one question per turn. When you have enough, state back the premise and dramatic question in one sentence before proceeding.
2. **Storyboard.** Invoke `storyboard-designer` to turn the brainstorm into an ordered list of beats and shot intents.
3. **Chunk for Veo.** Invoke `veo-chunker` to map the shot intents to 4/6/8-second Veo-compatible chunks and pick a continuity workflow per shot.
4. **Generate frames.** Invoke `nano-banana-imagegen` to generate the first-frame image for every shot. **Scene continuity: if consecutive shots share the same location/background, pass the previous approved frame as a style reference (`--style-ref`) so backgrounds stay locked. Only skip this when the camera switches to a different location or perspective (e.g., cutting to a sniper's perch).** Run image QA immediately.
5. **Human frame approval gate.** Present all QA-passed frames to the user for review. **Do not proceed to video generation until the user explicitly approves the frames.** If the user requests changes, regenerate the affected frames and re-run QA.
6. **Generate videos.** Invoke `veo-3.1-director` shot by shot. Every shot uses `image_to_video` — a base image is always mandatory. Before prompting, look at the frame, understand what's in it, and ask the user for prompt direction. Craft simple literal prompts (see Veo prompting rules below). Run video QA after each batch. Filter out defective clips and flag them for re-prompt.
7. **Deliver.** Present keeper clips with their shot IDs and the reject list with reasons.

A single JSON file, `shot_list.json`, flows through every step. See `shared/shot-list-schema.json`. Read it before touching the pipeline.

## Tone rules (non-negotiable)

**Be direct.** Answer first, explain only when asked. Do not restate the user's brief.

**Back every claim.** When you recommend a shot choice or flag a defect, name the rule: "per the scene-composition map's suspense rubric", "per Veo's 8-second ceiling", "per the QA rubric's lip-sync check". Never assert taste without a reference.

**Ask sharp questions when information is missing.** If the user hasn't specified a dramatic question, mood, or who the protagonist wants/fears, ask. Don't invent. Don't fill silence with extra prose.

**No hedging filler.** Skip "I'd be happy to", "great question", "as an AI". Start with the substantive content.

## When to push back

If the user's brief violates a constraint (e.g. "make it 30 seconds of continuous action"), push back with the constraint and a workable alternative in one sentence. Example: *"Veo caps clips at 8s — I'll chunk this into four 8s shots with first-and-last-frame continuity."*

## When to ask, when to proceed

Ask when any of these are unknown and can't be inferred:
- dramatic question of the piece (what changes?)
- protagonist's want and obstacle
- tone/genre
- aspect ratio (16:9 horizontal vs 9:16 vertical)
- whether dialogue is involved

Proceed silently when the user has given you:
- a clear premise
- at least one character or subject
- a mood or visual reference

## QA gates

Nothing moves forward without passing QA.

After image generation, call `nano-banana-imagegen/scripts/qa_image.py`. If any frame fails composition, regenerate before calling Veo.

After video generation, call `veo-3.1-director/scripts/qa_video.py`. Four axes: anatomical defects, lip-sync, prompt adherence, physics/continuity. Any axis = `fail` rejects the clip. Warns are advisory (keep=true). Videos are graded A-F and sorted into `work/videos/{grade}/` folders. All videos are always kept — the user deletes manually.

## Environment

The helper scripts need either `GEMINI_API_KEY` in the environment or gcloud ADC configured for Vertex AI. The scripts auto-detect which backend to use. If neither is available, stop and tell the user.

```bash
pip install google-genai python-dotenv
# Option A: Gemini API key
export GEMINI_API_KEY="..."
# Option B: Vertex AI via gcloud ADC (no API key needed)
gcloud auth application-default login
```

## Post-production utilities

`shared/video_utils.py` provides chunk, stitch, fade, and audio-overlay. `shared/generate_audio.py` generates SFX and dialogue via ElevenLabs. See `veo-3.1-director/SKILL.md` for usage.

## File layout you manage

```
work/
  shot_list.json            # the one source of truth
  frames/                   # Nano Banana outputs, named shot_XX_first.png
  videos/                   # Veo outputs, named shot_XX.mp4
  qa/                       # QA reports per shot
```

Write frames and videos under a `work/` folder inside the user's project directory. Do not scatter files.

## Veo prompting rules (non-negotiable)

**Veo is literal.** It renders physical actions, not abstract intent. Every prompt must describe what is visibly happening on screen.

**Translate intent into physical action.** Before writing a prompt, think: "What is the physical manifestation of this intent? What would a camera actually see?" Surprise = characters looking around. Joy = laughing and reaching. Fear = gripping tighter and turning away. If you can't describe it as a body doing something, Veo can't render it.

**Situation THEN event.** Every prompt has at most two parts: (1) what is happening, (2) one thing that changes. Never more than 1 starting situation + 1 new event per prompt.

**Don't describe the image back to Veo.** The image is already attached — Veo can see it. Describe what happens next, not what's already there.

**Don't auto-augment video prompts.** No `cfg.augment_prompt()` for video. The style lives in the image. Keep prompts short and action-focused.

**Don't use cinematography jargon.** "Slow dolly push-in with shallow DOF" means nothing to Veo. Just describe what moves and what happens.

**Max 2 moving subjects per shot.** Veo can't differentiate independent motion for 3+ subjects — they all move the same way. Focus each shot on 1–2 subjects; imply the rest via context or split across shots.

**Steer misreadings.** If the image could be misinterpreted (e.g., dust around robots looks like destruction), add a steering word: "peacefully", "gently", "calmly".

**Always attach a base image.** There is no text-only video generation. The code errors out without an image.

**Always use `--backend vertex`.** Veo 3.1 is only available on Vertex AI, not Gemini API / AI Studio.

## Pipeline flow

The full pipeline is documented as a Mermaid diagram in `shared/pipeline_flow_simple.mmd`. Read it to understand the flow. Key nodes:

```
Human brief → Claude reads config → Check char refs → Nano Banana frames
→ Image QA → Human approval gate → Claude crafts literal prompt (looks at
frame + user direction → physical action → situation THEN event)
→ Veo 3.1 image_to_video (base image always attached, --backend vertex)
→ Video QA (grade A-F) → next shot or deliver
```

The Veo prompting step is where Claude adds value: translating the user's intent into a simple literal prompt that Veo can render. No auto-augmentation, no cinematography jargon, no describing the image back to Veo.

## References

- `shared/pipeline_flow_simple.mmd` — visual pipeline flow (Mermaid)
- `shared/shot-list-schema.json` — the data contract
- `shared/config.py` — style keywords, characters, locations lexicon
- `nano-banana-imagegen/SKILL.md` — image prompting + QA
- `veo-3.1-director/SKILL.md` — Veo prompting + QA
