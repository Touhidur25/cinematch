
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):

    app_name: str = "Movie Recommendation API"
    app_version: str = "1.0.0"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Dataset Paths
    movies_path: Path = PROJECT_ROOT / "data/processed/movies_processed.pkl"
    ratings_path: Path = PROJECT_ROOT / "data/processed/ratings_processed.pkl"
    tags_path: Path = PROJECT_ROOT / "data/processed/tags_content.pkl"
    links_path: Path = PROJECT_ROOT / "data/raw/links.csv"

    # TMDB Configuration
    tmdb_read_access_token: str | None = None
    tmdb_image_base_url: str = "https://image.tmdb.org/t/p/w500"

    # MySQL Database Configuration
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "cinematch_db"
    db_user: str = "cinematch_user"
    db_password: SecretStr

    # JWT Configuration
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
