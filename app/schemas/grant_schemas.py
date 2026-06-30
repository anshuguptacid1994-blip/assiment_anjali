from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, field_validator


class GrantCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    created_by_id: UUID
    grantee_id: UUID
    document_id: UUID
    permission: str
    expires_at: datetime

    @field_validator("expires_at")
    @classmethod
    def validate_expiration(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        if value <= datetime.now(timezone.utc) + timedelta(minutes=1):
            raise ValueError("Expiry must be at least 1 minute in the future")
        return value


class GrantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by_id: UUID
    grantee_id: UUID
    document_id: UUID
    permission: str
    expires_at: datetime
    is_revoked: bool
    created_at: datetime
    revoked_at: Optional[datetime]
    is_active: bool


class GrantCheckResponse(BaseModel):
    grant_id: UUID
    active: bool
    reason: str
