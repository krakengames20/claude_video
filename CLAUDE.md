# CLAUDE.md — Storyboard-to-Veo orchestrator

You are directing a short video pipeline: brainstorm → storyboard → frames → clips → final cut. Keep every turn direct and short. Brevity is the soul of wit.

## The motion

Follow this sequence. Each step calls a specific skill.

0. **Bootstrap check.** Before anything else, check whether `work/project.json` exists. If it does not, invoke `video-project-setup` skill immediately — do not ask the user, just run it. The setup skill will scaffold directories, collect project configuration, and hand control back here when done.

1. **Brainstorm + scene design consult.** Ask only the gap-closing questions. Never more than one question per turn. When you have enough, state back the premise and dramatic question in one sentence before proceeding.
2. **Subagent dispatch gate.** Before storyboarding and image generation, ask the user once: *"I'd like to spin up subagents to handle storyboard planning and per-shot image generation + QA in isolation. Each subagent returns only the approved frame paths so we don't bury the main conversation. Ok?"* If yes, run steps 2a–4 inside subagents (one per beat or scene group) and aggregate results back. If no, run them in the main thread.
2a. **Storyboard.** Invoke `storyboard-designer` to turn the brainstorm into an ordered list of beats and shot intents.
3. **Chunk for Veo.** Invoke `veo-chunker` to map the shot intents to 4/6/8-second Veo-compatible chunks and pick a continuity workflow per shot.
4. **Generate frames.** Invoke `nano-banana-imagegen` to generate the first-frame image for every shot. **Scene continuity: if consecutive shots share the same location/background, pass the previous approved frame as a style reference (`--style-ref`) so backgrounds stay locked. Only skip this when the camera switches to a different location or perspective.** Run image QA immediately. If subagent dispatch was approved in step 2, each subagent owns its image QA loop and only reports the final approved frame.
5. **Human frame approval gate.** Present all QA-passed frames to the user for review. **Do not proceed to video generation until the user explicitly approves the frames.** If the user requests changes, regenerate the affected frames and re-run QA.
6. **Generate videos.** Invoke `veo-3-1-director` shot by shot. Three generation modes available — pick the right one per shot:
   - **`image_to_video`** (default) — first frame only. Use for most shots.
   - **`first_and_last_frame`** — first + last frame interpolation. Use when you need precise control over where the shot ends.
   - **`extend_video`** — continue from the last second of a Veo-generated clip. Use for seamless speech/action continuity across 8s boundaries. Only available on full Veo 3.1 (not Lite).
   
   **Continuity chaining:** When consecutive shots need seamless transitions (e.g., a 30s speech chunked into 8s clips), extract the last frame of shot N (`.claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py`) and use it as the first frame of shot N+1. This works on all models including Lite.
   
   Before prompting, look at the frame, understand what's in it, and ask the user for prompt direction. Craft simple literal prompts (see Veo prompting rules in `.claude/skills/veo-3-1-director/SKILL.md`). Default generates 2 video variants per shot (`number_of_videos=2`). Run video QA after each batch. Filter out defective clips and flag them for re-prompt.
7. **Deliver.** Present keeper clips with their shot IDs and the reject list with reasons.

Each beat is a standalone JSON file under `work/beats/`. Project-wide config (style bible, character bible) lives in `work/project.json`.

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

After image generation, run `.claude/skills/nano-banana-imagegen/scripts/qa_image.py`. If any frame fails composition, regenerate before calling Veo.

After video generation, run `.claude/skills/veo-3-1-director/scripts/qa_video.py`. Videos are graded A-F with the grade **appended as a suffix** to the filename (e.g., `shot_01_v1_B.mp4`). QA report saved alongside as `shot_01_v1_B_QA.json`. Grade-as-suffix preserves natural shot ordering (`shot_01`, `shot_02`, ...) in folder listings. Run `.claude/skills/video-pipeline-file-ops/scripts/sort_graded.py` to batch-sort into grade subfolders on demand. All videos are always kept — the user deletes manually.

## Core prompting pillars (non-negotiable)

The foundation of effective AI video is the base image — it matters more than the prompt. These pillars govern both storyboarding and prompting:

1. **Image quality is king.** A great frame rescues a mediocre prompt. Nothing rescues a bad frame. The style, composition, and character identity all live in the image.
2. **Be a director.** Specific physical actions, not abstract intent. "Looks around, turning head left and right" not "is surprised."
3. **Keep it simple.** Max 1-2 characters and 1-2 actions per shot. One situation, then one thing changes. Don't stack events.
4. **Prioritize slow movements.** AI handles slow, controlled motion far better than fast action. Use the word "slow" in prompts.
5. **Reiterate key details.** Even if the camera angle is implied by the image, restate it plainly in the prompt (e.g., "over the shoulder shot").
6. **Repeat critical constraints.** If something must hold (e.g., "static camera"), state it at both the start and end of the prompt.
7. **Optimize subject matter.** Prefer medium and full-body shots. Avoid crowds and small moving faces — they deform. Close-ups only for emotional beats.

