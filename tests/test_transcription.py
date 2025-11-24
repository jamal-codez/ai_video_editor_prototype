import json
from pathlib import Path
from src.transcription import Transcriber

def test_placeholder_transcript(tmp_path):
    # Create a dummy text "media" file to supply path (our placeholder transcriber doesn't require real media)
    media_file = tmp_path / "demo.txt"
    media_file.write_text("demo")
    t = Transcriber()
    out = t.transcribe(str(media_file))
    assert isinstance(out, dict)
    assert out["is_placeholder"] is True
    assert "words" in out
    assert len(out["words"]) > 0
