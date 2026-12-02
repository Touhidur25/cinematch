
import pandas as pd

from fastapi import APIRouter, HTTPException, Query, Request

from backend.app.schemas.recommendation import (
    MovieCatalogItem,
    MovieDetails,
    MovieListResponse,
)
from backend.app.services.tmdb_service import tmdb_service


router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)


# ==========================================
# GET RECOMMENDATION SERVICE
# ==========================================

def get_recommendation_service(request: Request):

    service = request.app.state.recommendation_service

    if service is None:
        raise HTTPException(
            status_code=503,
            detail="Recommendation service is not available."
        )

    return service


# ==========================================
# SERIALIZE MOVIE DATA
# ==========================================

def serialize_movies(dataframe):

    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None
    )

    records = dataframe.to_dict(orient="records")

    cleaned_records = []

    for record in records:

        cleaned_record = {}

        for key, value in record.items():

            if hasattr(value, "item"):
                value = value.item()

            cleaned_record[key] = value

        cleaned_records.append(cleaned_record)

    return cleaned_records


# ==========================================
# ADD TMDB POSTER URLS
# ==========================================

async def add_poster_urls(records):

    tmdb_ids = [
        record.get("tmdbId")
        for record in records
    ]

    poster_urls = await tmdb_service.get_poster_urls(
        tmdb_ids
    )

    for record in records:

        tmdb_id = record.get("tmdbId")

        record["poster_url"] = (
            poster_urls.get(int(tmdb_id))
            if tmdb_id is not None
            else None
        )

    return records


# ==========================================
# GET ALL MOVIES WITH SEARCH AND FILTERS
# ==========================================

@router.get(
    "",
    response_model=MovieListResponse
)
async def get_movies(
    request: Request,
    q: str | None = Query(default=None, min_length=1),
    genre: str | None = Query(default=None),
    year: int | None = Query(default=None, ge=1870, le=2100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):

    service = get_recommendation_service(request)
    engine = service.get_engine()

    movies = engine.movies.copy()

    if q:
        movies = movies[
            movies["clean_title"].str.contains(
                q.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    if genre:
        movies = movies[
            movies["genres"].str.contains(
                genre.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    if year is not None:
        movies = movies[
            movies["year"] == year
        ]

    total = len(movies)

    movies = movies.iloc[
        offset:offset + limit
    ]

    records = serialize_movies(movies)

    records = await add_poster_urls(records)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "movies": records
    }


# ==========================================
# SEARCH MOVIES
# ==========================================

@router.get(
    "/search",
    response_model=MovieListResponse
)
async def search_movies(
    request: Request,
    q: str = Query(min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):

    service = get_recommendation_service(request)
    engine = service.get_engine()

    movies = engine.movies.copy()

    movies = movies[
        movies["clean_title"].str.contains(
            q.strip(),
            case=False,
            regex=False,
            na=False
        )
    ]

    total = len(movies)

    movies = movies.iloc[
        offset:offset + limit
    ]

    records = serialize_movies(movies)

    records = await add_poster_urls(records)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "movies": records
    }


# ==========================================
# GET COMPLETE MOVIE DETAILS
# ==========================================

@router.get(
    "/{movie_id}",
    response_model=MovieDetails
)
async def get_movie_details(
    movie_id: int,
    request: Request,
):

    service = get_recommendation_service(request)
    engine = service.get_engine()

    movies = engine.movies

    movie = movies[
        movies["movieId"] == movie_id
    ]

    if movie.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Movie with ID {movie_id} not found."
        )

    records = serialize_movies(movie)

    movie_data = records[0]

    tmdb_id = movie_data.get("tmdbId")

    movie_data["poster_url"] = None

    movie_data["tmdb_id"] = (
        int(tmdb_id)
        if tmdb_id is not None
        else None
    )

    tmdb_details = await tmdb_service.fetch_movie_details(
        tmdb_id
    )

    if tmdb_details:

        movie_data.update(tmdb_details)

    return movie_data
