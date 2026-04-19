"""
Unit test: Veo 3.1 video generation via Vertex AI.
Model: veo-3.1-generate-001
"""
import time
from google import genai
from google.genai import types
from pathlib import Path

client = genai.Client(vertexai=True, project="kraken-4aa67", location="us-central1")

prompt = (
    "Wide shot of a metallic city skyline on a barren moon, "
    "golden sunlight catching brutalist metal buildings, "
    "small dust particles drifting upward in reduced gravity. "
    "Ambient: faint metallic wind. Photoreal cinematic."
)

print(f"[test] Sending prompt to veo-3.1-generate-001...")
operation = client.models.generate_videos(
    model="veo-3.1-generate-001",
    prompt=prompt,
    config=types.GenerateVideosConfig(
        aspect_ratio="16:9",
        duration_seconds=4,
        number_of_videos=1,
    ),
)

elapsed = 0
while not operation.done:
    print(f"[test] Waiting... ({elapsed}s)")
    time.sleep(15)
    elapsed += 15
    operation = client.operations.get(operation)
    if elapsed > 300:
        print("[test] ERROR: Timed out after 5 minutes.")
        exit(1)

if operation.error:
    print(f"[test] ERROR: {operation.error}")
    exit(1)

generated_video = operation.response.generated_videos[0]
video = generated_video.video

out_dir = Path("WORK/VIDEOS")
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / "test_video.mp4"

# Vertex AI: inspect what's available on the video object
print(f"[test] Video type: {type(video)}")
print(f"[test] Video attrs: {[a for a in dir(video) if not a.startswith('_')]}")
if hasattr(video, 'uri') and video.uri:
    print(f"[test] Video URI: {video.uri}")
if hasattr(video, 'video_bytes') and video.video_bytes:
    print(f"[test] Has video_bytes: {len(video.video_bytes)} bytes")

# Try multiple download approaches
try:
    # Approach 1: save() method
    video.save(str(out_path))
    print(f"[test] Saved via video.save()")
except Exception as e1:
    print(f"[test] save() failed: {e1}")
    try:
        # Approach 2: direct bytes
        if video.video_bytes:
            out_path.write_bytes(video.video_bytes)
            print(f"[test] Saved via video_bytes")
    except Exception as e2:
        print(f"[test] video_bytes failed: {e2}")
        try:
            # Approach 3: download via URI with httpx
            import httpx, subprocess
            token = subprocess.check_output(
                ["gcloud", "auth", "print-access-token"],
                stderr=subprocess.DEVNULL
            ).decode().strip()
            r = httpx.get(video.uri, headers={"Authorization": f"Bearer {token}"}, follow_redirects=True)
            out_path.write_bytes(r.content)
            print(f"[test] Saved via URI download")
        except Exception as e3:
            print(f"[test] URI download failed: {e3}")

if out_path.exists():
    print(f"[test] Video saved to {out_path} ({out_path.stat().st_size} bytes)")
    print("[test] SUCCESS")
else:
    print("[test] ERROR: No video file created.")
