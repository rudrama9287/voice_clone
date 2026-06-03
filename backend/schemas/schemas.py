from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from models.models import GenerationStatus, GenerationType


# ── Auth ──────────────────────────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict


# ── Voice Library ─────────────────────────────────────────────────────────────
class VoiceOut(BaseModel):
    id: int
    voice_name: str
    original_filename: str
    duration_seconds: float
    sample_rate: int
    file_size: int
    language: str
    created_at: datetime
    preview_url: Optional[str] = None

    class Config:
        from_attributes = True


# ── Generation ────────────────────────────────────────────────────────────────
class TTSRequest(BaseModel):
    voice_id: int
    text: str
    language: str = "en"

class GenerationOut(BaseModel):
    id: int
    generation_type: GenerationType
    text_input: Optional[str]
    status: GenerationStatus
    wav_url: Optional[str]
    mp3_url: Optional[str]
    duration_seconds: Optional[float]
    error_message: Optional[str]
    voice_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
