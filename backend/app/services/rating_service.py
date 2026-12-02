
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import MovieRating, User
from backend.app.schemas.rating import (
    MovieRatingCreate,
    MovieRatingUpdate,
)


# ==========================================
# CREATE MOVIE RATING
# ==========================================

def create_movie_rating(
    db: Session,
    current_user: User,
    rating_data: MovieRatingCreate,
):

    # Check whether user already rated this movie
    existing_rating = db.scalar(
        select(MovieRating).where(
            MovieRating.user_id == current_user.id,
            MovieRating.movie_id == rating_data.movie_id,
        )
    )

    if existing_rating is not None:
        raise ValueError(
            "You have already rated this movie. "
            "Please update your existing rating."
        )

    new_rating = MovieRating(
        user_id=current_user.id,
        movie_id=rating_data.movie_id,
        rating=rating_data.rating,
        review=rating_data.review,
    )

    db.add(new_rating)

    try:
        db.commit()
        db.refresh(new_rating)

    except Exception:
        db.rollback()
        raise

    return new_rating


# ==========================================
# GET CURRENT USER'S RATINGS
# ==========================================

def get_user_ratings(
    db: Session,
    current_user: User,
):

    return db.scalars(
        select(MovieRating)
        .where(
            MovieRating.user_id == current_user.id
        )
        .order_by(MovieRating.created_at.desc())
    ).all()


# ==========================================
# GET RATING FOR A SPECIFIC MOVIE
# ==========================================

def get_movie_rating(
    db: Session,
    current_user: User,
    movie_id: int,
):

    return db.scalar(
        select(MovieRating).where(
            MovieRating.user_id == current_user.id,
            MovieRating.movie_id == movie_id,
        )
    )


# ==========================================
# UPDATE MOVIE RATING
# ==========================================

def update_movie_rating(
    db: Session,
    current_user: User,
    movie_id: int,
    rating_data: MovieRatingUpdate,
):

    existing_rating = get_movie_rating(
        db=db,
        current_user=current_user,
        movie_id=movie_id,
    )

    if existing_rating is None:
        raise ValueError(
            "Rating not found for this movie."
        )

    update_data = rating_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise ValueError(
            "At least one field must be provided."
        )

    for field, value in update_data.items():
        setattr(existing_rating, field, value)

    try:
        db.commit()
        db.refresh(existing_rating)

    except Exception:
        db.rollback()
        raise

    return existing_rating


# ==========================================
# DELETE MOVIE RATING
# ==========================================

def delete_movie_rating(
    db: Session,
    current_user: User,
    movie_id: int,
):

    existing_rating = get_movie_rating(
        db=db,
        current_user=current_user,
        movie_id=movie_id,
    )

    if existing_rating is None:
        raise ValueError(
            "Rating not found for this movie."
        )

    try:
        db.delete(existing_rating)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return True
