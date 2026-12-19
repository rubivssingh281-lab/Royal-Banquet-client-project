from __future__ import annotations

import json
import logging
import os
import re
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from backend.app.config import get_settings
from backend.app.database import async_session_factory, get_db, init_db
from backend.app.routers import (
    auth_router,
    availability_router,
    blog_router,
    inquiries_router,
    testimonials_router,
    venues_router,
)
from backend.app.routers.bookings import router as bookings_router
from backend.app.schemas.contracts import ProblemDetail
from backend.app.seed import seed_data

settings = get_settings()
request_logger = logging.getLogger("royal_banquet.access")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application Lifespan Context Manager.
    Handles startup database initialization, auto-migration, and seed data.
    """
    # Initialize database tables
    await init_db()

    # Automatically seed authentic WordPress data if database is fresh
    async with async_session_factory() as session:
        await seed_data(session)

    yield

    # Clean shutdown tasks (if any)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Luxury Editorial Backend for The Royal Banquet Palace & Grand Ballrooms in Dwarka, Delhi.",
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/api/v1/openapi.json",
)

MAX_API_BODY_BYTES = 16 * 1024  # 16 KB cap for JSON form/API submissions
_SAFE_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


class RequestBodyTooLarge(Exception):
    pass


class ApiBodyLimitMiddleware:
    def __init__(self, app: ASGIApp, max_body_bytes: int):
        self.app = app
        self.max_body_bytes = max_body_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] not in {"POST", "PUT", "PATCH"}
            or not scope["path"].startswith("/api/")
        ):
            await self.app(scope, receive, send)
            return

        content_length = next(
            (value.decode("latin-1") for name, value in scope["headers"] if name == b"content-length"),
            None,
        )
        if content_length is not None:
            try:
                if int(content_length) > self.max_body_bytes:
                    await self._send_payload_too_large(scope, receive, send)
                    return
            except ValueError:
                pass

        body_bytes = 0

        async def limited_receive() -> Message:
            nonlocal body_bytes
            message = await receive()
            if message["type"] == "http.request":
                body_bytes += len(message.get("body", b""))
                if body_bytes > self.max_body_bytes:
                    raise RequestBodyTooLarge
            return message

        try:
            await self.app(scope, limited_receive, send)
        except RequestBodyTooLarge:
            await self._send_payload_too_large(scope, receive, send)

    async def _send_payload_too_large(
        self, scope: Scope, receive: Receive, send: Send
    ) -> None:
        problem = ProblemDetail(
            type="https://theroyalbanquetpalace.com/errors/payload-too-large",
            title="Payload Too Large",
            status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Request payload exceeds the maximum allowed size of {self.max_body_bytes // 1024} KB.",
            instance=scope["path"],
        ).model_dump()
        response = JSONResponse(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            content=problem,
        )
        await response(scope, receive, send)


app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(ApiBodyLimitMiddleware, max_body_bytes=MAX_API_BODY_BYTES)


@app.middleware("http")
async def enforce_json_content_type(request: Request, call_next):
    """Blocks non-JSON mutating API requests (mitigates simple-request CSRF & MIME confusion)."""
    if request.method in {"POST", "PUT", "PATCH"} and request.url.path.startswith("/api/"):
        content_type = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
        if content_type != "application/json":
            problem = ProblemDetail(
                type="https://theroyalbanquetpalace.com/errors/unsupported-media-type",
                title="Unsupported Media Type",
                status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Content-Type must be application/json for API mutations.",
                instance=str(request.url.path),
            ).model_dump()
            return JSONResponse(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, content=problem)
    return await call_next(request)


@app.middleware("http")
async def add_request_correlation_and_logging(request: Request, call_next):
    """Attaches sanitized X-Request-ID correlation header and emits structured access logs."""
    incoming_id = request.headers.get("x-request-id", "")
    request_id = incoming_id if _SAFE_REQUEST_ID_RE.match(incoming_id) else uuid.uuid4().hex[:16]
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    request_logger.info(
        json.dumps({
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        })
    )
    return response


# ─── SECURITY HEADERS & CORS CONFIGURATION ─────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """
    Applies zero-trust defensive HTTP security headers to all outbound responses.
    Mitigates Clickjacking, MIME-sniffing, XSS, cross-origin leaks, and unauthorized framing.
    """
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    if request.url.path.startswith("/api/v1/auth/"):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
    elif request.url.path.startswith(("/assets/", "/scraped_redesign_copy/")):
        response.headers["Cache-Control"] = "public, max-age=86400"
    if not request.url.path.startswith(("/docs", "/redoc", "/api/v1/openapi.json")):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' https://unpkg.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'"
        )
    if not settings.DEBUG:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
)

# ─── RFC 9457 PROBLEM DETAILS ERROR HANDLERS ────────────────────────────────
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Formats standard HTTPExceptions into RFC 9457 Problem Details."""
    content = ProblemDetail(
        type=f"https://theroyalbanquetpalace.com/errors/{exc.status_code}",
        title="Request Error",
        status=exc.status_code,
        detail=str(exc.detail),
        instance=str(request.url.path),
    ).model_dump()
    return JSONResponse(status_code=exc.status_code, content=content)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Formats Pydantic validation errors into RFC 9457 Problem Details."""
    errors = exc.errors()
    detail_msg = "; ".join([f"{'.'.join(str(l) for l in err['loc'])}: {err['msg']}" for err in errors])
    content = ProblemDetail(
        type="https://theroyalbanquetpalace.com/errors/validation-error",
        title="Validation Error",
        status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=detail_msg,
        instance=str(request.url.path),
    ).model_dump()
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=content)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catches unhandled exceptions and masks internal details."""
    content = ProblemDetail(
        type="https://theroyalbanquetpalace.com/errors/internal-server-error",
        title="Internal Server Error",
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="An unexpected error occurred while processing the reservation. Our team has been notified.",
        instance=str(request.url.path),
    ).model_dump()
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=content)


