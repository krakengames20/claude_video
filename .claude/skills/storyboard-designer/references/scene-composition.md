# Scene composition reference

Use this to pick shot size, angle, movement, and depth from a scene's emotional goal.

## AI-friendly composition

AI video models handle slow movement, 1-2 subjects, and medium/full-body framing best. When designing shots, avoid crowds, small moving faces, and fast complex motion — these deform in generation. The base image quality matters more than the video prompt, so design shots whose frames will be strong.

## The governing idea

Before any stylistic choice, answer: *what must the viewer see first, second, third?*

## Scene type → composition priorities

| Scene type | What composition must solve | Default tools |
|---|---|---|
| Dialogue | power, intimacy, reaction timing | medium shots, shot-reverse-shot discipline, proximity changes, eyeline tension |
| Action | geography + velocity | wide establishing, directional consistency, tracking shots, tempo shifts |
| Reveal / suspense | hide vs. reveal timing | negative space, off-screen sound implication, slow reframing, partial occlusion |
| Atmospheric | place, tone, scale | wide or extreme-wide, layered depth, small human anchor, atmospheric perspective |
| Transformation | visual change over time | deliberate changes in posture, distance, light, lens, or palette across the shot |

## Shot size selector

| Use when... | Shot size |
|---|---|
| Geography, loneliness, group relations, vulnerability matter | Wide |
| Body language and interaction matter most | Medium |
| Attention must collapse onto feeling, decision, revelation | Close-up |
| Continuity of attention, tension, or spatial realism matters | Long take / oner (use Veo timestamp workflow) |
| Rhythm, performance selection, informational control matters | Coverage-heavy editing (multiple short shots) |

## Emotional geometry

| Relationship | Staging cue |
|---|---|
| Characters aligned | parallel staging, shared frame, smoother camera, softer contrast |
| Characters in conflict | opposing vectors, separation, eyeline tension, broken symmetry |
| One character dominates | higher position, larger scale, cleaner light, centrality |
| Power shifts mid-scene | re-block, cross frame axis, alter lens distance, change angle |

## Movement logic

AI models render slow, controlled movement best. Plan for slow motion by default.

| Intent | Camera move | AI generation risk |
|---|---|---|
| Observational | locked or restrained | Low |
| Rising tension | slow push-in, tighter blocking | Low |
| Awe / discovery | slow dolly, pivot, layered entry | Medium |
| Chaos | disrupted framing, handheld | High — avoid unless split into short 4s shots |

## Depth strategy

| Intent | Choice |
|---|---|
| Intimate, graphic, claustrophobic | shallow space |
| Exploratory, immersive, relational | deep space |
| Voyeurism, realism, layered scene | foreground obstruction |

## Light & color

Light defines subject, sets mood, separates planes. Color organizes hierarchy and signals temperature. Both serve the frame — and the frame drives video quality.

## Checklist before locking a shot

1. What does the viewer see first? (the "first read")
2. Is the subject at medium or full-body scale? (avoid small faces)
3. Are there 2 or fewer moving subjects?
4. Is the planned motion slow and controlled?
5. What distracts? (remove anything competing that isn't paying rent)
