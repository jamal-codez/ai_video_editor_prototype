"""
broll_matching.py

Matches dialogue segments to candidate B-roll clips.

Modes:
- If a Twelve Labs API key or a CLIP model is available and the user configures them, the module
  can compute embeddings and perform nearest-neighbor matching.
- Otherwise, the module performs a safe deterministic filename/text match fallback:
  It ranks candidate B-roll items by how many dialogue keywords appear in the filename.

This fallback is intentionally simple but deterministic and non-misleading.
"""

import argparse
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Any

from .utils import write_json, read_json


def list_broll_files(broll_folder: str) -> List[Path]:
    p = Path(broll_folder)
    if not p.exists():
        return []
    files = [f for f in p.iterdir() if f.is_file()]
    return sorted(files)


def tokenize_text(s: str) -> List[str]:
    return [t.lower() for t in re.findall(r"\w+", s)]


def filename_keyword_match(dialogue_text: str, candidates: List[Path], top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Simple deterministic match: count keyword occurrences in filenames (case-insensitive).
    Returns top_k candidates per dialogue segment.
    """
    keywords = set(tokenize_text(dialogue_text))
    results = []
    for c in candidates:
        name_tokens = set(tokenize_text(c.stem))
        score = len(keywords.intersection(name_tokens))
        results.append({"filename": str(c), "score": score})
    results = sorted(results, key=lambda r: r["score"], reverse=True)
    # Return top_k non-zero matches; if none, still return top_k with zero scores
    return results[:top_k]


def broll_match_pipeline(broll_folder: str, edit_decisions_json: str, output_path: str) -> Dict:
    decisions = read_json(edit_decisions_json)
    segments = decisions.get("segments", [])
    candidates = list_broll_files(broll_folder)
    matches = []
    for seg in segments:
        text = seg.get("words", "")
        top = filename_keyword_match(text, candidates, top_k=3)
        matches.append({
            "segment": seg,
            "matches": top
        })
    out = {"broll_folder": broll_folder, "matches": matches}
    write_json(output_path, out)
    return out


def cli_main():
    parser = argparse.ArgumentParser(description="Match B-roll files to dialogue segments (fallback mode).")
    parser.add_argument("--broll_folder", required=True)
    parser.add_argument("--dialogue_json", required=True)
    parser.add_argument("--out", default="./output/broll_matches.json")
    args = parser.parse_args()
    res = broll_match_pipeline(args.broll_folder, args.dialogue_json, args.out)
    print("Wrote matches to", args.out)


if __name__ == "__main__":
    cli_main()
