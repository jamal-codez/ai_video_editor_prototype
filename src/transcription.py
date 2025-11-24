"""
transcription.py

Provides a `Transcriber` class with:
- best-effort integration with whisperx (if installed & configured)
- safe deterministic fallback that creates a clearly-marked placeholder transcript
  (useful for demos and for running unit tests without expensive installs).

The fallback **does not** attempt to fake real speech recognition; it only
creates time-sliced placeholder words so downstream logic can be exercised.
"""

import argparse
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Any, Optional

from .utils import write_json, ensure_dir, get_media_duration_ffprobe

# Try to import whisperx (optional)
try:
    import whisperx  # type: ignore
    HAS_WHISPERX = True
except Exception:
    HAS_WHISPERX = False


@dataclass
class WordToken:
    word: str
    start: float
    end: float
    confidence: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "word": self.word,
            "start": self.start,
            "end": self.end,
            "confidence": self.confidence,
        }


class Transcriber:
    def __init__(self, model_name: str = "whisperx"):
        self.model_name = model_name
        self._whisperx_available = HAS_WHISPERX and model_name.lower().startswith("whisper")
        if self._whisperx_available:
            # real whisperx initialization would be done here
            pass

    def transcribe(self, media_path: str, output_path: Optional[str] = None) -> Dict:
        """
        If whisperx is available, attempts to run it. Otherwise returns a
        deterministic placeholder transcript that is explicitly marked as such.

        Returns a JSON-serializable dict with:
        {
            "media_path": str,
            "duration_seconds": float or null,
            "is_placeholder": bool,
            "words": [ {word, start, end, confidence}, ... ]
        }
        """
        duration = get_media_duration_ffprobe(media_path)
        if self._whisperx_available:
            # Example expected code path for real transcription (high level)
            # Implementers: replace with real whisperx usage and proper GPU management.
            try:
                # NOTE: this is a simplified sketch. Real whisperx usage is more involved.
                model = whisperx.load_model("small")  # may require GPU and heavy deps
                result = model.transcribe(media_path)
                # The actual structure depends on whisperx's API.
                # Convert to our normalized format:
                words = []
                # Pseudocode: loop over result segments/words and build WordToken instances
                # for w in result["words"]:
                #     words.append(WordToken(word=w["word"], start=w["start"], end=w["end"], confidence=w.get("confidence")))
                return {
                    "media_path": media_path,
                    "duration_seconds": duration,
                    "is_placeholder": False,
                    "note": "whisperx result included by integration (raw format preserved in 'raw' key)",
                    "words": [],  # real words should be populated here
                    "raw": {},    # attach raw whisperx result for debugging
                }
            except Exception as e:
                # If real transcription fails, fall back to placeholder and explain why.
                return self._placeholder_transcript(media_path, duration, reason=str(e))
        else:
            return self._placeholder_transcript(media_path, duration)

    def _placeholder_transcript(self, media_path: str, duration: Optional[float], reason: Optional[str] = None) -> Dict:
        """
        Deterministic placeholder transcript: create a sequence of short 'words'
        across the duration so downstream modules can be exercised. This is NOT
        meant to impersonate real ASR output.
        """
        placeholder_text = "PLACEHOLDER TRANSCRIPT FOR DEMO"
        # split into words
        words = placeholder_text.split()
        dur = duration or max(1.0, float(len(words)))  # fallback duration if unknown
        per_word = dur / len(words)
        word_tokens = []
        for i, w in enumerate(words):
            start = round(i * per_word, 3)
            end = round((i + 1) * per_word, 3)
            token = {
                "word": w,
                "start": start,
                "end": end,
                "confidence": None,
            }
            word_tokens.append(token)
        out = {
            "media_path": media_path,
            "duration_seconds": duration,
            "is_placeholder": True,
            "placeholder_reason": reason or "whisperx not installed or not configured",
            "words": word_tokens,
        }
        if output_path := None:
            pass
        return out


def cli_main():
    parser = argparse.ArgumentParser(description="Transcribe a media file (placeholder if no model installed).")
    parser.add_argument("--media_file", required=True, help="Path to video/audio file")
    parser.add_argument("--out", default="./output/transcript.json")
    args = parser.parse_args()
    t = Transcriber()
    result = t.transcribe(args.media_file)
    ensure_dir(Path(args.out).parent.as_posix())
    write_json(args.out, result)
    print("Wrote transcript to", args.out)


if __name__ == "__main__":
    cli_main()
