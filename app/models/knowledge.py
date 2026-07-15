from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Float, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class NodeRole(str, enum.Enum):
    KNOWLEDGE = "knowledge"  # 知识：稳定形成的知识点、概念、技能、事实
    GOAL = "goal"  # 目标：长期目标、短期计划、待完成事项
    PREFERENCE = "preference"  # 偏好：个人习惯、喜好、风格、选择倾向
    DECISION = "decision"  # 决策：某次重要决定、技术选型、方案确定
    PRINCIPLE = "principle"  # 原则：长期形成的理念、方法论、价值观
    PERSON = "person"  # 人物：相关人物、联系人、团队成员
    PROJECT = "project"  # 项目：项目、产品、系统、业务


class RelationType(str, enum.Enum):
    IS_A = "is_a"
    PART_OF = "part_of"
    USES = "uses"
    DEPENDS_ON = "depends_on"
    RELATED_TO = "related_to"
    CREATED_BY = "created_by"
    LEADS_TO = "leads_to"
    CONFLICT_WITH = "conflict_with"
    SUPPORTS = "supports"


class KnowledgeNodeORM(Base):
    """知识节点表 — 与 DDL 对齐。"""

    __tablename__ = "knowledge_node"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    node_role: Mapped[str] = mapped_column(String(20), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0, server_default="1.0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_knowledge_node_name", "name"),
        Index("ix_knowledge_node_node_role", "node_role"),
        Index("ix_knowledge_node_created_at", "created_at"),
    )


class KnowledgeRelationORM(Base):
    """知识关系表 — 与 DDL 对齐。"""

    __tablename__ = "knowledge_relation"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("knowledge_node.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("knowledge_node.id", ondelete="CASCADE"),
        nullable=False,
    )
    relation_type: Mapped[str] = mapped_column(String(32), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0, server_default="1.0")

    __table_args__ = (
        Index("ix_knowledge_relation_source_id", "source_id"),
        Index("ix_knowledge_relation_target_id", "target_id"),
        Index("ix_knowledge_relation_relation_type", "relation_type"),
    )
