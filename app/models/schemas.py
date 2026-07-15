from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models.experience import SourceType


class ExperienceCreate(BaseModel):
    occurred_at: datetime
    source_type: SourceType | str
    source_id: str | None = Field(default=None, max_length=128)
    title: str | None = Field(default=None, max_length=200)
    summary: str
    raw_content: str | None = None
    entities: list[str] = Field(default_factory=list)
    importance: int = Field(default=50, ge=0, le=100)
    is_candidate: bool = True

    @field_validator("source_type", mode="before")
    @classmethod
    def _coerce_source_type(cls, v: Any) -> str:
        if isinstance(v, SourceType):
            return v.value
        return str(v)

    @field_validator("entities", mode="before")
    @classmethod
    def _normalize_entities(cls, v: Any) -> list[str]:
        if v is None:
            return []
        if not isinstance(v, list):
            return []
        seen: set[str] = set()
        out: list[str] = []
        for item in v:
            name = str(item).strip()
            if not name or name in seen:
                continue
            seen.add(name)
            out.append(name)
        return out


class Experience(BaseModel):
    id: int
    occurred_at: datetime
    source_type: str
    source_id: str | None = None
    title: str | None = None
    summary: str
    raw_content: str | None = None
    entities: list[str] = Field(default_factory=list)
    importance: int = 50
    is_candidate: bool = True
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class ObserveResult(BaseModel):
    created: list[Experience] = Field(default_factory=list)
    raw_extraction: dict[str, Any] | None = None
