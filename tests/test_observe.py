from __future__ import annotations

import pytest

from app.config import ENV_FILE, get_settings
from mos import ExperienceEngine

# 仅造假 chat 数据；LLM / DB 走 .env 配置的真实流程
CHAT_LIST = [
    {"role": "user", "content": "今天我们讨论 FastAPI 和 Python 类型系统。"},
    {
        "role": "assistant",
        "content": "可以用 Pydantic 做请求校验，并沉淀 Experience 与 Reflection。",
    },
    {"role": "user", "content": "Memory 模块先改成 Experience，实体抽取也要加上。"},
]


def test_settings_come_from_dotenv(dotenv_config: dict[str, str | None]) -> None:
    settings = get_settings()
    assert ENV_FILE.name == ".env"
    assert settings.pg_host == dotenv_config["PG_HOST"]
    assert str(settings.pg_port) == str(dotenv_config["PG_PORT"])
    assert settings.pg_user == dotenv_config["PG_USER"]
    assert settings.pg_password == dotenv_config["PG_PASSWORD"]
    assert settings.pg_database == dotenv_config["PG_DATABASE"]
    assert settings.llm_base_url == dotenv_config["LLM_BASE_URL"]
    assert settings.llm_api_key == dotenv_config["LLM_API_KEY"]
    assert settings.llm_model == dotenv_config["LLM_USE_MODEL"]
    assert settings.database_url.startswith("postgresql+asyncpg://")
    assert settings.pg_host in settings.database_url


@pytest.mark.asyncio
async def test_observe_with_mock_chat_list(engine: ExperienceEngine) -> None:
    result = await engine.observe(CHAT_LIST, source_id="sess-demo-001")

    assert result.raw_extraction is not None
    assert isinstance(result.created, list)

    for exp in result.created:
        assert exp.id > 0
        assert exp.summary.strip()
        assert exp.source_type
        assert exp.source_id == "sess-demo-001"
        assert isinstance(exp.entities, list)
        assert 0 <= exp.importance <= 100
