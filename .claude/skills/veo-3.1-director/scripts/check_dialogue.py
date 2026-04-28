"""
check_dialogue.py
------------------
Verify that a speech video contains the expected dialogue by transcribing
the audio with Gemini 2.5 Flash video understanding.

Usage:
    python check_dialogue.py --video WORK/VIDEOS/speech_01.mp4 --expected "THANK YOU ALL..."
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    project = os.environ.get("GCLOUD_PROJECT", "kraken-4aa67")
    location = os.environ.get("GCLOUD_LOCATION", "us-central1")
    return genai.Client(vertexai=True, project=project, location=location)


def check(video_path: str, expected: str) -> dict:
    client = get_client()
    video_bytes = Path(video_path).read_bytes()

    prompt = (
        "Listen carefully to the audio in this video. "
        "Transcribe EXACTLY what is spoken, word for word. "
        "If there is no speech, say 'NO SPEECH'. "
        "Only output the transcription, nothing else."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_bytes(data=video_bytes, mime_type="video/mp4"),
                    types.Part.from_text(text=prompt),
                ],
            )
        ],
    )

    transcription = response.text.strip()
    return {
        "video": video_path,
        "expected": expected,
        "transcribed": transcription,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--expected", required=True)
    args = ap.parse_args()

    result = check(args.video, args.expected)
    print(f"EXPECTED:     {result['expected']}")
    print(f"TRANSCRIBED:  {result['transcribed']}")


if __name__ == "__main__":
    main()
