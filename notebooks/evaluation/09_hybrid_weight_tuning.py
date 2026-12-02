
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


# ==========================================
# PROJECT PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from recommendation.hybrid import HybridRecommender


# ==========================================
# CONFIGURATION
# ==========================================

K = 10
RELEVANT_THRESHOLD = 4.0
TEST_SIZE = 0.2
RANDOM_STATE = 42


# ==========================================
# WEIGHT EXPERIMENTS
# ==========================================

WEIGHT_CONFIGS = {
    "F": {
        "collaborative": 0.85,
        "popularity": 0.15,
        "content": 0.00
    },
    "G": {
        "collaborative": 0.90,
        "popularity": 0.05,
        "content": 0.05
    },
    "H": {
        "collaborative": 0.95,
        "popularity": 0.05,
        "content": 0.00
    },
    "I": {
        "collaborative": 0.95,
        "popularity": 0.025,
        "content": 0.025
    },
    "J": {
        "collaborative": 1.00,
        "popularity": 0.00,
        "content": 0.00
    }
}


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
# TRAIN / TEST SPLIT
# Same split as 06 and 08
# ==========================================

train_by_user = {}
test_by_user = {}
train_parts = []

for user_id, user_ratings in ratings.groupby("userId"):

    train_data, test_data = train_test_split(
        user_ratings,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE
    )

    train_by_user[user_id] = train_data
    test_by_user[user_id] = test_data

    train_parts.append(train_data)


all_train = pd.concat(
    train_parts,
    ignore_index=True
)

print(f"Training ratings: {len(all_train)}")
print(f"Total users: {len(train_by_user)}")


# ==========================================
# TRAIN HYBRID MODEL ONCE
# ==========================================

hybrid_model = HybridRecommender(
    movies=movies,
    tags=tags,
    collaborative_weight=0.50,
    popularity_weight=0.30,
    content_weight=0.20,
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2,
    candidate_pool=200
)

hybrid_model.fit(all_train)

print("\nHybrid model trained successfully!")


# ==========================================
# EVALUATION METRICS
# ==========================================

def calculate_metrics(recommended_ids, relevant_ids, k=10):

    recommended_ids = recommended_ids[:k]

    hits = len(
        set(recommended_ids) & relevant_ids
    )

    precision = hits / k

    recall = (
        hits / len(relevant_ids)
        if relevant_ids
        else 0
    )

    # DCG
    dcg = 0.0

    for rank, movie_id in enumerate(recommended_ids):

        if movie_id in relevant_ids:
            dcg += 1 / np.log2(rank + 2)

    # Ideal DCG
    ideal_hits = min(len(relevant_ids), k)

    idcg = sum(
        1 / np.log2(rank + 2)
        for rank in range(ideal_hits)
    )

    ndcg = (
        dcg / idcg
        if idcg > 0
        else 0
    )

    return precision, recall, ndcg, hits


# ==========================================
# WEIGHT TUNING
# ==========================================

all_results = []

