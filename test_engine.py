
from pathlib import Path

import pandas as pd

from recommendation.engine import RecommendationEngine


# ==========================================
# PROJECT PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent


# ==========================================
# LOAD DATASETS
# ==========================================

movies = pd.read_pickle(
    PROJECT_ROOT / "data/processed/movies_processed.pkl"
)

ratings = pd.read_pickle(
    PROJECT_ROOT / "data/processed/ratings_processed.pkl"
)

tags = pd.read_pickle(
    PROJECT_ROOT / "data/processed/tags_content.pkl"
)

print("Datasets loaded successfully!")


# ==========================================
# INITIALIZE ENGINE
# ==========================================

engine = RecommendationEngine(
    movies=movies,
    ratings=ratings,
    tags=tags,
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2
)


# ==========================================
# TRAIN ENGINE
# ==========================================

engine.fit()


# ==========================================
# CHECK MODEL STATUS
# ==========================================

print("\nMODEL STATUS")

print(engine.get_model_status())


# ==========================================
# TEST 1: PERSONALIZED RECOMMENDATIONS
# ==========================================

print("\n" + "=" * 60)
print("PERSONALIZED RECOMMENDATIONS - USER 1")
print("=" * 60)

user_recommendations = engine.recommend_for_user(
    user_id=1,
    top_n=10
)

print(user_recommendations.to_string(index=False))


# ==========================================
# TEST 2: POPULARITY RECOMMENDATIONS
# ==========================================

print("\n" + "=" * 60)
print("POPULAR MOVIES")
print("=" * 60)

popular_recommendations = engine.recommend_popular(
    top_n=10
)

print(popular_recommendations.to_string(index=False))


# ==========================================
# TEST 3: SIMILAR MOVIES
# Pulp Fiction = movieId 296
# ==========================================

print("\n" + "=" * 60)
print("SIMILAR MOVIES - PULP FICTION")
print("=" * 60)

similar_movies = engine.recommend_similar_movies(
    movie_id=296,
    top_n=10
)

print(similar_movies.to_string(index=False))


# ==========================================
# TEST 4: COLD-START USER
# ==========================================

print("\n" + "=" * 60)
print("COLD-START USER TEST")
print("=" * 60)

cold_start_recommendations = engine.recommend_for_user(
    user_id=9999,
    top_n=10
)

print(cold_start_recommendations.to_string(index=False))

print("\nAll engine tests completed!")
