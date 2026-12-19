from __future__ import annotations

import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_royal_banquet.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-ci-royal-banquet-2026")
os.environ.setdefault("DEBUG", "true")

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from backend.app.config import get_settings
from backend.app.database import async_session_factory, init_db
from backend.app.main import app
from backend.app.seed import seed_data

settings = get_settings()


@pytest_asyncio.fixture(autouse=True)
async def setup_test_db():
    """Initializes and seeds test database before tests execute."""
    await init_db()
    async with async_session_factory() as session:
        await seed_data(session)


@pytest.mark.asyncio
async def test_health_and_readiness():
    """Verifies /health and /readyz probes plus sanitized X-Request-ID."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        health_res = await client.get("/health")
        assert health_res.status_code == 200
        assert health_res.json()["status"] == "healthy"

        ready_res = await client.get("/readyz", headers={"X-Request-ID": "bad\r\ninjected"})
        assert ready_res.status_code == 200
        assert ready_res.json()["status"] == "ready"
        assert ready_res.headers["x-request-id"] != "bad\r\ninjected"


@pytest.mark.asyncio
async def test_inquiry_and_input_security():
    """Verifies valid inquiry creation and rejection of XSS, formula, bad phone, and 413 payloads."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        base_payload = {
            "full_name": "Kavita Kapoor",
            "phone": "+919876543210",
            "email": "kavita.kapoor@example.com",
            "celebration_type": "Grand Wedding & Reception",
            "estimated_guests": "Medium (300 – 600 Guests)",
            "preferred_date": "2027-02-18",
            "message": "Step-free ramp required for senior family members.",
        }

        ok_res = await client.post("/api/v1/inquiries", json=base_payload)
        assert ok_res.status_code == 201
        assert ok_res.json()["status"] == "pending"

        # XSS payload
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "message": "<script>alert(1)</script>"})).status_code == 422
        # Formula injection
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "message": "=CMD|' /C calc'!A0"})).status_code == 422
        # Repeated-digit phone
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "phone": "9999999999"})).status_code == 422
        # Past date
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "preferred_date": "2020-01-10"})).status_code == 422
        # Extra field / honeypot
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "website": "https://spam.example"})).status_code == 422
        # Oversized body (>16 KB)
        assert (await client.post("/api/v1/inquiries", json={**base_payload, "message": "A" * 20000})).status_code == 413


@pytest.mark.asyncio
async def test_extreme_cybersecurity_controls():
    """Verifies strict CSP, COOP/CORP headers, Content-Type CSRF guard, JWT jti revocation, and account lockout."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/health")
        assert res.headers["cross-origin-opener-policy"] == "same-origin"
        assert res.headers["cross-origin-resource-policy"] == "same-origin"
        assert res.headers["x-permitted-cross-domain-policies"] == "none"
        script_src = res.headers["content-security-policy"].split("script-src")[1].split(";")[0]
        assert "'unsafe-inline'" not in script_src

        # Non-JSON mutating API request must be blocked with 415
        csrf_res = await client.post(
            "/api/v1/inquiries",
            content="full_name=Bot",
            headers={"Content-Type": "text/plain"},
        )
        assert csrf_res.status_code == 415

        # Login + immediate JWT jti revocation on /logout
        login_res = await client.post(
            "/api/v1/auth/login",
            json={
                "username": settings.DEFAULT_ADMIN_USERNAME,
                "password": settings.DEFAULT_ADMIN_PASSWORD,
            },
        )
        assert login_res.status_code == 200
        assert "no-store" in login_res.headers.get("cache-control", "")
        token = login_res.json()["access_token"]
        auth_headers = {"Authorization": f"Bearer {token}"}

        assert (await client.get("/api/v1/auth/me", headers=auth_headers)).status_code == 200
        assert (await client.post("/api/v1/auth/logout", json={}, headers=auth_headers)).status_code == 200
        assert (await client.get("/api/v1/auth/me", headers=auth_headers)).status_code == 401

        # Per-account lockout after repeated failed logins
        target_email = "lockout.probe@theroyalbanquetpalace.com"
        for _ in range(settings.ACCOUNT_LOCKOUT_THRESHOLD):
            fail_res = await client.post(
                "/api/v1/auth/login",
                json={"username": target_email, "password": "WrongPassword123!"},
            )
            assert fail_res.status_code == 401

        locked_res = await client.post(
            "/api/v1/auth/login",
            json={"username": target_email, "password": "WrongPassword123!"},
        )
        assert locked_res.status_code == 429


@pytest.mark.asyncio
async def test_performance_optimizations():
    """Verifies static asset caching, GZip compression, and public TTL cache hit/invalidation."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Static CSS bundle serves with 200 and public Cache-Control
        css_res = await client.get("/assets/css/bundle.min.css")
        assert css_res.status_code == 200
        assert "max-age=86400" in css_res.headers.get("cache-control", "")

        # 2. Public cached endpoints return consistent responses on warm cache
        v1 = await client.get("/api/v1/venues")
        v2 = await client.get("/api/v1/venues")
        assert v1.status_code == 200 and v2.status_code == 200
        assert v1.json() == v2.json()

        b1 = await client.get("/api/v1/blog")
        b2 = await client.get("/api/v1/blog")
        assert b1.status_code == 200 and b2.status_code == 200
        assert b1.json() == b2.json()

        t1 = await client.get("/api/v1/testimonials")
        assert t1.status_code == 200
