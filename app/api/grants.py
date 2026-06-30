from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.grant_models import Document, Grant, User
from app.schemas.grant_schemas import GrantCheckResponse, GrantCreate, GrantRead
from app.services.grant_service import GrantService

router = APIRouter(prefix="/grants", tags=["grants"])
service = GrantService()


@router.post("", response_model=GrantRead, status_code=status.HTTP_201_CREATED)
async def create_grant(payload: GrantCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(
        select(Grant).where(
            Grant.grantee_id == payload.grantee_id,
            Grant.document_id == payload.document_id,
            Grant.is_revoked.is_(False),
            Grant.expires_at > datetime.now(timezone.utc),
        )
    )
    grants = existing.scalars().all()
    if grants:
        raise HTTPException(status_code=400, detail="This grantee/document pair already has an active grant")

    grant = Grant(
        created_by_id=payload.created_by_id,
        grantee_id=payload.grantee_id,
        document_id=payload.document_id,
        permission=payload.permission,
        expires_at=payload.expires_at,
    )
    db.add(grant)
    await db.commit()
    await db.refresh(grant)
    return GrantRead.model_validate({**grant.__dict__, "is_active": grant.is_revoked is False and grant.expires_at > datetime.now(timezone.utc)})


@router.get("", response_model=list[GrantRead])
async def list_grants(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Grant).order_by(Grant.created_at.desc()))
    grants = result.scalars().all()
    return [GrantRead.model_validate({**grant.__dict__, "is_active": grant.is_revoked is False and grant.expires_at > datetime.now(timezone.utc)}) for grant in grants]


@router.get("/{grant_id}", response_model=GrantRead)
async def get_grant(grant_id: UUID, db: AsyncSession = Depends(get_db)):
    grant = await db.get(Grant, grant_id)
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    return GrantRead.model_validate({**grant.__dict__, "is_active": grant.is_revoked is False and grant.expires_at > datetime.now(timezone.utc)})


@router.delete("/{grant_id}", response_model=GrantRead)
async def revoke_grant(grant_id: UUID, user_id: UUID = Query(...), db: AsyncSession = Depends(get_db)):
    grant = await db.get(Grant, grant_id)
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    if grant.is_revoked:
        raise HTTPException(status_code=409, detail="Grant is already revoked")
    if grant.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="Grant has expired")
    if grant.created_by_id != user_id:
        raise HTTPException(status_code=403, detail="Only the creator can revoke a grant")

    grant.is_revoked = True
    grant.revoked_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(grant)
    return GrantRead.model_validate({**grant.__dict__, "is_active": grant.is_revoked is False and grant.expires_at > datetime.now(timezone.utc)})


@router.get("/{grant_id}/check", response_model=GrantCheckResponse)
async def check_grant(grant_id: UUID, db: AsyncSession = Depends(get_db)):
    grant = await db.get(Grant, grant_id)
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    active = not grant.is_revoked and grant.expires_at > datetime.now(timezone.utc)
    reason = "active" if active else ("revoked" if grant.is_revoked else "expired")
    return GrantCheckResponse(grant_id=grant.id, active=active, reason=reason)
