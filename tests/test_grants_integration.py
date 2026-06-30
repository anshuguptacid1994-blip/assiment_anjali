from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.core.database import init_db, SessionLocal
from app.models.grant_models import User, Document


@pytest.fixture
async def client():
    try:
        await init_db()
    except Exception as exc:
        pytest.skip(f"PostgreSQL is not available: {exc}")

    async with SessionLocal() as session:
        await session.execute("TRUNCATE TABLE grants_svc.grants, grants_svc.documents, grants_svc.users RESTART IDENTITY CASCADE")
        await session.commit()

        alice = User(id="11111111-1111-1111-1111-111111111111", name="Alice")
        bob = User(id="22222222-2222-2222-2222-222222222222", name="Bob")
        carol = User(id="33333333-3333-3333-3333-333333333333", name="Carol")
        documents = [
            Document(id="44444444-4444-4444-4444-444444444444", title="Q1 Report"),
            Document(id="55555555-5555-5555-5555-555555555555", title="Product Roadmap"),
            Document(id="66666666-6666-6666-6666-666666666666", title="Budget 2026"),
        ]
        session.add_all([alice, bob, carol, *documents])
        await session.commit()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_full_grant_flow(client):
    payload = {
        "created_by_id": "11111111-1111-1111-1111-111111111111",
        "grantee_id": "22222222-2222-2222-2222-222222222222",
        "document_id": "44444444-4444-4444-4444-444444444444",
        "permission": "view",
        "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
    }

    response = await client.post("/grants", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["permission"] == "view"
    assert body["is_active"] is True

    list_response = await client.get("/grants")
    assert list_response.status_code == 200
    assert len(list_response.json()) >= 1

    grant_id = body["id"]
    check_response = await client.get(f"/grants/{grant_id}/check")
    assert check_response.status_code == 200
    assert check_response.json()["active"] is True

    revoke_response = await client.delete(f"/grants/{grant_id}", params={"user_id": "11111111-1111-1111-1111-111111111111"})
    assert revoke_response.status_code == 200
    assert revoke_response.json()["is_revoked"] is True

    after_revoke = await client.get(f"/grants/{grant_id}/check")
    assert after_revoke.status_code == 200
    assert after_revoke.json()["active"] is False
