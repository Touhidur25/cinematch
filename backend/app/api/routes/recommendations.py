
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    status,
)
from sqlalchemy.orm import Session

from backend.app.api.dependencies.auth import get_current_user
from backend.app.db.database import get_db
from backend.app.models import User

from backend.app.schemas.recommendation import (
    UserRecommendationResponse,
    PopularMoviesResponse,
    SimilarMoviesResponse,
)

from backend.app.services.rating_service import get_user_ratings
from backend.app.services.tmdb_service import tmdb_service


router = APIRouter(
    tags=["Recommendations"]
)


# ==========================================
# GET RECOMMENDATION SERVICE
# ==========================================

def get_recommendation_service(request: Request):

    service = request.app.state.recommendation_service

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service is not available."
        )

    return service


# ==========================================
# ADD TMDB POSTERS TO MOVIES
# ==========================================

async def add_poster_urls(records, engine):

    if not records:
        return records

    movie_lookup = (
        engine.movies[
            ["movieId", "tmdbId"]
        ]
        .dropna(subset=["tmdbId"])
        .set_index("movieId")["tmdbId"]
        .to_dict()
    )

    tmdb_ids = []

    for record in records:

        movie_id = int(record["movieId"])
        tmdb_id = movie_lookup.get(movie_id)

        if tmdb_id is not None:
            tmdb_ids.append(int(tmdb_id))

    poster_urls = await tmdb_service.get_poster_urls(
        tmdb_ids
    )

    for record in records:

        movie_id = int(record["movieId"])
        tmdb_id = movie_lookup.get(movie_id)

        record["poster_url"] = (
            poster_urls.get(int(tmdb_id))
            if tmdb_id is not None
            else None
        )

    return records


# ==========================================
# REGISTERED USER RECOMMENDATIONS
# ==========================================

@router.get(
    "/recommendations/me",
    response_model=UserRecommendationResponse
)
async def get_my_recommendations(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    top_n: int = Query(default=10, ge=1, le=50)
):

    service = get_recommendation_service(request)

    try:

        engine = service.get_engine()

        # Get only the logged-in user's ratings from MySQL
        ratings = get_user_ratings(
            db=db,
            current_user=current_user
        )

        # Convert database ratings into model input
        user_ratings = [
            (rating.movie_id, rating.rating)
            for rating in ratings
        ]

        # Generate personalized recommendations
        recommendations = engine.recommend_for_rated_movies(
            user_ratings=user_ratings,
            top_n=top_n
        )

        records = recommendations.to_dict(
            orient="records"
        )

        # Add movie poster URLs
        records = await add_poster_urls(
            records,
            engine
        )

        return {
            "user_id": current_user.id,
            "total": len(records),
            "recommendations": records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )


# ==========================================
# MOVIELENS USER RECOMMENDATIONS
# ==========================================

@router.get(
    "/recommendations/{user_id}",
    response_model=UserRecommendationResponse
)
async def get_user_recommendations(
    user_id: int,
    request: Request,
    top_n: int = Query(default=10, ge=1, le=50)
):

    service = get_recommendation_service(request)

    try:

        engine = service.get_engine()

        recommendations = engine.recommend_for_user(
            user_id=user_id,
            top_n=top_n
        )

        records = recommendations.to_dict(
            orient="records"
        )

        records = await add_poster_urls(
            records,
            engine
        )

        return {
            "user_id": user_id,
            "total": len(records),
            "recommendations": records
        }

    except RuntimeError as error:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )


# ==========================================
# POPULAR MOVIES
# ==========================================

@router.get(
    "/movies/popular",
    response_model=PopularMoviesResponse
)
async def get_popular_movies(
    request: Request,
    top_n: int = Query(default=10, ge=1, le=50)
):

    service = get_recommendation_service(request)

    try:

        engine = service.get_engine()

        recommendations = engine.recommend_popular(
            top_n=top_n
        )

        records = recommendations.to_dict(
            orient="records"
        )

        records = await add_poster_urls(
            records,
            engine
        )

        return {
            "total": len(records),
            "movies": records
        }

    except RuntimeError as error:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )


# ==========================================
# SIMILAR MOVIES
# ==========================================

@router.get(
    "/movies/{movie_id}/similar",
    response_model=SimilarMoviesResponse
)
async def get_similar_movies(
    movie_id: int,
    request: Request,
    top_n: int = Query(default=10, ge=1, le=50)
):

    service = get_recommendation_service(request)

    try:

        engine = service.get_engine()

        recommendations = engine.recommend_similar_movies(
            movie_id=movie_id,
            top_n=top_n
        )

        records = recommendations.to_dict(
            orient="records"
        )

        records = await add_poster_urls(
            records,
            engine
        )

        return {
            "movie_id": movie_id,
            "total": len(records),
            "similar_movies": records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )
