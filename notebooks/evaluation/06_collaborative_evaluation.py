
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from recommendation.content_based import ContentBasedRecommender
from recommendation.collaborative import (
    ItemBasedCollaborativeRecommender
)


# ==================================================
# 1. LOAD DATASETS
# ==================================================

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


# ==================================================
# 2. CREATE TRAIN / TEST SPLITS
# ==================================================

train_parts = []
test_by_user = {}
train_by_user = {}

for user_id, user_ratings in ratings.groupby("userId"):

    train_data, test_data = train_test_split(
        user_ratings,
        test_size=0.2,
        random_state=42
    )

    train_parts.append(train_data)

    train_by_user[user_id] = train_data
    test_by_user[user_id] = test_data


all_train = pd.concat(
    train_parts,
    ignore_index=True
)

print("\nTrain/Test split completed!")

print("Training ratings:", len(all_train))
print("Testing ratings:", sum(
    len(data) for data in test_by_user.values()
))


# ==================================================
# 3. TRAIN CONTENT-BASED MODEL
# ==================================================

content_model = ContentBasedRecommender(
    movies=movies,
    tags=tags,
    genre_weight=0.7,
    tag_weight=0.3
)

content_model.fit()

print("\nContent-Based Model trained successfully!")


# ==================================================
# 4. TRAIN COLLABORATIVE FILTERING MODEL
# ==================================================

collaborative_model = ItemBasedCollaborativeRecommender(
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2
)

collaborative_model.fit(
    ratings=all_train,
    movies=movies
)

print("Collaborative Filtering Model trained successfully!")


# ==================================================
# 5. TRAIN POPULARITY MODEL
# ==================================================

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
    (
        movie_stats["rating_count"]
        / (movie_stats["rating_count"] + m)
    )
    * movie_stats["average_rating"]
    +
    (
        m
        / (movie_stats["rating_count"] + m)
    )
    * global_average
)

popularity_model = movie_stats.merge(
    movies[
        ["movieId", "clean_title", "year", "genres"]
    ],
    on="movieId",
    how="left"
)

popularity_model = popularity_model.sort_values(
    "weighted_rating",
    ascending=False
).reset_index(drop=True)

print("Popularity Model trained successfully!")


# ==================================================
# 6. EVALUATION METRICS
# ==================================================

def calculate_metrics(
    recommended_ids,
    relevant_ids,
    k=10
):

    recommended_ids = recommended_ids[:k]

    hits = [
        1 if movie_id in relevant_ids else 0
        for movie_id in recommended_ids
    ]

    hit_count = sum(hits)

    # Precision@K
    precision = hit_count / k

    # Recall@K
    recall = (
        hit_count / len(relevant_ids)
        if relevant_ids else 0
    )

    # DCG@K
    dcg = sum(
        relevance / np.log2(position + 2)
        for position, relevance in enumerate(hits)
    )

    # Ideal DCG@K
    ideal_hits = min(len(relevant_ids), k)

    idcg = sum(
        1 / np.log2(position + 2)
        for position in range(ideal_hits)
    )

    # NDCG@K
    ndcg = dcg / idcg if idcg > 0 else 0

    return precision, recall, ndcg, hit_count


# ==================================================
# 7. PREPARE CONTENT-BASED INDEX
# ==================================================

content_movies = content_model.movies

movie_to_index = {
    movie_id: index
    for index, movie_id in enumerate(
        content_movies["movieId"]
    )
}


# ==================================================
# 8. EVALUATE ALL THREE MODELS
# ==================================================

results = {
    "Content-Based": [],
    "Popularity": [],
    "Collaborative": []
}

diagnostics = {
    model: {
        "users_with_hits": 0,
        "users_without_hits": 0,
        "total_hits": 0
    }
    for model in results
}

evaluation_users = 0

K = 10

