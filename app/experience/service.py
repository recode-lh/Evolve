from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.llm.client import LLMClient, load_prompt
from app.logging import get_logger
from app.models.schemas import Experience, ExperienceCreate, ObserveResult
from app.repository.experience import ExperienceRepository

logger = get_logger(__name__)


class ExperienceService:
    """Experience 入库：逐条 create / observe。"""

    def __init__(
        self,
        session: AsyncSession,
        llm: LLMClient | None = None,
    ) -> None:
        self.repo = ExperienceRepository(session)
        self.llm = llm or LLMClient()

    async def create(self, data: ExperienceCreate) -> Experience:
        experience = await self.repo.create(data)
        logger.info(
            "experience_created",
            experience_id=experience.id,
            source_type=experience.source_type,
        )
        return experience

    async def observe(
        self,
        chat: str | list[dict[str, Any]] | dict[str, Any],
        *,
        source_id: str | None = None,
        occurred_at: datetime | None = None,
    ) -> ObserveResult:
        """从交互中蒸馏经验并逐条入库（不存整段原始聊天为唯一字段；可填 raw_content 摘录）。"""
        chat_text = _normalize_chat(chat)
        system = load_prompt("observe_extract")
        user = f"待提炼的交互内容：\n\n{chat_text}"

        try:
            extracted = await self.llm.acomplete_json(system=system, user=user)
        except Exception as exc:
            logger.error("observe_extract_failed", error=str(exc))
            extracted = {"experiences": []}

        now = occurred_at or datetime.now(UTC).replace(tzinfo=None)
        created: list[Experience] = []
        items = extracted.get("experiences") or []
        for item in items:
            summary = (item.get("summary") or "").strip()
            if not summary:
                continue
            importance = int(item.get("importance", 50))
            importance = max(0, min(100, importance))
            data = ExperienceCreate(
                occurred_at=_parse_dt(item.get("occurred_at")) or now,
                source_type=item.get("source_type") or "chat",
                source_id=item.get("source_id") or source_id,
                title=item.get("title"),
                summary=summary,
                raw_content=item.get("raw_content") or chat_text[:2000],
                entities=_normalize_entities(item.get("entities")),
                importance=importance,
                is_candidate=bool(item.get("is_candidate", True)),
            )
            created.append(await self.create(data))

        return ObserveResult(created=created, raw_extraction=extracted)


def _normalize_entities(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    seen: set[str] = set()
    out: list[str] = []
    for item in value:
        name = str(item).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def _parse_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None) if value.tzinfo else value
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return dt.replace(tzinfo=None) if dt.tzinfo else dt
        except ValueError:
            return None
    return None


def _normalize_chat(chat: str | list[dict[str, Any]] | dict[str, Any]) -> str:
    if isinstance(chat, str):
        return chat
    if isinstance(chat, dict):
        if "messages" in chat:
            return _normalize_chat(chat["messages"])
        role = chat.get("role", "user")
        content = chat.get("content", str(chat))
        return f"{role}: {content}"
    lines = []
    for msg in chat:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        lines.append(f"{role}: {content}")
    return "\n".join(lines)
