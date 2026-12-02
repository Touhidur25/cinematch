
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split


# ==========================================
# 1. PROJECT IMPORT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from recommendation.content_based import ContentBasedRecommender


# ==========================================
# 2. LOAD DATASETS
# ==========================================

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


# ==========================================
# 3. TRAIN CONTENT-BASED MODEL
# ==========================================

recommender = ContentBasedRecommender(
    movies=movies,
    tags=tags,
    genre_weight=0.7,
    tag_weight=0.3
)

recommender.fit()

print("Content-Based Model trained successfully!")


# ==========================================
# 4. EVALUATION METRICS
# ==========================================

def precision_at_k(recommended, relevant, k=10):

    hits = len(
        set(recommended[:k]) & relevant
    )

    return hits / k


def recall_at_k(recommended, relevant, k=10):

    hits = len(
        set(recommended[:k]) & relevant
    )

    if not relevant:
        return 0.0

    return hits / len(relevant)


def ndcg_at_k(recommended, relevant, k=10):

    recommended = recommended[:k]

    dcg = sum(
        1 / np.log2(position + 2)
        for position, movie_id in enumerate(recommended)
        if movie_id in relevant
    )

    ideal_hits = min(len(relevant), k)

    idcg = sum(
        1 / np.log2(position + 2)
        for position in range(ideal_hits)
    )

    if idcg == 0:
        return 0.0

    return dcg / idcg


# ==========================================
# 5. PREPARE MOVIE INDEX
# ==========================================

movie_to_index = {
    movie_id: index
    for index, movie_id in enumerate(
        recommender.movies["movieId"]
    )
}


# ==========================================
# 6. CREATE TRAIN/TEST SPLITS
# ==========================================

user_splits = []
all_train_data = []

for user_id, user_ratings in ratings.groupby("userId"):

    if len(user_ratings) < 5:
        continue

    train_data, test_data = train_test_split(
        user_ratings,
        test_size=0.2,
        random_state=42
    )

    # Movies liked by user in training data
    liked_movies = train_data[
        train_data["rating"] >= 4.0
    ]["movieId"].tolist()

    # Relevant movies in test data
    relevant_movies = set(
        test_data[
            test_data["rating"] >= 4.0
        ]["movieId"].tolist()
    )

    if not liked_movies or not relevant_movies:
        continue

    user_splits.append({
        "userId": user_id,
        "train": train_data,
        "liked_movies": liked_movies,
        "relevant_movies": relevant_movies
    })

    all_train_data.append(train_data)


# Combine all training ratings
all_train = pd.concat(
    all_train_data,
    ignore_index=True
)

print("\nEvaluation users:", len(user_splits))


# ==========================================
# 7. BUILD POPULARITY BASELINE
# ==========================================

movie_stats = (
    all_train
    .groupby("movieId")["rating"]
    .agg(["count", "mean"])
    .reset_index()
)

movie_stats.columns = [
    "movieId",
    "rating_count",
    "average_rating"
]

global_average = all_train["rating"].mean()

m = 20

movie_stats["weighted_rating"] = (
    (movie_stats["rating_count"] /
     (movie_stats["rating_count"] + m))
    * movie_stats["average_rating"]
    +
    (m /
     (movie_stats["rating_count"] + m))
    * global_average
)

popularity_map = movie_stats.set_index(
    "movieId"
)["weighted_rating"].to_dict()

# Movies without training ratings get global average
popularity_scores = (
    recommender.movies["movieId"]
    .map(popularity_map)
    .fillna(global_average)
    .to_numpy()
)


# ==========================================
# 8. EVALUATE BOTH MODELS
# ==========================================

results = []

