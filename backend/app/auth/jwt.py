from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from jose import JWTError, jwt

from app.core.settings import settings

# =========================
# Access Token (Login JWT)
# =========================

def create_access_token(subject: str, expires_delta: int | None = None) -> str:
    if expires_delta is not None:
        expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta)
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    payload = {
        "sub": subject,
        "exp": expire
    }

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])


# =========================
# OAuth State (Gmail Flow)
# =========================

OAUTH_STATE_PURPOSE = "gmail_oauth"
OAUTH_STATE_EXPIRE_MINUTES = 10


def create_oauth_state(subject: str, expires_delta: int | None = None) -> str:
    """Create short-lived OAuth state for Gmail login"""

    minutes = expires_delta if expires_delta is not None else OAUTH_STATE_EXPIRE_MINUTES
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)

    payload = {
        "sub": subject,
        "exp": expire,
        "purpose": OAUTH_STATE_PURPOSE
    }

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_oauth_state(token: str) -> Dict[str, Any]:
    """Decode and validate OAuth state"""

    payload = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.algorithm]
    )

    if payload.get("purpose") != OAUTH_STATE_PURPOSE:
        raise JWTError("Invalid OAuth state token")

    return payload