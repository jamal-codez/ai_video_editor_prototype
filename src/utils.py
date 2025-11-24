"""
Utility helpers for the prototype.
- media metadata (durations)
- safe subprocess/ffmpeg wrappers
- simple JSON read/write helpers
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Dict, Optional


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def write_json(path: str, data: Dict) -> None:
    ensure_dir(Path(path).parent.as_posix())
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def read_json(path: str) -> Dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_cmd(cmd: list, capture_output: bool = True) -> subprocess.CompletedProcess:
    """
    Run a command safely. Raises CalledProcessError on non-zero exit.
    """
    return subprocess.run(cmd, check=True, capture_output=capture_output, text=True)


def get_media_duration_ffprobe(path: str) -> Optional[float]:
    """
    Use ffprobe (part of FFmpeg) to get media duration in seconds.
    Returns None if ffprobe isn't available or fails.
    """
    if not Path(path).exists():
        return None
    try:
        out = run_cmd(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path]
        )
        return float(out.stdout.strip())
    except Exception:
        return None
