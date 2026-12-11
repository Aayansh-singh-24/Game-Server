"""Password hashing and JWT handling for the user authentication flow."""

from datetime import datetime, timedelta, timezone

import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash

from game_server.config.setting import setting

password_hash = PasswordHash.recommended()
# Use the same Argon2 work for unknown users to reduce username-enumeration timing leaks.
_DUMMY_PASSWORD_HASH = password_hash.hash("not-a-real-account-password")


def hash_password(password: str) -> str:
    """Hash a password with the recommended Argon2id configuration."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a raw password against its stored password hash."""
    
    try:
        return password_hash.verify(password, hashed_password)
    except Exception:
        # Malformed or unsupported stored hashes must fail closed for login.
        return False


def create_access_token(user_id: int) -> str:
    """Create a signed JWT for an authenticated user."""
    if user_id <= 0:
        raise ValueError("user_id must be a positive integer")
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=setting.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": expires_at},
        setting.JWT_SECRET_KEY.get_secret_value(),
        algorithm=setting.JWT_ALGORITHM,
    )


def get_user_id_from_token(token: str) -> int | None:
    """Validate a bearer JWT and return its user ID, or None if invalid."""
    try:
        payload = jwt.decode(
            token,
            setting.JWT_SECRET_KEY.get_secret_value(),
            algorithms=["HS256"],
            options={"require": ["sub", "iat", "exp"]},
        )
        subject = payload["sub"]
        if not isinstance(subject, str) or not subject.isdecimal():
            return None
        user_id = int(subject)
        return user_id if user_id > 0 else None
    except (InvalidTokenError, KeyError, TypeError, ValueError):
        return None


def verify_unknown_user_password(password: str) -> None:
    """Perform password-hash work when a login username does not exist."""
    verify_password(password, _DUMMY_PASSWORD_HASH)
