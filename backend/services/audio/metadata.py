import os
import subprocess
from typing import Tuple

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".m4a"}
MAX_SIZE_MB = 50


def validate_audio_file(filename: str, size: int):
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")
    if size > MAX_SIZE_MB * 1024 * 1024:
        raise ValueError(f"File too large. Max {MAX_SIZE_MB}MB")
    if size < 1024:
        raise ValueError("File too small — upload a real audio sample")

def get_audio_metadata(file_path):
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "a:0",
                "-show_entries", "format=duration:stream=sample_rate",
                "-of", "default=noprint_wrappers=1:nokey=1",
                file_path,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )

        print("FFPROBE STDOUT:")
        print(result.stdout)

        print("FFPROBE STDERR:")
        print(result.stderr)

        lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
        print("PARSED LINES:", lines)

        sample_rate = int(lines[0]) if len(lines) > 0 else 0
        duration = float(lines[1]) if len(lines) > 1 else 0.0
        # duration = float(lines[0]) if len(lines) > 0 else 0.0
        # sample_rate = int(lines[1]) if len(lines) > 1 else 0

        return duration, sample_rate

    except Exception as e:
        print("METADATA ERROR:", e)
        return 0.0, 0
# def get_audio_metadata(file_path: str) -> Tuple[float, int]:
#     """
#     Returns (duration_seconds, sample_rate) using ffprobe.
#     Falls back to (0.0, 0) on any error.
#     """
#     try:
#         result = subprocess.run(
#             [
#                 "ffprobe", "-v", "error",
#                 "-select_streams", "a:0",
#                 "-show_entries", "format=duration:stream=sample_rate",
#                 "-of", "default=noprint_wrappers=1:nokey=1",
#                 file_path,
#             ],
#             capture_output=True, text=True, timeout=15,
#         )
#         lines = [l.strip() for l in result.stdout.strip().splitlines() if l.strip()]
#         duration    = float(lines[0]) if len(lines) > 0 else 0.0
#         sample_rate = int(lines[1])   if len(lines) > 1 else 0
#         return duration, sample_rate
#     except Exception:
#         return 0.0, 0
