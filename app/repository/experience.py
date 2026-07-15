from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.experience import ExperienceORM
from app.models.schemas import Experience, ExperienceCreate


def _orm_to_schema(row: ExperienceORM) -> Experience:
    return Experience(
        id=row.id,
        occurred_at=row.occurred_at,
        source_type=row.source_type,
        source_id=row.source_id,
        title=row.title,
        summary=row.summary,
        raw_content=row.raw_content,
        entities=list(row.entities or []),
        importance=row.importance,
        is_candidate=row.is_candidate,
        created_at=row.created_at,
    )


class ExperienceRepository:
    """Persistence for one-by-one experience入库."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: ExperienceCreate) -> Experience:
        source_type = (
            data.source_type.value if hasattr(data.source_type, "value") else str(data.source_type)
        )
        row = ExperienceORM(
            occurred_at=data.occurred_at,
            source_type=source_type,
            source_id=data.source_id,
            title=data.title,
            summary=data.summary,
            raw_content=data.raw_content,
            entities=list(data.entities or []),
            importance=data.importance,
            is_candidate=data.is_candidate,
        )
        self.session.add(row)
        await self.session.flush()
        await self.session.refresh(row)
        return _orm_to_schema(row)
