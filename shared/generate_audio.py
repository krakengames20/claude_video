"""
generate_audio.py — Generate sound effects and speech via ElevenLabs API.

Two modes:
  sfx   — text_to_sound_effects (ambient, foley, mechanical sounds)
  tts   — text_to_speech (character dialogue)

Requires ELEVENLABS_API_KEY in .env or environment.

Usage:
    # Sound effect
    python shared/generate_audio.py sfx "metallic wind howling across a barren moon surface" \
        --duration 8 --out WORK/AUDIO/shot_01_ambient.mp3

    # Dialogue line
    python shared/generate_audio.py tts "We need drones at the platform, now." \
        --voice "George" --out WORK/AUDIO/shot_16_kess.mp3

    # List available voices
    python shared/generate_audio.py voices
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

load_dotenv()


def get_client() -> ElevenLabs:
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        sys.exit("ERROR: ELEVENLABS_API_KEY not set. Add it to .env or environment.")
    return ElevenLabs(api_key=api_key)


def generate_sfx(text: str, duration: float = 8.0, out: str | None = None) -> Path:
    """Generate a sound effect from a text description."""
    client = get_client()

    if out:
        out_path = Path(out)
    else:
        slug = text[:40].replace(" ", "_").replace('"', "")
        out_path = Path(f"WORK/AUDIO/{slug}.mp3")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    result = client.text_to_sound_effects.convert(
        text=text,
        duration_seconds=duration,
        output_format="mp3_44100_128",
    )

    with open(out_path, "wb") as f:
        for chunk in result:
            f.write(chunk)

    print(f"[sfx] {out_path} ({duration}s)")
    return out_path


def generate_tts(text: str, voice: str = "George", model: str = "eleven_multilingual_v2",
                 out: str | None = None) -> Path:
    """Generate speech from text using a named voice."""
    client = get_client()

    if out:
        out_path = Path(out)
    else:
        slug = text[:40].replace(" ", "_").replace('"', "")
        out_path = Path(f"WORK/AUDIO/{slug}.mp3")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_id = _resolve_voice(client, voice)

    result = client.text_to_speech.convert(
        voice_id=voice_id,
        text=text,
        model_id=model,
        output_format="mp3_44100_128",
    )

    with open(out_path, "wb") as f:
        for chunk in result:
            f.write(chunk)

    print(f"[tts] {out_path} (voice={voice})")
    return out_path


def _resolve_voice(client: ElevenLabs, name_or_id: str) -> str:
    """Resolve a voice name to its ID. If it looks like an ID already, return as-is."""
    if len(name_or_id) > 15 and " " not in name_or_id:
        return name_or_id

    voices = client.voices.get_all()
    for v in voices.voices:
        if v.name and v.name.lower() == name_or_id.lower():
            return v.voice_id
    sys.exit(f"ERROR: voice '{name_or_id}' not found. Run 'voices' to list available voices.")


def list_voices():
    """Print all available voices."""
    client = get_client()
    voices = client.voices.get_all()
    print(f"{'Name':<30} {'ID':<25} {'Category'}")
    print("-" * 75)
    for v in voices.voices:
        cat = v.category or ""
        print(f"{v.name:<30} {v.voice_id:<25} {cat}")


def main():
    parser = argparse.ArgumentParser(description="Generate audio via ElevenLabs.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_sfx = sub.add_parser("sfx", help="Generate a sound effect from text")
    p_sfx.add_argument("text", help="Description of the sound effect")
    p_sfx.add_argument("--duration", type=float, default=8.0, help="Duration in seconds (default: 8)")
    p_sfx.add_argument("--out", help="Output path (default: WORK/AUDIO/<slug>.mp3)")

    p_tts = sub.add_parser("tts", help="Generate speech from text")
    p_tts.add_argument("text", help="The dialogue text to speak")
    p_tts.add_argument("--voice", default="George", help="Voice name or ID (default: George)")
    p_tts.add_argument("--model", default="eleven_multilingual_v2", help="Model ID")
    p_tts.add_argument("--out", help="Output path (default: WORK/AUDIO/<slug>.mp3)")

    sub.add_parser("voices", help="List all available voices")

    args = parser.parse_args()

    if args.command == "sfx":
        generate_sfx(args.text, args.duration, args.out)
    elif args.command == "tts":
        generate_tts(args.text, args.voice, args.model, args.out)
    elif args.command == "voices":
        list_voices()


if __name__ == "__main__":
    main()
