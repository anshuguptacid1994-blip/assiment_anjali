from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID


class GrantService:
    def ensure_no_duplicate_active_grant(self, existing_grants, grantee_id: str, document_id: str) -> None:
        for grant in existing_grants:
            if str(grant["grantee_id"]) == str(grantee_id) and str(grant["document_id"]) == str(document_id) and not grant["is_revoked"] and grant["expires_at"] > datetime.now(timezone.utc):
                raise ValueError("This grantee/document pair already has an active grant")

    def can_revoke(self, grant, user_id: str) -> bool:
        return str(grant["created_by_id"]) == str(user_id) and not grant["is_revoked"] and grant["expires_at"] > datetime.now(timezone.utc)
