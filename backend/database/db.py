from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/voice_studio_db"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # auto-recover stale connections
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# NOTE: Do NOT call Base.metadata.create_all() here.
# All schema management is handled by Alembic migrations.
# Run: alembic upgrade head

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
