
import pandas as pd

from recommendation.hybrid import HybridRecommender


# Load processed datasets
movies = pd.read_pickle(
    "data/processed/movies_processed.pkl"
)

ratings = pd.read_pickle(
    "data/processed/ratings_processed.pkl"
)

tags = pd.read_pickle(
    "data/processed/tags_content.pkl"
)

print("Datasets loaded successfully!")


# Initialize Hybrid Model
hybrid_model = HybridRecommender(
    movies=movies,
    tags=tags,
    collaborative_weight=0.5,
    popularity_weight=0.3,
    content_weight=0.2,
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2
)


# Train model
hybrid_model.fit(ratings)


# Generate recommendations
user_id = 1

recommendations = hybrid_model.recommend(
    user_id=user_id,
    top_n=10
)


print(f"\nHybrid Recommendations for User {user_id}:\n")

print(
    recommendations.to_string(index=False)
)
