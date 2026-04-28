"""
generate_video.py
-----------------
Generate video clips with Veo 3.1 via the Gemini / Vertex AI API.

Three generation modes:
    1. image_to_video       — first frame only (default)
    2. first_and_last_frame — first + last frame interpolation
    3. extend_video         — continue from the last second of a Veo-generated clip
                              (Veo 3.1 / 3.1 Fast only — NOT available on Lite)

Usage:
    # Mode 1: image_to_video (first frame only)
    python generate_video.py \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --out work/videos/ \
        --prompt-override "the family plays ball, then gravity shifts and they float"

    # Mode 2: first + last frame continuity
    python generate_video.py \
        --shot-id shot_02 \
        --shot-list work/shot_list.json \
        --last-frame WORK/FRAMES/LAST/shot_01_last.png \
        --out work/videos/ \
        --prompt-override "gravity shifts and objects float upward"

    # Mode 3: extend a previous Veo-generated video
    python generate_video.py \
        --shot-id shot_02 \
        --shot-list work/shot_list.json \
        --extend-video work/videos/shot_01.mp4 \
        --out work/videos/ \
        --prompt-override "the politician continues speaking, gesturing with right hand"

    # Generate 4 variants per shot
    python generate_video.py \
        --shot-id shot_01 \
        --shot-list work/shot_list.json \
        --out work/videos/ \
        --number-of-videos 4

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

_root = Path(__file__).resolve().parent
while not (_root / "CLAUDE.md").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root / "shared"))
import config as cfg

load_dotenv()

MODELS = {
    "gemini": {"lite": "veo-3.1-lite-generate-preview", "full": "veo-3.1-generate-preview"},
    "vertex": {"lite": "veo-3.1-lite-generate-001", "full": "veo-3.1-generate-001"},
}


def _resolve_model(backend: str, tier: str = "lite") -> str:
    if backend == "auto":
        backend = "gemini" if os.environ.get("GEMINI_API_KEY") else "vertex"
    return MODELS[backend][tier]
POLL_INTERVAL_S = 15
MAX_WAIT_S = 600
DEFAULT_NUMBER_OF_VIDEOS = 2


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


def load_video(path: str) -> types.Video:
    p = Path(path)
    if not p.exists():
        sys.exit(f"ERROR: video not found: {path}")
    return types.Video(video_bytes=p.read_bytes(), mime_type="video/mp4")


def _poll_operation(client: genai.Client, operation) -> object:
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
    return operation


def _save_videos(operation, out_path: Path, shot_id: str,
                 prompt: str, negative: str) -> list[Path]:
    generated = operation.response.generated_videos
    if not generated:
        sys.exit("ERROR: no videos returned.")

    saved = []
    for i, gv in enumerate(generated):
        if len(generated) == 1:
            suffix = ""
        else:
            suffix = f"_v{i + 1}"

        if out_path.is_dir():
            file_path = out_path / f"{shot_id}{suffix}.mp4"
        elif len(generated) > 1:
            file_path = out_path.with_stem(f"{out_path.stem}{suffix}")
        else:
            file_path = out_path

        file_path.parent.mkdir(parents=True, exist_ok=True)
        gv.video.save(str(file_path))
        saved.append(file_path)

        txt_path = file_path.with_suffix(".txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"shot_id: {shot_id}\n---\nPROMPT:\n{prompt}\n")
            if negative:
                f.write(f"---\nNEGATIVE:\n{negative}\n")
        print(f"[veo] saved {file_path}")

    return saved


# ── Entry point 1: first frame only (image_to_video) ─────────────────────

def image_to_video(
    first_frame_path: str,
    prompt: str,
    out_path: Path,
    shot_id: str = "shot",
    duration_s: int = 8,
    negative_prompt: str = "",
    number_of_videos: int = DEFAULT_NUMBER_OF_VIDEOS,
    backend: str = "auto",
    model_override: str | None = None,
) -> list[Path]:
    """Generate video from a first frame image."""
    client = get_client(backend)
    negative = cfg.negative_prompt(negative_prompt)
    model = model_override or _resolve_model(backend, "lite")

    cfg_kwargs = {
        "aspect_ratio": cfg.ASPECT_RATIO,
        "duration_seconds": duration_s,
        "resolution": cfg.RESOLUTION,
        "number_of_videos": number_of_videos,
    }
    actual_backend = "gemini" if os.environ.get("GEMINI_API_KEY") and backend != "vertex" else "vertex"
    if actual_backend == "vertex":
        cfg_kwargs["generate_audio"] = True
    if negative:
        cfg_kwargs["negative_prompt"] = negative

    print(f"[veo] image_to_video, {duration_s}s, {number_of_videos} video(s), submitting...")
    print(f"[veo] backend: {actual_backend}, model: {model}")
    print(f"[veo] prompt: {prompt}")
    print(f"[veo] first frame: {first_frame_path}")

    operation = client.models.generate_videos(
        model=model,
        prompt=prompt,
        image=load_image(first_frame_path),
        config=types.GenerateVideosConfig(**cfg_kwargs),
    )
    operation = _poll_operation(client, operation)
    return _save_videos(operation, out_path, shot_id, prompt, negative)


# ── Entry point 2: first + last frame (interpolation) ────────────────────

def first_and_last_frame_to_video(
    first_frame_path: str,
    last_frame_path: str,
    prompt: str,
    out_path: Path,
    shot_id: str = "shot",
    duration_s: int = 8,
    negative_prompt: str = "",
    number_of_videos: int = DEFAULT_NUMBER_OF_VIDEOS,
    backend: str = "auto",
) -> list[Path]:
    """Generate video interpolating between first and last frame images."""
    client = get_client(backend)
    negative = cfg.negative_prompt(negative_prompt)
    model = _resolve_model(backend, "lite")

    cfg_kwargs = {
        "aspect_ratio": cfg.ASPECT_RATIO,
        "duration_seconds": duration_s,
        "resolution": cfg.RESOLUTION,
        "number_of_videos": number_of_videos,
        "last_frame": load_image(last_frame_path),
    }
    actual_backend = "gemini" if os.environ.get("GEMINI_API_KEY") and backend != "vertex" else "vertex"
    if actual_backend == "vertex":
        cfg_kwargs["generate_audio"] = True
    if negative:
        cfg_kwargs["negative_prompt"] = negative

    print(f"[veo] first+last frame, {duration_s}s, {number_of_videos} video(s), submitting...")
    print(f"[veo] backend: {actual_backend}, model: {model}")
    print(f"[veo] prompt: {prompt}")
    print(f"[veo] first frame: {first_frame_path}")
    print(f"[veo] last frame: {last_frame_path}")

    operation = client.models.generate_videos(
        model=model,
        prompt=prompt,
        image=load_image(first_frame_path),
        config=types.GenerateVideosConfig(**cfg_kwargs),
    )
    operation = _poll_operation(client, operation)
    return _save_videos(operation, out_path, shot_id, prompt, negative)


# ── Entry point 3: extend a Veo-generated video ──────────────────────────

def extend_video(
    video_path: str,
    prompt: str,
    out_path: Path,
    shot_id: str = "shot",
    negative_prompt: str = "",
    number_of_videos: int = DEFAULT_NUMBER_OF_VIDEOS,
    backend: str = "auto",
) -> list[Path]:
    """Extend an existing Veo-generated video by ~7 seconds.

    Uses the full Veo 3.1 model (not Lite — Lite does not support extension).
    Veo reads the last 1 second (24 frames) of the source video and generates
    a continuation. Can be chained up to 20 times for ~148s total.
    """
    client = get_client(backend)
    negative = cfg.negative_prompt(negative_prompt)
    model = _resolve_model(backend, "full")

    cfg_kwargs = {
        "aspect_ratio": cfg.ASPECT_RATIO,
        "resolution": cfg.RESOLUTION,
        "number_of_videos": number_of_videos,
    }
    actual_backend = "gemini" if os.environ.get("GEMINI_API_KEY") and backend != "vertex" else "vertex"
    if actual_backend == "vertex":
        cfg_kwargs["generate_audio"] = True
    if negative:
        cfg_kwargs["negative_prompt"] = negative

    print(f"[veo] extend_video, {number_of_videos} video(s), submitting...")
    print(f"[veo] backend: {actual_backend}, model: {model}")
    print(f"[veo] prompt: {prompt}")
    print(f"[veo] source video: {video_path}")

    operation = client.models.generate_videos(
        model=model,
        prompt=prompt,
        video=load_video(video_path),
        config=types.GenerateVideosConfig(**cfg_kwargs),
    )
    operation = _poll_operation(client, operation)
    return _save_videos(operation, out_path, shot_id, prompt, negative)


# ── Legacy unified entry point (used by CLI) ─────────────────────────────

def generate(shot: dict, project: dict, out_path: Path, backend: str = "auto",
             prompt_override: str | None = None,
             first_frame_override: str | None = None,
             last_frame_path: str | None = None,
             extend_video_path: str | None = None,
             number_of_videos: int = DEFAULT_NUMBER_OF_VIDEOS,
             model_override: str | None = None) -> list[Path]:
    """Dispatch to the appropriate generation mode based on arguments."""
    image_path = first_frame_override or shot.get("continuity", {}).get("first_frame_image", "")
    prompt = prompt_override or shot.get("video_prompt", "")
    if not prompt:
        sys.exit("ERROR: no prompt. Use --prompt-override or set 'video_prompt' in the shot.")

    shot_id = shot.get("id", "shot")
    duration_s = shot.get("duration_s", 8)
    negative = shot.get("negative_prompt", "")

    if extend_video_path:
        return extend_video(
            video_path=extend_video_path, prompt=prompt, out_path=out_path,
            shot_id=shot_id, negative_prompt=negative,
            number_of_videos=number_of_videos, backend=backend,
        )

    if not image_path:
        sys.exit("ERROR: no base image. Every Veo generation requires a first_frame_image in the shot.")

    if last_frame_path:
        return first_and_last_frame_to_video(
            first_frame_path=image_path, last_frame_path=last_frame_path,
            prompt=prompt, out_path=out_path, shot_id=shot_id,
            duration_s=duration_s, negative_prompt=negative,
            number_of_videos=number_of_videos, backend=backend,
        )

    return image_to_video(
        first_frame_path=image_path, prompt=prompt, out_path=out_path,
        shot_id=shot_id, duration_s=duration_s, negative_prompt=negative,
        number_of_videos=number_of_videos, backend=backend,
        model_override=model_override,
    )


def main():
    ap = argparse.ArgumentParser(
        description="Generate video clips with Veo 3.1. Three modes: "
                    "image_to_video (default), first+last frame, extend video.")
    ap.add_argument("--shot-id", required=True)
    ap.add_argument("--shot-list", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", choices=["gemini", "vertex", "auto"], default="auto",
                    help="API backend: gemini (AI Studio), vertex (Vertex AI), auto (pick from env)")
    ap.add_argument("--model", default=None,
                    help="Override Veo model (e.g. veo-3.1-generate-001 for full model with better dialogue)")
    ap.add_argument("--prompt-override", help="Use this prompt verbatim")
    ap.add_argument("--first-frame",
                    help="Override the first-frame image path (instead of reading from shot_list)")
    ap.add_argument("--last-frame",
                    help="Path to a last-frame image for first+last frame interpolation")
    ap.add_argument("--extend-video",
                    help="Path to a Veo-generated video to extend (uses full Veo 3.1, not Lite)")
    ap.add_argument("--number-of-videos", type=int, default=DEFAULT_NUMBER_OF_VIDEOS,
                    help=f"Number of video variants to generate, 1-4 (default: {DEFAULT_NUMBER_OF_VIDEOS})")
    args = ap.parse_args()

    if args.last_frame and args.extend_video:
        sys.exit("ERROR: --last-frame and --extend-video are mutually exclusive.")

    if args.number_of_videos < 1 or args.number_of_videos > 4:
        sys.exit("ERROR: --number-of-videos must be between 1 and 4.")

    with open(args.shot_list) as f:
        data = json.load(f)

    shot = next((s for s in data["shots"] if s["id"] == args.shot_id), None)
    if not shot:
        sys.exit(f"ERROR: shot_id '{args.shot_id}' not found.")

    generate(shot, data["project"], Path(args.out), backend=args.backend,
             prompt_override=args.prompt_override,
             first_frame_override=args.first_frame,
             last_frame_path=args.last_frame,
             extend_video_path=args.extend_video,
             number_of_videos=args.number_of_videos,
             model_override=args.model)


if __name__ == "__main__":
    main()
