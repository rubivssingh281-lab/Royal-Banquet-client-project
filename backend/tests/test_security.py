from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError
from jose import jwt
from starlette.requests import Request

from backend.app.config import Settings, get_settings
from backend.app.services.rate_limiter import InMemoryRateLimiter
from backend.app.services.auth_service import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_production_settings_require_debug_disabled_and_strong_secret():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", DEBUG=True, SECRET_KEY="s" * 32)

    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", DEBUG=False, SECRET_KEY="short")

    settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        DEBUG=False,
        SECRET_KEY="s" * 32,
    )
    assert settings.DEBUG is False


def test_passwords_use_bcrypt_without_weak_fallbacks():
    hashed_password = get_password_hash("high-entropy-test-password")
    assert hashed_password.startswith("$2")
    assert verify_password("high-entropy-test-password", hashed_password)
    assert not verify_password("incorrect-password", hashed_password)


def test_jwt_requires_expiration_issued_at_and_issuer():
    token = create_access_token({"sub": "admin@example.com"})
    assert decode_access_token(token)["sub"] == "admin@example.com"

    settings = get_settings()
    claims = {
        "sub": "admin@example.com",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    missing_issuer = jwt.encode(
        {**claims, "iat": datetime.now(timezone.utc)},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    missing_issued_at = jwt.encode(
        {**claims, "iss": "royal-banquet-auth-service"},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    assert decode_access_token(missing_issuer) is None
    assert decode_access_token(missing_issued_at) is None


def test_rate_limiter_ignores_untrusted_forwarded_ip_headers():
    limiter = InMemoryRateLimiter(requests_limit=5)
    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "headers": [(b"x-forwarded-for", b"203.0.113.42")],
        "client": ("192.0.2.10", 1234),
    })
    assert limiter._get_client_ip(request) == "192.0.2.10"

    request_without_peer = Request({
        "type": "http",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "headers": [(b"x-forwarded-for", b"203.0.113.42")],
    })
    assert limiter._get_client_ip(request_without_peer) == "unknown"
