"""
API Key & JWT authentication middleware and helpers.
"""

import hashlib
import hmac
import datetime
import secrets
from typing import Optional

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, ALGORITHM, API_KEY
from app.database import get_db
from app.models import User

# ── Password hashing (SHA-256 + salt, no bcrypt C deps) ──────────────────────

_salt_cache: dict[str, str] = {}


def _parse_stored(stored: str) -> tuple[str, str]:
    """Return (salt, hash) from a stored string 'salt$hash'."""
    parts = stored.split("$", 1)
    if len(parts) != 2:
        # fallback for legacy
        return ("", stored)
    return parts[0], parts[1]


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"


def verify_password(plain: str, stored: str) -> bool:
    salt, expected = _parse_stored(stored)
    h = hashlib.sha256((salt + plain).encode()).hexdigest()
    return h == expected


bearer_scheme = HTTPBearer(auto_error=False)


# ── JWT tokens ───────────────────────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[datetime.timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.timezone.utc) + (
        expires_delta or datetime.timedelta(minutes=60)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


# ── Bearer-token / API-key user extraction ───────────────────────────────────

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Extracts and validates the current user.
    Priority:
      1. JWT Bearer token → looks up user by 'sub' (user_id).
      2. API-Key header → returns a synthetic user placeholder.
    Raises 401 if neither is present or valid.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token = credentials.credentials

    # --- Try JWT ---
    try:
        payload = decode_access_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except HTTPException:
        raise
    except Exception:
        pass  # fall through to API key check

    # --- Try API key (static, simple comparison) ---
    if token == API_KEY:
        # Return a synthetic user stub for API-key-based access
        class ApiKeyUser:
            def __init__(self):
                self.id = "api-key-user"
                self.username = "api"
                self.is_active = True
        return ApiKeyUser()

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
    )


# ── CORS ─────────────────────────────────────────────────────────────────────
# (Configured directly in main.py, no middleware class needed here)