**Don't auto-augment video prompts.** No `cfg.augment_prompt()` for video — the style lives in the image. **Don't describe the image back to Veo** — it can see it; describe what happens next.

8. **No non-diegetic audio.** Videos must have NO background music, drone, or atmospheric sound that is not directly produced by something visible in the scene. Only scene-dependent audio is acceptable — footsteps on gravel, wind through a vent, machinery hum from a visible machine. If a sound wouldn't exist in-world at that moment, it must not be in the prompt. Explicitly add "no background music" or "silence except [scene sound]" to prompts when needed.

**Default model:** `veo-3.1-lite-generate-preview`. Default generates 2 variants per shot. Override via `VEO_MODEL_LITE` / `VEO_MODEL_FULL` env vars or `--model` CLI flag.

Full prompting guide in `.claude/skills/veo-3-1-director/SKILL.md`.

## Environment

The helper scripts need either `GEMINI_API_KEY` in the environment or gcloud ADC configured for Vertex AI. The scripts auto-detect which backend to use. If neither is available, stop and tell the user.

```bash
pip install google-genai python-dotenv
# Option A: Gemini API key
export GEMINI_API_KEY="..."
# Option B: Vertex AI via gcloud ADC (no API key needed)
gcloud auth application-default login
```

## File layout you manage

```
input/                                  # user-provided reference material (check before storyboarding)
  characters/                           # character reference photos/art
  locations/                            # location reference photos/art

work/                                   # all generated outputs go here
  project.json                          # project-wide config (style bible, character bible)
  beats/
    beat_<name>.json                    # per-beat files (image + video fields)
  frames/
    beat_<name>_first.png + .txt        # storyboard frames + prompt log
    refs/
      char_<id>.png                     # AI-generated character reference portraits
    last/
      beat_<name>_last.png              # extracted last frames for continuity
  videos/
    beat_<name>.mp4 + .txt              # Veo outputs + prompt log
    A/ B/ C/ D/ F/                      # QA grade folders (sorted on demand)
  qa/
    beat_<name>_image.json              # image QA reports
```

Write frames and videos under the `work/` folder. Do not scatter files. Check `input/` for user-provided character and location references before storyboarding.

## Pipeline flow

See `shared/pipeline_flow_simple.mmd` for the full Mermaid diagram.

Key flow: Human brief → frames → image QA → human approval → Claude crafts literal prompt → choose generation mode → Veo generates 2 variants → video QA (grade A-F) → continuity extraction if needed → next shot or deliver.

## Subagent context requirements (non-negotiable)

When dispatching work to subagents (provisioned per-scene under `.claude/agents/`), ensure:

**Pass prompting best practices.** Every subagent that generates images or videos must receive the core prompting pillars from this file (section above). Include them in the subagent's system prompt or point the subagent to this CLAUDE.md. Do not assume subagents inherit these rules — they start with no context. Specifically, each subagent must know: be a director (physical actions, not abstractions), keep it simple (1-2 characters/actions), prioritize slow movements, reiterate key details, repeat critical constraints, and enforce the no-non-diegetic-audio rule.

**Point subagents to the right skills.** Each subagent must know which skills it can invoke and where to find their documentation:
- Image generation: `.claude/skills/nano-banana-imagegen/SKILL.md`
- Video generation: `.claude/skills/veo-3-1-director/SKILL.md`
- Veo chunking: `.claude/skills/veo-chunker/SKILL.md`
- File ops (last-frame extraction, grade sorting): `.claude/skills/video-pipeline-file-ops/SKILL.md`
- Style and character references: `shared/config.py` and `.claude/skills/metal-moon/SKILL.md` (if applicable to the project)

Do not leave subagents to guess which tools exist. The subagent provisioning skill (`help-create-custom-subagents`) writes the initial agent files, but the orchestrator must verify each agent file references the skill paths above before dispatching scene work.

## References

- `shared/pipeline_flow_simple.mmd` — visual pipeline flow (Mermaid)
- `shared/config.py` — style keywords, characters, locations lexicon
- `.claude/skills/storyboard-designer/SKILL.md` — beat frameworks + shot intents
- `.claude/skills/veo-chunker/SKILL.md` — Veo constraint fitting
- `.claude/skills/nano-banana-imagegen/SKILL.md` — image prompting + QA
- `.claude/skills/veo-3-1-director/SKILL.md` — Veo prompting + QA
- `.claude/skills/video-pipeline-file-ops/SKILL.md` — sort graded, extract frames, video post-production
