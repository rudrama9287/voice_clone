from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from auth.jwt import get_current_user
from models.models import User, Generation, GenerationStatus
import os
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/")
def get_history(
    skip:  int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    gens = (
        db.query(Generation)
        .filter(Generation.user_id == current_user.id)
        .order_by(Generation.created_at.desc())
        .offset(skip).limit(limit)
        .all()
    )
    return [_gen_response(g) for g in gens]


@router.delete("/{gen_id}")
def delete_generation(
    gen_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    gen = db.query(Generation).filter(
        Generation.id == gen_id, Generation.user_id == current_user.id
    ).first()
    if not gen:
        raise HTTPException(status_code=404, detail="Not found")

    # 1. Delete WAV
    _safe_delete(gen.wav_path)
    # 2. Delete MP3
    _safe_delete(gen.mp3_path)
    # 3. Delete source file (voice-to-voice only)
    _safe_delete(gen.source_file)
    # 4. Delete DB record
    db.delete(gen); db.commit()

    logger.info(f"User {current_user.id} deleted generation: {gen_id}")
    return {"message": "Generation deleted"}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_delete(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _gen_response(g: Generation) -> dict:
    item = {
        "id":               g.id,
        "generation_type":  g.generation_type,
        "text_input":       g.text_input,
        "status":           g.status,
        "duration_seconds": g.duration_seconds,
        "error_message":    g.error_message,
        "voice_name":       g.voice.voice_name if g.voice else None,
        "created_at":       g.created_at,
        "wav_url":          None,
        "mp3_url":          None,
    }
    if g.status == GenerationStatus.completed:
        if g.wav_path:
            item["wav_url"] = f"/generated/{os.path.basename(g.wav_path)}"
        if g.mp3_path:
            item["mp3_url"] = f"/generated/{os.path.basename(g.mp3_path)}"
    return item
