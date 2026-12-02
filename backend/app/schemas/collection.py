
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


CollectionType = Literal[
    "watch_later",
    "favorite",
    "watched",
]


class CollectionCreate(BaseModel):

    movie_id: int = Field(gt=0)

    collection_type: CollectionType


class CollectionResponse(BaseModel):

    id: int
    movie_id: int
    collection_type: CollectionType

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class CollectionListResponse(BaseModel):

    total: int

    collection_type: CollectionType | None = None

    movies: list[dict]
