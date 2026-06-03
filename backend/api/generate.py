from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File, Form
from sqlalchemy.orm import Session
from database.db import get_db, SessionLocal
from auth.jwt import get_current_user
from models.models import User, Voice, Generation, GenerationStatus, GenerationType
from schemas.schemas import TTSRequest
from services.audio import wav_to_mp3, to_wav, get_audio_metadata
import uuid, os
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

STORAGE_PATH = os.getenv("STORAGE_PATH", ".")


# ── Background workers ────────────────────────────────────────────────────────
# Architecture note: these functions are designed to be easily swapped
# for Redis/RQ jobs in a future refactor. The function signatures and
# DB update pattern remain identical; only the dispatch mechanism changes.
def _do_tts(gen_id: int, text: str, target_wav: str, language: str, wav_path: str, mp3_path: str):
    db = SessionLocal()

    try:
        gen = db.query(Generation).filter(
            Generation.id == gen_id
        ).first()

        if not gen:
            logger.error(f"Generation {gen_id} not found")
            return

        gen.status = GenerationStatus.processing
        db.commit()

        from services.tts import OmniVoiceProvider

        provider = OmniVoiceProvider()

        provider.generate(
            text=text,
            ref_audio_path=target_wav,
            language=language,
            output_wav=wav_path
        )

        mp3_ok = wav_to_mp3(wav_path, mp3_path)

        duration, _ = get_audio_metadata(wav_path)

        # Reload generation row
        gen = db.query(Generation).filter(
            Generation.id == gen_id
        ).first()

        if not gen:
            logger.error(
                f"Generation {gen_id} was deleted before completion"
            )
            return

        gen.wav_path = wav_path
        gen.mp3_path = mp3_path if mp3_ok else None
        gen.duration_seconds = duration
        gen.status = GenerationStatus.completed

        db.commit()

        logger.info(f"TTS job completed: {gen.id}")

    except Exception as e:
        logger.error(f"TTS job failed {gen_id}: {e}")

        try:
            gen = db.query(Generation).filter(
                Generation.id == gen_id
            ).first()

            if gen:
                gen.status = GenerationStatus.failed
                gen.error_message = str(e)[:500]
                db.commit()

        except Exception as db_error:
            logger.error(
                f"Failed updating DB for job {gen_id}: {db_error}"
            )

        if os.path.exists(wav_path):
            os.remove(wav_path)

        if os.path.exists(mp3_path):
            os.remove(mp3_path)

    finally:
        db.close()
# def _do_tts(gen_id: int, text: str, target_wav: str, language: str, wav_path: str, mp3_path: str):
#     db = SessionLocal()
#     gen = db.query(Generation).filter(Generation.id == gen_id).first()
#     try:
#         gen.status = GenerationStatus.processing
#         db.commit()

#         from services.tts import OmniVoiceProvider
#         provider = OmniVoiceProvider()
#         provider.generate(text=text, ref_audio_path=target_wav, language=language, output_wav=wav_path)

#         # Auto-convert to MP3
#         mp3_ok = wav_to_mp3(wav_path, mp3_path)

#         duration, _ = get_audio_metadata(wav_path)
#         gen.wav_path         = wav_path
#         gen.mp3_path         = mp3_path if mp3_ok else None
#         gen.duration_seconds = duration
#         gen.status           = GenerationStatus.completed
#         logger.info(f"TTS job completed: {gen.id}")

#     except Exception as e:
#         logger.error(f"TTS job failed {gen_id}: {e}")
#         gen.status        = GenerationStatus.failed
#         gen.error_message = str(e)[:500]
#         # Cleanup partial files on failure
#         if os.path.exists(wav_path): os.remove(wav_path)
#         if os.path.exists(mp3_path): os.remove(mp3_path)
#     finally:
#         db.commit(); db.close()


def _do_conversion(gen_id: int, source_wav: str, target_wav: str, wav_path: str, mp3_path: str):
    db = SessionLocal()
    gen = db.query(Generation).filter(Generation.id == gen_id).first()
    try:
        gen.status = GenerationStatus.processing
        db.commit()

        from services.voice_conversion import run_voice_conversion
        run_voice_conversion(source_wav=source_wav, target_wav=target_wav, output_wav=wav_path)

        mp3_ok = wav_to_mp3(wav_path, mp3_path)

        duration, _ = get_audio_metadata(wav_path)
        gen.wav_path         = wav_path
        gen.mp3_path         = mp3_path if mp3_ok else None
        gen.duration_seconds = duration
        gen.status           = GenerationStatus.completed
        logger.info(f"Voice conversion job completed: {gen.id}")

    except Exception as e:
        logger.error(f"Conversion job failed {gen_id}: {e}")
        gen.status        = GenerationStatus.failed
        gen.error_message = str(e)[:500]
        # Cleanup partial files on failure
        if os.path.exists(wav_path): os.remove(wav_path)
        if os.path.exists(mp3_path): os.remove(mp3_path)
    finally:
        db.commit(); db.close()


# ── Mode 1: Text → Voice ──────────────────────────────────────────────────────

