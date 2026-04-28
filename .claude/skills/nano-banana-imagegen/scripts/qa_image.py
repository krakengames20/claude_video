"""
qa_image.py
-----------
Run an image QA pass on a generated storyboard frame using Gemini 2.5 Flash
as a vision model. Checks the frame against the shot's expectations and
writes a structured JSON report.

Usage:
    python qa_image.py \
        --image work/frames/shot_01_first.png \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --report work/qa/shot_01_image.json

Requires: GEMINI_API_KEY
Install: pip install google-genai pillow
"""

import argparse
import json
import os
import sys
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


def build_qa_prompt(shot: dict, project: dict) -> str:
    """
    Construct the QA instruction. Asks the vision model to return strict JSON.
    """
    must_show = shot.get("qa_expectations", {}).get("must_show", [])
    must_not_show = shot.get("qa_expectations", {}).get("must_not_show", [])
    style = project.get("style_bible", {})
    character_ids = [c["id"] for c in project.get("character_bible", [])]

    return f"""You are a storyboard quality-assurance reviewer. Review the attached image against the following shot specification and return a STRICT JSON object. No prose outside JSON.

SHOT INTENT: {shot.get("intent", "")}
CINEMATOGRAPHY: {json.dumps(shot.get("cinematography", {}))}
SUBJECT (locked description): {shot.get("subject", "")}
ACTION: {shot.get("action", "")}
CONTEXT: {shot.get("context", "")}
STYLE/AMBIANCE: {shot.get("style_ambiance", "")}

PROJECT STYLE BIBLE: {json.dumps(style)}
CHARACTER IDS referenced: {character_ids}

MUST-SHOW items (each must be visibly present): {json.dumps(must_show)}
MUST-NOT-SHOW items (each must be absent): {json.dumps(must_not_show)}

Return exactly this JSON shape:
{{
  "shot_id": "{shot["id"]}",
  "overall": "pass|warn|fail",
  "checks": {{
    "intent_match": {{"status": "pass|fail", "note": "..."}},
    "must_show": [{{"item": "...", "status": "pass|fail", "note": "..."}}],
    "must_not_show": [{{"item": "...", "status": "pass|fail", "note": "..."}}],
    "composition": {{"status": "pass|warn|fail", "note": "..."}},
    "character_lock": {{"status": "pass|warn|fail|n/a", "note": "..."}},
    "style_consistency": {{"status": "pass|warn|fail", "note": "..."}}
  }},
  "suggested_prompt_amendment": "One-sentence concrete prompt change that would fix any failures. Empty string if all pass."
}}

Rules:
- overall = "fail" if ANY check is fail on intent_match, must_show, must_not_show, or character_lock.
- overall = "warn" if only composition or style_consistency warn/fail.
- overall = "pass" only if no fails and no warns.
- Be concrete in notes. Say WHAT is wrong, not vague complaints."""


def run_qa(image_path: Path, prompt: str) -> dict:
    client = get_client()

    with open(image_path, "rb") as f:
        img_bytes = f.read()

    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(data=img_bytes, mime_type=mime),
                types.Part.from_text(text=prompt),
            ],
        ),
    ]

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
    )

    response = client.models.generate_content(
        model=MODEL, contents=contents, config=config
    )
    text = response.text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Model occasionally wraps in ```json fences; strip and retry.
        cleaned = text.strip("`").lstrip("json").strip()
        return json.loads(cleaned)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--shot-id", required=True)
    ap.add_argument("--shot-list", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    with open(args.shot_list) as f:
        data = json.load(f)

    shot = next((s for s in data["shots"] if s["id"] == args.shot_id), None)
    if not shot:
        sys.exit(f"ERROR: shot_id '{args.shot_id}' not found.")

    prompt = build_qa_prompt(shot, data["project"])
    report = run_qa(Path(args.image), prompt)

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        json.dump(report, f, indent=2)

    print(f"[qa_image] shot {args.shot_id}: {report.get('overall', '?').upper()} -> {out}")
    if report.get("overall") == "fail":
        print(f"[qa_image] suggested amendment: {report.get('suggested_prompt_amendment', '')}")
        sys.exit(1)  # non-zero so pipeline scripts can branch


if __name__ == "__main__":
    main()
