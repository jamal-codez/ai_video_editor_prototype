from setuptools import setup, find_packages

setup(
    name="ai_video_editor_prototype",
    version="0.1.0",
    description="Prototype AI video editing pipeline (transcribe, paper-edit, b-roll match, FCPXML export).",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        # keep core minimal; see requirements.txt for optional packages
        "pymediainfo>=1.8.0",
        "ffmpeg-python>=0.2.0",
        "xmltodict>=0.12.0",
    ],
    python_requires=">=3.10",
)
