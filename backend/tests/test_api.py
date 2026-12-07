from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from backend.app.database import async_session_factory, init_db
from backend.app.main import app
from backend.app.models.entities import AdminUser
from backend.app.seed import seed_data
from backend.app.services.auth_service import get_password_hash

TEST_ADMIN_EMAIL = "test-admin@example.com"
TEST_ADMIN_PASSWORD = "only-for-automated-tests"


@pytest_asyncio.fixture(autouse=True)
async def setup_test_db():
    """Initializes and seeds test database before tests execute."""
    await init_db()
    async with async_session_factory() as session:
        await seed_data(session)
        existing_admin = await session.execute(
            select(AdminUser).where(AdminUser.email == TEST_ADMIN_EMAIL)
        )
        if not existing_admin.scalars().first():
            session.add(AdminUser(
                email=TEST_ADMIN_EMAIL,
                hashed_password=get_password_hash(TEST_ADMIN_PASSWORD),
                full_name="Automated Test Admin",
                role="superadmin",
                is_active=True,
            ))
            await session.commit()


@pytest.mark.asyncio
async def test_healthcheck():
    """Verifies service health check response."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_get_venues():
    """Verifies palatial venues are seeded and returned."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/venues")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
        slugs = [v["slug"] for v in data]
        assert "the-royal-palace" in slugs
        assert "the-royal-banquet" in slugs


