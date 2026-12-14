from __future__ import annotations

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.config import get_settings
from backend.app.database import get_db
from backend.app.models.entities import AdminUser
from backend.app.schemas.contracts import LoginRequestDTO, TokenResponseDTO
from backend.app.services.auth_service import (
    account_lockout,
    create_access_token,
    decode_access_token,
    get_current_admin,
    oauth2_scheme,
    revoked_tokens,
    verify_dummy_password,
    verify_password,
)
from backend.app.services.rate_limiter import auth_rate_limiter
from backend.app.services.security_audit import log_security_event

settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Admin Concierge Authentication"])


@router.post(
    "/login",
    response_model=TokenResponseDTO,
    dependencies=[Depends(auth_rate_limiter)],
    summary="Admin Login & Bearer Token Generation"
)
async def login(request: Request, payload: LoginRequestDTO, db: AsyncSession = Depends(get_db)):
    """Authenticates admin staff and issues signed JWT bearer token with lockout & timing guards."""
    client_ip = request.client.host if request.client else "unknown"
    email_key = str(payload.username).strip().lower()

    retry_after = account_lockout.is_locked(email_key)
    if retry_after > 0:
        log_security_event(
            "AUTH_LOCKED_ATTEMPT",
            actor=email_key,
            client_ip=client_ip,
            resource="/api/v1/auth/login",
            outcome="blocked",
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Account temporarily locked due to repeated failed login attempts.",
            headers={"Retry-After": str(retry_after)},
        )

    res = await db.execute(select(AdminUser).where(AdminUser.email == email_key))
    user = res.scalars().first()

    if not user:
        verify_dummy_password(payload.password)
        locked_now = account_lockout.record_failure(email_key)
        log_security_event(
            "AUTH_FAILURE",
            actor=email_key,
            client_ip=client_ip,
            resource="/api/v1/auth/login",
            outcome="denied",
            details={"reason": "unknown_account", "lockout_triggered": locked_now},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email address or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(payload.password, user.hashed_password):
        locked_now = account_lockout.record_failure(email_key)
        log_security_event(
            "AUTH_FAILURE",
            actor=email_key,
            client_ip=client_ip,
            resource="/api/v1/auth/login",
            outcome="denied",
            details={"reason": "bad_password", "lockout_triggered": locked_now},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email address or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        log_security_event(
            "AUTH_DISABLED_ACCOUNT",
            actor=email_key,
            client_ip=client_ip,
            resource="/api/v1/auth/login",
            outcome="denied",
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin user account has been disabled."
        )

    account_lockout.reset(email_key)
    user.last_login = datetime.now(timezone.utc)
    await db.commit()

    token = create_access_token(
        data={"sub": user.email, "role": user.role, "name": user.full_name}
    )

    log_security_event(
        "AUTH_SUCCESS",
        actor=user.email,
        client_ip=client_ip,
        resource="/api/v1/auth/login",
        outcome="success",
    )

    return TokenResponseDTO(
        access_token=token,
        token_type="bearer",
        expires_in_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        user_email=user.email,
        full_name=user.full_name,
        role=user.role
    )


@router.post("/logout", status_code=status.HTTP_200_OK, summary="Revoke Current Bearer Token")
async def logout(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    current_admin: AdminUser = Depends(get_current_admin),
):
    """Immediately revokes the caller's JWT jti so it cannot be reused."""
    if token:
        decoded = decode_access_token(token)
        if decoded and decoded.get("jti"):
            revoked_tokens.revoke(str(decoded["jti"]), decoded.get("exp"))
    log_security_event(
        "TOKEN_REVOKED",
        actor=current_admin.email,
        client_ip=request.client.host if request.client else "unknown",
        resource="/api/v1/auth/logout",
        outcome="success",
    )
    return {"status": "logged_out"}


@router.get("/me", summary="Get Authenticated Admin Profile")
async def get_me(current_admin: AdminUser = Depends(get_current_admin)):
    """Returns profile information for the actively authenticated staff member."""
    return {
        "id": current_admin.id,
        "email": current_admin.email,
        "full_name": current_admin.full_name,
        "role": current_admin.role,
        "is_active": current_admin.is_active,
        "last_login": current_admin.last_login
    }
