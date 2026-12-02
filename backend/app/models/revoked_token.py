
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base


class RevokedToken(Base):

    __tablename__ = "revoked_tokens"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # JWT Unique Identifier
    jti: Mapped[str] = mapped_column(
        String(36),
        unique=True,
        index=True,
        nullable=False,
    )

    # Token Owner
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Token Expiration
    expires_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    # Revocation Timestamp
    revoked_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return f"<RevokedToken(jti={self.jti}, user_id={self.user_id})>"
