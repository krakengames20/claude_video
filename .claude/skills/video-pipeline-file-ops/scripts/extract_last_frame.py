"""
extract_last_frame.py
---------------------
Extract the last frame of a video clip as a PNG image.
Used to seed the next shot's first-frame for scene continuity
(first-and-last-frame Veo workflow).

Usage:
    # Single video
    python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
        --video WORK/VIDEOS/shot_01.mp4 \
        --out WORK/FRAMES/LAST/shot_01_last.png

    # Auto: extract from a shot ID, finds video in WORK/VIDEOS/ tree
    python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
        --shot-id shot_01 \
        --out WORK/FRAMES/LAST/shot_01_last.png

    # Batch: all videos in a directory
    python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
        --video-dir WORK/VIDEOS \
        --out-dir WORK/FRAMES/LAST

    # Step back N frames from the end (default 0 = true last frame)
    python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
        --video WORK/VIDEOS/shot_01.mp4 \
        --offset 2 \
        --out WORK/FRAMES/LAST/shot_01_last.png

Requires: pip install opencv-python
"""

import argparse
import sys
from pathlib import Path

try:
    import cv2
except ImportError:
    sys.exit("ERROR: opencv-python not installed. Run: pip install opencv-python")


def extract_last_frame(video_path: Path, out_path: Path, offset: int = 0) -> Path:
    """Extract the last frame (minus offset) from a video file.

    Args:
        video_path: path to the .mp4 file
        out_path: where to save the PNG
        offset: number of frames to step back from the end (0 = true last frame)

    Returns:
        The output path on success.
    """
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        sys.exit(f"ERROR: cannot open video: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if total_frames < 1:
        cap.release()
        sys.exit(f"ERROR: video has no frames: {video_path}")

    target_frame = max(0, total_frames - 1 - offset)
    cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        sys.exit(f"ERROR: could not read frame {target_frame} from {video_path}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), frame)

    print(f"[extract] {video_path.name} -> {out_path.name}")
    print(f"[extract]   {width}x{height}, {fps:.1f}fps, {total_frames} frames, extracted frame {target_frame}")
    return out_path


def find_video(shot_id: str, search_dir: Path) -> Path | None:
    """Find a video for a shot ID, searching the WORK/VIDEOS tree (including grade subfolders)."""
    filename = f"{shot_id}.mp4"
    # Direct match
    direct = search_dir / filename
    if direct.exists():
        return direct
    # Search grade subfolders (A/, B/, C/, etc.)
    for mp4 in search_dir.rglob(filename):
        return mp4
    return None


def main():
    ap = argparse.ArgumentParser(description="Extract the last frame of a video clip as PNG.")
    ap.add_argument("--video", help="Path to a single video file")
    ap.add_argument("--shot-id", help="Shot ID — auto-finds video in WORK/VIDEOS/")
    ap.add_argument("--video-dir", help="Directory of videos for batch extraction")
    ap.add_argument("--out", help="Output PNG path (single mode)")
    ap.add_argument("--out-dir", help="Output directory (batch mode)", default="work/frames/last")
    ap.add_argument("--offset", type=int, default=0,
                    help="Frames to step back from the end (default 0 = last frame)")

    args = ap.parse_args()

    if args.video:
        # Single video mode
        video_path = Path(args.video)
        if not video_path.exists():
            sys.exit(f"ERROR: video not found: {args.video}")
        if args.out:
            out_path = Path(args.out)
        else:
            out_dir = Path(args.out_dir)
            out_path = out_dir / f"{video_path.stem}_last.png"
        extract_last_frame(video_path, out_path, args.offset)

    elif args.shot_id:
        # Shot ID mode — find video automatically
        video_dir = Path("work/videos")
        video_path = find_video(args.shot_id, video_dir)
        if not video_path:
            sys.exit(f"ERROR: no video found for {args.shot_id} in {video_dir}")
        if args.out:
            out_path = Path(args.out)
        else:
            out_dir = Path(args.out_dir)
            out_path = out_dir / f"{args.shot_id}_last.png"
        extract_last_frame(video_path, out_path, args.offset)

    elif args.video_dir:
        # Batch mode — all mp4s in directory
        video_dir = Path(args.video_dir)
        out_dir = Path(args.out_dir)
        mp4s = sorted(video_dir.glob("*.mp4"))
        if not mp4s:
            sys.exit(f"ERROR: no .mp4 files found in {video_dir}")
        print(f"[extract] batch: {len(mp4s)} videos → {out_dir}/")
        for mp4 in mp4s:
            out_path = out_dir / f"{mp4.stem}_last.png"
            extract_last_frame(mp4, out_path, args.offset)
        print(f"[extract] done: {len(mp4s)} frames extracted")

    else:
        ap.error("Provide --video, --shot-id, or --video-dir")


if __name__ == "__main__":
    main()
