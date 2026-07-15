from __future__ import annotations

from app.config import Settings, get_settings
from app.logging import get_logger

logger = get_logger(__name__)


class EvolveRuntime:
    """Optional process-level runtime (DB init)."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    async def start(self) -> None:
        from app.db import init_db

        await init_db(self.settings)
        logger.info("db_ready", database=self.settings.pg_database)

    async def stop(self) -> None:
        from app.db import dispose_engine

        await dispose_engine()
