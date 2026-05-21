"""
qa_video.py
-----------
Grade a Veo video clip A-F using Gemini 2.5 Flash vision.

Returns a letter grade and justification. Renames the video file with the
grade as a SUFFIX (e.g. shot_01_v1.mp4 -> shot_01_v1_A.mp4) so natural
shot ordering (shot_01, shot_02, ...) is preserved when sorting filenames
alphabetically. Saves a QA report alongside the video. Does NOT move
files — use sort_graded.py for that.

Grade scale:
    A — high quality, no issues
    B — minor cosmetic notes, still a keeper
    C — noticeable issues but usable
    D — single major defect
    F — multiple defects, unusable

Usage:
    python qa_video.py \
        --video work/videos/shot_01_v1.mp4 \
        --beat work/beats/beat_intro.json

Requires: GEMINI_API_KEY or gcloud ADC
Install: pip install google-genai
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-2.5-flash"

GRADE_SUFFIX_RE = re.compile(r"_([A-F])$")


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    project = os.environ.get("GCLOUD_PROJECT")
    if not project:
        sys.exit(
            "ERROR: No auth configured. Set GEMINI_API_KEY or GCLOUD_PROJECT in your .env file.\n"
            "See .env.example for setup instructions."
        )
    location = os.environ.get("GCLOUD_LOCATION", "us-central1")
    return genai.Client(vertexai=True, project=project, location=location)


def build_qa_prompt(beat: dict) -> str:
    dialogue = beat.get("audio", {}).get("dialogue", "")
    lip_sync = beat.get("qa_expectations", {}).get("dialogue_lip_sync_required", False)

    # Read the actual video prompt if available — this is what Veo was told to do
    video_prompt = beat.get("video_prompt", "")

    return f"""You are a video quality-assurance grader. Watch the attached video and assign a letter grade.

SHOT INTENT: {beat.get("intent", "")}
VIDEO PROMPT USED: {video_prompt}
EXPECTED SUBJECT: {beat.get("subject", "")}
EXPECTED ACTION: {beat.get("action", "")}
EXPECTED CONTEXT: {beat.get("context", "")}
EXPECTED DURATION: {beat.get("duration_s", 0)} seconds
DIALOGUE: {dialogue}
LIP-SYNC REQUIRED: {"yes" if lip_sync else "no"}

MUST-SHOW: {json.dumps(beat.get("qa_expectations", {}).get("must_show", []))}
MUST-NOT-SHOW: {json.dumps(beat.get("qa_expectations", {}).get("must_not_show", []))}

Grade scale:
- A: excellent execution, no defects, prompt-accurate
- B: good execution, minor cosmetic notes (slight texture drift, small framing shift)
- C: noticeable issues but usable (one anatomical glitch, partial prompt miss)
- D: single major defect (bad lip-sync, wrong subject, limb deformation)
- F: multiple major defects, unusable

Check: anatomical integrity, lip-sync (if required), prompt adherence, physics/continuity.
Return your grade and a short justification explaining what you saw."""


def run_qa(video_path: Path, prompt: str) -> dict:
    client = get_client()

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

    response_schema = {
        "type": "object",
        "properties": {
            "grade": {
                "type": "string",
                "enum": ["A", "B", "C", "D", "F"],
            },
            "justification": {
                "type": "string",
            },
        },
        "required": ["grade", "justification"],
    }

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=response_schema,
    )

    response = client.models.generate_content(
        model=MODEL, contents=contents, config=config
    )
    text = response.text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        cleaned = text.strip("`").lstrip("json").strip()
        return json.loads(cleaned)


def strip_grade_suffix(stem: str) -> str:
    """Remove existing grade suffix like '_A' from a filename stem."""
    m = GRADE_SUFFIX_RE.search(stem)
    if m:
        return stem[: m.start()]
    return stem


def grade_rename(video_path: Path, grade: str) -> Path:
    """Rename video file with grade as a suffix. Returns new path.

    Example: shot_01_v1.mp4 -> shot_01_v1_A.mp4

    Suffix (not prefix) is used so natural alphabetical sorting preserves
    the shot order (shot_01, shot_02, ...) in folder listings.
    """
    clean_stem = strip_grade_suffix(video_path.stem)
    new_name = f"{clean_stem}_{grade}{video_path.suffix}"
    new_path = video_path.parent / new_name
    if new_path != video_path:
        video_path.rename(new_path)
    # Also rename .txt prompt sidecar if present
    txt_sidecar = video_path.with_suffix(".txt")
    if txt_sidecar.exists():
        new_txt = new_path.with_suffix(".txt")
        if new_txt != txt_sidecar:
            txt_sidecar.rename(new_txt)
    return new_path


def save_qa_report(video_path: Path, report: dict) -> Path:
    """Save QA report alongside the graded video."""
    report_path = video_path.with_name(video_path.stem + "_QA.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report_path


def main():
    ap = argparse.ArgumentParser(
        description="Grade a video clip A-F. Renames file with grade suffix (e.g. shot_01_v1_A.mp4).")
    ap.add_argument("--video", required=True, help="Path to the video file")
    ap.add_argument("--beat", required=True, help="Path to the beat JSON file")
    args = ap.parse_args()

    with open(args.beat) as f:
        beat = json.load(f)

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"ERROR: video not found: {args.video}")

    prompt = build_qa_prompt(beat)
    report = run_qa(video_path, prompt)

    grade = report.get("grade", "C")

    # Rename with grade prefix
    graded_path = grade_rename(video_path, grade)
    report["graded_path"] = str(graded_path)

    # Save QA report alongside
    report_path = save_qa_report(graded_path, report)

    print(f"[qa] {grade} {graded_path.name}")
    print(f"[qa] {report.get('justification', '')}")
    print(f"[qa] report: {report_path}")

    if grade in ("D", "F"):
        sys.exit(1)


if __name__ == "__main__":
    main()
