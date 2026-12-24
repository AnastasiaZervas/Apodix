"""Receipts on disk: one SQLite table, one JPEG file per receipt."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    image_sha256: Mapped[str] = mapped_column(String(64), index=True)
    # What the pipeline read, and what the user changed: kept apart, so the model's output stays auditable.
    extraction: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    corrected: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=None)
    confidence: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=True)
    review_fields: Mapped[list[str]] = mapped_column(JSON, default=list)
    warnings: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(16), default="needs_review")  # needs_review | approved
    error: Mapped[str | None] = mapped_column(String(500), default=None)
    ocr_text: Mapped[str | None] = mapped_column(Text, default=None)  # the evidence the confidence was built from
    pipeline: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    timings: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


def make_session_factory(url: str) -> sessionmaker[Session]:
    engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})
    Base.metadata.create_all(engine)
    return sessionmaker(engine, expire_on_commit=False)
