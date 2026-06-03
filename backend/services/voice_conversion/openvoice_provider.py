"""
OpenVoice V2 — Voice-to-Voice Conversion
Repo:  https://github.com/myshell-ai/OpenVoice
Paper: https://arxiv.org/abs/2312.01479

Install:
    pip install git+https://github.com/myshell-ai/OpenVoice.git

Checkpoints:
    bash backend/setup.sh   ← downloads automatically

Architecture is future-ready: run() can be dispatched via Redis/RQ
without changing the caller in api/generate.py.
"""

import os
import torch

DEVICE          = os.getenv("OPENVOICE_DEVICE", "cpu")
CKPT_CONVERTER  = os.getenv("OPENVOICE_CKPT",   "checkpoints/converter")

_converter_cache = None  # loaded once per process


def _load_converter():
    global _converter_cache
    if _converter_cache is None:
        from openvoice.api import ToneColorConverter
        conv = ToneColorConverter(
            f"{CKPT_CONVERTER}/config.json", device=DEVICE
        )
        conv.load_ckpt(f"{CKPT_CONVERTER}/checkpoint.pth")
        _converter_cache = conv
    return _converter_cache


def run_voice_conversion(source_wav: str, target_wav: str, output_wav: str) -> None:
    """
    Convert the speaker identity in `source_wav` to match `target_wav`.

    Args:
        source_wav:  Path to source speaker audio (any language/content).
        target_wav:  Path to target speaker reference audio (3-30 sec).
        output_wav:  Where to write the converted WAV.

    Raises:
        RuntimeError on model failure.
    """
    from openvoice import se_extractor

    converter = _load_converter()

    target_se, _ = se_extractor.get_se(
        target_wav, converter, target_dir="processed", vad=True
    )
    source_se, _ = se_extractor.get_se(
        source_wav, converter, target_dir="processed", vad=True
    )

    converter.convert(
        audio_src_path=source_wav,
        src_se=source_se,
        tgt_se=target_se,
        output_path=output_wav,
        message="@AIVoiceStudio",
    )


def is_available() -> bool:
    """Check if OpenVoice package and checkpoints are present."""
    try:
        import openvoice  # noqa: F401
        return (
            os.path.exists(f"{CKPT_CONVERTER}/config.json")
            and os.path.exists(f"{CKPT_CONVERTER}/checkpoint.pth")
        )
    except ImportError:
        return False
