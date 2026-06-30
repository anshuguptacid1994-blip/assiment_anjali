from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.schemas.grant_schemas import GrantCreate
from app.services.grant_service import GrantService


def test_expiration_must_be_at_least_one_minute_in_future():
    with pytest.raises(ValidationError):
        GrantCreate(
            created_by_id="11111111-1111-1111-1111-111111111111",
            grantee_id="22222222-2222-2222-2222-222222222222",
            document_id="33333333-3333-3333-3333-333333333333",
            permission="view",
            expires_at=datetime.now(timezone.utc) - timedelta(seconds=30),
        )


def test_duplicate_active_grant_is_rejected():
    service = GrantService()
    existing_grants = [
        {
            "grantee_id": "22222222-2222-2222-2222-222222222222",
            "document_id": "33333333-3333-3333-3333-333333333333",
            "is_revoked": False,
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
        }
    ]

    with pytest.raises(ValueError, match="already has an active grant"):
        service.ensure_no_duplicate_active_grant(existing_grants, "22222222-2222-2222-2222-222222222222", "33333333-3333-3333-3333-333333333333")


def test_revoke_authorization_is_checked():
    service = GrantService()
    grant = {"created_by_id": "11111111-1111-1111-1111-111111111111", "is_revoked": False, "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)}

    assert service.can_revoke(grant, "11111111-1111-1111-1111-111111111111") is True
    assert service.can_revoke(grant, "99999999-9999-9999-9999-999999999999") is False
