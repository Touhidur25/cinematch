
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
# Same approach as 06_collaborative_evaluation.py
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


all_train = pd.concat(train_parts, ignore_index=True)

print(f"Training ratings: {len(all_train)}")
print(f"Total users: {len(train_by_user)}")


# ==========================================
# TRAIN HYBRID MODEL
# ==========================================

hybrid_model = HybridRecommender(
    movies=movies,
    tags=tags,
    collaborative_weight=0.5,
    popularity_weight=0.3,
    content_weight=0.2,
    k_neighbors=50,
    shrinkage=10.0,
    similarity_shrinkage=20.0,
    min_co_raters=2,
    candidate_pool=200
)

hybrid_model.fit(all_train)

print("Hybrid Model trained successfully!")


# ==========================================
# EVALUATION METRICS
# ==========================================

def calculate_metrics(recommended_ids, relevant_ids, k=10):

    recommended_ids = recommended_ids[:k]

    hits = len(set(recommended_ids) & relevant_ids)

    precision = hits / k if k > 0 else 0

    recall = (
        hits / len(relevant_ids)
        if len(relevant_ids) > 0
        else 0
    )

    # Binary NDCG
    dcg = 0.0

    for rank, movie_id in enumerate(recommended_ids):

        if movie_id in relevant_ids:
            dcg += 1 / np.log2(rank + 2)

    ideal_hits = min(len(relevant_ids), k)

    idcg = sum(
        1 / np.log2(rank + 2)
        for rank in range(ideal_hits)
    )

    ndcg = dcg / idcg if idcg > 0 else 0

    return precision, recall, ndcg, hits


# ==========================================
# EVALUATE USERS
# Same filtering criteria as Model 06
# ==========================================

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

    # Relevant movies from test data
    relevant_ids = set(
        test_user.loc[
            test_user["rating"] >= RELEVANT_THRESHOLD,
            "movieId"
        ]
    )

    # Skip users without relevant test movies
    if not relevant_ids:
        continue

    # User's liked training movies
    liked_train = train_user[
        train_user["rating"] >= RELEVANT_THRESHOLD
    ]

    # Skip users without liked training movies
    if liked_train.empty:
        continue

    # Get hybrid recommendations
    recommendations = hybrid_model.recommend(
        user_id=user_id,
        top_n=K
    )

    recommended_ids = (
        recommendations["movieId"].head(K).tolist()
        if not recommendations.empty
        else []
    )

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


# ==========================================
# FINAL RESULTS
# ==========================================

avg_precision = np.mean(precision_scores)
avg_recall = np.mean(recall_scores)
avg_ndcg = np.mean(ndcg_scores)
avg_hits = np.mean(hit_counts)

print("\n========== HYBRID MODEL EVALUATION ==========")

print(f"Evaluated users: {evaluation_users}")

print(f"Precision@{K}: {avg_precision:.4f}")
print(f"Recall@{K}:    {avg_recall:.4f}")
print(f"NDCG@{K}:      {avg_ndcg:.4f}")

print(f"Users with hits: {users_with_hits}")
print(f"Zero-hit users:  {zero_hit_users}")
print(f"Average hits:    {avg_hits:.4f}")


# ==========================================
# SAVE RESULTS
# ==========================================

results = pd.DataFrame([{
    "model": "Hybrid",
    "evaluated_users": evaluation_users,
    "precision@10": avg_precision,
    "recall@10": avg_recall,
    "ndcg@10": avg_ndcg,
    "users_with_hits": users_with_hits,
    "zero_hit_users": zero_hit_users,
    "avg_hits": avg_hits
}])

output_path = (
    PROJECT_ROOT / "data/processed/hybrid_evaluation.csv"
)

results.to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")
