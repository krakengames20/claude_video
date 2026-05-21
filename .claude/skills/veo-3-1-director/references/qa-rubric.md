# Video QA rubric

Four axes. Any one failing rejects the clip. This is the contract `qa_video.py` enforces.

## The four axes

### 1. Anatomical integrity

**What to check:** hands, faces, limbs, eyes.

**Pass:** bodies behave consistently through the clip. Fingers count correctly. Faces stay the same person. Eyes track plausibly.

**Warn:** minor fidelity drops (slightly off proportions but not breaking identity).

**Fail:** extra fingers, morphing faces, limbs passing through objects, eyes drifting to impossible positions, melting features.

**Evidence format:** `"00:03.2 - subject's left hand shows 6 fingers"`

---

### 2. Lip-sync

**Applies only when** `shot.qa_expectations.dialogue_lip_sync_required == true`.

**What to check:** mouth movement matches the dialogue line in the prompt.

**Pass:** lip shape matches spoken phonemes within reasonable tolerance. Beginning and end of speech align with mouth open/close.

**Warn:** slight lag or lead (<0.3s). Lip shape approximate but not egregiously wrong.

**Fail:** mouth moves when character is silent; character is silent while dialogue plays; lip shape totally wrong for the words.

**n/a:** no dialogue in the shot.

**Evidence:** `"00:01.0 - dialogue 'What the hell' begins but mouth doesn't move until 00:01.8"`

---

### 3. Prompt adherence

**What to check:** the subject, action, context, and style match the shot brief.

**Pass:** all must-show items visible; no must-not-show items visible; subject identifiable; action happens; setting matches.

**Warn:** one must-show is ambiguous or partially visible; minor style deviation.

**Fail:** wrong subject (different person/object); action missing or fundamentally different; setting doesn't match; a must-not-show item is prominent.

**Evidence:** `"00:02 - brief specified empty cubicles behind; video shows people at desks"`

---

### 4. Physics / continuity

**What to check:** plausible motion, consistent lighting, no impossible events within the clip.

**Pass:** objects move in physically consistent ways. Lighting stays consistent through the clip. No frame-to-frame pops.

**Warn:** subtle lighting drift; mild motion inconsistency that doesn't break realism.

**Fail:** objects teleporting, duplicating, or passing through each other; lighting changing mid-shot without a motivated source; subjects morphing into different objects; frames cutting/popping.

**Evidence:** `"00:05.5 - coffee cup on desk disappears between frames, no motivated occlusion"`

---

## Overall verdict logic

- `keep: true` and `overall: "pass"` → all four axes pass (lip_sync may be n/a).
- `overall: "fail"` → any axis is fail. `keep: false`. Rejected.
- `overall: "warn"` → no fails, but at least one warn. `keep: false`. Surface to user for judgment call.

Only `keep: true` clips move to the final `keepers.json`.

## Reprompt suggestions

When a clip fails, the QA report should propose a specific change. Common patterns:

| Failure axis | Typical reprompt suggestion |
|---|---|
| Anatomical on complex action | "Reduce duration to 4s; simplify action to single verb" |
| Lip-sync on long dialogue | "Shorten the dialogue line or split into two shots" |
| Prompt adherence — subject wrong | "Strengthen locked subject description; move it earlier in prompt" |
| Prompt adherence — action missing | "Make action more specific and concrete" |
| Physics on fast motion | "Switch to 4s duration; simplify moving elements" |
| Lighting continuity | "Specify light source and direction more explicitly in style_ambiance" |

## Evidence discipline

Every warn or fail must have timestamps or specific descriptions. Vague complaints ("looks bad") are not actionable. The prompt in `qa_video.py` enforces this by requiring the `evidence` array to contain `timestamp + description` strings.

## Escalation after 3 failed retries

If a shot fails QA three times in a row with different prompt amendments, stop and surface to the user. The issue is likely structural:

- duration/action mismatch (cut into multiple shots)
- Veo limitations (certain actions/effects don't generate cleanly)
- underspecified brief (user needs to make a creative call)

Do not silently burn generations on a structurally broken shot.
