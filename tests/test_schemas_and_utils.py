from __future__ import annotations

from datetime import datetime

from app.experience.service import _normalize_chat
from app.llm.client import _parse_json, _pseudo_embedding, load_prompt
from app.models.schemas import ExperienceCreate
from prompts import OBSERVE_EXTRACT
from prompts.observe_extract import PROMPT as OBSERVE_PY

import pytest


def test_load_prompt_from_py() -> None:
    assert "经验抽取" in load_prompt("observe_extract")


def test_prompt_exports() -> None:
    assert OBSERVE_PY == OBSERVE_EXTRACT
    assert "严格 JSON" in OBSERVE_EXTRACT
    assert "source_type" in OBSERVE_EXTRACT


def test_experience_create_schema() -> None:
    m = ExperienceCreate(
        occurred_at=datetime(2026, 7, 15, 12, 0, 0),
        source_type="chat",
        source_id="sess-1",
        title="Python 偏好",
        summary="偏好使用带类型注解的 Python 与 pydantic",
        entities=["Python", "pydantic"],
        importance=80,
        is_candidate=True,
    )
    assert m.source_type == "chat"
    assert m.importance == 80
    assert m.entities == ["Python", "pydantic"]
    assert m.summary.startswith("偏好")


def test_parse_json_fenced() -> None:
    text = """```json
{"experiences": [{"summary": "demo", "importance": 60}]}
```"""
    assert _parse_json(text)["experiences"][0]["summary"] == "demo"


def test_pseudo_embedding_dim_and_norm() -> None:
    vec = _pseudo_embedding("hello", 32)
    assert len(vec) == 32
    norm = sum(v * v for v in vec) ** 0.5
    assert norm == pytest.approx(1.0, abs=1e-6)


def test_normalize_chat_messages() -> None:
    text = _normalize_chat(
        [
            {"role": "user", "content": "hi"},
            {"role": "assistant", "content": "hello"},
        ]
    )
    assert "user: hi" in text
    assert "assistant: hello" in text
