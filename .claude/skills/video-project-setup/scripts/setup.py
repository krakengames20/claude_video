"""
setup.py
--------
Scaffold a new video project. Creates the required directory tree,
writes starter template files, and prints onboarding instructions.

Invoked automatically by Claude when it detects a fresh project
(work/project.json does not exist). Safe to re-run — only creates
what is missing.

Usage:
    python .claude/skills/video-project-setup/scripts/setup.py
"""

import json
import sys
from pathlib import Path


def find_project_root() -> Path:
    p = Path(__file__).resolve().parent
    while not (p / "CLAUDE.md").exists() and p != p.parent:
        p = p.parent
    if not (p / "CLAUDE.md").exists():
        sys.exit("ERROR: Could not find project root (no CLAUDE.md found in parent directories).")
    return p


DIRS = [
    "input/characters",
    "input/locations",
    "work/beats",
    "work/frames/refs",
    "work/frames/last",
    "work/videos/A",
    "work/videos/B",
    "work/videos/C",
    "work/videos/D",
    "work/videos/F",
    "work/qa",
    "work/audio",
]

PROJECT_JSON_TEMPLATE = {
    "project_name": "My Video Project",
    "style_reference_image": "",
    "style_bible": {
        "visual_style": "TODO: describe your art style, e.g. 'cinematic illustration, painterly brushwork'",
        "color_palette": "TODO: describe your color palette, e.g. 'cool blues and silver, warm orange accents'",
        "lighting_rules": "TODO: describe lighting, e.g. 'harsh overhead light, deep shadows, no warm sources'",
    },
    "character_bible": [],
    "location_bible": [],
}

ENV_EXAMPLE = """\
# Authentication — choose ONE option.

# Option A: Gemini API key (simpler, no gcloud setup required)
GEMINI_API_KEY=your-gemini-api-key-here

# Option B: Vertex AI via gcloud ADC
# Run: gcloud auth application-default login
GCLOUD_PROJECT=your-gcp-project-id
GCLOUD_LOCATION=global
"""


def main():
    root = find_project_root()
    created = []

    for d in DIRS:
        dir_path = root / d
        dir_path.mkdir(parents=True, exist_ok=True)
        gitkeep = dir_path / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
            created.append(str(dir_path.relative_to(root)) + "/")

    project_json = root / "work" / "project.json"
    if not project_json.exists():
        with open(project_json, "w", encoding="utf-8") as f:
            json.dump(PROJECT_JSON_TEMPLATE, f, indent=2)
        created.append("work/project.json")

    env_example = root / ".env.example"
    if not env_example.exists():
        env_example.write_text(ENV_EXAMPLE, encoding="utf-8")
        created.append(".env.example")

    if created:
        print("[setup] Created:")
        for item in created:
            print(f"  {item}")
    else:
        print("[setup] Nothing to create — project already scaffolded.")

    print()
    print("Next steps:")
    print("  1. Copy .env.example → .env and fill in your API key or GCP project ID.")
    print("  2. Tell Claude your project name, visual style, characters, and locations.")
    print("  3. Drop reference images into input/characters/<Name>/ and input/locations/<Name>/")
    print("  4. Tell Claude your video idea to begin storyboarding.")


if __name__ == "__main__":
    main()