# ─── ROUTER MOUNTING ────────────────────────────────────────────────────────
api_v1_prefix = "/api/v1"
app.include_router(inquiries_router, prefix=api_v1_prefix)
app.include_router(venues_router, prefix=api_v1_prefix)
app.include_router(availability_router, prefix=api_v1_prefix)
app.include_router(bookings_router, prefix=api_v1_prefix)
app.include_router(testimonials_router, prefix=api_v1_prefix)
app.include_router(blog_router, prefix=api_v1_prefix)
app.include_router(auth_router, prefix=api_v1_prefix)


# ─── STATIC MEDIA MOUNTS ────────────────────────────────────────────────────
# Ensure static assets and scraped copies can be served seamlessly
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assets_path = os.path.join(base_dir, "assets")
scraped_path = os.path.join(base_dir, "scraped_redesign_copy")

if os.path.isdir(assets_path):
    app.mount("/assets", StaticFiles(directory=assets_path), name="assets")

if os.path.isdir(scraped_path):
    app.mount("/scraped_redesign_copy", StaticFiles(directory=scraped_path), name="scraped_copy")


# ─── SYSTEM STATUS & HEALTH CHECK ───────────────────────────────────────────
@app.get("/", tags=["System Information"])
async def root():
    """Welcome endpoint providing service metadata and API entry points."""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "endpoints": {
            "inquiries": f"{api_v1_prefix}/inquiries",
            "venues": f"{api_v1_prefix}/venues",
            "availability": f"{api_v1_prefix}/availability/check",
            "testimonials": f"{api_v1_prefix}/testimonials",
            "blog": f"{api_v1_prefix}/blog",
            "auth": f"{api_v1_prefix}/auth/login",
        },
        "status": "operational"
    }


@app.get("/health", tags=["System Information"])
async def health_check():
    """Liveness probe verifying server health."""
    return {"status": "healthy", "service": "The Royal Banquet Palace API"}


@app.get("/readyz", tags=["System Information"])
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Readiness probe verifying live database connectivity."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection unavailable.",
        )
