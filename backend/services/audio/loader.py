import subprocess
import os


def to_wav(input_path: str, output_path: str, sample_rate: int = 22050) -> str:
    """
    Convert any audio format to a normalised 22050Hz mono WAV.
    Required because OpenVoice expects a specific sample rate.
    Returns output_path on success, raises RuntimeError on failure.
    """
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", input_path,
            "-ar", str(sample_rate),
            "-ac", "1",          # mono
            "-sample_fmt", "s16",
            output_path,
        ],
        capture_output=True, timeout=60,
    )
    if result.returncode != 0 or not os.path.exists(output_path):
        raise RuntimeError(
            f"ffmpeg failed to convert audio: {result.stderr.decode()[:300]}"
        )
    return output_path
