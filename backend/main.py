from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import os
import logging
from logging_config import setup_logging
from startup.model_checks import check_models_on_startup

load_dotenv()
setup_logging()

from api import auth, voices, generate, history, health

logger = logging.getLogger(__name__)

# Verify models and directories on startup
check_models_on_startup()

app = FastAPI(
    title="AI Voice Studio",
    version="2.0.0",
    description="Multi-user SaaS platform for Text→Voice and Voice→Voice AI generation",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORAGE_PATH = os.getenv("STORAGE_PATH", ".")
os.makedirs(os.path.join(STORAGE_PATH, "uploads"),   exist_ok=True)
os.makedirs(os.path.join(STORAGE_PATH, "generated"), exist_ok=True)
os.makedirs(os.path.join(STORAGE_PATH, "processed"), exist_ok=True)

app.mount("/uploads",   StaticFiles(directory=os.path.join(STORAGE_PATH, "uploads")),   name="uploads")
app.mount("/generated", StaticFiles(directory=os.path.join(STORAGE_PATH, "generated")), name="generated")

app.include_router(auth.router,     prefix="/api/v1/auth",     tags=["Auth"])
app.include_router(voices.router,   prefix="/api/v1/voices",   tags=["Voice Library"])
app.include_router(generate.router, prefix="/api/v1/generate", tags=["Generate"])
app.include_router(history.router,  prefix="/api/v1/history",  tags=["History"])
app.include_router(health.router,   prefix="/health",          tags=["Health"])

@app.get("/")
def root():
    return {"service": "AI Voice Studio API", "version": "2.0.0", "docs": "/docs"}
