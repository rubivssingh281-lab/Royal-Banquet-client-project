from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any, Optional

audit_logger = logging.getLogger("royal_banquet.security_audit")


def _mask_email(email: Optional[str]) -> str:
    if not email or "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    prefix = local[:2] if len(local) >= 2 else local[:1]
    return f"{prefix}***@{domain}"


def log_security_event(
    event_type: str,
    *,
    actor: Optional[str] = None,
    client_ip: Optional[str] = None,
    resource: Optional[str] = None,
    outcome: str = "success",
    details: Optional[dict[str, Any]] = None,
) -> None:
    """Emits a structured JSON security audit record without leaking secrets or full PII."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event_type,
        "outcome": outcome,
        "actor": _mask_email(actor) if actor and "@" in actor else (actor or "anonymous"),
        "client_ip": client_ip or "unknown",
        "resource": resource or "",
        "details": details or {},
    }
    audit_logger.info(json.dumps(record))
