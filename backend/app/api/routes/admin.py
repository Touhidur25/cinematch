
import math

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.app.api.dependencies.auth import require_admin
from backend.app.db.database import get_db
from backend.app.models import (
    User,
    MovieRating,
    MovieCollection,
)
from backend.app.schemas.admin import (
    UserStatusUpdate,
    AdminUserListResponse,
    AdminUserStatusResponse,
)
from backend.app.services.recommendation_service import (
    recommendation_service,
)
from backend.app.services.tmdb_service import tmdb_service


router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"],
)


# ==========================================
# DASHBOARD ANALYTICS
# ==========================================

@router.get("/dashboard")
def get_admin_dashboard(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Get overall platform analytics. Admin access only."""

    total_users = db.scalar(
        select(func.count(User.id))
    ) or 0

    active_users = db.scalar(
        select(func.count(User.id)).where(
            User.is_active.is_(True)
        )
    ) or 0

    engine = recommendation_service.get_engine()

    total_movies = int(
        engine.movies["movieId"].nunique()
    )

    total_ratings = db.scalar(
        select(func.count(MovieRating.id))
    ) or 0

    average_rating = db.scalar(
        select(func.avg(MovieRating.rating))
    )

    collection_counts = {}

    for collection_type in (
        "watch_later",
        "favorite",
        "watched",
    ):
        count = db.scalar(
            select(func.count(MovieCollection.id)).where(
                MovieCollection.collection_type == collection_type
            )
        ) or 0

        collection_counts[collection_type] = count

    total_collections = sum(
        collection_counts.values()
    )

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_movies": total_movies,
        "total_ratings": total_ratings,
        "average_rating": round(
            float(average_rating or 0),
            2,
        ),
        "total_collections": total_collections,
        "collections": collection_counts,
    }


# ==========================================
# POPULAR MOVIES
# ==========================================

@router.get("/popular-movies")
def get_admin_popular_movies(
    current_admin: User = Depends(require_admin),
    top_n: int = Query(default=10, ge=1, le=50),
):
    """Get most popular movies from MovieLens. Admin only."""

    engine = recommendation_service.get_engine()

    popular_movies = (
        engine.popularity_model.popular_movies
    )

    if popular_movies is None:
        return {
            "total": 0,
            "movies": [],
        }

    top_movies = popular_movies.head(top_n)

    movies = []

    for _, row in top_movies.iterrows():

        movie = {}

        for column, value in {
            "movie_id": row["movieId"],
            "title": row["clean_title"],
            "year": row["year"],
            "genres": row["genres"],
            "rating_count": row["rating_count"],
            "average_rating": row["average_rating"],
            "weighted_rating": row["weighted_rating"],
        }.items():

            if hasattr(value, "item"):
                value = value.item()

            if isinstance(value, float) and math.isnan(value):
                value = None

            movie[column] = value

        if movie["movie_id"] is not None:
            movie["movie_id"] = int(movie["movie_id"])

        if movie["rating_count"] is not None:
            movie["rating_count"] = int(movie["rating_count"])

        movies.append(movie)

    return {
        "total": len(movies),
        "movies": movies,
    }


# ==========================================
# MOST RATED MOVIES
# ==========================================

@router.get("/most-rated-movies")
def get_admin_most_rated_movies(
    current_admin: User = Depends(require_admin),
    top_n: int = Query(default=10, ge=1, le=50),
):
    """Get movies with the highest rating counts. Admin only."""

    engine = recommendation_service.get_engine()

    popular_movies = (
        engine.popularity_model.popular_movies
    )

    if popular_movies is None:
        return {
            "total": 0,
            "movies": [],
        }

    top_movies = (
        popular_movies
        .sort_values(
            by="rating_count",
            ascending=False,
        )
        .head(top_n)
    )

    movies = []

    for _, row in top_movies.iterrows():

        movie = {}

        for column, value in {
            "movie_id": row["movieId"],
            "title": row["clean_title"],
            "year": row["year"],
            "genres": row["genres"],
            "rating_count": row["rating_count"],
            "average_rating": row["average_rating"],
        }.items():

            if hasattr(value, "item"):
                value = value.item()

            if isinstance(value, float) and math.isnan(value):
                value = None

            movie[column] = value

        if movie["movie_id"] is not None:
            movie["movie_id"] = int(movie["movie_id"])

        if movie["rating_count"] is not None:
            movie["rating_count"] = int(movie["rating_count"])

        movies.append(movie)

    return {
        "total": len(movies),
        "movies": movies,
    }


# ==========================================
# RECENT REGISTERED USERS
# ==========================================

@router.get("/recent-users")
def get_admin_recent_users(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    limit: int = Query(default=10, ge=1, le=100),
):
    """Get recently registered users. Admin only."""

    users = db.scalars(
        select(User)
        .order_by(
            User.created_at.desc(),
            User.id.desc(),
        )
        .limit(limit)
    ).all()

    return {
        "total": len(users),
        "users": [
            {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "created_at": user.created_at,
                "is_active": user.is_active,
                "is_admin": user.is_admin,
            }
            for user in users
        ],
    }


# ==========================================
# RECENT RATINGS
# ==========================================

@router.get("/recent-ratings")
def get_admin_recent_ratings(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    limit: int = Query(default=10, ge=1, le=100),
):
    """Get recently submitted ratings. Admin only."""

    engine = recommendation_service.get_engine()

    movie_lookup = (
        engine.movies
        .set_index("movieId")
        .to_dict("index")
    )

    rating_records = db.execute(
        select(
            MovieRating,
            User.full_name,
            User.email,
        )
        .join(
            User,
            User.id == MovieRating.user_id,
        )
        .order_by(
            MovieRating.created_at.desc(),
            MovieRating.id.desc(),
        )
        .limit(limit)
    ).all()

    ratings = []

    for rating, full_name, email in rating_records:

        movie_data = movie_lookup.get(
            rating.movie_id,
            {},
        )

        movie_title = movie_data.get(
            "clean_title",
            "Unknown movie",
        )

        if hasattr(movie_title, "item"):
            movie_title = movie_title.item()

        if isinstance(movie_title, float) and math.isnan(movie_title):
            movie_title = "Unknown movie"

        ratings.append({
            "id": rating.id,
            "user": {
                "id": rating.user_id,
                "full_name": full_name,
                "email": email,
            },
            "movie": {
                "movie_id": rating.movie_id,
                "title": movie_title,
            },
            "rating": float(rating.rating),
            "review": rating.review,
            "created_at": rating.created_at,
        })

    return {
        "total": len(ratings),
        "ratings": ratings,
    }


# ==========================================
# GLOBAL MOVIE COLLECTIONS
# ==========================================

@router.get("/collections/{collection_type}")
async def get_admin_global_collections(
    collection_type: str,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """
    Get all users' movies in a specific collection.
    Admin access only.
    """

    allowed_types = {
        "watch_later",
        "favorite",
        "watched",
    }

    if collection_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid collection type.",
        )

    engine = recommendation_service.get_engine()

    # Total collection entries
    total = db.scalar(
        select(func.count(MovieCollection.id))
        .where(
            MovieCollection.collection_type == collection_type
        )
    ) or 0

    # Fetch collection entries with user information
    collection_records = db.execute(
        select(
            MovieCollection,
            User.id,
            User.full_name,
            User.email,
        )
        .join(
            User,
            User.id == MovieCollection.user_id,
        )
        .where(
            MovieCollection.collection_type == collection_type
        )
        .order_by(
            MovieCollection.created_at.desc(),
            MovieCollection.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    ).all()

    movie_lookup = (
        engine.movies
        .set_index("movieId")
        .to_dict("index")
    )

    movies = []

    for item, user_id, full_name, email in collection_records:

        movie_data = movie_lookup.get(
            item.movie_id
        )

        if movie_data is None:
            continue

        title = movie_data.get(
            "clean_title",
            "Unknown movie",
        )

        year = movie_data.get("year")
        genres = movie_data.get("genres")
        tmdb_id = movie_data.get("tmdbId")

        if hasattr(title, "item"):
            title = title.item()

        if hasattr(year, "item"):
            year = year.item()

        if hasattr(genres, "item"):
            genres = genres.item()

        if hasattr(tmdb_id, "item"):
            tmdb_id = tmdb_id.item()

        if isinstance(year, float) and math.isnan(year):
            year = None

        if isinstance(tmdb_id, float) and math.isnan(tmdb_id):
            tmdb_id = None

        movies.append({
            "collection_id": item.id,
            "movie_id": item.movie_id,
            "title": title,
            "year": year,
            "genres": genres,
            "collection_type": item.collection_type,
            "created_at": item.created_at,
            "user": {
                "id": user_id,
                "full_name": full_name,
                "email": email,
            },
            "poster_url": None,
        })

    # Add TMDB poster URLs
    tmdb_ids = [
        movie_data.get("tmdbId")
        for movie_data in [
            movie_lookup.get(item.movie_id, {})
            for item, _, _, _ in collection_records
        ]
        if movie_data.get("tmdbId") is not None
    ]

    poster_urls = await tmdb_service.get_poster_urls(
        tmdb_ids
    )

    for movie in movies:
        original_tmdb_id = movie_lookup[
            movie["movie_id"]
        ].get("tmdbId")

        if original_tmdb_id is not None:
            if hasattr(original_tmdb_id, "item"):
                original_tmdb_id = original_tmdb_id.item()

            if original_tmdb_id is not None:
                movie["poster_url"] = poster_urls.get(
                    int(original_tmdb_id)
                )

    return {
        "total": total,
        "collection_type": collection_type,
        "limit": limit,
        "offset": offset,
        "movies": movies,
    }


# ==========================================
# USER MANAGEMENT
# ==========================================

@router.get(
    "/users",
    response_model=AdminUserListResponse,
)
def get_admin_users(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    search: str | None = Query(default=None, min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Get users with optional name/email search."""

    query = select(User)

    if search:
        search_term = f"%{search.strip()}%"

        query = query.where(
            or_(
                User.full_name.ilike(search_term),
                User.email.ilike(search_term),
            )
        )

    total = db.scalar(
        select(func.count()).select_from(
            query.subquery()
        )
    ) or 0

    users = db.scalars(
        query
        .order_by(
            User.created_at.desc(),
            User.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    ).all()

    return {
        "total": total,
        "users": [
            {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "is_active": user.is_active,
                "is_admin": user.is_admin,
                "created_at": user.created_at,
            }
            for user in users
        ],
    }


# ==========================================
# ACTIVATE / DEACTIVATE USER
# ==========================================

@router.patch(
    "/users/{user_id}/status",
    response_model=AdminUserStatusResponse,
)
def update_admin_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Activate or deactivate a normal user. Admin only."""

    user = db.scalar(
        select(User).where(
            User.id == user_id
        )
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot change your own account status",
        )

    if user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account status cannot be changed through this endpoint",
        )

    user.is_active = status_data.is_active

    db.commit()
    db.refresh(user)

    return {
        "message": (
            "User activated successfully"
            if user.is_active
            else "User deactivated successfully"
        ),
        "user_id": user.id,
        "is_active": user.is_active,
    }