@router.post("/text-to-voice")
def text_to_voice(
    req: TTSRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    if len(req.text) > 1000:
        raise HTTPException(status_code=400, detail="Max 1000 characters")

    voice = _get_voice_or_404(req.voice_id, current_user.id, db)

    job_id   = uuid.uuid4()
    wav_path = os.path.join(STORAGE_PATH, "generated", f"tts_{job_id}.wav")
    mp3_path = os.path.join(STORAGE_PATH, "generated", f"tts_{job_id}.mp3")

    gen = Generation(
        user_id         = current_user.id,
        voice_id        = voice.id,
        generation_type = GenerationType.tts,
        text_input      = req.text,
        status          = GenerationStatus.queued,
    )
    db.add(gen); db.commit(); db.refresh(gen)

    logger.info(f"User {current_user.id} queued TTS job {gen.id}")
    background_tasks.add_task(
        _do_tts, gen.id, req.text, voice.file_path, req.language, wav_path, mp3_path
    )
    return {"generation_id": gen.id, "status": GenerationStatus.queued, "type": "tts"}


# ── Mode 2: Voice → Voice ─────────────────────────────────────────────────────

@router.post("/voice-to-voice")
async def voice_to_voice(
    background_tasks: BackgroundTasks,
    target_voice_id: int = Form(...),
    source_audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_voice = _get_voice_or_404(target_voice_id, current_user.id, db)

    ext = os.path.splitext(source_audio.filename)[1].lower()
    if ext not in {".wav", ".mp3", ".ogg", ".flac", ".m4a"}:
        raise HTTPException(status_code=400, detail="Unsupported audio format")

    content = await source_audio.read()
    if len(content) < 1024:
        raise HTTPException(status_code=400, detail="Source audio too small")

    # Save source, normalise to WAV for model
    raw_path = os.path.join(STORAGE_PATH, "uploads", f"src_{uuid.uuid4()}{ext}")
    with open(raw_path, "wb") as f:
        f.write(content)

    src_wav = raw_path.replace(ext, "_norm.wav")
    try:
        to_wav(raw_path, src_wav)

        print("=" * 60)
        print("RAW FILE :", raw_path)
        print("WAV FILE :", src_wav)
        print("WAV EXISTS:", os.path.exists(src_wav))

        duration, sr = get_audio_metadata(src_wav)

        print("DURATION :", duration)
        print("SAMPLE RATE :", sr)
        print("=" * 60)

        if duration < 3 or duration > 60:
            raise ValueError(
                f"Audio duration must be 3-60 seconds. Got {duration:.1f}s"
            )

        if sr < 16000:
            raise ValueError(
                f"Audio sample rate must be >= 16000 Hz. Got {sr}"
            )
        # to_wav(raw_path, src_wav)
        # duration, sr = get_audio_metadata(src_wav)
        # if duration < 3 or duration > 60:
        #     raise ValueError(f"Audio duration must be 3-60 seconds. Got {duration:.1f}s")
        # if sr < 16000:
        #     raise ValueError(f"Audio sample rate must be >= 16000 Hz. Got {sr}")
        
    except Exception as e:
        if os.path.exists(raw_path): os.remove(raw_path)
        if os.path.exists(src_wav): os.remove(src_wav)
        raise HTTPException(status_code=422, detail=str(e))

    job_id   = uuid.uuid4()
    wav_path = os.path.join(STORAGE_PATH, "generated", f"conv_{job_id}.wav")
    mp3_path = os.path.join(STORAGE_PATH, "generated", f"conv_{job_id}.mp3")

    gen = Generation(
        user_id         = current_user.id,
        voice_id        = target_voice.id,
        generation_type = GenerationType.conversion,
        text_input      = f"[Voice conversion from: {source_audio.filename}]",
        source_file     = src_wav,
        status          = GenerationStatus.queued,
    )
    db.add(gen); db.commit(); db.refresh(gen)

    logger.info(f"User {current_user.id} queued V2V job {gen.id}")
    background_tasks.add_task(
        _do_conversion, gen.id, src_wav, target_voice.file_path, wav_path, mp3_path
    )
    return {"generation_id": gen.id, "status": GenerationStatus.queued, "type": "conversion"}


# ── Status polling ────────────────────────────────────────────────────────────

@router.get("/status/{gen_id}")
def get_status(
    gen_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    gen = db.query(Generation).filter(
        Generation.id == gen_id, Generation.user_id == current_user.id
    ).first()
    if not gen:
        raise HTTPException(status_code=404, detail="Generation not found")

    res = {
        "id":              gen.id,
        "status":          gen.status,
        "generation_type": gen.generation_type,
        "text_input":      gen.text_input,
        "duration_seconds":gen.duration_seconds,
        "created_at":      gen.created_at,
        "wav_url":         None,
        "mp3_url":         None,
        "error_message":   None,
    }
    if gen.status == GenerationStatus.completed:
        if gen.wav_path:
            res["wav_url"] = f"/generated/{os.path.basename(gen.wav_path)}"
        if gen.mp3_path:
            res["mp3_url"] = f"/generated/{os.path.basename(gen.mp3_path)}"
    if gen.status == GenerationStatus.failed:
        res["error_message"] = gen.error_message

    return res


# ── Helper ────────────────────────────────────────────────────────────────────

def _get_voice_or_404(voice_id: int, user_id: int, db: Session) -> Voice:
    voice = db.query(Voice).filter(
        Voice.id == voice_id, Voice.user_id == user_id
    ).first()
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    return voice
