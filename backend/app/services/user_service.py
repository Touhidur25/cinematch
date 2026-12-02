
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.models import User, RevokedToken
from backend.app.schemas.user import UserRegister, UserUpdate
from backend.app.services.security import hash_password, verify_password


def create_user(
    db: Session,
    user_data: UserRegister,
) -> User:

    normalized_email = user_data.email.strip().lower()

    existing_user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    if existing_user:
        raise ValueError("Email already registered")

    hashed_password = hash_password(
        user_data.password
    )

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=normalized_email,
        hashed_password=hashed_password,
        is_admin=False,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    return new_user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:

    normalized_email = email.strip().lower()

    user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    if user is None:
        return None

    if not verify_password(
        password,
        user.hashed_password,
    ):
        return None

    if not user.is_active:
        return None

    return user


def update_user(
    db: Session,
    current_user: User,
    user_data: UserUpdate,
) -> User:

    update_data = user_data.model_dump(
        exclude_unset=True
    )

    # Normalize and validate email
    if "email" in update_data:
        if update_data["email"] is None:
            raise ValueError("Email cannot be null")

        normalized_email = update_data["email"].strip().lower()

        existing_user = db.scalar(
            select(User).where(
                User.email == normalized_email,
                User.id != current_user.id,
            )
        )

        if existing_user:
            raise ValueError("Email already registered")

        update_data["email"] = normalized_email

    # Normalize and validate full name
    if "full_name" in update_data:
        if update_data["full_name"] is None:
            raise ValueError("Full name cannot be null")

        update_data["full_name"] = update_data["full_name"].strip()

    # Check which fields actually changed
    name_changed = (
        "full_name" in update_data
        and update_data["full_name"] != current_user.full_name
    )

    email_changed = (
        "email" in update_data
        and update_data["email"] != current_user.email
    )

    # Apply changed values
    if name_changed:
        current_user.full_name = update_data["full_name"]
        current_user.name_updated_at = datetime.now()

    if email_changed:
        current_user.email = update_data["email"]
        current_user.email_updated_at = datetime.now()

    try:
        db.commit()
        db.refresh(current_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    return current_user


def revoke_access_token(
    db: Session,
    user_id: int,
    jti: str,
    expires_at: datetime,
) -> None:
    """
    Revoke an access token by storing its unique JWT ID.
    """

    revoked_token = RevokedToken(
        jti=jti,
        user_id=user_id,
        expires_at=expires_at.astimezone(
            __import__("datetime").timezone.utc
        ).replace(tzinfo=None),
    )

    try:
        db.add(revoked_token)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise ValueError("Token has already been revoked")
