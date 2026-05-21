---
name: video-project-setup
description: Initialize a new video project for the Veo storyboard pack. Scaffolds the input/ and work/ directory trees, creates work/project.json, and guides project configuration. Use when the project has not been initialized (work/project.json does not exist), or when the user says "set up video project", "initialize video project", "start new video project", or "new video project".
license: MIT
compatibility: "Python 3.10+. No external API calls. Part of the Veo storyboard skill pack — paired with storyboard-designer, veo-chunker, nano-banana-imagegen, veo-3-1-director, video-pipeline-file-ops."
metadata:
  author: VIDEO_CLAUDE_CODE
  version: 0.1.0
---

# video-project-setup

## When to run

Run this skill automatically if `work/project.json` does not exist. Do not wait for the user to ask — check at the start of every session.

## Step 1: Scaffold the file system

```bash
python .claude/skills/video-project-setup/scripts/setup.py
```

This creates all required directories and writes starter template files. It is safe to re-run — it only creates what is missing.

## Step 2: Environment check

Check whether `.env` exists at the project root.

If it does not exist, tell the user:

> "Copy `.env.example` to `.env` and fill in **one** of the following:
> - `GEMINI_API_KEY=your-key` (Gemini API — no gcloud needed)
> - `GCLOUD_PROJECT=your-project-id` + run `gcloud auth application-default login` (Vertex AI)
>
> Stop here until one auth path is configured."

Do not proceed past Step 2 until `.env` exists.

## Step 3: Guide project configuration

Ask the user one question per turn — never more. Collect the following in order:

1. **Project name** — what is this video project called?
2. **Visual style** — describe the art style, color palette, and lighting approach. Or share a reference image.
3. **Characters** — who are the main characters? For each: name, physical description (age, build, skin tone, hair, eyes, signature clothing). Repeat until the user says they are done.
4. **Locations** — what are the key locations? For each: name and visual description. Repeat until done.

As each answer arrives, write it into `shared/config.py` and `work/project.json`.

## Step 4: Input folder guidance

After Step 3, tell the user:

> "Project configured. Now drop reference images into:
> - `input/characters/<CharacterName>/` — at least one photo or illustration per character
> - `input/locations/<LocationName>/` — at least one establishing shot per location
>
> Use the exact folder names you gave me. When your references are in place, tell me your video idea and we'll start storyboarding."

## Output on completion

- `work/project.json` populated with project name and style/character/location bibles
- `shared/config.py` updated with the user's STYLES, CHARACTERS, and LOCATIONS
- User knows exactly where to drop reference images
- Session ready to proceed to `/storyboard-designer`
