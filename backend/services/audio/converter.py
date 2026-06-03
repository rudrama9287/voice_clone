import subprocess
import os


def wav_to_mp3(wav_path: str, mp3_path: str, bitrate: str = "192k") -> bool:
    """
    Convert a WAV file to MP3 using ffmpeg.
    Returns True on success, False on failure.
    Every generation produces both WAV and MP3 outputs.
    """
    try:
        result = subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", wav_path,
                "-codec:a", "libmp3lame",
                "-b:a", bitrate,
                mp3_path,
            ],
            capture_output=True, timeout=120,
        )
        return result.returncode == 0 and os.path.exists(mp3_path)
    except Exception:
        return False
