# Video Splitter

A small Python utility to split video files into segments using timestamps and FFmpeg.

---

## Features

* Split videos into multiple segments based on user-provided timestamps.
* Supports both `MM:SS` and `HH:MM:SS` timestamp formats.
* Uses `ffmpeg`/`ffprobe` to read video duration and extract segments without re-encoding (`-c copy`) for speed.
* Accepts timestamps via CLI (comma-separated or multiple args) and supports custom source and output folders.
* Automatically creates an output folder and names segments with start/end timestamps.

---

## Requirements

* Python 3.7+
* FFmpeg (includes `ffprobe`) installed and available in your system `PATH`.

To install FFmpeg:

* **Windows**: download from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html) and add the `bin` folder to `PATH`.
* **macOS**: `brew install ffmpeg` (Homebrew required).
* **Linux**: use your distro package manager (e.g., `sudo apt install ffmpeg`).

---

## Installation

Clone the repo, then make sure you have Python and FFmpeg available.

```bash
git clone <your-repo-url>
cd <repo-folder>
# Optionally create and activate a venv
python -m venv .venv
source .venv/bin/activate  # macOS / Linux
.\.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt  # (no external deps required for the script itself)
```

> Note: This script has no additional Python dependencies — it calls `ffmpeg`/`ffprobe` as subprocesses.

---

## Usage

There are two main ways to use the script: **directly edit the example inside the `main()`** (useful for quick runs), or use the **CLI**.

### CLI Examples

```bash
# Comma-separated timestamps in a single argument
python video_splitter.py video.mp4 '2:00,5:00,7:30'

# Multiple timestamp arguments
python video_splitter.py video.mp4 1:30 3:45 6:20

# Specify source and target folders
python video_splitter.py video.mp4 '0:30,2:00' --source ./input --target ./segments
```

### Direct usage in `main()`

The script includes an example block when no CLI args are provided. You can modify these variables directly:

```python
filename = "3.mkv"
timestamps = ["6:00","12:00","18:00"]
source_folder = "C:\\path\\to\\input"
target_folder = "C:\\path\\to\\output"
```

---

## Timestamp formats

* Supported: `MM:SS` (e.g. `02:30`) and `HH:MM:SS` (e.g. `01:02:30`).
* Timestamps greater than the video duration will be ignored with a warning.
* Duplicate timestamps are removed and segments shorter than 1 second are skipped.

---

## Output naming

Output files are named using the original filename and segment indices, for example:

```
originalname_segment_01_00-00-00_to_00-02-00.mp4
```

Timestamps in filenames use `-` instead of `:` to keep names filesystem-friendly.

---

## Implementation notes

* `get_video_duration()` uses `ffprobe` to obtain the entire duration of the video in seconds.
* Splitting is done with `ffmpeg -ss <start> -t <duration> -c copy` to avoid re-encoding for speed. This is fast but:

  * Some formats/containers may result in keyframe alignment artifacts; if you need frame-accurate cuts, remove `-c copy` and let `ffmpeg` re-encode or place `-ss` before `-i` with re-encoding.
  * The script adds `-avoid_negative_ts make_zero` to reduce timestamp issues in some containers.

---

## Supported video extensions

`{.mp4, .avi, .mov, .mkv, .wmv, .flv, .webm, .m4v}` — the script scans the source folder for these when listing available videos.

---

## Troubleshooting

* **`FFmpeg/FFprobe not found`**: Ensure FFmpeg is installed and `ffmpeg`/`ffprobe` are available on the `PATH`.
* **`Could not get duration`**: The input file may be corrupted or ffprobe failed to parse it.
* **Segment creation fails**: Check the `ffmpeg` error printed by the script. Try running the assembled `ffmpeg` command manually to inspect the error.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/awesome`
3. Commit your changes: `git commit -m "Add awesome feature"`
4. Push to the branch and open a PR

Please include tests for any significant changes.

---

## License

This project is released under the MIT License. See `LICENSE` for details.

---

## Author

`Adarsh Raj Jaiswal` (you) — feel free to edit the author line.

---

If you want, I can also produce a short `README` (one-paragraph) or add a `requirements.txt` and a small PowerShell/Bash wrapper for Windows/macOS automation — tell me which you prefer.
