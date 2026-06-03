from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.db import get_db
import os

router = APIRouter()


@router.get("/")
def health_root(db: Session = Depends(get_db)):
    """Master health check — returns status of all subsystems."""
    db_ok      = _check_database(db)
    storage_ok = _check_storage()
    omni_ok    = _check_omnivoice()
    openvoice_ok = _check_openvoice()

    all_ok = db_ok and storage_ok

    return {
        "status":    "healthy" if all_ok else "degraded",
        "database":  db_ok,
        "storage":   storage_ok,
        "omnivoice": omni_ok,
        "openvoice": openvoice_ok,
    }


@router.get("/database")
def health_database(db: Session = Depends(get_db)):
    ok = _check_database(db)
    return {"database": ok, "status": "ok" if ok else "error"}


@router.get("/storage")
def health_storage():
    ok = _check_storage()
    return {"storage": ok, "status": "ok" if ok else "error"}


@router.get("/models")
def health_models():
    omni_ok      = _check_omnivoice()
    openvoice_ok = _check_openvoice()
    return {
        "omnivoice": omni_ok,
        "openvoice": openvoice_ok,
        "status":    "ok" if (omni_ok and openvoice_ok) else "degraded",
    }


# ── Internal checks ───────────────────────────────────────────────────────────

def _check_database(db: Session) -> bool:
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def _check_storage() -> bool:
    storage = os.getenv("STORAGE_PATH", ".")
    uploads   = os.path.join(storage, "uploads")
    generated = os.path.join(storage, "generated")
    try:
        return (
            os.path.isdir(uploads)
            and os.access(uploads, os.W_OK)
            and os.path.isdir(generated)
            and os.access(generated, os.W_OK)
        )
    except Exception:
        return False


def _check_omnivoice() -> bool:
    from services.tts import is_available
    return is_available()


def _check_openvoice() -> bool:
    from services.voice_conversion import is_available
    return is_available()
