
import pandas as pd

from recommendation.popularity import PopularityRecommender

# Load processed data
movies = pd.read_pickle(
    "data/processed/movies_processed.pkl"
)

ratings = pd.read_pickle(
    "data/processed/ratings_processed.pkl"
)

# Initialize recommender
recommender = PopularityRecommender(
    ratings=ratings,
    movies=movies
)

# Experiment 1: Minimum ratings = 20
recommender.fit(min_ratings=20)

print("\n========== MIN RATINGS = 20 ==========")
print(recommender.recommend(10).to_string(index=False))


# Experiment 2: Minimum ratings = 100
recommender.fit(min_ratings=100)

print("\n========== MIN RATINGS = 100 ==========")
print(recommender.recommend(10).to_string(index=False))
