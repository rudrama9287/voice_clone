from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from database.db import get_db
from auth.jwt import get_current_user
from models.models import User, Voice
from services.audio import validate_audio_file, get_audio_metadata
import uuid, os
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

STORAGE_PATH = os.getenv("STORAGE_PATH", ".")


@router.post("/upload", status_code=201)
async def upload_voice(
    voice_name: str = Form(...),
    language:   str = Form("English"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    try:
        validate_audio_file(file.filename, len(content))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    ext       = os.path.splitext(file.filename)[1].lower()
    filename  = f"{uuid.uuid4()}{ext}"
    save_path = os.path.join(STORAGE_PATH, "uploads", filename)

    with open(save_path, "wb") as f:
        f.write(content)

    duration, sample_rate = get_audio_metadata(save_path)

    voice = Voice(
        user_id           = current_user.id,
        voice_name        = voice_name.strip(),
        file_path         = save_path,
        original_filename = file.filename,
        duration_seconds  = duration,
        sample_rate       = sample_rate,
        file_size         = len(content),
        language          = language,
    )
    db.add(voice); db.commit(); db.refresh(voice)

    logger.info(f"User {current_user.id} uploaded voice: {voice.id}")
    return _voice_response(voice, filename)


@router.get("/")
def list_voices(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    voices = (
        db.query(Voice)
        .filter(Voice.user_id == current_user.id)
        .order_by(Voice.created_at.desc())
        .all()
    )
    return [_voice_response(v, os.path.basename(v.file_path)) for v in voices]


@router.patch("/{voice_id}/rename")
def rename_voice(
    voice_id: int,
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    voice = _get_voice_or_404(voice_id, current_user.id, db)
    new_name = (body.get("name") or "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    voice.voice_name = new_name
    db.commit()
    return {"id": voice.id, "voice_name": voice.voice_name}


@router.delete("/{voice_id}")
def delete_voice(
    voice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    voice = _get_voice_or_404(voice_id, current_user.id, db)

    # 1. Delete WAV file from disk
    _safe_delete(voice.file_path)

    # 2. Delete DB record
    db.delete(voice); db.commit()
    logger.info(f"User {current_user.id} deleted voice: {voice_id}")
    return {"message": "Voice deleted"}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_voice_or_404(voice_id: int, user_id: int, db: Session) -> Voice:
    voice = db.query(Voice).filter(
        Voice.id == voice_id, Voice.user_id == user_id
    ).first()
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    return voice


def _safe_delete(path: str):
    """Delete a file if it exists — no error if missing."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _voice_response(voice: Voice, filename: str) -> dict:
    return {
        "id":                voice.id,
        "voice_name":        voice.voice_name,
        "original_filename": voice.original_filename,
        "duration_seconds":  voice.duration_seconds,
        "sample_rate":       voice.sample_rate,
        "file_size":         voice.file_size,
        "language":          voice.language,
        "created_at":        voice.created_at,
        "preview_url":       f"/uploads/{filename}",
    }
