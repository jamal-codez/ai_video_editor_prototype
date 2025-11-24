import json
from pathlib import Path
from src.fcpxml_exporter import create_fcpxml

def test_create_fcpxml(tmp_path):
    # create minimal edit decisions and matches
    edit = {
        "segments": [
            {"start": 0.0, "end": 1.0, "duration": 1.0, "words": "hello world", "media_path": "file://demo_a.mp4"}
        ]
    }
    matches = {
        "matches": [
            {"segment": edit["segments"][0], "matches": [{"filename": "file://demo_b.mp4", "score": 1}]}
        ]
    }
    out_file = tmp_path / "out.xml"
    create_fcpxml(edit, matches, str(out_file))
    assert out_file.exists()
    text = out_file.read_text()
    assert "<fcpxml" in text
