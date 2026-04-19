"""
Unit test: Nano Banana Pro image generation via Vertex AI.
Model: gemini-3-pro-image-preview
"""
from google import genai
from google.genai import types
from pathlib import Path

client = genai.Client(vertexai=True, project="kraken-4aa67", location="global")

prompt = (
    "Wide shot at slightly low angle of a metallic brutalist building "
    "with metal ladders bolted to its exterior wall, on a barren moon surface "
    "with metallic dust underfoot, golden sunlight catching the metal surfaces. "
    "Photoreal cinematic, 35mm film grain."
)

print(f"[test] Sending prompt to gemini-3-pro-image-preview...")
response = client.models.generate_content(
    model="gemini-3-pro-image-preview",
    contents=[prompt],
    config=types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
)

out_dir = Path("WORK/FRAMES")
out_dir.mkdir(parents=True, exist_ok=True)

saved = False
for part in response.parts:
    if part.text is not None:
        print(f"[test:text] {part.text}")
    elif part.inline_data is not None:
        img = part.as_image()
        out_path = out_dir / "test_image.png"
        img.save(str(out_path))
        print(f"[test] Image saved to {out_path} ({img.size[0]}x{img.size[1]})")
        saved = True

if not saved:
    print("[test] ERROR: No image returned.")
else:
    print("[test] SUCCESS")
