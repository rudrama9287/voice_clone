"""
Abstract TTS provider interface.

Architecture is future-ready for Redis + RQ background jobs.
Current implementation: synchronous in FastAPI BackgroundTasks.
Future: swap run() calls for rq.Queue.enqueue() without changing callers.
"""
from abc import ABC, abstractmethod


class TTSProvider(ABC):
    """Base class for all Text-to-Voice providers."""

    @abstractmethod
    def generate(self, text: str, ref_audio_path: str, language: str, output_wav: str) -> None:
        """
        Synthesise `text` in the voice of `ref_audio_path`.
        Must write a valid WAV file to `output_wav`.
        Raises RuntimeError on failure.
        """
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name."""
        ...
