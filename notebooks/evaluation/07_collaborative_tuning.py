
import sys
from pathlib import Path
from itertools import product

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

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

print("Datasets loaded successfully!")


# ==================================================
# 2. CREATE TRAIN / TEST SPLIT
# ==================================================

train_parts = []
train_by_user = {}
test_by_user = {}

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


# ==================================================
# 3. EVALUATION CONFIGURATION
# ==================================================

K = 10

k_neighbors_values = [50]

similarity_shrinkage_values = [5.0, 10.0, 20.0]

min_co_raters_values = [2, 3, 5]

configurations = list(
    product(
        k_neighbors_values,
        similarity_shrinkage_values,
        min_co_raters_values
    )
)

print("\nTotal configurations:", len(configurations))


# ==================================================
# 4. EVALUATION METRICS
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

    precision = hit_count / k

    recall = (
        hit_count / len(relevant_ids)
        if relevant_ids else 0
    )

    dcg = sum(
        relevance / np.log2(position + 2)
        for position, relevance in enumerate(hits)
    )

    ideal_hits = min(len(relevant_ids), k)

    idcg = sum(
        1 / np.log2(position + 2)
        for position in range(ideal_hits)
    )

    ndcg = dcg / idcg if idcg > 0 else 0

    return precision, recall, ndcg, hit_count


# ==================================================
# 5. PREPARE EVALUATION USERS
# ==================================================

evaluation_users = []

for user_id in sorted(train_by_user):

    user_train = train_by_user[user_id]
    user_test = test_by_user[user_id]

    relevant_ids = set(
        user_test.loc[
            user_test["rating"] >= 4.0,
            "movieId"
        ]
    )

    liked_movies = user_train[
        user_train["rating"] >= 4.0
    ]

    if not relevant_ids or liked_movies.empty:
        continue

    evaluation_users.append(
        (user_id, relevant_ids)
    )

print("Evaluation users:", len(evaluation_users))


# ==================================================
# 6. RUN HYPERPARAMETER TUNING
# ==================================================

tuning_results = []

for config_number, (
    k_neighbors,
    similarity_shrinkage,
    min_co_raters
) in enumerate(configurations, start=1):

    print("\n" + "=" * 55)

    print(
        f"Configuration {config_number}/{len(configurations)}"
    )

    print("k_neighbors:", k_neighbors)
    print("similarity_shrinkage:", similarity_shrinkage)
    print("min_co_raters:", min_co_raters)

    # Train model

    model = ItemBasedCollaborativeRecommender(
        k_neighbors=k_neighbors,
        shrinkage=10.0,
        similarity_shrinkage=similarity_shrinkage,
        min_co_raters=min_co_raters
    )

    model.fit(
        ratings=all_train,
        movies=movies
    )

    print("Model trained!")

    # Evaluate model

    user_metrics = []

    users_with_hits = 0
    total_hits = 0

    for user_id, relevant_ids in evaluation_users:

        recommendations = model.recommend(
            user_id=user_id,
            top_n=K,
            ratings=all_train
        )

        recommended_ids = (
            recommendations["movieId"].tolist()
            if not recommendations.empty
            else []
        )

        precision, recall, ndcg, hits = calculate_metrics(
            recommended_ids,
            relevant_ids,
            k=K
        )

        user_metrics.append({
            "precision": precision,
            "recall": recall,
            "ndcg": ndcg
        })

        if hits > 0:
            users_with_hits += 1

        total_hits += hits

    metrics_df = pd.DataFrame(user_metrics)

    # Aggregate metrics

    precision_mean = metrics_df["precision"].mean()
    recall_mean = metrics_df["recall"].mean()
    ndcg_mean = metrics_df["ndcg"].mean()

    average_hits = (
        total_hits / len(evaluation_users)
        if evaluation_users else 0
    )

    result = {
        "k_neighbors": k_neighbors,
        "similarity_shrinkage": similarity_shrinkage,
        "min_co_raters": min_co_raters,
        "Precision@10": precision_mean,
        "Recall@10": recall_mean,
        "NDCG@10": ndcg_mean,
        "users_with_hits": users_with_hits,
        "average_hits": average_hits
    }

    tuning_results.append(result)

    print(
        f"Precision@10: {precision_mean:.4f}"
    )

    print(
        f"Recall@10: {recall_mean:.4f}"
    )

    print(
        f"NDCG@10: {ndcg_mean:.4f}"
    )

    print(
        f"Users with hits: {users_with_hits}"
    )


# ==================================================
# 7. DISPLAY FINAL RESULTS
# ==================================================

results_df = pd.DataFrame(tuning_results)

results_df = results_df.sort_values(
    "NDCG@10",
    ascending=False
).reset_index(drop=True)

print("\n")
print("=" * 65)
print("========== HYPERPARAMETER TUNING RESULTS ==========")
print("=" * 65)

print(
    results_df.to_string(
        index=False,
        float_format=lambda value: f"{value:.4f}"
    )
)


# ==================================================
# 8. BEST CONFIGURATION
# ==================================================

best_result = results_df.iloc[0]

print("\n========== BEST CONFIGURATION ==========")

print("k_neighbors:", int(best_result["k_neighbors"]))

print(
    "similarity_shrinkage:",
    best_result["similarity_shrinkage"]
)

print(
    "min_co_raters:",
    int(best_result["min_co_raters"])
)

print(
    "Best Precision@10:",
    round(best_result["Precision@10"], 4)
)

print(
    "Best Recall@10:",
    round(best_result["Recall@10"], 4)
)

print(
    "Best NDCG@10:",
    round(best_result["NDCG@10"], 4)
)


# ==================================================
# 9. SAVE RESULTS
# ==================================================

output_path = (
    PROJECT_ROOT
    / "data/processed/collaborative_tuning_results.csv"
)

results_df.to_csv(
    output_path,
    index=False
)

print("\nTuning results saved successfully!")
print("File:", output_path)
