"""
sort_graded.py — Move grade-suffixed videos into grade subfolders.

Reads a directory for files matching *_{A-F}.mp4 (grade suffix written
by qa_video.py), moves each into a {grade}/ subfolder. Also moves
matching .txt and _QA.json sidecars.

The grade is a SUFFIX (not a prefix) so natural alphabetical sorting in
the source directory preserves shot order (shot_01, shot_02, ...) before
files are moved into per-grade folders.

Usage:
    python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/
    python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/ --dry-run
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

GRADE_RE = re.compile(r"^(.+)_([A-F])\.mp4$")


def sort_graded(directory: Path, dry_run: bool = False) -> int:
    moved = 0
    for mp4 in sorted(directory.glob("*_[A-F].mp4")):
        m = GRADE_RE.match(mp4.name)
        if not m:
            continue
        grade = m.group(2)
        grade_dir = directory / grade
        if not dry_run:
            grade_dir.mkdir(exist_ok=True)

        dest = grade_dir / mp4.name
        print(f"{'[dry-run] ' if dry_run else ''}{mp4.name} -> {grade}/{mp4.name}")
        if not dry_run:
            shutil.move(str(mp4), str(dest))

        # Move sidecars
        for sidecar in [mp4.with_suffix(".txt"), mp4.with_name(mp4.stem + "_QA.json")]:
            if sidecar.exists():
                sidecar_dest = grade_dir / sidecar.name
                if not dry_run:
                    shutil.move(str(sidecar), str(sidecar_dest))

        moved += 1

    print(f"{'[dry-run] ' if dry_run else ''}sorted {moved} video(s)")
    return moved


def main():
    ap = argparse.ArgumentParser(description="Sort grade-suffixed videos into per-grade subfolders.")
    ap.add_argument("directory", help="Directory containing graded videos")
    ap.add_argument("--dry-run", action="store_true", help="Show what would be moved without moving")
    args = ap.parse_args()

    d = Path(args.directory)
    if not d.is_dir():
        sys.exit(f"ERROR: {args.directory} is not a directory")

    sort_graded(d, args.dry_run)


if __name__ == "__main__":
    main()
