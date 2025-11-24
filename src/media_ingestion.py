"""
media_ingestion.py

Scans an input folder for media (A-roll and B-roll). Extracts a simple
metadata JSON for each file and (optionally) extracts audio using ffmpeg.

This module intentionally uses safe, deterministic operations. No heavy ML.
"""

import argparse
import json
import os
from pathlib import Path
from typing import List, Dict

from .utils import get_media_duration_ffprobe, write_json, ensure_dir


VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def find_media_files(folder: str) -> List[Path]:
    p = Path(folder)
    if not p.exists():
        return []
    files = []
    for f in p.rglob("*"):
        if f.is_file() and f.suffix.lower() in VIDEO_EXTS:
            files.append(f)
    return sorted(files)


def build_media_metadata(path: Path) -> Dict:
    duration = get_media_duration_ffprobe(str(path))
    return {
        "filename": path.name,
        "path": str(path.resolve()),
        "size_bytes": path.stat().st_size,
        "duration_seconds": duration,
    }


def ingest_folder(input_folder: str, output_dir: str) -> Dict:
    files = find_media_files(input_folder)
    result = {"input_folder": input_folder, "count": len(files), "media": []}
    for f in files:
        meta = build_media_metadata(f)
        result["media"].append(meta)
    ensure_dir(output_dir)
    out_path = os.path.join(output_dir, "ingestion_metadata.json")
    write_json(out_path, result)
    return result


def main():
    parser = argparse.ArgumentParser(description="Ingest media folder and produce metadata JSON.")
    parser.add_argument("--input_folder", required=True)
    parser.add_argument("--output_dir", default="./output")
    args = parser.parse_args()
    meta = ingest_folder(args.input_folder, args.output_dir)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
