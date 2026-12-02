
import numpy as np
import pandas as pd

from recommendation.popularity import PopularityRecommender
from recommendation.content_based import ContentBasedRecommender
from recommendation.collaborative import ItemBasedCollaborativeRecommender


class HybridRecommender:

    def __init__(
        self,
        movies,
        tags,
        collaborative_weight=0.5,
        popularity_weight=0.3,
        content_weight=0.2,
        k_neighbors=50,
        shrinkage=10.0,
        similarity_shrinkage=20.0,
        min_co_raters=2,
        candidate_pool=200
    ):

        self.movies = movies.copy()
        self.tags = tags.copy()

        self.set_weights(
            collaborative_weight,
            popularity_weight,
            content_weight
        )

        if candidate_pool < 1:
            raise ValueError("candidate_pool must be at least 1.")

        self.candidate_pool = candidate_pool

        self.popularity_model = None

        self.content_model = ContentBasedRecommender(
            movies=self.movies,
            tags=self.tags,
            genre_weight=0.7,
            tag_weight=0.3
        )

        self.collaborative_model = ItemBasedCollaborativeRecommender(
            k_neighbors=k_neighbors,
            shrinkage=shrinkage,
            similarity_shrinkage=similarity_shrinkage,
            min_co_raters=min_co_raters
        )

        self.train_ratings = None
        self.is_fitted = False

    # =========================================
    # UPDATE MODEL WEIGHTS
    # =========================================

    def set_weights(
        self,
        collaborative_weight,
        popularity_weight,
        content_weight
    ):

        weights = {
            "collaborative": float(collaborative_weight),
            "popularity": float(popularity_weight),
            "content": float(content_weight)
        }

        if any(weight < 0 for weight in weights.values()):
            raise ValueError("Weights cannot be negative.")

        total_weight = sum(weights.values())

        if total_weight <= 0:
            raise ValueError(
                "At least one model weight must be positive."
            )

        # Normalize weights so their sum is always 1
        self.weights = {
            name: weight / total_weight
            for name, weight in weights.items()
        }

        return self

    # =========================================
    # TRAIN MODELS
    # =========================================

    def fit(self, ratings):

        self.train_ratings = ratings.copy()

        # 1. Popularity Model
        self.popularity_model = PopularityRecommender(
            ratings=self.train_ratings,
            movies=self.movies
        )

        self.popularity_model.fit(min_ratings=20)

        # 2. Content-Based Model
        self.content_model.fit()

        # 3. Collaborative Model
        self.collaborative_model.fit(
            ratings=self.train_ratings,
            movies=self.movies
        )

        self.is_fitted = True

        print("Hybrid Recommendation Model trained successfully!")

        return self

    # =========================================
    # NORMALIZE MODEL RANKINGS
    # =========================================

    @staticmethod
    def _rank_normalize(scores, candidate_pool):

        scores = scores.dropna()

        if scores.empty:
            return pd.Series(dtype=float)

        scores = scores.sort_values(ascending=False)
        scores = scores.head(candidate_pool)

        normalized_scores = pd.Series(
            {
                movie_id: 1.0 - (rank / candidate_pool)
                for rank, movie_id in enumerate(scores.index)
            },
            dtype=float
        )

        return normalized_scores

    # =========================================
    # CONTENT-BASED USER PROFILE
    # =========================================

    def _get_content_scores(self, user_id):

        user_ratings = self.train_ratings[
            self.train_ratings["userId"] == user_id
        ]

        liked_movies = user_ratings[
            user_ratings["rating"] >= 4.0
        ]

        if liked_movies.empty:
            return pd.Series(dtype=float)

        liked_ids = liked_movies["movieId"].values

        liked_weights = (
            liked_movies["rating"].values - 3.0
        )

        content_movies = self.content_model.movies

        movie_ids = content_movies["movieId"].values

        movie_index = {
            movie_id: index
            for index, movie_id in enumerate(movie_ids)
        }

        valid_liked = [
            (movie_id, weight)
            for movie_id, weight in zip(
                liked_ids,
                liked_weights
            )
            if movie_id in movie_index
        ]

        if not valid_liked:
            return pd.Series(dtype=float)

        indices = [
            movie_index[movie_id]
            for movie_id, _ in valid_liked
        ]

        weights = np.array(
            [weight for _, weight in valid_liked],
            dtype=float
        )

        similarity_matrix = self.content_model.similarity_matrix

        similarities = similarity_matrix[:, indices]

        content_scores = np.average(
            similarities,
            axis=1,
            weights=weights
        )

        return pd.Series(
            content_scores,
            index=movie_ids
        )

    # =========================================
    # GENERATE HYBRID RECOMMENDATIONS
    # =========================================

    def recommend(self, user_id, top_n=10):

        if not self.is_fitted:
            raise ValueError("Call fit() before recommend().")

        if top_n < 1:
            raise ValueError("top_n must be at least 1.")

        user_ratings = self.train_ratings[
            self.train_ratings["userId"] == user_id
        ]

        seen_movies = set(user_ratings["movieId"])

        # =====================================
        # 1. POPULARITY CANDIDATES
        # =====================================

        popularity_data = self.popularity_model.popular_movies

        popularity_data = popularity_data[
            ~popularity_data["movieId"].isin(seen_movies)
        ]

        popularity_scores = (
            popularity_data
            .set_index("movieId")["weighted_rating"]
            .head(self.candidate_pool)
        )

        popularity_ranks = self._rank_normalize(
            popularity_scores,
            self.candidate_pool
        )

        # =====================================
        # 2. CONTENT CANDIDATES
        # =====================================

        content_scores = self._get_content_scores(user_id)

        if not content_scores.empty:

            content_scores = content_scores[
                ~content_scores.index.isin(seen_movies)
            ]

            content_scores = (
                content_scores
                .sort_values(ascending=False)
                .head(self.candidate_pool)
            )

        content_ranks = self._rank_normalize(
            content_scores,
            self.candidate_pool
        )

        # =====================================
        # 3. COLLABORATIVE CANDIDATES
        # =====================================

        collaborative_ranks = pd.Series(dtype=float)

        if not user_ratings.empty:

            collaborative_data = (
                self.collaborative_model.recommend(
                    user_id=user_id,
                    top_n=self.candidate_pool,
                    ratings=self.train_ratings
                )
            )

            if not collaborative_data.empty:

                collaborative_scores = (
                    collaborative_data
                    .set_index("movieId")["predicted_rating"]
                )

                collaborative_ranks = self._rank_normalize(
                    collaborative_scores,
                    self.candidate_pool
                )

        # =====================================
        # 4. COMBINE CANDIDATE MOVIES
        # =====================================

        candidate_ids = list(dict.fromkeys(
            list(collaborative_ranks.index)
            + list(popularity_ranks.index)
            + list(content_ranks.index)
        ))

        if not candidate_ids:
            return pd.DataFrame()

        recommendations = pd.DataFrame(
            index=pd.Index(candidate_ids, name="movieId")
        )

        recommendations["collaborative_rank"] = (
            collaborative_ranks
            .reindex(candidate_ids)
            .fillna(0.0)
        )

        recommendations["popularity_rank"] = (
            popularity_ranks
            .reindex(candidate_ids)
            .fillna(0.0)
        )

        recommendations["content_rank"] = (
            content_ranks
            .reindex(candidate_ids)
            .fillna(0.0)
        )

        # =====================================
        # 5. WEIGHTED HYBRID SCORE
        # =====================================

        recommendations["hybrid_score"] = (
            recommendations["collaborative_rank"]
            * self.weights["collaborative"]

            + recommendations["popularity_rank"]
            * self.weights["popularity"]

            + recommendations["content_rank"]
            * self.weights["content"]
        )

        # =====================================
        # 6. ADD MOVIE INFORMATION
        # =====================================

        recommendations = recommendations.reset_index()

        recommendations = recommendations.merge(
            self.movies[
                ["movieId", "clean_title", "year", "genres"]
            ],
            on="movieId",
            how="left"
        )

        # =====================================
        # 7. FINAL RANKING
        # =====================================

        recommendations = recommendations.sort_values(
            ["hybrid_score", "movieId"],
            ascending=[False, True]
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "hybrid_score",
                "collaborative_rank",
                "popularity_rank",
                "content_rank"
            ]
        ].head(top_n).reset_index(drop=True)