for user_id in sorted(train_by_user):

    user_train = train_by_user[user_id]
    user_test = test_by_user[user_id]

    # Relevant movies: test ratings >= 4.0
    relevant_ids = set(
        user_test.loc[
            user_test["rating"] >= 4.0,
            "movieId"
        ]
    )

    # Skip users without relevant test movies
    if not relevant_ids:
        continue

    # User's liked training movies
    liked_movies = user_train[
        user_train["rating"] >= 4.0
    ]

    if liked_movies.empty:
        continue

    seen_movies = set(user_train["movieId"])

    evaluation_users += 1

    # ----------------------------------------------
    # A. CONTENT-BASED RECOMMENDATIONS
    # ----------------------------------------------

    liked_indices = []
    liked_weights = []

    for row in liked_movies.itertuples():

        if row.movieId not in movie_to_index:
            continue

        liked_indices.append(
            movie_to_index[row.movieId]
        )

        liked_weights.append(
            row.rating - 3.0
        )

    if liked_indices:

        content_scores = np.average(
            content_model.similarity_matrix[liked_indices],
            axis=0,
            weights=liked_weights
        )

        content_candidates = [
            index
            for index in np.argsort(content_scores)[::-1]
            if content_movies.iloc[index]["movieId"]
            not in seen_movies
        ][:K]

        content_recommendations = [
            content_movies.iloc[index]["movieId"]
            for index in content_candidates
        ]

    else:
        content_recommendations = []


    # ----------------------------------------------
    # B. POPULARITY RECOMMENDATIONS
    # ----------------------------------------------

    popularity_candidates = popularity_model[
        ~popularity_model["movieId"].isin(seen_movies)
    ]

    popularity_recommendations = (
        popularity_candidates
        .head(K)["movieId"]
        .tolist()
    )


    # ----------------------------------------------
    # C. COLLABORATIVE FILTERING RECOMMENDATIONS
    # ----------------------------------------------

    collaborative_recommendations = (
        collaborative_model.recommend(
            user_id=user_id,
            top_n=K,
            ratings=all_train
        )
    )

    collaborative_ids = (
        collaborative_recommendations["movieId"].tolist()
        if not collaborative_recommendations.empty
        else []
    )


    # ----------------------------------------------
    # D. CALCULATE METRICS
    # ----------------------------------------------

    recommendations_by_model = {
        "Content-Based": content_recommendations,
        "Popularity": popularity_recommendations,
        "Collaborative": collaborative_ids
    }

    for model_name, recommended_ids in (
        recommendations_by_model.items()
    ):

        precision, recall, ndcg, hits = calculate_metrics(
            recommended_ids,
            relevant_ids,
            k=K
        )

        results[model_name].append({
            "precision": precision,
            "recall": recall,
            "ndcg": ndcg,
            "hits": hits
        })

        if hits > 0:
            diagnostics[model_name]["users_with_hits"] += 1
        else:
            diagnostics[model_name]["users_without_hits"] += 1

        diagnostics[model_name]["total_hits"] += hits


# ==================================================
# 9. DISPLAY RESULTS
# ==================================================

print("\n========== MODEL COMPARISON ==========")

print("Evaluated users:", evaluation_users)

comparison = {}

for model_name, model_results in results.items():

    if not model_results:
        continue

    comparison[model_name] = {
        "Precision@10": np.mean([
            item["precision"] for item in model_results
        ]),
        "Recall@10": np.mean([
            item["recall"] for item in model_results
        ]),
        "NDCG@10": np.mean([
            item["ndcg"] for item in model_results
        ])
    }

comparison_df = pd.DataFrame(comparison)

print(
    comparison_df.to_string(
        float_format=lambda value: f"{value:.4f}"
    )
)


# ==================================================
# 10. DISPLAY DIAGNOSTICS
# ==================================================

print("\n========== MODEL DIAGNOSTICS ==========")

for model_name, data in diagnostics.items():

    print(f"\n{model_name}")

    print(
        "Users with at least one relevant recommendation:",
        data["users_with_hits"]
    )

    print(
        "Users with zero relevant recommendations:",
        data["users_without_hits"]
    )

    print(
        "Average relevant hits:",
        round(
            data["total_hits"] / evaluation_users,
            4
        ) if evaluation_users else 0
    )


# ==================================================
# 11. SAVE RESULTS
# ==================================================

output_path = (
    PROJECT_ROOT / "data/processed/model_comparison.csv"
)

comparison_df.to_csv(output_path)

print("\nComparison results saved successfully!")
print("File:", output_path)
