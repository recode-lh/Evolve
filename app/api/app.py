from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_session_factory, init_db
from app.experience.service import ExperienceService
from app.logging import setup_logging
from app.models.schemas import Experience, ExperienceCreate, ObserveResult


async def get_session() -> Any:
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        await init_db(settings)
        yield

    app = FastAPI(
        title="Evolve MOS",
        description="Optional HTTP surface — experience 入库 only",
        version="0.1.0",
        lifespan=lifespan,
    )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/experiences", response_model=Experience)
    async def create_experience(
        body: ExperienceCreate,
        session: AsyncSession = Depends(get_session),
    ) -> Experience:
        return await ExperienceService(session).create(body)

    @app.post("/observe", response_model=ObserveResult)
    async def observe(
        body: dict[str, Any],
        session: AsyncSession = Depends(get_session),
    ) -> ObserveResult:
        chat = body.get("chat", body)
        return await ExperienceService(session).observe(chat)

    return app
