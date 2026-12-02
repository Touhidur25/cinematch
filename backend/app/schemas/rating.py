
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


# ==========================================
# CREATE MOVIE RATING
# ==========================================

class MovieRatingCreate(BaseModel):

    movie_id: int = Field(
        gt=0,
        description="MovieLens movie ID",
    )

    rating: float = Field(
        ge=1.0,
        le=5.0,
        description="Movie rating between 1 and 5",
    )

    review: str | None = Field(
        default=None,
        max_length=5000,
    )

    @field_validator("review")
    @classmethod
    def clean_review(cls, value):

        if value is None:
            return None

        value = value.strip()

        return value if value else None


# ==========================================
# UPDATE MOVIE RATING
# ==========================================

class MovieRatingUpdate(BaseModel):

    rating: float | None = Field(
        default=None,
        ge=1.0,
        le=5.0,
    )

    review: str | None = Field(
        default=None,
        max_length=5000,
    )

    @field_validator("review")
    @classmethod
    def clean_review(cls, value):

        if value is None:
            return None

        value = value.strip()

        return value if value else None


# ==========================================
# MOVIE RATING RESPONSE
# ==========================================

class MovieRatingResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    user_id: int
    movie_id: int
    rating: float
    review: str | None

    created_at: datetime
    updated_at: datetime
