"""Password hashing and JWT handling for the user authentication flow."""

from datetime import datetime, timedelta, timezone

import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash

from game_server.config.setting import setting

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password with the recommended Argon2id configuration."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a raw password against its stored password hash."""
    
    try:
        return password_hash.verify(password, hashed_password)
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int) -> str:
    """Create a signed JWT for an authenticated user."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=setting.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": expires_at},
        setting.JWT_SECRET_KEY,
        algorithm=setting.JWT_ALGORITHM,
    )


def get_user_id_from_token(token: str) -> int | None:
    """Validate a bearer JWT and return its user ID, or None if invalid."""
    try:
        payload = jwt.decode(token, setting.JWT_SECRET_KEY, algorithms=[setting.JWT_ALGORITHM])
        return int(payload["sub"])
    except (InvalidTokenError, KeyError, TypeError, ValueError):
        return None