for user in user_splits:

    user_id = user["userId"]

    train_data = user["train"]

    relevant_movies = user["relevant_movies"]

    # --------------------------------------
    # A. RATING-WEIGHTED USER PROFILE
    # --------------------------------------

    liked_train = train_data[
        train_data["rating"] >= 4.0
    ]

    liked_indices = [
        movie_to_index[movie_id]
        for movie_id in liked_train["movieId"]
        if movie_id in movie_to_index
    ]

    liked_weights = [
        rating - 3.0
        for movie_id, rating in zip(
            liked_train["movieId"],
            liked_train["rating"]
        )
        if movie_id in movie_to_index
    ]

    if not liked_indices:
        continue

    # Calculate weighted similarity scores
    content_scores = np.average(
        recommender.similarity_matrix[liked_indices],
        axis=0,
        weights=liked_weights
    ).copy()

    # Exclude previously rated movies
    seen_movies = set(train_data["movieId"])

    for movie_id in seen_movies:

        if movie_id in movie_to_index:

            content_scores[
                movie_to_index[movie_id]
            ] = -np.inf

    # Top 10 Content-Based recommendations
    content_top_indices = np.argsort(
        content_scores
    )[::-1][:10]

    content_recommendations = (
        recommender.movies.iloc[content_top_indices]
        ["movieId"]
        .tolist()
    )

    # --------------------------------------
    # B. POPULARITY BASELINE
    # --------------------------------------

    user_popularity_scores = popularity_scores.copy()

    for movie_id in seen_movies:

        if movie_id in movie_to_index:

            user_popularity_scores[
                movie_to_index[movie_id]
            ] = -np.inf

    # Top 10 Popularity recommendations
    popularity_top_indices = np.argsort(
        user_popularity_scores
    )[::-1][:10]

    popularity_recommendations = (
        recommender.movies.iloc[popularity_top_indices]
        ["movieId"]
        .tolist()
    )

    # --------------------------------------
    # C. CALCULATE METRICS
    # --------------------------------------

    results.append({

        "userId": user_id,

        "content_precision@10": precision_at_k(
            content_recommendations,
            relevant_movies
        ),

        "content_recall@10": recall_at_k(
            content_recommendations,
            relevant_movies
        ),

        "content_ndcg@10": ndcg_at_k(
            content_recommendations,
            relevant_movies
        ),

        "content_hits@10": len(
            set(content_recommendations) & relevant_movies
        ),

        "popularity_precision@10": precision_at_k(
            popularity_recommendations,
            relevant_movies
        ),

        "popularity_recall@10": recall_at_k(
            popularity_recommendations,
            relevant_movies
        ),

        "popularity_ndcg@10": ndcg_at_k(
            popularity_recommendations,
            relevant_movies
        ),

        "popularity_hits@10": len(
            set(popularity_recommendations) & relevant_movies
        )
    })


# ==========================================
# 9. FINAL MODEL COMPARISON
# ==========================================

evaluation_df = pd.DataFrame(results)

print("\n========== MODEL COMPARISON ==========")

print("Evaluated users:", len(evaluation_df))

comparison = evaluation_df.drop(
    columns=["userId"]
).mean()

comparison_table = pd.DataFrame({

    "Content-Based": [
        comparison["content_precision@10"],
        comparison["content_recall@10"],
        comparison["content_ndcg@10"]
    ],

    "Popularity": [
        comparison["popularity_precision@10"],
        comparison["popularity_recall@10"],
        comparison["popularity_ndcg@10"]
    ]

}, index=[
    "Precision@10",
    "Recall@10",
    "NDCG@10"
])

print("\n", comparison_table.round(4))


# ==========================================
# 10. DIAGNOSTIC REPORT
# ==========================================

print("\n========== CONTENT-BASED DIAGNOSTICS ==========")

print(
    "Users with at least one relevant recommendation:",
    (evaluation_df["content_hits@10"] > 0).sum()
)

print(
    "Users with zero relevant recommendations:",
    (evaluation_df["content_hits@10"] == 0).sum()
)

print(
    "Average relevant hits:",
    round(evaluation_df["content_hits@10"].mean(), 4)
)

print("\n========== POPULARITY DIAGNOSTICS ==========")

print(
    "Users with at least one relevant recommendation:",
    (evaluation_df["popularity_hits@10"] > 0).sum()
)

print(
    "Users with zero relevant recommendations:",
    (evaluation_df["popularity_hits@10"] == 0).sum()
)


# ==========================================
# 11. SAVE RESULTS
# ==========================================

output_path = (
    "data/processed/model_comparison.csv"
)

evaluation_df.to_csv(
    output_path,
    index=False
)

print("\nComparison results saved successfully!")
print("File:", output_path)