for config_name, weights in WEIGHT_CONFIGS.items():

    print("\n" + "=" * 55)
    print(f"EXPERIMENT: {config_name}")
    print("=" * 55)

    # Update actual model weights
    hybrid_model.set_weights(
        collaborative_weight=weights["collaborative"],
        popularity_weight=weights["popularity"],
        content_weight=weights["content"]
    )

    print(f"Active weights: {hybrid_model.weights}")

    precision_scores = []
    recall_scores = []
    ndcg_scores = []
    hit_counts = []

    evaluation_users = 0
    users_with_hits = 0
    zero_hit_users = 0

    for user_id in sorted(train_by_user):

        train_user = train_by_user[user_id]
        test_user = test_by_user[user_id]

        # Relevant test movies
        relevant_ids = set(
            test_user.loc[
                test_user["rating"] >= RELEVANT_THRESHOLD,
                "movieId"
            ]
        )

        # Skip users without relevant test movies
        if not relevant_ids:
            continue

        # User must have at least one liked training movie
        liked_train = train_user[
            train_user["rating"] >= RELEVANT_THRESHOLD
        ]

        if liked_train.empty:
            continue

        # Generate recommendations
        recommendations = hybrid_model.recommend(
            user_id=user_id,
            top_n=K
        )

        recommended_ids = (
            recommendations["movieId"].head(K).tolist()
            if not recommendations.empty
            else []
        )

        # Calculate metrics
        precision, recall, ndcg, hits = calculate_metrics(
            recommended_ids,
            relevant_ids,
            K
        )

        precision_scores.append(precision)
        recall_scores.append(recall)
        ndcg_scores.append(ndcg)
        hit_counts.append(hits)

        evaluation_users += 1

        if hits > 0:
            users_with_hits += 1
        else:
            zero_hit_users += 1

    # Aggregate metrics
    avg_precision = (
        np.mean(precision_scores)
        if precision_scores else 0
    )

    avg_recall = (
        np.mean(recall_scores)
        if recall_scores else 0
    )

    avg_ndcg = (
        np.mean(ndcg_scores)
        if ndcg_scores else 0
    )

    avg_hits = (
        np.mean(hit_counts)
        if hit_counts else 0
    )

    result = {
        "experiment": config_name,
        "collaborative_weight": weights["collaborative"],
        "popularity_weight": weights["popularity"],
        "content_weight": weights["content"],
        "evaluated_users": evaluation_users,
        "precision@10": avg_precision,
        "recall@10": avg_recall,
        "ndcg@10": avg_ndcg,
        "users_with_hits": users_with_hits,
        "zero_hit_users": zero_hit_users,
        "avg_hits": avg_hits
    }

    all_results.append(result)

    print(f"Evaluated users: {evaluation_users}")
    print(f"Precision@10: {avg_precision:.4f}")
    print(f"Recall@10:    {avg_recall:.4f}")
    print(f"NDCG@10:      {avg_ndcg:.4f}")
    print(f"Users with hits: {users_with_hits}")
    print(f"Zero-hit users:  {zero_hit_users}")
    print(f"Average hits:    {avg_hits:.4f}")


# ==========================================
# FINAL COMPARISON
# ==========================================

results_df = pd.DataFrame(all_results)

results_df = results_df.sort_values(
    by="ndcg@10",
    ascending=False
).reset_index(drop=True)

print("\n" + "=" * 70)
print("HYBRID WEIGHT TUNING RESULTS")
print("=" * 70)

print(
    results_df[
        [
            "experiment",
            "collaborative_weight",
            "popularity_weight",
            "content_weight",
            "precision@10",
            "recall@10",
            "ndcg@10",
            "users_with_hits",
            "avg_hits"
        ]
    ].to_string(index=False)
)


# ==========================================
# BEST CONFIGURATION
# ==========================================

best_result = results_df.iloc[0]

print("\n" + "=" * 70)
print("BEST WEIGHT CONFIGURATION")
print("=" * 70)

print(f"Experiment: {best_result['experiment']}")

print(
    f"Collaborative: "
    f"{best_result['collaborative_weight']:.3f}"
)

print(
    f"Popularity:    "
    f"{best_result['popularity_weight']:.3f}"
)

print(
    f"Content:       "
    f"{best_result['content_weight']:.3f}"
)

print(
    f"Precision@10: "
    f"{best_result['precision@10']:.4f}"
)

print(
    f"Recall@10:    "
    f"{best_result['recall@10']:.4f}"
)

print(
    f"NDCG@10:      "
    f"{best_result['ndcg@10']:.4f}"
)


# ==========================================
# SAVE RESULTS
# ==========================================

output_path = (
    PROJECT_ROOT / "data/processed/hybrid_weight_tuning.csv"
)

results_df.to_csv(
    output_path,
    index=False
)

print(f"\nResults saved to: {output_path}")
