"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-01-01 00:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── users ─────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id",         sa.Integer(),     primary_key=True),
        sa.Column("name",       sa.String(100),   nullable=False),
        sa.Column("email",      sa.String(255),   nullable=False, unique=True),
        sa.Column("password",   sa.String(255),   nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_id",    "users", ["id"])

    # ── voices ────────────────────────────────────────────────────────────────
    op.create_table(
        "voices",
        sa.Column("id",                sa.Integer(),    primary_key=True),
        sa.Column("user_id",           sa.Integer(),    sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("voice_name",        sa.String(255),  nullable=False),
        sa.Column("file_path",         sa.Text(),       nullable=False),
        sa.Column("original_filename", sa.String(255)),
        sa.Column("duration_seconds",  sa.Float(),      default=0.0),
        sa.Column("sample_rate",       sa.Integer(),    default=0),
        sa.Column("file_size",         sa.BigInteger(), default=0),
        sa.Column("language",          sa.String(50),   default="English"),
        sa.Column("created_at",        sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_voices_id",      "voices", ["id"])
    op.create_index("ix_voices_user_id", "voices", ["user_id"])

    # ── generations ───────────────────────────────────────────────────────────
    generation_status = sa.Enum(
        "queued", "processing", "completed", "failed",
        name="generationstatus"
    )
    generation_type = sa.Enum(
        "tts", "conversion",
        name="generationtype"
    )

    op.create_table(
        "generations",
        sa.Column("id",               sa.Integer(),       primary_key=True),
        sa.Column("user_id",          sa.Integer(),       sa.ForeignKey("users.id",   ondelete="CASCADE"),   nullable=False),
        sa.Column("voice_id",         sa.Integer(),       sa.ForeignKey("voices.id",  ondelete="SET NULL"),  nullable=True),
        sa.Column("generation_type",  generation_type,    nullable=False),
        sa.Column("text_input",       sa.Text(),          nullable=True),
        sa.Column("source_file",      sa.Text(),          nullable=True),
        sa.Column("wav_path",         sa.Text(),          nullable=True),
        sa.Column("mp3_path",         sa.Text(),          nullable=True),
        sa.Column("duration_seconds", sa.Float(),         nullable=True),
        sa.Column("status",           generation_status,  nullable=False, default="queued"),
        sa.Column("error_message",    sa.Text(),          nullable=True),
        sa.Column("created_at",       sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_generations_id",      "generations", ["id"])
    op.create_index("ix_generations_user_id", "generations", ["user_id"])


def downgrade() -> None:
    op.drop_table("generations")
    op.execute("DROP TYPE IF EXISTS generationstatus")
    op.execute("DROP TYPE IF EXISTS generationtype")
    op.drop_table("voices")
    op.drop_table("users")
