"""
video_utils.py — chunk, stitch, fade, and audio-overlay for video clips.

Uses OpenCV for chunk/stitch, moviepy for fade/audio operations.

Usage:
    # Chunk: keep 1.5s to 4.0s
    python shared/video_utils.py chunk WORK/VIDEOS/shot_16_v1.mp4 1.5 4.0

    # Stitch: join two clips in order
    python shared/video_utils.py stitch WORK/VIDEOS/shot_01.mp4 WORK/VIDEOS/shot_02.mp4

    # Fade: 1s fade-in, 2s fade-out
    python shared/video_utils.py fade WORK/VIDEOS/shot_01.mp4 --fade-in 1.0 --fade-out 2.0

    # Audio overlay: mix an audio file onto a video
    python shared/video_utils.py audio-overlay WORK/VIDEOS/shot_01.mp4 WORK/AUDIO/ambient.mp3

    # Audio overlay with volume and offset
    python shared/video_utils.py audio-overlay WORK/VIDEOS/shot_01.mp4 WORK/AUDIO/sfx.mp3 --volume 0.5 --offset 1.5
"""

import argparse
import sys
from pathlib import Path

import cv2


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ts_label(seconds: float) -> str:
    whole = int(seconds)
    frac = int(round((seconds - whole) * 1000))
    return f"{whole}s{frac:03d}"


# ---------------------------------------------------------------------------
# Chunk (OpenCV)
# ---------------------------------------------------------------------------

def chunk(video_path: str, start: float, end: float, out: str | None = None) -> Path:
    """Extract [start, end] seconds from a video."""
    src = Path(video_path)
    if not src.exists():
        sys.exit(f"ERROR: {src} not found.")

    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps else 0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if start < 0 or end <= start:
        sys.exit(f"ERROR: invalid range [{start}, {end}].")
    if start > duration:
        sys.exit(f"ERROR: start {start}s exceeds video duration {duration:.2f}s.")

    end = min(end, duration)

    if out:
        out_path = Path(out)
    else:
        out_path = src.parent / f"{src.stem}_chunk{_ts_label(start)}-{_ts_label(end)}.mp4"

    start_frame = int(start * fps)
    end_frame = int(end * fps)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, fps, (w, h))

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    for _ in range(start_frame, end_frame):
        ret, frame = cap.read()
        if not ret:
            break
        writer.write(frame)

    writer.release()
    cap.release()
    print(f"[chunk] {out_path} ({end - start:.2f}s, frames {start_frame}-{end_frame})")
    return out_path


# ---------------------------------------------------------------------------
# Stitch (OpenCV)
# ---------------------------------------------------------------------------

def stitch(video_paths: list[str], out: str | None = None) -> Path:
    """Concatenate videos in order."""
    srcs = [Path(p) for p in video_paths]
    for s in srcs:
        if not s.exists():
            sys.exit(f"ERROR: {s} not found.")
    if len(srcs) < 2:
        sys.exit("ERROR: stitch needs at least 2 videos.")

    if out:
        out_path = Path(out)
    else:
        out_path = srcs[0].parent / f"{srcs[0].stem}+{srcs[-1].stem}_stitched.mp4"

    cap0 = cv2.VideoCapture(str(srcs[0]))
    fps = cap0.get(cv2.CAP_PROP_FPS)
    w = int(cap0.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap0.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap0.release()

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, fps, (w, h))

    total_written = 0
    for src in srcs:
        cap = cv2.VideoCapture(str(src))
        src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if src_w != w or src_h != h:
            print(f"WARNING: {src} is {src_w}x{src_h}, expected {w}x{h}. Resizing.")

        count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if src_w != w or src_h != h:
                frame = cv2.resize(frame, (w, h))
            writer.write(frame)
            count += 1
        total_written += count
        cap.release()
        print(f"[stitch] added {src.name} ({count} frames)")

    writer.release()
    print(f"[stitch] {out_path} ({total_written} frames, {total_written / fps:.2f}s)")
    return out_path


# ---------------------------------------------------------------------------
# Fade (moviepy)
# ---------------------------------------------------------------------------

