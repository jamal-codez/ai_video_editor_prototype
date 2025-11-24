from src.paper_edit import simple_rule_based_paper_edit

def test_simple_rule_based_paper_edit():
    transcript = {
        "words": [
            {"word": "hello", "start": 0.0, "end": 0.5},
            {"word": "world", "start": 0.6, "end": 1.0},
            {"word": "this", "start": 3.0, "end": 3.4},
            {"word": "is", "start": 3.5, "end": 3.8},
            {"word": "test", "start": 3.9, "end": 4.2},
        ]
    }
    out = simple_rule_based_paper_edit(transcript, min_segment_duration=0.1)
    assert "segments" in out
    segments = out["segments"]
    assert isinstance(segments, list)
    # Expect at least one segment
    assert len(segments) >= 1
    # segments should have start/end/duration
    for s in segments:
        assert "start" in s and "end" in s and "duration" in s
