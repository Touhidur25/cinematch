
from datetime import datetime
from typing import Literal

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base


CollectionType = Literal[
    "watch_later",
    "favorite",
    "watched",
]


class MovieCollection(Base):

    __tablename__ = "user_movie_collections"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Collection Owner
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    # MovieLens Movie ID
    movie_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Collection Type
    collection_type: Mapped[str] = mapped_column(
        Enum(
            "watch_later",
            "favorite",
            "watched",
            name="collection_type",
        ),
        nullable=False,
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
            "collection_type",
            name="uq_user_movie_collection",
        ),
        Index(
            "idx_collection_user_type",
            "user_id",
            "collection_type",
        ),
        Index(
            "idx_collection_movie",
            "movie_id",
        ),
    )

    def __repr__(self):
        return (
            f"<MovieCollection("
            f"user_id={self.user_id}, "
            f"movie_id={self.movie_id}, "
            f"collection_type={self.collection_type}"
            f")>"
        )
