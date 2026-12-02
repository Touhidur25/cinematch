
import pandas as pd

from typing import Literal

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

from backend.app.schemas.collection import (
    CollectionCreate,
    CollectionResponse,
    CollectionListResponse,
)

from backend.app.services.collection_service import (
    add_to_collection,
    get_user_collection,
    remove_from_collection,
)

from backend.app.services.tmdb_service import tmdb_service


router = APIRouter(
    prefix="/collections",
    tags=["Movie Collections"],
)


CollectionType = Literal[
    "watch_later",
    "favorite",
    "watched",
]


# ==========================================
# GET RECOMMENDATION SERVICE
# ==========================================

def get_recommendation_service(request: Request):

    service = request.app.state.recommendation_service

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service is not available.",
        )

    return service


# ==========================================
# VALIDATE MOVIE ID
# ==========================================

def validate_movie_id(
    request: Request,
    movie_id: int,
):

    service = get_recommendation_service(request)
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
# SERIALIZE MOVIE DATA
# ==========================================

def serialize_movies(dataframe):

    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None,
    )

    records = dataframe.to_dict(
        orient="records"
    )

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
# ADD POSTER URLS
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
# BUILD COLLECTION MOVIE RESPONSE
# ==========================================

async def build_collection_response(
    collection_items,
    engine,
):

    records = []

    for item in collection_items:

        movie = engine.movies[
            engine.movies["movieId"] == item.movie_id
        ]

        if movie.empty:
            continue

        movie_record = serialize_movies(movie)[0]

        movie_record["collection_id"] = item.id
        movie_record["collection_type"] = item.collection_type
        movie_record["created_at"] = item.created_at
        movie_record["updated_at"] = item.updated_at

        records.append(movie_record)

    records = await add_poster_urls(records)

    return records


# ==========================================
# ADD MOVIE TO COLLECTION
# ==========================================

@router.post(
    "",
    response_model=CollectionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_collection_item(
    collection_data: CollectionCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    validate_movie_id(
        request=request,
        movie_id=collection_data.movie_id,
    )

    try:

        return add_to_collection(
            db=db,
            current_user=current_user,
            collection_data=collection_data,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


# ==========================================
# GET ALL USER COLLECTIONS
# ==========================================

@router.get(
    "",
    response_model=CollectionListResponse,
)
async def get_my_collections(
    request: Request,
    collection_type: CollectionType | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    service = get_recommendation_service(request)
    engine = service.get_engine()

    collection_items = get_user_collection(
        db=db,
        current_user=current_user,
        collection_type=collection_type,
    )

    records = await build_collection_response(
        collection_items=collection_items,
        engine=engine,
    )

    return {
        "total": len(records),
        "collection_type": collection_type,
        "movies": records,
    }


# ==========================================
# GET SPECIFIC COLLECTION
# ==========================================

@router.get(
    "/{collection_type}",
    response_model=CollectionListResponse,
)
async def get_specific_collection(
    collection_type: CollectionType,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    service = get_recommendation_service(request)
    engine = service.get_engine()

    collection_items = get_user_collection(
        db=db,
        current_user=current_user,
        collection_type=collection_type,
    )

    records = await build_collection_response(
        collection_items=collection_items,
        engine=engine,
    )

    return {
        "total": len(records),
        "collection_type": collection_type,
        "movies": records,
    }


# ==========================================
# REMOVE MOVIE FROM COLLECTION
# ==========================================

@router.delete(
    "/{collection_type}/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_collection_item(
    collection_type: CollectionType,
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:

        remove_from_collection(
            db=db,
            current_user=current_user,
            movie_id=movie_id,
            collection_type=collection_type,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    return None
