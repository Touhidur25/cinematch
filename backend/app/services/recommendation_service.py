
import joblib
import pandas as pd

from pathlib import Path

from backend.app.core.config import settings
from recommendation.engine import RecommendationEngine


# ==========================================
# MODEL PERSISTENCE CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_CACHE_DIR = PROJECT_ROOT / "artifacts"
MODEL_CACHE_PATH = MODEL_CACHE_DIR / "recommendation_engine.joblib"

# Increase this version whenever recommendation algorithms
# or their training logic change.
MODEL_VERSION = "1"

MODEL_CONFIG = {
    "k_neighbors": 50,
    "shrinkage": 10.0,
    "similarity_shrinkage": 20.0,
    "min_co_raters": 2,
    "min_popularity_ratings": 20,
}


class RecommendationService:

    def __init__(self):
        self.engine = None

    # ==========================================
    # DATASET VALIDATION
    # ==========================================

    def get_dataset_paths(self):

        return {
            "movies": settings.movies_path,
            "ratings": settings.ratings_path,
            "tags": settings.tags_path,
            "links": settings.links_path,
        }

    def validate_datasets(self):

        dataset_paths = self.get_dataset_paths()

        for name, path in dataset_paths.items():

            if not path.exists():
                raise FileNotFoundError(
                    f"{name} dataset not found: {path}"
                )

        return dataset_paths

    # ==========================================
    # CACHE FINGERPRINT
    # ==========================================

    def get_cache_signature(self, dataset_paths):

        dataset_info = {}

        for name, path in dataset_paths.items():

            stat = path.stat()

            dataset_info[name] = {
                "path": str(path.resolve()),
                "size": stat.st_size,
                "modified": stat.st_mtime_ns,
            }

        return {
            "model_version": MODEL_VERSION,
            "model_config": MODEL_CONFIG,
            "datasets": dataset_info,
        }

    # ==========================================
    # LOAD DATASETS
    # ==========================================

    def load_datasets(self, dataset_paths):

        print("\nLoading recommendation datasets...")

        movies = pd.read_pickle(dataset_paths["movies"])
        ratings = pd.read_pickle(dataset_paths["ratings"])
        tags = pd.read_pickle(dataset_paths["tags"])
        links = pd.read_csv(dataset_paths["links"])

        links["tmdbId"] = pd.to_numeric(
            links["tmdbId"],
            errors="coerce"
        ).astype("Int64")

        movies = movies.merge(
            links[["movieId", "tmdbId"]],
            on="movieId",
            how="left"
        )

        print("Datasets loaded successfully!")
        print(f"Movies: {len(movies)}")
        print(f"Ratings: {len(ratings)}")
        print(f"Tags: {len(tags)}")
        print(
            f"Movies with TMDB ID: {movies['tmdbId'].notna().sum()}"
        )

        return movies, ratings, tags

    # ==========================================
    # TRAIN RECOMMENDATION ENGINE
    # ==========================================

    def train_engine(self, movies, ratings, tags):

        print("\nTraining recommendation models...")

        engine = RecommendationEngine(
            movies=movies,
            ratings=ratings,
            tags=tags,
            **MODEL_CONFIG,
        )

        engine.fit()

        print("\nRecommendation models trained successfully!")

        return engine

    # ==========================================
    # SAVE TRAINED MODEL
    # ==========================================

    def save_engine(self, engine, signature):

        MODEL_CACHE_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        cache_data = {
            "signature": signature,
            "engine": engine,
        }

        temporary_path = MODEL_CACHE_PATH.with_suffix(
            ".tmp"
        )

        joblib.dump(
            cache_data,
            temporary_path,
            compress=3,
        )

        # Replace cache atomically after successful save
        temporary_path.replace(MODEL_CACHE_PATH)

        print(
            f"\nRecommendation model saved: {MODEL_CACHE_PATH}"
        )

    # ==========================================
    # LOAD TRAINED MODEL
    # ==========================================

    def load_cached_engine(self, expected_signature):

        if not MODEL_CACHE_PATH.exists():
            print("\nNo saved recommendation model found.")
            return None

        print("\nChecking saved recommendation model...")

        try:

            cache_data = joblib.load(MODEL_CACHE_PATH)

            if not isinstance(cache_data, dict):
                raise ValueError("Invalid model cache format.")

            if cache_data.get("signature") != expected_signature:

                print(
                    "Saved model is outdated. Retraining required."
                )

                return None

            engine = cache_data.get("engine")

            if not isinstance(engine, RecommendationEngine):
                raise ValueError("Invalid recommendation engine.")

            if not engine.is_fitted:
                raise ValueError("Saved recommendation engine is not fitted.")

            print("\nSaved recommendation model loaded successfully!")
            print("Skipping model training.")

            return engine

        except Exception as error:

            print(
                f"\nCould not load saved model: {error}"
            )

            print("A fresh model will be trained.")

            return None

    # ==========================================
    # INITIALIZE RECOMMENDATION SERVICE
    # ==========================================

    def load_engine(self, force_retrain=False):

        dataset_paths = self.validate_datasets()

        signature = self.get_cache_signature(
            dataset_paths
        )

        # Try loading existing model first
        if not force_retrain:

            cached_engine = self.load_cached_engine(
                signature
            )

            if cached_engine is not None:

                self.engine = cached_engine

                print("\nRecommendation Service is ready!")

                return self.engine

        else:

            print("\nManual model retraining requested.")

        # Cache unavailable, outdated, or force retraining
        movies, ratings, tags = self.load_datasets(
            dataset_paths
        )

        self.engine = self.train_engine(
            movies,
            ratings,
            tags
        )

        self.save_engine(
            self.engine,
            signature
        )

        print("\nRecommendation Service is ready!")

        return self.engine

    # ==========================================
    # GET INITIALIZED ENGINE
    # ==========================================

    def get_engine(self):

        if self.engine is None:
            raise RuntimeError(
                "Recommendation engine is not initialized."
            )

        return self.engine

    # ==========================================
    # MODEL STATUS
    # ==========================================

    def get_status(self):

        if self.engine is None:
            return {
                "initialized": False,
                "models": None
            }

        return {
            "initialized": True,
            "models": self.engine.get_model_status()
        }


recommendation_service = RecommendationService()
