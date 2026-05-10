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
    """Decode JWT. Returns None on failure instead of raising HTTPException."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


# ── Bearer-token / API-key user extraction ───────────────────────────────────

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """
    Extracts and validates the current user.
    Priority:
      1. API-Key check (first, since it's simpler)
      2. JWT Bearer token → looks up user by 'sub' (user_id).
    Raises 401 if neither is present or valid.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token = credentials.credentials

    # --- Try API key first (fast path) ---
    if token == API_KEY:
        class ApiKeyUser:
            def __init__(self):
                self.id = "api-key-user"
                self.username = "api"
                self.is_active = True
        return ApiKeyUser()

    # --- Try JWT ---
    payload = decode_access_token(token)
    if payload is not None:
        user_id: str = payload.get("sub")
        if user_id is not None:
            user = db.query(User).filter(User.id == user_id).first()
            if user is not None:
                return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
    )


# ── Optional auth (for endpoints that work anonymously) ──────────────────────

def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """Like get_current_user but returns None instead of raising 401."""
    if credentials is None:
        return None
    token = credentials.credentials

    # API key
    if token == API_KEY:
        class ApiKeyUser:
            def __init__(self):
                self.id = "api-key-user"
                self.username = "api"
                self.is_active = True
        return ApiKeyUser()

    # JWT
    payload = decode_access_token(token)
    if payload is not None:
        user_id = payload.get("sub")
        if user_id is not None:
            user = db.query(User).filter(User.id == user_id).first()
            if user is not None:
                return user
    return None
