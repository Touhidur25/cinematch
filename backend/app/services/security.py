
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from backend.app.core.config import settings


# Argon2 Password Hashing
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Convert a plain password into a secure Argon2 hash.
    """
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a plain password against its stored hash.
    """
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


# JWT Token Creation
def create_access_token(
    user_id: int,
) -> str:
    """
    Create a JWT access token with a unique token ID.
    """

    current_time = datetime.now(timezone.utc)

    expire_time = current_time + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "jti": str(uuid4()),
        "iat": current_time,
        "exp": expire_time,
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    return token


# JWT Token Verification
def verify_access_token(
    token: str,
) -> dict:
    """
    Decode and verify a JWT access token.
    """

    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
    )

    return payload
