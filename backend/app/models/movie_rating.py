
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Float,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base


class MovieRating(Base):

    __tablename__ = "movie_ratings"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Rating Owner
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # MovieLens Movie ID
    movie_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
    )

    # Movie Rating (1.0 - 5.0)
    rating: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # Optional Review
    review: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Table Constraints
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "movie_id",
            name="uq_user_movie_rating",
        ),
        CheckConstraint(
            "rating >= 1.0 AND rating <= 5.0",
            name="ck_movie_rating_range",
        ),
    )

    def __repr__(self):
        return (
            f"<MovieRating("
            f"user_id={self.user_id}, "
            f"movie_id={self.movie_id}, "
            f"rating={self.rating}"
            f")>"
        )
