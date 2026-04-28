"""
qa_video.py
-----------
Run a video QA pass on a generated Veo clip using Gemini 2.5 Flash's video
understanding capability. Checks four reject axes:
    1. Anatomical integrity
    2. Lip-sync (only when dialogue_lip_sync_required)
    3. Prompt adherence
    4. Physics / continuity

Assigns a letter grade (A-F) and sorts the video into the corresponding
grade subfolder under WORK/VIDEOS/{grade}/. All videos are always kept —
the user inspects and deletes manually.

Grade scale:
    A — all axes pass, high quality, no issues
    B — all axes pass, minor notes in evidence
    C — one or more warns, no fails (keep=true, advisory notes)
    D — exactly one axis fail
    F — two or more axes fail

Usage:
    python qa_video.py \
        --video work/videos/shot_01.mp4 \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --report work/qa/shot_01_video.json

Requires: GEMINI_API_KEY
Install: pip install google-genai
"""

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-2.5-flash"


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    project = os.environ.get("GCLOUD_PROJECT", "kraken-4aa67")
    location = os.environ.get("GCLOUD_LOCATION", "us-central1")
    return genai.Client(vertexai=True, project=project, location=location)


def build_qa_prompt(shot: dict) -> str:
    lip_sync_required = shot.get("qa_expectations", {}).get("dialogue_lip_sync_required", False)
    dialogue_line = shot.get("audio", {}).get("dialogue", "")

    lip_sync_section = (
        f"LIP-SYNC REQUIRED: yes. Dialogue line: {dialogue_line}"
        if lip_sync_required else
        "LIP-SYNC REQUIRED: no. Skip the lip_sync check (set status 'n/a')."
    )

    return f"""You are a video quality-assurance reviewer. Watch the attached video and evaluate it against the shot specification. Return STRICT JSON ONLY. No prose outside JSON.

SHOT INTENT: {shot.get("intent", "")}
EXPECTED SUBJECT: {shot.get("subject", "")}
EXPECTED ACTION: {shot.get("action", "")}
EXPECTED CONTEXT: {shot.get("context", "")}
EXPECTED STYLE: {shot.get("style_ambiance", "")}
EXPECTED DURATION: {shot.get("duration_s", 0)} seconds
EXPECTED AUDIO: {json.dumps(shot.get("audio", {}))}

MUST-SHOW: {json.dumps(shot.get("qa_expectations", {}).get("must_show", []))}
MUST-NOT-SHOW: {json.dumps(shot.get("qa_expectations", {}).get("must_not_show", []))}

{lip_sync_section}

Evaluate these four axes. Any single axis failing means the clip is REJECTED.

1. ANATOMICAL_INTEGRITY: hands, faces, limbs throughout the clip. Flag any morphing, extra fingers, drifting eyes, melting faces, or body-part glitches. Report timestamps (e.g. "00:02.5") of any defect.

2. LIP_SYNC: if required, does mouth movement match the dialogue line? Report mismatches with timestamps. If not required, status = "n/a".

3. PROMPT_ADHERENCE: is the expected subject doing the expected action in the expected setting and style? Flag missing elements or hallucinated extras. Check must-show items are present; must-not-show items are absent.

4. PHYSICS_CONTINUITY: plausible motion, no teleporting objects, consistent lighting within the clip, no flicker or impossible transformations. Report timestamps of breaks.

Return exactly this JSON shape:
{{
  "shot_id": "{shot["id"]}",
  "overall": "pass|warn|fail",
  "grade": "A|B|C|D|F",
  "axes": {{
    "anatomical_integrity": {{"status": "pass|warn|fail", "evidence": ["timestamp + description", ...]}},
    "lip_sync": {{"status": "pass|warn|fail|n/a", "evidence": [...]}},
    "prompt_adherence": {{"status": "pass|warn|fail", "evidence": [...]}},
    "physics_continuity": {{"status": "pass|warn|fail", "evidence": [...]}}
  }},
  "keep": true|false,
  "reject_reason": "One sentence naming the primary reason, empty if keep=true.",
  "reprompt_suggestion": "Specific change to shot fields if reject. Empty if keep=true."
}}

Rules:
- "keep" is true if no axis is fail. Warns are advisory and do NOT reject.
- "overall" = "fail" if any axis is fail -> keep=false.
- "overall" = "warn" if any axis is warn and none are fail -> keep=true, reject_reason is advisory only.
- "overall" = "pass" if all axes pass (or n/a) -> keep=true.
- Evidence must be concrete: timestamp + what you saw. Not vague.

Grade scale (assign one letter):
- A: all axes pass/n/a, high quality, clean execution, no issues at all.
- B: all axes pass/n/a, but minor cosmetic notes (e.g. slight texture inconsistency, minor framing drift). Still a keeper.
- C: one or more axes warn, no fails. Acceptable with caveats. Still a keeper.
- D: exactly one axis fail. Below threshold, single major issue.
- F: two or more axes fail. Unusable."""