def fade(video_path: str, fade_in: float = 0, fade_out: float = 0,
         out: str | None = None) -> Path:
    """Apply fade-in from black and/or fade-out to black."""
    from moviepy import VideoFileClip, vfx

    src = Path(video_path)
    if not src.exists():
        sys.exit(f"ERROR: {src} not found.")
    if fade_in <= 0 and fade_out <= 0:
        sys.exit("ERROR: specify at least one of --fade-in or --fade-out.")

    if out:
        out_path = Path(out)
    else:
        label = ""
        if fade_in > 0:
            label += f"_fi{_ts_label(fade_in)}"
        if fade_out > 0:
            label += f"_fo{_ts_label(fade_out)}"
        out_path = src.parent / f"{src.stem}{label}.mp4"

    clip = VideoFileClip(str(src))
    if fade_in > 0:
        clip = clip.with_effects([vfx.FadeIn(fade_in)])
    if fade_out > 0:
        clip = clip.with_effects([vfx.FadeOut(fade_out)])

    clip.write_videofile(str(out_path), logger=None)
    clip.close()
    print(f"[fade] {out_path} (in={fade_in}s, out={fade_out}s)")
    return out_path


# ---------------------------------------------------------------------------
# Audio overlay (moviepy)
# ---------------------------------------------------------------------------

def audio_overlay(video_path: str, audio_path: str, volume: float = 1.0,
                  offset: float = 0, out: str | None = None) -> Path:
    """Mix an audio file onto a video. Trims audio to video length."""
    from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip

    src = Path(video_path)
    aud = Path(audio_path)
    if not src.exists():
        sys.exit(f"ERROR: {src} not found.")
    if not aud.exists():
        sys.exit(f"ERROR: {aud} not found.")

    if out:
        out_path = Path(out)
    else:
        out_path = src.parent / f"{src.stem}_audio.mp4"

    clip = VideoFileClip(str(src))
    audio = AudioFileClip(str(aud))

    if volume != 1.0:
        audio = audio.with_volume_scaled(volume)
    if offset > 0:
        audio = audio.with_start(offset)

    # Trim audio to not exceed video duration
    max_dur = clip.duration - offset if offset > 0 else clip.duration
    if audio.duration > max_dur:
        audio = audio.subclipped(0, max_dur)

    tracks = [audio]
    if clip.audio is not None:
        tracks.insert(0, clip.audio)

    clip = clip.with_audio(CompositeAudioClip(tracks))
    clip.write_videofile(str(out_path), logger=None)
    clip.close()
    print(f"[audio-overlay] {out_path} (audio={aud.name}, vol={volume}, offset={offset}s)")
    return out_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Video post-production utilities.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_chunk = sub.add_parser("chunk", help="Extract a time range from a video")
    p_chunk.add_argument("video", help="Input video path")
    p_chunk.add_argument("start", type=float, help="Start time in seconds")
    p_chunk.add_argument("end", type=float, help="End time in seconds")
    p_chunk.add_argument("--out", help="Output path (default: auto-named)")

    p_stitch = sub.add_parser("stitch", help="Concatenate videos in order")
    p_stitch.add_argument("videos", nargs="+", help="Video paths in order")
    p_stitch.add_argument("--out", help="Output path (default: auto-named)")

    p_fade = sub.add_parser("fade", help="Apply fade-in/out to black")
    p_fade.add_argument("video", help="Input video path")
    p_fade.add_argument("--fade-in", type=float, default=0, help="Fade-in duration (seconds)")
    p_fade.add_argument("--fade-out", type=float, default=0, help="Fade-out duration (seconds)")
    p_fade.add_argument("--out", help="Output path (default: auto-named)")

    p_audio = sub.add_parser("audio-overlay", help="Mix audio onto a video")
    p_audio.add_argument("video", help="Input video path")
    p_audio.add_argument("audio", help="Audio file path (mp3, wav, etc.)")
    p_audio.add_argument("--volume", type=float, default=1.0, help="Audio volume multiplier (default: 1.0)")
    p_audio.add_argument("--offset", type=float, default=0, help="Start audio at this offset in seconds")
    p_audio.add_argument("--out", help="Output path (default: auto-named)")

    args = parser.parse_args()

    if args.command == "chunk":
        chunk(args.video, args.start, args.end, args.out)
    elif args.command == "stitch":
        stitch(args.videos, args.out)
    elif args.command == "fade":
        fade(args.video, args.fade_in, args.fade_out, args.out)
    elif args.command == "audio-overlay":
        audio_overlay(args.video, args.audio, args.volume, args.offset, args.out)


if __name__ == "__main__":
    main()
