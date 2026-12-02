
import pandas as pd

from recommendation.content_based import ContentBasedRecommender


# ==========================================
# 1. Load Processed Datasets
# ==========================================

movies = pd.read_pickle(
    "data/processed/movies_processed.pkl"
)

tags = pd.read_pickle(
    "data/processed/tags_content.pkl"
)


# ==========================================
# 2. Initialize Content-Based Recommender
# ==========================================

recommender = ContentBasedRecommender(
    movies=movies,
    tags=tags,
    genre_weight=0.7,
    tag_weight=0.3
)


# ==========================================
# 3. Build Similarity Matrices
# ==========================================

recommender.fit()

print("Content-Based Recommender trained successfully!")


# ==========================================
# 4. Test Recommendations: Pulp Fiction
# ==========================================

target_movie_id = 296

recommendations = recommender.recommend(
    movie_id=target_movie_id,
    top_n=10
)

print("\nMovies similar to Pulp Fiction:\n")

print(
    recommendations.to_string(index=False)
)


# ==========================================
# 5. Inspect Target Movie
# ==========================================

target_movie = recommender.movies[
    recommender.movies["movieId"] == target_movie_id
].iloc[0]

print("\nTarget Movie:")
print(
    target_movie[
        ["movieId", "clean_title", "tag_text"]
    ].to_string()
)


# ==========================================
# 6. Similarity Breakdown
# ==========================================

target_index = recommender.movies.index[
    recommender.movies["movieId"] == target_movie_id
][0]

print("\nSimilarity Breakdown:\n")

for _, movie in recommendations.iterrows():

    candidate_id = movie["movieId"]

    candidate_index = recommender.movies.index[
        recommender.movies["movieId"] == candidate_id
    ][0]

    genre_score = recommender.genre_similarity[
        target_index, candidate_index
    ]

    tag_score = recommender.tag_similarity[
        target_index, candidate_index
    ]

    final_score = recommender.similarity_matrix[
        target_index, candidate_index
    ]

    print(
        f"{movie['clean_title']} "
        f"| Genre: {genre_score:.4f} "
        f"| Tag: {tag_score:.4f} "
        f"| Final: {final_score:.4f}"
    )


# ==========================================
# 7. Tag Availability Check
# ==========================================

candidate_movie_id = 4242

candidate_movie = recommender.movies[
    recommender.movies["movieId"] == candidate_movie_id
].iloc[0]

print("\nTag Availability Check:")

print(
    "Pulp Fiction tags:",
    bool(target_movie["tag_text"].strip())
)

print(
    "Beautiful Creatures tags:",
    bool(candidate_movie["tag_text"].strip())
)


# ==========================================
# 8. Hybrid Formula Verification
# ==========================================

# Compare Pulp Fiction with Fight Club

comparison_movie_id = 2959

comparison_index = recommender.movies.index[
    recommender.movies["movieId"] == comparison_movie_id
][0]

genre_score = recommender.genre_similarity[
    target_index, comparison_index
]

tag_score = recommender.tag_similarity[
    target_index, comparison_index
]

final_score = recommender.similarity_matrix[
    target_index, comparison_index
]

expected_score = (
    recommender.genre_weight * genre_score
    + recommender.tag_weight * tag_score
)

print("\nPulp Fiction vs Fight Club")

print("Genre Similarity:", round(genre_score, 4))
print("Tag Similarity:", round(tag_score, 4))
print("Final Similarity:", round(final_score, 4))
print("Expected Hybrid Score:", round(expected_score, 4))

print(
    "\nHybrid Calculation Correct:",
    abs(final_score - expected_score) < 1e-9
)
