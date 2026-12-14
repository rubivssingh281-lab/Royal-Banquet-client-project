from __future__ import annotations

import logging
import time
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.config import get_settings
from backend.app.database import get_db
from backend.app.models.entities import AdminUser

logger = logging.getLogger("auth_service")
settings = get_settings()
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pre-computed dummy bcrypt hash used when user lookup misses to prevent timing enumeration
_DUMMY_BCRYPT_HASH = password_context.hash("RoyalBanquetDummyTimingGuard!2026")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


class AccountLockoutGuard:
    """Tracks consecutive failed logins per account email to thwart distributed brute force."""

    def __init__(self, threshold: int = 5, lockout_seconds: int = 300, max_accounts: int = 5000):
        self.threshold = threshold
        self.lockout_seconds = lockout_seconds
        self.max_accounts = max_accounts
        self._failures: Dict[str, List[float]] = defaultdict(list)
        self._locked_until: Dict[str, float] = {}

    def is_locked(self, email: str) -> int:
        key = email.strip().lower()
        now = time.monotonic()
        until = self._locked_until.get(key)
        if until is None:
            return 0
        if now >= until:
            del self._locked_until[key]
            self._failures.pop(key, None)
            return 0
        return max(1, int(until - now))

    def record_failure(self, email: str) -> bool:
        key = email.strip().lower()
        now = time.monotonic()
        if len(self._failures) >= self.max_accounts:
            self._failures.clear()
        window_start = now - self.lockout_seconds
        recent = [ts for ts in self._failures[key] if ts > window_start]
        recent.append(now)
        self._failures[key] = recent
        if len(recent) >= self.threshold:
            self._locked_until[key] = now + self.lockout_seconds
            return True
        return False

    def reset(self, email: str) -> None:
        key = email.strip().lower()
        self._failures.pop(key, None)
        self._locked_until.pop(key, None)


class RevokedTokenStore:
    """Bounded in-memory JTI revocation store for immediate logout invalidation."""

    def __init__(self, max_entries: int = 10000):
        self.max_entries = max_entries
        self._revoked: Dict[str, float] = {}

    def revoke(self, jti: str, exp_ts: Optional[float] = None) -> None:
        now = time.time()
        # Prune expired JTIs
        expired = [k for k, exp in self._revoked.items() if exp <= now]
        for k in expired:
            del self._revoked[k]
        while len(self._revoked) >= self.max_entries:
            oldest = next(iter(self._revoked))
            del self._revoked[oldest]
        self._revoked[jti] = exp_ts if exp_ts else (now + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    def is_revoked(self, jti: str) -> bool:
        exp = self._revoked.get(jti)
        if exp is None:
            return False
        if time.time() >= exp:
            del self._revoked[jti]
            return False
        return True


account_lockout = AccountLockoutGuard(
    threshold=settings.ACCOUNT_LOCKOUT_THRESHOLD,
    lockout_seconds=settings.ACCOUNT_LOCKOUT_SECONDS,
)
revoked_tokens = RevokedTokenStore()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a password against its bcrypt hash."""
    try:
        return password_context.verify(plain_password, hashed_password)
    except (UnknownHashError, ValueError, TypeError):
        return False


def verify_dummy_password(plain_password: str) -> None:
    """Executes a constant-time dummy bcrypt check when an account is not found."""
    verify_password(plain_password, _DUMMY_BCRYPT_HASH)


def get_password_hash(password: str) -> str:
    """Hashes a password with bcrypt."""
    return password_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates cryptographically signed JWT token with expiry, issuer, audience, and unique jti claims.
    Unsigned or forged tokens are strictly rejected.
    """
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": now,
        "iss": "royal-banquet-auth-service",
        "aud": "royal-banquet-api",
        "jti": uuid.uuid4().hex,
    })

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decodes and cryptographically validates JWT token signature, claims, and revocation status.
    Any attempt to pass unsigned or forged tokens raises JWTError and returns None.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            issuer="royal-banquet-auth-service",
            audience="royal-banquet-api",
            options={"require_exp": True, "require_iat": True, "require_iss": True, "require_jti": True},
        )
        jti = payload.get("jti")
        if not jti or revoked_tokens.is_revoked(str(jti)):
            return None
        return payload
    except JWTError as e:
        logger.warning(f"JWT validation failure: {str(e)}")
        return None


async def get_current_admin(
    token: Optional[str] = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> AdminUser:
    """Dependency ensuring caller is an authenticated admin user."""
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    email: str = payload["sub"]
    result = await db.execute(select(AdminUser).where(AdminUser.email == email, AdminUser.is_active == True))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin account not found or disabled",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
