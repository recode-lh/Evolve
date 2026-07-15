from __future__ import annotations

import mos
from mos import ExperienceEngine


def test_package_exports() -> None:
    assert mos.__version__ == "0.1.0"
    assert ExperienceEngine is mos.ExperienceEngine


def test_engine_constructs() -> None:
    engine = ExperienceEngine()
    assert engine.settings.pg_database == "evolve"
    assert engine.settings.llm_model == "qwen"
