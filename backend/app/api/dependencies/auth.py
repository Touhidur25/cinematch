
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models import User, RevokedToken
from backend.app.services.security import verify_access_token


# Bearer Token Authentication
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db),
) -> User:
    """
    Authenticate user using JWT and check token revocation.
    """

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )

    # Check whether token exists
    if credentials is None:
        raise unauthorized_error

    token = credentials.credentials

    # Verify JWT token
    try:
        payload = verify_access_token(token)

        user_id = int(payload.get("sub"))
        jti = payload.get("jti")

        if not jti:
            raise unauthorized_error

    except (InvalidTokenError, TypeError, ValueError):
        raise unauthorized_error

    # Check whether token has been revoked
    revoked_token = db.scalar(
        select(RevokedToken).where(
            RevokedToken.jti == jti
        )
    )

    if revoked_token is not None:
        raise unauthorized_error

    # Find user in database
    user = db.scalar(
        select(User).where(
            User.id == user_id
        )
    )

    if user is None or not user.is_active:
        raise unauthorized_error

    return user


# Admin Authorization
def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Allow access only to active Admin users.
    """

    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    return current_user
