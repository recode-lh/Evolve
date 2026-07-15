from __future__ import annotations

from pathlib import Path

import pytest
from dotenv import dotenv_values

from app.config import ENV_FILE, get_settings
from app.db import dispose_engine


@pytest.fixture(autouse=True)
def _reload_settings_from_dotenv() -> None:
    """Ensure tests always bind Settings / engine to project-root .env."""
    assert ENV_FILE.exists(), f".env not found: {ENV_FILE}"
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def dotenv_config() -> dict[str, str | None]:
    values = dotenv_values(ENV_FILE)
    assert values, f"empty .env: {ENV_FILE}"
    return values


@pytest.fixture
async def engine(dotenv_config: dict[str, str | None]):
    """ExperienceEngine wired with Settings loaded from .env."""
    from mos import ExperienceEngine

    get_settings.cache_clear()
    await dispose_engine()

    settings = get_settings()
    assert settings.pg_host == dotenv_config["PG_HOST"]
    assert str(settings.pg_port) == str(dotenv_config["PG_PORT"])
    assert settings.pg_database == dotenv_config["PG_DATABASE"]
    assert settings.llm_base_url == dotenv_config["LLM_BASE_URL"]
    assert settings.llm_model == dotenv_config["LLM_USE_MODEL"]

    eng = ExperienceEngine(settings=settings)
    await eng.setup()
    try:
        yield eng
    finally:
        await eng.close()
        await dispose_engine()
        get_settings.cache_clear()
