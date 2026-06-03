import enum
from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    ForeignKey, Float, BigInteger, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database.db import Base


class GenerationStatus(str, enum.Enum):
    queued     = "queued"
    processing = "processing"
    completed  = "completed"
    failed     = "failed"


class GenerationType(str, enum.Enum):
    tts        = "tts"         # Text → Voice
    conversion = "conversion"  # Voice → Voice


class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(100), nullable=False)
    email      = Column(String(255), unique=True, index=True, nullable=False)
    password   = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    voices      = relationship("Voice",      back_populates="user", cascade="all, delete-orphan")
    generations = relationship("Generation", back_populates="user", cascade="all, delete-orphan")


class Voice(Base):
    """Voice profile stored in the library."""
    __tablename__ = "voices"

    id                = Column(Integer, primary_key=True, index=True)
    user_id           = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    voice_name        = Column(String(255), nullable=False)
    file_path         = Column(Text, nullable=False)
    original_filename = Column(String(255))
    duration_seconds  = Column(Float, default=0.0)
    sample_rate       = Column(Integer, default=0)
    file_size         = Column(BigInteger, default=0)
    language          = Column(String(50), default="English")
    created_at        = Column(DateTime(timezone=True), server_default=func.now())

    user        = relationship("User",       back_populates="voices")
    generations = relationship("Generation", back_populates="voice")


class Generation(Base):
    """A single TTS or voice-conversion generation job."""
    __tablename__ = "generations"

    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    voice_id        = Column(Integer, ForeignKey("voices.id", ondelete="SET NULL"), nullable=True)
    generation_type = Column(SAEnum(GenerationType), nullable=False)
    text_input      = Column(Text, nullable=True)
    source_file     = Column(Text, nullable=True)   # voice-to-voice source
    wav_path        = Column(Text, nullable=True)   # output WAV
    mp3_path        = Column(Text, nullable=True)   # output MP3 (auto-converted)
    duration_seconds= Column(Float, nullable=True)
    status          = Column(SAEnum(GenerationStatus), default=GenerationStatus.queued, nullable=False)
    error_message   = Column(Text, nullable=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())

    user  = relationship("User",  back_populates="generations")
    voice = relationship("Voice", back_populates="generations")
