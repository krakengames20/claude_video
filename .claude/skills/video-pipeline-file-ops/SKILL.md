---
name: video-pipeline-file-ops
description: File management utilities for the Veo storyboard pack — sort QA-graded video outputs into per-grade subfolders, and extract last frames for continuity chaining between shots. Use when graded videos need sorting, when extracting the last frame of a clip to seed the next shot, or when the user says "sort graded videos", "extract last frame", or "continuity chain".
license: MIT
compatibility: "Python 3.10+. Requires opencv-python (last-frame extraction). No external API calls."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# video-pipeline-file-ops

File management for the Veo storyboard pack: sorting QA-graded outputs and extracting frames for continuity chaining.

## Naming convention (important)

QA grades are written as a **suffix** on the filename, never a prefix:

```
shot_01_v1_A.mp4         shot_01_v1_A_QA.json
shot_02_v1_B.mp4         shot_02_v1_B_QA.json
shot_03_v1_F.mp4         shot_03_v1_F_QA.json
```

Why the suffix and not a prefix: the leading token is the shot index (`shot_01`, `shot_02`, ...) which represents the position in the beat track. Keeping the index first means alphabetical / natural sorting in any file browser, in a video editor's bin, or in a script that iterates the directory still reflects scene order. A grade prefix would re-sort the directory by quality and destroy the narrative order.

`sort_graded.py` and `qa_video.py` both rely on this convention. Do not rename files with a leading grade.

## Scripts

### `sort_graded.py` — sort QA-graded videos into subfolders

Reads a directory for files matching `*_{A-F}.mp4` (grade suffix from `qa_video.py`), moves each into a `{grade}/` subfolder. Also moves matching `.txt` and `_QA.json` sidecars. Inside each grade folder, shot ordering is preserved.

```bash
python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/
python .claude/skills/video-pipeline-file-ops/scripts/sort_graded.py work/videos/ --dry-run
```

### `extract_last_frame.py` — extract last frame for continuity chaining

Extracts the last frame of a video clip as PNG. Used to seed the next shot's first-frame for scene continuity (first-and-last-frame Veo workflow or continuity chaining across Lite).

```bash
# Single video
python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
    --video work/videos/shot_01.mp4 \
    --out work/frames/last/shot_01_last.png

# Batch: all videos in a directory
python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
    --video-dir work/videos \
    --out-dir work/frames/last

# Step back N frames from the end (default 0 = true last frame)
python .claude/skills/video-pipeline-file-ops/scripts/extract_last_frame.py \
    --video work/videos/shot_01.mp4 \
    --offset 2 \
    --out work/frames/last/shot_01_last.png
```

## Dependencies

- `opencv-python` — extract_last_frame
- No dependency on `shared/config.py` or any other skill's scripts
