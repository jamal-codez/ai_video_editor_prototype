# AI Video Editor Prototype

## Overview
This project is a personal prototype that demonstrates an AI-powered video editing pipeline built in Python.  
It automates four major stages of the editing workflow:

1. **Word-Level Transcription** (WhisperX)
2. **Intelligent Paper Editing** using GPT-based models
3. **Semantic B-Roll Matching** using CLIP/Twelve Labs API
4. **FCPXML Timeline Export** for Final Cut Pro (v1.10+)

The purpose of this prototype is to explore automated editing workflows similar to tools like Eddie.ai.

---

## Features

### 🔹 1. Word-Level Transcription (WhisperX)
- Extracts audio from A-roll content
- Produces highly accurate word-level timestamps
- Saves transcript as JSON for downstream processing

### 🔹 2. Intelligent Paper Edit (GPT-4o / Claude)
- Removes long silences and filler moments
- Chooses the strongest dialogue takes
- Generates a structured Edit Decision List (EDL)

### 🔹 3. Contextual B-Roll Matching (CLIP / Twelve Labs)
- Embeds B-roll clips using CLIP or Twelve Labs
- Matches B-roll shots to spoken content using semantic similarity
- Outputs B-roll segments with timing information

### 🔹 4. Final Cut Pro XML Export
- Converts the final timeline into a valid **FCPXML 1.10+** file
- Dialogue is placed on the primary storyline
- B-roll is connected at the appropriate timecodes

---

## Directory Structure

ai_video_editor_prototype/
├── README.md
├── requirements.txt
├── setup.py
├── src/
│ ├── init.py
│ ├── media_ingestion.py
│ ├── transcription.py
│ ├── paper_edit.py
│ ├── broll_matching.py
│ ├── fcpxml_exporter.py
│ └── utils.py
├── examples/
│ ├── sample_a_roll.mp4
│ ├── sample_b_roll.mp4
│ └── output_fcpxml.xml
└── tests/
├── test_transcription.py
├── test_paper_edit.py
├── test_broll_matching.py
└── test_fcpxml_exporter.py



---

## Installation

### Clone the repo
```bash
git clone https://github.com/yourusername/ai_video_editor_prototype.git
cd ai_video_editor_prototype
pip install -r requirements.txt

```

Note: WhisperX and CLIP require PyTorch. You may need the GPU-compatible PyTorch installation from https://pytorch.org



---

## Usage (Prototype Steps)
1. Ingest Media
python src/media_ingestion.py --input_folder ./examples

2. Run Transcription
python src/transcription.py --video ./examples/sample_a_roll.mp4

3. Generate Paper Edit
python src/paper_edit.py --transcript ./output/transcript.json

4. B-Roll Matching
python src/broll_matching.py --broll_folder ./examples

5. Export Final Cut Pro XML
python src/fcpxml_exporter.py --edit_decisions ./output/edit_decisions.json


---

## Testing

### Run the included test suite:

pytest tests/

Notes

This project is an R&D prototype, not a production-ready tool.

GPU acceleration is recommended for WhisperX and CLIP.

Twelve Labs API key is required for advanced video understanding.

FCPXML output is simplified for prototype purposes.