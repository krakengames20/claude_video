# Image prompt patterns for Nano Banana

Concrete patterns that work well with Gemini 2.5 Flash Image (model ID `gemini-2.5-flash-image-preview`). Use these as templates; fill in the bracketed fields from the shot JSON.

## Pattern A — Standard shot frame

```
[shot_size] at [angle], [lens_focus] of [locked subject description],
[action/pose], [context/environment]. [lighting rules], [color palette],
[visual style]. Photoreal cinematic.
```

**Example:**
> Medium shot at eye level, shallow depth of field of a freckled woman in her 30s with a messy brown ponytail and a leather satchel, crouching to examine a moss-covered stone carving, in a sun-dappled jungle clearing at dawn. Warm golden rim light from behind, lush green palette, 35mm film grain. Photoreal cinematic.

## Pattern B — Character reference image

Use this when building `character_bible` entries for ingredients-to-video.

```
Full-body reference portrait, neutral standing pose, front-facing, eye level,
of [locked character description]. Plain grey studio backdrop.
Even, diffused studio lighting. Sharp focus, clear facial detail.
Photoreal cinematic.
```

**Why neutral pose + grey backdrop:** Veo's ingredients feature extracts identity cues from these frames. A busy scene image confuses the lock.

## Pattern C — Product / hero shot

```
Product shot of [specific product with material and detail],
[angle], [surface/context], [lighting style]. [brand palette notes].
Sharp edge definition, reflections controlled, studio-clean background.
Photoreal.
```

## Pattern D — Atmospheric / environment plate

```
[wide/extreme-wide shot] of [specific environment with concrete details],
[time of day], [weather], [key light direction], [atmospheric perspective notes].
[visual style]. Photoreal cinematic.
```

**Example:**
> Wide shot of a lone lighthouse on a basalt cliff, late afternoon, heavy overcast with a single break in the clouds casting a cold shaft of light on the ocean, strong atmospheric haze reducing distant detail. Muted blue-grey palette. Photoreal cinematic.

## Pattern E — First-and-last-frame pair

Generate two images from related prompts sharing the same subject, setting, lighting, and style. Vary only camera position or subject pose.

**First frame:**
> Medium shot of [subject], [pose A], [setting], [lighting]. [style].

**Last frame:**
> [new shot size / angle] of [same subject], [pose B], [same setting], [same lighting]. [same style].

The scene bible and locked subject descriptor ensure consistency. Feed both to Veo's `first_and_last_frame` workflow.

## Do

- Copy the locked character description verbatim.
- Name specific materials, eras, brands when relevant ("beige 1980s CRT monitor", "raw concrete wall").
- State the light source and quality ("hard backlight", "soft diffused daylight from camera left").
- Specify a single visual style ("35mm film grain", "hand-painted gouache", "photoreal cinematic").

## Don't

- Stack styles ("anime meets Baroque meets cyberpunk").
- Use "no X" phrasing (Nano Banana sometimes renders the negated thing). Describe the scene affirmatively.
- Leave characters vague. "A woman" → drift. "A freckled woman in her 30s with a messy brown ponytail" → lock.
- Over-specify unnecessary gear. Lens family (wide-angle, macro, shallow DOF) helps; camera model names rarely do.

## Iteration loop

If QA fails, the QA report names the specific issue. Amend the ONE relevant line of the prompt and regenerate. Resist rewriting the whole prompt — you'll introduce new drift.

Typical amendments:
- "too bright" → add "dim, underexposed"
- "character wrong" → copy the locked description again and bump it earlier in the prompt
- "background cluttered" → add "minimal, uncluttered background"
- "style off" → move the style clause earlier in the prompt

## Batch generation tip

Run the same prompt 3 times and pick the best. Model variance is real, and the cost is low relative to a failed video generation downstream.
