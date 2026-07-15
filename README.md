# Evolve / MOS

AI **growth experience** SDK — 当前阶段只做经历逐条入库。

## 表结构

```sql
CREATE TABLE experiences (
    id              BIGSERIAL PRIMARY KEY,
    occurred_at     TIMESTAMP NOT NULL,
    source_type     VARCHAR(20) NOT NULL,    -- chat/work/document/code/meeting/...
    source_id       VARCHAR(128),
    title           VARCHAR(200),
    summary         TEXT NOT NULL,
    raw_content     TEXT,
    entities        TEXT[] NOT NULL DEFAULT '{}',  -- 主题实体，便于 WHERE 'X'=ANY(entities)
    importance      SMALLINT DEFAULT 50,     -- 0~100
    is_candidate    BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

## SDK

```python
from datetime import datetime
from mos import ExperienceEngine

engine = ExperienceEngine()
await engine.setup()

await engine.observe(chat, source_id="sess-1")

await engine.create(
    occurred_at=datetime.utcnow(),
    source_type="chat",
    source_id="sess-1",
    title="Python 偏好",
    summary="偏好使用 pydantic 与类型注解",
    entities=["Python", "pydantic"],
    importance=80,
)
```

| API | 作用 |
|-----|------|
| `create()` | 逐条写入 |
| `observe()` | LLM 蒸馏后逐条入库 |
