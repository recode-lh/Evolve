from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.config import Settings, get_settings
from app.logging import get_logger

logger = get_logger(__name__)


def load_prompt(name: str) -> str:
    """Load a prompt by module stem (e.g. ``observe_extract``)."""
    import importlib

    stem = name.removesuffix(".txt").removesuffix(".py")
    module = importlib.import_module(f"prompts.{stem}")
    prompt = getattr(module, "PROMPT", None)
    if not isinstance(prompt, str) or not prompt.strip():
        raise FileNotFoundError(f"Prompt PROMPT missing in prompts.{stem}")
    return prompt.strip()


class LLMClient:
    """OpenAI-compatible LLM client via LangChain."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.chat = ChatOpenAI(
            base_url=self.settings.llm_base_url,
            api_key=self.settings.llm_api_key,
            model=self.settings.llm_model,
            temperature=self.settings.llm_temperature,
            timeout=self.settings.llm_timeout,
        )
        self.embeddings = OpenAIEmbeddings(
            base_url=self.settings.llm_base_url,
            api_key=self.settings.llm_api_key,
            model=self.settings.embedding_model,
            timeout=self.settings.llm_timeout,
        )

    async def acomplete(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
    ) -> str:
        llm = self.chat
        if temperature is not None:
            llm = llm.bind(temperature=temperature)
        messages = [SystemMessage(content=system), HumanMessage(content=user)]
        response = await llm.ainvoke(messages)
        content = response.content
        if isinstance(content, list):
            return "".join(str(part) for part in content)
        return str(content)

    async def acomplete_json(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
    ) -> dict[str, Any]:
        text = await self.acomplete(system=system, user=user, temperature=temperature)
        return _parse_json(text)

    async def aembed(self, text: str) -> list[float]:
        try:
            return await self.embeddings.aembed_query(text)
        except Exception as exc:
            logger.warning("embedding_failed", error=str(exc))
            # Fallback: deterministic pseudo-embedding so SDK keeps working offline
            return _pseudo_embedding(text, self.settings.embedding_dim)

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        try:
            return await self.embeddings.aembed_documents(texts)
        except Exception as exc:
            logger.warning("embedding_batch_failed", error=str(exc))
            return [_pseudo_embedding(t, self.settings.embedding_dim) for t in texts]


def _parse_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # drop ```json / ``` fences
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
        return {"items": data}
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            return json.loads(text[start : end + 1])
        raise


def _pseudo_embedding(text: str, dim: int) -> list[float]:
    """Deterministic fallback when embedding endpoint is unavailable."""
    import hashlib
    import math

    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values: list[float] = []
    seed = int.from_bytes(digest[:8], "big")
    for i in range(dim):
        seed = (1103515245 * seed + 12345 + i) & 0x7FFFFFFF
        values.append((seed / 0x7FFFFFFF) * 2 - 1)
    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / norm for v in values]
