from datetime import datetime, timedelta, timezone
import hmac
import os
import secrets

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

TOKEN_TTL_SECONDS = 60 * 60 * 12  # 12 hours
_DEV_FALLBACK_SECRET = secrets.token_urlsafe(32)
_security = HTTPBearer(auto_error=False)


def _get_jwt_secret() -> str:
    return os.getenv("JWT_SECRET", "").strip() or _DEV_FALLBACK_SECRET


def verify_admin_password(candidate: str) -> bool:
    """Verify the admin password against ADMIN_PASSWORD_HASH or ADMIN_PASSWORD."""
    pw_hash = os.getenv("ADMIN_PASSWORD_HASH", "").strip()
    if pw_hash:
        return bcrypt.checkpw(candidate.encode("utf-8"), pw_hash.encode("utf-8"))

    configured = os.getenv("ADMIN_PASSWORD", "").strip() or "sibin-admin-2026"
    return hmac.compare_digest(candidate, configured)


def create_admin_token() -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": "admin",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=TOKEN_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, _get_jwt_secret(), algorithm="HS256")


def require_admin(
    creds: HTTPAuthorizationCredentials | None = Depends(_security),
) -> str:
    if creds is None or creds.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authentication credentials.",
        )
    try:
        payload = jwt.decode(creds.credentials, _get_jwt_secret(), algorithms=["HS256"])
        if payload.get("sub") != "admin":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid admin token.",
            )
        return "admin"
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid token.",
        ) from exc
