from __future__ import annotations

import mos
from mos import ExperienceEngine


def test_package_exports() -> None:
    assert mos.__version__ == "0.1.0"
    assert ExperienceEngine is mos.ExperienceEngine


def test_engine_constructs_with_dotenv(dotenv_config: dict[str, str | None]) -> None:
    engine = ExperienceEngine()
    assert engine.settings.pg_host == dotenv_config["PG_HOST"]
    assert engine.settings.pg_database == dotenv_config["PG_DATABASE"]
    assert engine.settings.llm_model == dotenv_config["LLM_USE_MODEL"]
    assert engine.settings.llm_base_url == dotenv_config["LLM_BASE_URL"]
