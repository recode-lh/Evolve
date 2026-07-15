"""Evolve CLI / process entrypoint.

Preferred usage is the SDK::

    from mos import ExperienceEngine
    engine = ExperienceEngine()
    await engine.setup()
    await engine.observe(chat)
"""

from __future__ import annotations

import argparse
import asyncio

from app.config import get_settings
from app.logging import get_logger, setup_logging


logger = get_logger(__name__)


async def _cmd_init() -> None:
    from app.db import dispose_engine, init_db

    settings = get_settings()
    await init_db(settings)
    logger.info("schema_initialized", database=settings.pg_database)
    await dispose_engine()


async def _cmd_demo() -> None:
    from mos import ExperienceEngine

    engine = ExperienceEngine()
    await engine.setup()
    result = await engine.observe(
        [
            {"role": "user", "content": "I prefer typed Python with pydantic models."},
            {
                "role": "assistant",
                "content": "Understood — I'll use pydantic and type hints going forward.",
            },
        ]
    )
    print(f"created={len(result.created)}")
    for item in result.created:
        print(f"  - [{item.id}] {item.title or ''} | {item.summary[:80]}")
    await engine.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Evolve MOS")
    parser.add_argument(
        "command",
        nargs="?",
        default="api",
        choices=["api", "init", "demo"],
        help="api | init | demo",
    )
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    settings = get_settings()
    setup_logging(settings.log_level)

    if args.command == "init":
        asyncio.run(_cmd_init())
        return

    if args.command == "demo":
        asyncio.run(_cmd_demo())
        return

    import uvicorn

    from app.api.app import create_app

    uvicorn.run(create_app(), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
