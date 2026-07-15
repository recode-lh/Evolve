from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import Settings, get_settings
from app.db import dispose_engine, init_db, session_scope
from app.experience.service import ExperienceService
from app.llm.client import LLMClient
from app.logging import get_logger, setup_logging
from app.models.schemas import Experience, ExperienceCreate, ObserveResult

logger = get_logger(__name__)


class ExperienceEngine:
    """
    Public SDK：当前仅支持经历逐条入库。

    Example::

        from mos import ExperienceEngine

        engine = ExperienceEngine()
        await engine.setup()
        await engine.observe(chat)
        await engine.create(
            occurred_at=datetime.utcnow(),
            source_type="chat",
            summary="偏好使用 pydantic",
        )
    """

    def __init__(
        self,
        settings: Settings | None = None,
        llm: LLMClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        setup_logging(self.settings.log_level)
        self._llm = llm
        self._ready = False

    @property
    def llm(self) -> LLMClient:
        if self._llm is None:
            self._llm = LLMClient(self.settings)
        return self._llm

    async def setup(self) -> None:
        await init_db(self.settings)
        self._ready = True
        logger.info("experience_engine_ready")

    async def close(self) -> None:
        await dispose_engine()
        self._ready = False

    async def create(
        self,
        *,
        summary: str,
        occurred_at: datetime | None = None,
        source_type: str = "chat",
        source_id: str | None = None,
        title: str | None = None,
        raw_content: str | None = None,
        entities: list[str] | None = None,
        importance: int = 50,
        is_candidate: bool = True,
        **kwargs: Any,
    ) -> Experience:
        data = ExperienceCreate(
            occurred_at=occurred_at or datetime.utcnow(),
            source_type=source_type,
            source_id=source_id,
            title=title,
            summary=summary,
            raw_content=raw_content,
            entities=entities or [],
            importance=importance,
            is_candidate=is_candidate,
            **{k: v for k, v in kwargs.items() if k in ExperienceCreate.model_fields},
        )
        async with session_scope(self.settings) as session:
            return await ExperienceService(session, self.llm).create(data)

    async def observe(
        self,
        chat: str | list[dict[str, Any]] | dict[str, Any],
        *,
        source_id: str | None = None,
        occurred_at: datetime | None = None,
    ) -> ObserveResult:
        """观察一次交互，蒸馏出经验并逐条入库。"""
        async with session_scope(self.settings) as session:
            return await ExperienceService(session, self.llm).observe(
                chat,
                source_id=source_id,
                occurred_at=occurred_at,
            )
