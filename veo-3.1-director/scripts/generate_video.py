"""
generate_video.py
-----------------
Generate a single video clip with Veo 3.1 via the Gemini API.
Always uses image_to_video — a base image is mandatory.

Usage:
    python generate_video.py \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --out work/videos/shot_01.mp4 \
        --prompt-override "the family plays ball, then gravity shifts and they float"

    # First-and-last-frame continuity (interpolation between two images):
    python generate_video.py \
        --shot-id shot_02 \
        --shot-list work/shot_list.json \
        --last-frame WORK/FRAMES/LAST/shot_01_last.png \
        --out work/videos/shot_02.mp4 \
        --prompt-override "gravity shifts and objects float upward"

Requires: gcloud ADC for Vertex AI, or GEMINI_API_KEY for AI Studio.
Install: pip install google-genai
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Add shared/ to path for config import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "shared"))
import config as cfg

load_dotenv()

VIDEO_MODEL = "veo-3.1-generate-001"
POLL_INTERVAL_S = 15
MAX_WAIT_S = 600  # 10 minutes


def get_client(backend: str = "auto") -> genai.Client:
    """Create a Gemini client.

    backend: "gemini" forces AI Studio (API key), "vertex" forces Vertex AI,
             "auto" picks gemini if GEMINI_API_KEY is set, else vertex.
    """
    if backend == "gemini" or (backend == "auto" and os.environ.get("GEMINI_API_KEY")):
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            sys.exit("ERROR: --backend gemini requires GEMINI_API_KEY in env.")
        return genai.Client(api_key=api_key)
    project = os.environ.get("GCLOUD_PROJECT", "kraken-4aa67")
    location = os.environ.get("GCLOUD_LOCATION", "us-central1")
    return genai.Client(vertexai=True, project=project, location=location)


def load_image(path: str) -> types.Image:
    p = Path(path)
    if not p.exists():
        sys.exit(f"ERROR: image not found: {path}")
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return types.Image(image_bytes=p.read_bytes(), mime_type=mime)


def save_prompt(out_path: Path, prompt: str, negative: str, shot_id: str) -> None:
    """Save the prompt to a .txt file alongside the output."""
    txt_path = out_path.with_suffix(".txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"shot_id: {shot_id}\n")
        f.write(f"---\n")
        f.write(f"PROMPT:\n{prompt}\n")
        if negative:
            f.write(f"---\nNEGATIVE:\n{negative}\n")
    print(f"[veo] prompt saved {txt_path}")


def generate(shot: dict, project: dict, out_path: Path, backend: str = "auto",
             prompt_override: str | None = None,
             last_frame_path: str | None = None) -> None:
    client = get_client(backend)

    # Image is mandatory — always image_to_video
    image_path = shot.get("continuity", {}).get("first_frame_image", "")
    if not image_path:
        sys.exit("ERROR: no base image. Every Veo generation requires a first_frame_image in the shot.")

    prompt = prompt_override or shot.get("video_prompt", "")
    if not prompt:
        sys.exit("ERROR: no prompt. Use --prompt-override or set 'video_prompt' in the shot.")

    print(f"[veo] prompt: {prompt}")
    print(f"[veo] image: {image_path}")
    if last_frame_path:
        print(f"[veo] last frame: {last_frame_path}")

    # Anti-drift negative prompt
    negative = cfg.negative_prompt(shot.get("negative_prompt", ""))

    cfg_kwargs = {
        "aspect_ratio": cfg.ASPECT_RATIO,
        "duration_seconds": shot.get("duration_s", 8),
        "resolution": cfg.RESOLUTION,
        "number_of_videos": 1,
    }
    # generate_audio is Vertex AI only; Gemini API raises if present.
    # Veo 3.1 generates audio by default (None = on), so omit for AI Studio.
    if not os.environ.get("GEMINI_API_KEY"):
        cfg_kwargs["generate_audio"] = True
    if negative:
        cfg_kwargs["negative_prompt"] = negative
    # First-and-last-frame continuity: pass the last frame via the API
    if last_frame_path:
        cfg_kwargs["last_frame"] = load_image(last_frame_path)

    config = types.GenerateVideosConfig(**cfg_kwargs)

    mode = "first+last frame" if last_frame_path else "image_to_video"
    print(f"[veo] {mode}, duration={cfg_kwargs['duration_seconds']}s, submitting...")
    operation = client.models.generate_videos(
        model=VIDEO_MODEL,
        prompt=prompt,
        image=load_image(image_path),
        config=config,
    )

    waited = 0
    while not operation.done:
        if waited >= MAX_WAIT_S:
            sys.exit(f"ERROR: Veo operation timed out after {MAX_WAIT_S}s")
        time.sleep(POLL_INTERVAL_S)
        waited += POLL_INTERVAL_S
        operation = client.operations.get(operation)
        print(f"[veo] ...waiting ({waited}s)")

    if operation.error:
        sys.exit(f"ERROR: Veo operation failed: {operation.error}")

    generated = operation.response.generated_videos
    if not generated:
        sys.exit("ERROR: no videos returned.")

    video_obj = generated[0].video
    # If out_path is a directory, construct filename from shot_id
    if out_path.is_dir():
        out_path = out_path / f"{shot.get('id', 'video')}.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    video_obj.save(str(out_path))

    save_prompt(out_path, prompt, negative, shot.get("id", "unknown"))
    print(f"[veo] saved {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot-id", required=True)
    ap.add_argument("--shot-list", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", choices=["gemini", "vertex", "auto"], default="auto",
                    help="API backend: gemini (AI Studio), vertex (Vertex AI), auto (pick from env)")
    ap.add_argument("--prompt-override", help="Use this prompt verbatim")
    ap.add_argument("--last-frame",
                    help="Path to a last-frame image for first+last frame continuity (Veo API parameter)")
    args = ap.parse_args()

    with open(args.shot_list) as f:
        data = json.load(f)

    shot = next((s for s in data["shots"] if s["id"] == args.shot_id), None)
    if not shot:
        sys.exit(f"ERROR: shot_id '{args.shot_id}' not found.")

    generate(shot, data["project"], Path(args.out), backend=args.backend,
             prompt_override=args.prompt_override,
             last_frame_path=args.last_frame)


if __name__ == "__main__":
    main()
