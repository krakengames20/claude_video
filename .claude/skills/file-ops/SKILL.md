---
name: file-ops
description: Pipeline file management utilities for sorting QA-graded video outputs and extracting last frames for continuity chaining. Use when graded videos need sorting into subfolders, when extracting the last frame of a clip to seed the next shot, or when the user says "sort videos", "extract last frame", or "continuity chain".
---

# file-ops

Pipeline file management utilities: sorting QA-graded outputs and extracting frames for continuity chaining.

## Scripts

### `sort_graded.py` — sort QA-graded videos into subfolders

Reads a directory for files matching `{A-F}_*.mp4` (grade prefix from `qa_video.py`), moves each into a `{grade}/` subfolder. Also moves matching `.txt` and `_QA.json` sidecars.

```bash
python .claude/skills/file-ops/scripts/sort_graded.py work/videos/
python .claude/skills/file-ops/scripts/sort_graded.py work/videos/ --dry-run
```

### `extract_last_frame.py` — extract last frame for continuity chaining

Extracts the last frame of a video clip as PNG. Used to seed the next shot's first-frame for scene continuity (first-and-last-frame Veo workflow or continuity chaining across Lite).

```bash
# Single video
python .claude/skills/file-ops/scripts/extract_last_frame.py \
    --video work/videos/shot_01.mp4 \
    --out work/frames/last/shot_01_last.png

# Batch: all videos in a directory
python .claude/skills/file-ops/scripts/extract_last_frame.py \
    --video-dir work/videos \
    --out-dir work/frames/last

# Step back N frames from the end (default 0 = true last frame)
python .claude/skills/file-ops/scripts/extract_last_frame.py \
    --video work/videos/shot_01.mp4 \
    --offset 2 \
    --out work/frames/last/shot_01_last.png
```

## Dependencies

- `opencv-python` — extract_last_frame
- No dependency on `shared/config.py` or any other skill's scripts
