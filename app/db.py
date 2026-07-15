from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import Settings, get_settings

_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine(settings: Settings | None = None) -> AsyncEngine:
    global _engine
    if _engine is None:
        settings = settings or get_settings()
        _engine = create_async_engine(
            settings.database_url,
            pool_size=settings.pool_size,
            max_overflow=settings.max_overflow,
            pool_timeout=settings.pool_timeout,
            pool_recycle=settings.pool_recycle,
            echo=settings.echo_sql,
        )
    return _engine


def get_session_factory(settings: Settings | None = None) -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            get_engine(settings),
            class_=AsyncSession,
            expire_on_commit=False,
        )
    return _session_factory


@asynccontextmanager
async def session_scope(
    settings: Settings | None = None,
) -> AsyncGenerator[AsyncSession, None]:
    factory = get_session_factory(settings)
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db(settings: Settings | None = None) -> None:
    """Create tables. Drops legacy experience tables on schema rebuild (V1)."""
    from sqlalchemy import text

    from app.models.base import Base

    engine = get_engine(settings)
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        # Rebuild tables to match current DDL during early iteration
        await conn.execute(text("DROP TABLE IF EXISTS experience_relations CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS experiences CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS knowledge_relation CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS knowledge_node CASCADE"))
        await conn.execute(text("DROP TYPE IF EXISTS experience_type CASCADE"))
        await conn.execute(text("DROP TYPE IF EXISTS relation_type CASCADE"))
        # Ensure ORM modules are registered on Base.metadata
        import app.models  # noqa: F401

        await conn.run_sync(Base.metadata.create_all)



async def dispose_engine() -> None:
    global _engine, _session_factory
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _session_factory = None