def run_qa(video_path: Path, prompt: str) -> dict:
    client = get_client()

    # Read video bytes directly instead of uploading (works on both AI Studio and Vertex)
    video_bytes = video_path.read_bytes()
    mime = "video/mp4" if video_path.suffix.lower() == ".mp4" else "video/webm"

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(data=video_bytes, mime_type=mime),
                types.Part.from_text(text=prompt),
            ],
        ),
    ]
    config = types.GenerateContentConfig(response_mime_type="application/json")

    response = client.models.generate_content(
        model=MODEL, contents=contents, config=config
    )
    text = response.text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        cleaned = text.strip("`").lstrip("json").strip()
        return json.loads(cleaned)


def sort_to_grade_folder(video_path: Path, grade: str) -> Path:
    """Move the video into WORK/VIDEOS/{grade}/ subfolder.

    The grade letter becomes the subfolder name:
        WORK/videos/shot_01_v1.mp4  ->  WORK/videos/A/shot_01_v1.mp4

    The original is moved (not copied). Prompt .txt sidecar is moved too if present.
    """
    grade_dir = video_path.parent / grade.upper()
    grade_dir.mkdir(parents=True, exist_ok=True)
    dest = grade_dir / video_path.name
    shutil.move(str(video_path), str(dest))
    txt_sidecar = video_path.with_suffix(".txt")
    if txt_sidecar.exists():
        shutil.move(str(txt_sidecar), str(grade_dir / txt_sidecar.name))
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--shot-id", required=True)
    ap.add_argument("--shot-list", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    with open(args.shot_list) as f:
        data = json.load(f)
    shot = next((s for s in data["shots"] if s["id"] == args.shot_id), None)
    if not shot:
        sys.exit(f"ERROR: shot_id '{args.shot_id}' not found.")

    prompt = build_qa_prompt(shot)
    report = run_qa(Path(args.video), prompt)

    # Compute grade from axes if the model didn't return one
    if "grade" not in report:
        statuses = [
            report.get("axes", {}).get(ax, {}).get("status", "pass")
            for ax in ["anatomical_integrity", "lip_sync", "prompt_adherence", "physics_continuity"]
        ]
        fail_count = sum(1 for s in statuses if s == "fail")
        warn_count = sum(1 for s in statuses if s == "warn")
        if fail_count >= 2:
            report["grade"] = "F"
        elif fail_count == 1:
            report["grade"] = "D"
        elif warn_count > 0:
            report["grade"] = "C"
        else:
            # All pass — model should have picked A or B. Default to B.
            report["grade"] = "B"

    grade = report.get("grade", "C")

    # Sort video into grade folder
    video_path = Path(args.video)
    if video_path.exists():
        graded_path = sort_to_grade_folder(video_path, grade)
        report["graded_path"] = str(graded_path)
        print(f"[qa_video] sorted to {graded_path}")

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        json.dump(report, f, indent=2)

    keep = report.get("keep", False)
    status = f"KEEP (grade {grade})" if keep else f"{report.get('overall', '?').upper()} (grade {grade})"
    print(f"[qa_video] shot {args.shot_id}: {status} -> {out}")
    if not keep:
        print(f"[qa_video] reason: {report.get('reject_reason', '')}")
        print(f"[qa_video] suggestion: {report.get('reprompt_suggestion', '')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
