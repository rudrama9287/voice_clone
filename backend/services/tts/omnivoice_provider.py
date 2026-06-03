"""
OmniVoice TTS Provider
Model: k2-fsa/OmniVoice  (https://github.com/k2-fsa/icefall / HuggingFace)

Install:
    pip install omnivoice

Usage:
    The model downloads automatically from HuggingFace on first run (~2-4 GB).
    Set OMNIVOICE_DEVICE=cuda for GPU inference (faster).

Supported languages: en, zh, ja, ko, fr, de, es, pt, hi, ar, ru, ...
"""

import os
import torch
import soundfile as sf
from services.tts.provider import TTSProvider

DEVICE = os.getenv("OMNIVOICE_DEVICE", "cpu")


class OmniVoiceProvider(TTSProvider):
    """
    Text → Voice cloning using OmniVoice (k2-fsa/OmniVoice).

    Pipeline:
      1. Load OmniVoice model (cached after first load)
      2. model.generate(text, ref_audio) → numpy audio array
      3. Write output WAV
    """

    _model = None  # class-level cache — loaded once per process

    @property
    def name(self) -> str:
        return "OmniVoice (k2-fsa/OmniVoice)"

    def _load_model(self):
        if OmniVoiceProvider._model is None:
            from omnivoice import OmniVoice
            OmniVoiceProvider._model = OmniVoice.from_pretrained(
                "k2-fsa/OmniVoice",
                device_map=DEVICE,
                dtype=torch.float32,
                load_asr=True,   # enables reference-audio speaker embedding
            )
        return OmniVoiceProvider._model

    def generate(self, text: str, ref_audio_path: str, language: str, output_wav: str) -> None:
        """
        Synthesise `text` in the voice of `ref_audio_path`.
        Writes output to `output_wav`.
        """
        model = self._load_model()

        audio = model.generate(
            text=text,
            ref_audio=ref_audio_path,
            language=language,
        )

        if isinstance(audio, (list, tuple)):
            audio = audio[0]

        # audio is a numpy array (float32, shape: [samples])
        # OmniVoice outputs at 22050 Hz by default
        sample_rate = getattr(model, "sample_rate", 22050)
        sf.write(output_wav, audio, sample_rate)


def is_available() -> bool:
    """Check if OmniVoice package is installed."""
    try:
        import omnivoice  # noqa: F401
        return True
    except ImportError:
        return False
