
from pydantic import BaseModel


# ==========================================
# COMMON MOVIE FIELDS
# ==========================================

class MovieBase(BaseModel):

    movieId: int
    clean_title: str
    year: int | None = None
    genres: str
    poster_url: str | None = None


# ==========================================
# MOVIE DETAILS
# ==========================================

class MovieDetails(MovieBase):

    tmdb_id: int | None = None
    overview: str | None = None
    tagline: str | None = None

    release_date: str | None = None
    runtime: int | None = None

    vote_average: float | None = None
    vote_count: int | None = None

    original_language: str | None = None
    status: str | None = None

    backdrop_url: str | None = None
    tmdb_genres: list[str] = []


# ==========================================
# PERSONALIZED RECOMMENDATION
# ==========================================

class MovieRecommendation(MovieBase):

    recommendation_score: float
    recommendation_source: str


class UserRecommendationResponse(BaseModel):

    user_id: int
    total: int
    recommendations: list[MovieRecommendation]


# ==========================================
# POPULAR MOVIES
# ==========================================

class PopularMovie(MovieBase):

    recommendation_score: float
    recommendation_source: str
    rating_count: int
    average_rating: float


class PopularMoviesResponse(BaseModel):

    total: int
    movies: list[PopularMovie]


# ==========================================
# SIMILAR MOVIES
# ==========================================

class SimilarMovie(MovieBase):

    similarity_score: float
    recommendation_source: str


class SimilarMoviesResponse(BaseModel):

    movie_id: int
    total: int
    similar_movies: list[SimilarMovie]


# ==========================================
# MOVIE CATALOG
# ==========================================

class MovieCatalogItem(MovieBase):
    pass


class MovieListResponse(BaseModel):

    total: int
    limit: int
    offset: int
    movies: list[MovieCatalogItem]
