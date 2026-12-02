
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.app.api.dependencies.auth import get_current_user
from backend.app.db.database import get_db
from backend.app.models import User
from backend.app.schemas.rating import (
    MovieRatingCreate,
    MovieRatingUpdate,
    MovieRatingResponse,
)
from backend.app.services.rating_service import (
    create_movie_rating,
    get_user_ratings,
    get_movie_rating,
    update_movie_rating,
    delete_movie_rating,
)


router = APIRouter(
    prefix="/ratings",
    tags=["Movie Ratings & Reviews"],
)


# ==========================================
# VALIDATE MOVIE ID
# ==========================================

def validate_movie_id(
    request: Request,
    movie_id: int,
):

    service = request.app.state.recommendation_service

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service is not available.",
        )

    engine = service.get_engine()

    movie_exists = (
        engine.movies["movieId"] == movie_id
    ).any()

    if not movie_exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found.",
        )


# ==========================================
# CREATE MOVIE RATING AND REVIEW
# ==========================================

@router.post(
    "",
    response_model=MovieRatingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_rating(
    rating_data: MovieRatingCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    validate_movie_id(
        request=request,
        movie_id=rating_data.movie_id,
    )

    try:
        return create_movie_rating(
            db=db,
            current_user=current_user,
            rating_data=rating_data,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


# ==========================================
# GET ALL RATINGS BY CURRENT USER
# ==========================================

@router.get(
    "/me",
    response_model=list[MovieRatingResponse],
)
def get_my_ratings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return get_user_ratings(
        db=db,
        current_user=current_user,
    )


# ==========================================
# GET CURRENT USER'S RATING FOR A MOVIE
# ==========================================

@router.get(
    "/{movie_id}",
    response_model=MovieRatingResponse,
)
def get_rating(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    rating = get_movie_rating(
        db=db,
        current_user=current_user,
        movie_id=movie_id,
    )

    if rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You have not rated this movie yet.",
        )

    return rating


# ==========================================
# UPDATE CURRENT USER'S MOVIE RATING
# ==========================================

@router.put(
    "/{movie_id}",
    response_model=MovieRatingResponse,
)
def update_rating(
    movie_id: int,
    rating_data: MovieRatingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:
        return update_movie_rating(
            db=db,
            current_user=current_user,
            movie_id=movie_id,
            rating_data=rating_data,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
            if str(error) == "Rating not found for this movie."
            else status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ==========================================
# DELETE CURRENT USER'S MOVIE RATING
# ==========================================

@router.delete(
    "/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_rating(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:
        delete_movie_rating(
            db=db,
            current_user=current_user,
            movie_id=movie_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    return None
