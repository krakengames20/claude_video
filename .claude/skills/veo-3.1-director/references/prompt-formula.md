# Veo 3.1 prompt formula

The base image is the most significant factor. The prompt describes what happens next — simply and literally.

## The formula

**[Framing] + [Subject] + [Action] + [Context] + [Style & Ambiance]**

Optionally followed by separate sentences for dialogue, SFX, and ambient audio, then an affirmative negative prompt.

### Part 1 — Framing

State the shot framing plainly: "medium shot", "over the shoulder shot", "close-up". Even if the image implies the angle, restate it to reinforce. Skip technical jargon — "shallow DOF dolly push-in" means nothing to Veo.

If the framing is critical (e.g., "static camera"), repeat it at the end of the prompt too.

### Part 2 — Subject

The focal character or object. The image carries their appearance — say "the man" or "the family", not a full description. Only elaborate on subject details if they've changed since the frame.

### Part 3 — Action

What the subject does over the clip duration. Concrete verbs, slow controlled movement. Use the word "slow" explicitly — AI handles it far better than fast action. One action, or at most a simple sequence of two.

Good: *"slowly rubs his temples, then looks up as the screen flickers"*
Bad: *"thinks, considers, reflects, makes a decision, and gets up"*

### Part 4 — Context

Environment and background. Specific nouns with named materials and eras.

Good: *"a cluttered 1980s office with fluorescent tubes, empty cubicles behind"*
Bad: *"a gloomy office"*

### Part 5 — Style & Ambiance

The style lives in the image — text just reinforces. One short clause for lighting and mood.

Good: *"harsh fluorescent lights, green monitor glow, slightly grainy"*
Bad: *"beautiful cinematic dreamy"*

## Audio sentences

Append AFTER the main prompt, each as a separate sentence:

- Dialogue: use quotation marks. *"She says, \"We have to leave now.\""*
- SFX: prefix with "SFX:". *"SFX: thunder cracks in the distance."*
- Ambient: prefix with "Ambient:". *"Ambient: the quiet hum of a starship bridge."*

## Negative prompt

Affirmative only — describe what IS there, not what's absent. Veo sometimes renders direct negations.

## Repetition technique

If a constraint is critical, state it at the start AND end of the prompt:

```
Static camera, medium shot of the man slowly turning to face the window,
office at night, cold fluorescent light. Static camera.
```

## Full worked example

```
Over the shoulder shot of a freckled woman in her 30s, slowly crouching
to read moss-covered carvings, in a sun-dappled jungle clearing at dawn
with crumbling stone ruins. Warm golden rim light, 35mm film grain.
She whispers, "This wasn't supposed to be here." SFX: distant bird calls.
Ambient: a low swelling orchestral hum. Over the shoulder, slow movement.
```

## Duration discipline

- 8s: atmospheric, sweeping, reveal
- 6s: dialogue (single line)
- 4s: fast or complex action (shorter = fewer artifacts)

Prefer slow movement at any duration. If action must be fast, use 4s.

## Workflow-specific notes

- **image_to_video:** The frame shows subject and context. Focus the prompt on action and camera movement. Don't restate what the image shows.
- **first_and_last_frame:** Two frames define start and end. Prompt describes the transition.
- **ingredients_to_video:** Name the provided references in the prompt.

## Common mistakes

- Stacking events: "A happens, then B, then C" — one situation + one event only
- More than 2 moving subjects — they all move identically
- Describing the image back to Veo instead of what happens next
- Fast complex motion without shortening duration to 4s
- Forgetting audio on atmospheric shots (they feel dead)
- Not repeating a critical constraint (like "static camera")

## Source

[Ultimate prompting guide for Veo 3.1 (Google Cloud, 2025)](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
