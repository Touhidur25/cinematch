
import pandas as pd

from recommendation.collaborative import (
    ItemBasedCollaborativeRecommender
)


# Load processed datasets
movies = pd.read_pickle(
    "data/processed/movies_processed.pkl"
)

ratings = pd.read_pickle(
    "data/processed/ratings_processed.pkl"
)

print("Datasets loaded successfully!")


# Train collaborative filtering model
recommender = ItemBasedCollaborativeRecommender(
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2
)

recommender.fit(
    ratings=ratings,
    movies=movies
)

print("Item-Based Collaborative Filtering trained successfully!")


# Select a user
user_id = 1

# Generate recommendations
recommendations = recommender.recommend(
    user_id=user_id,
    top_n=10,
    ratings=ratings
)

pd.set_option("display.precision", 10)

print(f"\nRecommendations for User {user_id}:\n")

print(recommendations.to_string(index=False))


# Show user's previous ratings
user_history = ratings[
    ratings["userId"] == user_id
].merge(
    movies[["movieId", "clean_title"]],
    on="movieId",
    how="left"
)

print("\nUser's Previous Ratings:\n")

print(
    user_history[
        ["clean_title", "rating"]
    ].sort_values(
        "rating",
        ascending=False
    ).head(10).to_string(index=False)
)
