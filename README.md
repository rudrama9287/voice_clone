# AI Voice Studio

Production-ready multi-user SaaS for AI voice cloning and conversion.

## What it does

| Feature | Model | Description |
|---|---|---|
| Text → Voice | OmniVoice (k2-fsa/OmniVoice) | Type text, clone any voice |
| Voice → Voice | OpenVoice V2 | Convert one voice to sound like another |
| Voice Library | — | Upload, rename, preview, delete voice samples |
| Generation History | — | Play, download WAV + MP3, delete |
| Auth | JWT | Multi-user, bcrypt passwords, 7-day tokens |

---

## Tech Stack

| Layer | Tech |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS, React Router, Axios |
| Backend | FastAPI, SQLAlchemy, Alembic, Pydantic, python-dotenv |
| AI — TTS | OmniVoice (`k2-fsa/OmniVoice`) |
| AI — Conversion | OpenVoice V2 (ToneColorConverter) |
| Audio | FFmpeg, librosa, soundfile |
| Database | **PostgreSQL 16** (only supported DB) |
| Migrations | Alembic |
| Deployment | Local Setup |

---

## Getting Started

Follow the steps below to set up and run the application locally.

### 1 — PostgreSQL (required)

```sql
CREATE DATABASE voice_studio_db;
```

### 2 — Backend

**Windows (PowerShell):**
```powershell
cd backend
uv venv --python 3.11 venv
.\venv\Scripts\activate
uv pip install -r requirements.txt

# Install OpenVoice V2 + download checkpoints
.\setup.ps1

cp .env.example .env
# Edit .env: set DATABASE_URL with your PostgreSQL password and JWT_SECRET_KEY

# Run database migrations (never use create_all)
alembic upgrade head

# Start server
uvicorn main:app --reload --port 8000
```

**Linux/Mac:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install OpenVoice V2 + download checkpoints
bash setup.sh

cp .env.example .env
# Edit .env: set DATABASE_URL with your PostgreSQL password and JWT_SECRET_KEY

# Run database migrations (never use create_all)
alembic upgrade head

# Start server
uvicorn main:app --reload --port 8000
```

### 3 — Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

---

## Database Migrations (Alembic)

```bash
# Apply all pending migrations
alembic upgrade head

# Create a new migration after changing models/models.py
alembic revision --autogenerate -m "add new column"

# Rollback one step
alembic downgrade -1

# View migration history
alembic history
```

**Never** call `Base.metadata.create_all()` — all schema management goes through Alembic.

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:password@localhost:5432/voice_studio_db` |
| `JWT_SECRET_KEY` | Secret for signing JWT tokens | *(must change)* |
| `STORAGE_PATH` | Root for uploads/ and generated/ | `.` |
| `OMNIVOICE_DEVICE` | `cpu` or `cuda` for OmniVoice | `cpu` |
| `OPENVOICE_DEVICE` | `cpu` or `cuda` for OpenVoice | `cpu` |
| `OPENVOICE_CKPT` | Path to OpenVoice converter checkpoint | `checkpoints/converter` |
| `CORS_ORIGINS` | Allowed origins for CORS (comma-separated) | `http://localhost:5173` |

---

## Health Checks

```
GET /health              → all subsystems
GET /health/database     → PostgreSQL ping
GET /health/storage      → uploads/ and generated/ writable
GET /health/models       → OmniVoice + OpenVoice loaded
```

Example response:
```json
{
  "status": "healthy",
  "database": true,
  "storage": true,
  "omnivoice": true,
  "openvoice": true
}
```

---

## Output Formats

Every generation produces **both WAV and MP3**:
- `wav_path` — full quality, lossless
- `mp3_path` — 192kbps, auto-converted via ffmpeg
- Both paths stored in the `generations` table
- Both URLs returned in API responses

---

## Generation Status Flow

```
queued → processing → completed
                   → failed
```

Stored in PostgreSQL as a native enum (`generationstatus`).

---

## Architecture Notes

### Future-Ready for Redis/RQ

Background job functions (`_do_tts`, `_do_conversion`) are isolated
with standard signatures. To move to Redis Queue:

```python
# Current (FastAPI BackgroundTasks):
background_tasks.add_task(_do_tts, gen.id, ...)

# Future (Redis/RQ — no other code changes needed):
queue.enqueue(_do_tts, gen.id, ...)
```

### AI Service Structure

```
services/
├── tts/
│   ├── provider.py             ← Abstract TTSProvider interface
│   └── omnivoice_provider.py  ← OmniVoice implementation
├── voice_conversion/
│   └── openvoice_provider.py  ← OpenVoice V2 implementation
└── audio/
    ├── metadata.py             ← duration, sample_rate extraction
    ├── converter.py            ← WAV → MP3 via ffmpeg
    └── loader.py               ← normalise any audio → 22050Hz WAV
```

---

## API Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | /api/v1/auth/register | No | Register |
| POST | /api/v1/auth/login | No | Login → JWT |
| GET | /api/v1/auth/profile | Yes | Current user |
| POST | /api/v1/voices/upload | Yes | Upload voice sample |
| GET | /api/v1/voices/ | Yes | List voices |
| PATCH | /api/v1/voices/{id}/rename | Yes | Rename voice |
| DELETE | /api/v1/voices/{id} | Yes | Delete voice + file |
| POST | /api/v1/generate/text-to-voice | Yes | Start TTS job |
| POST | /api/v1/generate/voice-to-voice | Yes | Start conversion job |
| GET | /api/v1/generate/status/{id} | Yes | Poll job status |
| GET | /api/v1/history/ | Yes | Generation history |
| DELETE | /api/v1/history/{id} | Yes | Delete + remove files |
| GET | /health | No | All subsystems |
| GET | /health/database | No | DB only |
| GET | /health/storage | No | Storage only |
| GET | /health/models | No | Model availability |

---

## File Deletion

Delete Voice: removes WAV file → removes DB record  
Delete Generation: removes WAV → removes MP3 → removes source file → removes DB record  
No orphan files are ever left on disk.

---

## Voice Sample Tips

- WAV format gives best results for voice cloning
- 5–30 seconds of clean speech
- No background noise, music, or echo
- Only clone voices you own or have permission to use
