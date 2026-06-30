from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, Boolean, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "grants_svc"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = {"schema": "grants_svc"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200), nullable=False)


class Grant(Base):
    __tablename__ = "grants"
    __table_args__ = (
        UniqueConstraint("grantee_id", "document_id", "is_revoked", name="uq_active_grant_per_pair"),
        {"schema": "grants_svc"},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_by_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grants_svc.users.id"), nullable=False)
    grantee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grants_svc.users.id"), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grants_svc.documents.id"), nullable=False)
    permission: Mapped[str] = mapped_column(String(20), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    creator: Mapped[User] = relationship(foreign_keys=[created_by_id])
    grantee: Mapped[User] = relationship(foreign_keys=[grantee_id])
    document: Mapped[Document] = relationship(foreign_keys=[document_id])
