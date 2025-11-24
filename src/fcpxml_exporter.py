"""
fcpxml_exporter.py

Generates a basic FCPXML v1.10+ skeleton from edit decisions and matched B-rolls.

This exporter aims to produce a minimal, well-structured FCPXML file:
- Primary storyline contains the selected dialogue segments as placeholders referencing the original media.
- Connected clips for B-roll are created but the exporter uses file references (local paths).
- The exporter is intentionally simple and does not implement every Final Cut Pro feature.

Important: Real FCP compatibility depends on Final Cut's tolerance for missing fields and actual media references.
Please test exported XML in Final Cut Pro and iterate if needed.
"""

import argparse
import json
import os
import xml.etree.ElementTree as ET
from typing import Dict, Any, List

from .utils import write_json, read_json, ensure_dir

FCPXML_NAMESPACE = "http://www.apple.com/fcpxml"
ET.register_namespace("", FCPXML_NAMESPACE)


def create_fcpxml(edit_decisions: Dict, matches: Dict, output_file: str) -> None:
    # Minimal structure adapted for FCPXML 1.10-ish structure
    fcpxml = ET.Element("fcpxml", version="1.10")
    resources = ET.SubElement(fcpxml, "resources")
    # For each unique media referenced in decisions, add a resource
    resource_id_map = {}
    resource_count = 0

    def register_media(path: str) -> str:
        nonlocal resource_count
        if path in resource_id_map:
            return resource_id_map[path]
        resource_count += 1
        rid = f"r{resource_count}"
        media = ET.SubElement(resources, "asset", id=rid, src=path)
        resource_id_map[path] = rid
        return rid

    # Create library > event > project > sequence > spine structure
    library = ET.SubElement(fcpxml, "library")
    event = ET.SubElement(library, "event", name="AutoEvent")
    project = ET.SubElement(event, "project", name="AutoProject")
    sequence = ET.SubElement(project, "sequence", duration="3600/600s")  # placeholder duration
    spine = ET.SubElement(sequence, "spine")

    # Add primary storyline clips for each segment
    segments = edit_decisions.get("segments", [])
    for idx, seg in enumerate(segments):
        media_path = edit_decisions.get("media_path") or seg.get("media_path") or seg.get("source") or "file://LOCAL_PLACEHOLDER"
        start_time = seg.get("start", 0.0)
        duration = seg.get("duration", max(0.1, seg.get("duration", 1.0)))
        rid = register_media(media_path)
        # In FCPXML, 'clip' with a 'start' and 'duration' (we use simplified notation)
        clip = ET.SubElement(spine, "clip", name=f"dialogue_{idx}", start=str(start_time), duration=str(duration))
        ET.SubElement(clip, "asset-clip", ref=rid)

        # If matches exist, add connected clips (as 'connected' elements)
        # We add up to 1 connected clip for simplicity
        match_entry = matches.get("matches", [])[idx] if idx < len(matches.get("matches", [])) else None
        if match_entry:
            # match_entry expected to be {"segment": ..., "matches":[{filename,score}, ...]}
            candidate = match_entry["matches"][0] if match_entry["matches"] else None
            if candidate:
                bpath = candidate.get("filename")
                brid = register_media(bpath)
                connected = ET.SubElement(spine, "connected", start=str(start_time), duration=str(duration))
                ET.SubElement(connected, "asset-clip", ref=brid)

    # Write XML
    tree = ET.ElementTree(fcpxml)
    ensure_dir(os.path.dirname(output_file) or ".")
    tree.write(output_file, encoding="utf-8", xml_declaration=True)
    # Optionally pretty print with xml.dom.minidom for readability (not required)
    try:
        import xml.dom.minidom as md
        pretty = md.parseString(ET.tostring(fcpxml, encoding="utf-8")).toprettyxml(indent="  ")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(pretty)
    except Exception:
        # fallback: the ElementTree output was already written
        pass


def cli_main():
    parser = argparse.ArgumentParser(description="Export edit decisions + matches to a basic FCPXML file.")
    parser.add_argument("--edit_json", required=True)
    parser.add_argument("--matches_json", required=True)
    parser.add_argument("--output", default="./examples/output_fcpxml.xml")
    args = parser.parse_args()
    edits = read_json(args.edit_json)
    matches = read_json(args.matches_json)
    create_fcpxml(edits, matches, args.output)
    print("Wrote FCPXML to", args.output)


if __name__ == "__main__":
    cli_main()
