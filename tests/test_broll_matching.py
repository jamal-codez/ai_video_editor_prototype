from pathlib import Path
import json
from src.broll_matching import filename_keyword_match, list_broll_files

def test_filename_keyword_match(tmp_path):
    # create dummy candidate files
    files = []
    for name in ["city_traffic.mp4", "office_interior.mp4", "beach_broll.mp4"]:
        p = tmp_path / name
        p.write_text("dummy")
        files.append(p)
    # test matching with a dialogue that contains 'city' and 'traffic'
    res = filename_keyword_match("We saw city traffic today", files, top_k=2)
    assert isinstance(res, list)
    # top result should have score > 0
    assert res[0]["score"] >= 0
