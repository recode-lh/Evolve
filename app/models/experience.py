from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Index, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class SourceType(str, enum.Enum):
    CHAT = "chat"
    WORK = "work"
    DOCUMENT = "document"
    CODE = "code"
    MEETING = "meeting"
    OTHER = "other"


class ExperienceORM(Base):
    """经历入库表 — 与 DDL 对齐。"""

    __tablename__ = "experiences"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    raw_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    entities: Mapped[list[str]] = mapped_column(
        ARRAY(Text),
        nullable=False,
        default=list,
        server_default="{}",
    )
    importance: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=50, server_default="50")
    is_candidate: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_experiences_occurred_at", "occurred_at"),
        Index("ix_experiences_source_type", "source_type"),
        Index("ix_experiences_importance", "importance"),
        Index("ix_experiences_created_at", "created_at"),
        Index("ix_experiences_entities", "entities", postgresql_using="gin"),
    )
