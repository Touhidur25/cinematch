
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import MovieCollection, User
from backend.app.schemas.collection import CollectionCreate


def add_to_collection(
    db: Session,
    current_user: User,
    collection_data: CollectionCreate,
):
    existing_collection = db.scalar(
        select(MovieCollection).where(
            MovieCollection.user_id == current_user.id,
            MovieCollection.movie_id == collection_data.movie_id,
            MovieCollection.collection_type == collection_data.collection_type,
        )
    )

    if existing_collection is not None:
        raise ValueError(
            "This movie already exists in your collection."
        )

    new_collection = MovieCollection(
        user_id=current_user.id,
        movie_id=collection_data.movie_id,
        collection_type=collection_data.collection_type,
    )

    db.add(new_collection)

    try:
        db.commit()
        db.refresh(new_collection)

    except Exception:
        db.rollback()
        raise

    return new_collection


def get_user_collection(
    db: Session,
    current_user: User,
    collection_type: str | None = None,
):
    query = select(MovieCollection).where(
        MovieCollection.user_id == current_user.id
    )

    if collection_type is not None:
        query = query.where(
            MovieCollection.collection_type == collection_type
        )

    query = query.order_by(
        MovieCollection.created_at.desc()
    )

    return db.scalars(query).all()


def remove_from_collection(
    db: Session,
    current_user: User,
    movie_id: int,
    collection_type: str,
):
    collection_item = db.scalar(
        select(MovieCollection).where(
            MovieCollection.user_id == current_user.id,
            MovieCollection.movie_id == movie_id,
            MovieCollection.collection_type == collection_type,
        )
    )

    if collection_item is None:
        raise ValueError(
            "Movie not found in your collection."
        )

    try:
        db.delete(collection_item)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return True