@pytest.mark.asyncio
async def test_get_blog_posts():
    """Verifies authentic WordPress blog posts are accessible."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/blog")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        assert any("Marriage Hall in Delhi" in b["title"] for b in data)


@pytest.mark.asyncio
async def test_availability_check():
    """Verifies date and capacity recommender engine."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/api/v1/availability/check",
            params={"date": "2026-11-20", "guests": "grand"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["date"] == "2026-11-20"
        assert "The Royal Palace" in data["recommended_venue"]


@pytest.mark.asyncio
async def test_submit_inquiry():
    """Verifies family inquiry lead capture and validation."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "full_name": "Kavita Kapoor",
            "phone": "+919876543210",
            "email": "kavita.kapoor@example.com",
            "celebration_type": "Grand Wedding & Reception",
            "estimated_guests": "Medium (300 – 600 Guests)",
            "preferred_date": "2026-12-18",
            "message": "Step-free ramp required for senior family members."
        }
        response = await client.post("/api/v1/inquiries", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["id"] > 0
        assert data["full_name"] == "Kavita Kapoor"
        assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_admin_auth_and_protected_stats():
    """Verifies admin JWT token issuance and stats access."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login
        login_res = await client.post(
            "/api/v1/auth/login",
            json={
                "username": TEST_ADMIN_EMAIL,
                "password": TEST_ADMIN_PASSWORD
            }
        )
        assert login_res.status_code == 200
        assert login_res.headers["cache-control"] == "no-store"
        assert login_res.headers["pragma"] == "no-cache"
        token = login_res.json()["access_token"]
        assert token is not None

        # Fetch stats with token
        headers = {"Authorization": f"Bearer {token}"}
        stats_res = await client.get("/api/v1/inquiries/stats", headers=headers)
        assert stats_res.status_code == 200
        stats = stats_res.json()
        assert "pending" in stats
        assert stats["total"] >= 1


@pytest.mark.asyncio
async def test_inquiry_input_security_validation():
    """Verifies strict rejection of XSS payloads, past dates, invalid phones, and extra fields."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        base_payload = {
            "full_name": "Kavita Kapoor",
            "phone": "+919876543210",
            "email": "kavita.kapoor@example.com",
            "celebration_type": "Grand Wedding & Reception",
            "estimated_guests": "Medium (300 – 600 Guests)",
            "preferred_date": "2026-12-18",
            "message": "Looking forward to a tour."
        }

        # 1. Script/HTML injection in message must be rejected (422)
        xss_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "message": "<script>alert(1)</script>"
        })
        assert xss_res.status_code == 422

        # 2. Past date must be rejected (422)
        past_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "preferred_date": "2020-01-10"
        })
        assert past_res.status_code == 422

        # 3. Unknown extra fields must be rejected (422)
        extra_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "website": "https://spam.example"
        })
        assert extra_res.status_code == 422

        # 4. Invalid availability date format must be rejected (422)
        avail_res = await client.get("/api/v1/availability/check", params={"date": "invalid-date", "guests": "grand"})
        assert avail_res.status_code == 422

        # 5. CSV / Formula injection in message must be rejected (422)
        formula_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "message": "=CMD|' /C calc'!A0"
        })
        assert formula_res.status_code == 422

        # 6. Repeated-digit fake phone must be rejected (422)
        fake_phone_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "phone": "9999999999"
        })
        assert fake_phone_res.status_code == 422

        # 7. Unallowlisted celebration type must be rejected (422)
        bad_type_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "celebration_type": "Arbitrary Unlisted Event"
        })
        assert bad_type_res.status_code == 422

        # 8. Malicious slug on venues/blog must be rejected (422)
        bad_slug_res = await client.get("/api/v1/venues/../../etc/passwd")
        assert bad_slug_res.status_code in (404, 422)
        bad_slug_chars = await client.get("/api/v1/blog/<script>")
        assert bad_slug_chars.status_code == 422

        # 9. Oversized payload (>16 KB) must be rejected with 413
        oversized_res = await client.post("/api/v1/inquiries", json={
            **base_payload,
            "message": "A" * 20000
        })
        assert oversized_res.status_code == 413


@pytest.mark.asyncio
async def test_readiness_quote_bookings_export_and_moderation():
    """Verifies /readyz, quote estimator, admin booking slot locking, CSV export, and moderation."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Readiness probe & correlation ID
        ready_res = await client.get("/readyz")
        assert ready_res.status_code == 200
        assert ready_res.json()["status"] == "ready"
        assert "x-request-id" in ready_res.headers

        # 2. Quote estimator
        quote_res = await client.get(
            "/api/v1/availability/quote",
            params={"celebration_type": "Grand Wedding & Reception", "guest_tier": "grand", "season": "peak"}
        )
        assert quote_res.status_code == 200
        quote_data = quote_res.json()
        assert quote_data["estimated_min_inr"] > 0
        assert "The Royal Palace" in quote_data["recommended_venue"]

        # 3. Admin login
        login_res = await client.post(
            "/api/v1/auth/login",
            json={
                "username": settings.DEFAULT_ADMIN_USERNAME,
                "password": settings.DEFAULT_ADMIN_PASSWORD
            }
        )
        assert login_res.status_code == 200
        headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

        # 4. Booking slot lock + conflict detection + release
        venues_res = await client.get("/api/v1/venues")
        venue_id = venues_res.json()[0]["id"]
        slot_payload = {
            "venue_id": venue_id,
            "booked_date": "2027-02-14",
            "slot": "evening",
            "celebration_type": "Grand Wedding & Reception"
        }
        create_slot = await client.post("/api/v1/bookings", json=slot_payload, headers=headers)
        assert create_slot.status_code == 201
        booking_id = create_slot.json()["id"]

        conflict_slot = await client.post("/api/v1/bookings", json=slot_payload, headers=headers)
        assert conflict_slot.status_code == 409

        release_slot = await client.delete(f"/api/v1/bookings/{booking_id}", headers=headers)
        assert release_slot.status_code == 200
        assert release_slot.json()["is_locked"] is False

        # 5. CSV export
        csv_res = await client.get("/api/v1/inquiries/export", headers=headers)
        assert csv_res.status_code == 200
        assert "text/csv" in csv_res.headers["content-type"]
        assert "Full Name" in csv_res.text

        # 6. Testimonial moderation
        review_res = await client.post("/api/v1/testimonials", json={
            "author_names": "Riya & Arjun",
            "event_type": "Grand Wedding",
            "rating": 5,
            "review_text": "Flawless hospitality and step-free comfort for our grandparents."
        })
        assert review_res.status_code == 201
        review_id = review_res.json()["id"]

        mod_res = await client.patch(f"/api/v1/testimonials/{review_id}/approve?approved=true", headers=headers)
        assert mod_res.status_code == 200
        assert mod_res.json()["is_approved"] is True


@pytest.mark.asyncio
async def test_streaming_inquiry_body_limit_without_content_length():
    async def oversized_body():
        yield b'{"message":"'
        yield b"A" * 20000
        yield b'"}'

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/inquiries",
            content=oversized_body(),
            headers={"Content-Type": "application/json"},
        )
    assert response.status_code == 413
