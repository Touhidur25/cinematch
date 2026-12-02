
import pandas as pd

from recommendation.collaborative import (
    ItemBasedCollaborativeRecommender
)


# Load datasets
movies = pd.read_pickle(
    "data/processed/movies_processed.pkl"
)

ratings = pd.read_pickle(
    "data/processed/ratings_processed.pkl"
)

# Train model
recommender = ItemBasedCollaborativeRecommender(
    k_neighbors=50
)

recommender.fit(ratings, movies)

user_id = 1

user_ratings = ratings[
    ratings["userId"] == user_id
]

user_mean = recommender.user_means[user_id]

print("\n========== USER RATING STATISTICS ==========")

print("User ID:", user_id)
print("Total ratings:", len(user_ratings))
print("Average rating:", round(user_mean, 4))
print("Minimum rating:", user_ratings["rating"].min())
print("Maximum rating:", user_ratings["rating"].max())

print("\nRating distribution:")

print(
    user_ratings["rating"]
    .value_counts()
    .sort_index()
)

print("\n========== RATING DEVIATION ==========")

user_ratings = user_ratings.copy()

user_ratings["rating_deviation"] = (
    user_ratings["rating"] - user_mean
)

print(
    user_ratings["rating_deviation"]
    .describe()
)

print("\n========== RECOMMENDATION DETAILS ==========")

recommendations = recommender.recommend(
    user_id=user_id,
    top_n=10,
    ratings=ratings
)

print(
    recommendations.to_string(index=False)
)
