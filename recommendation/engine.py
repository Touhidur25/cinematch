
import pandas as pd

from recommendation.collaborative import (
    ItemBasedCollaborativeRecommender
)
from recommendation.content_based import (
    ContentBasedRecommender
)
from recommendation.popularity import (
    PopularityRecommender
)


class RecommendationEngine:

    def __init__(
        self,
        movies,
        ratings,
        tags,
        k_neighbors=50,
        shrinkage=10.0,
        similarity_shrinkage=20.0,
        min_co_raters=2,
        min_popularity_ratings=20
    ):

        self.movies = movies.copy()
        self.ratings = ratings.copy()
        self.tags = tags.copy()

        self.k_neighbors = k_neighbors
        self.shrinkage = shrinkage
        self.similarity_shrinkage = similarity_shrinkage
        self.min_co_raters = min_co_raters
        self.min_popularity_ratings = min_popularity_ratings

        # Models
        self.collaborative_model = None
        self.popularity_model = None
        self.content_model = None

        self.is_fitted = False

    # ==========================================
    # TRAIN ALL MODELS
    # ==========================================

    def fit(self):

        required_columns = {
            "userId",
            "movieId",
            "rating"
        }

        missing_columns = required_columns - set(
            self.ratings.columns
        )

        if missing_columns:
            raise ValueError(
                f"Ratings missing columns: {missing_columns}"
            )

        if self.ratings.empty:
            raise ValueError("Ratings dataset is empty.")

        print("Training recommendation models...")

        # 1. Collaborative Filtering
        self.collaborative_model = (
            ItemBasedCollaborativeRecommender(
                k_neighbors=self.k_neighbors,
                shrinkage=self.shrinkage,
                similarity_shrinkage=self.similarity_shrinkage,
                min_co_raters=self.min_co_raters
            )
        )

        self.collaborative_model.fit(
            ratings=self.ratings,
            movies=self.movies
        )

        print("Collaborative Filtering trained!")

        # 2. Popularity-Based
        self.popularity_model = PopularityRecommender(
            ratings=self.ratings,
            movies=self.movies
        )

        self.popularity_model.fit(
            min_ratings=self.min_popularity_ratings
        )

        print("Popularity Model trained!")

        # 3. Content-Based
        self.content_model = ContentBasedRecommender(
            movies=self.movies,
            tags=self.tags,
            genre_weight=0.7,
            tag_weight=0.3
        )

        self.content_model.fit()

        print("Content-Based Model trained!")

        self.is_fitted = True

        print("\nRecommendation Engine ready!")

        return self

    # ==========================================
    # CHECK MODEL STATUS
    # ==========================================

    def _check_fitted(self):

        if not self.is_fitted:
            raise ValueError(
                "Recommendation Engine is not trained. "
                "Call fit() first."
            )

    # ==========================================
    # POPULARITY RECOMMENDATIONS
    # ==========================================

    def recommend_popular(
        self,
        top_n=10,
        exclude_movie_ids=None
    ):

        self._check_fitted()

        popular_movies = self.popularity_model.popular_movies.copy()

        # Exclude already watched/rated movies
        if exclude_movie_ids is not None:

            popular_movies = popular_movies[
                ~popular_movies["movieId"].isin(
                    set(exclude_movie_ids)
                )
            ]

        recommendations = popular_movies.head(top_n).copy()

        recommendations = recommendations.rename(
            columns={
                "weighted_rating": "recommendation_score"
            }
        )

        recommendations["recommendation_source"] = "popularity"

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "recommendation_score",
                "recommendation_source",
                "rating_count",
                "average_rating"
            ]
        ].reset_index(drop=True)

    # ==========================================
    # PERSONALIZED MOVIELENS RECOMMENDATIONS
    # ==========================================

    def recommend_for_user(
        self,
        user_id,
        top_n=10
    ):

        self._check_fitted()

        user_ratings = self.ratings[
            self.ratings["userId"] == user_id
        ]

        # Movies already rated by this user
        seen_movie_ids = set(
            user_ratings["movieId"]
        )

        # COLD-START USER
        if (
            user_ratings.empty
            or user_id not in self.collaborative_model.user_to_index
        ):

            print(
                f"User {user_id}: Using popularity fallback."
            )

            return self.recommend_popular(
                top_n=top_n,
                exclude_movie_ids=seen_movie_ids
            )

        # COLLABORATIVE FILTERING
        recommendations = (
            self.collaborative_model.recommend(
                user_id=user_id,
                top_n=top_n,
                ratings=self.ratings
            )
        )

        # Popularity fallback
        if recommendations.empty:

            print(
                f"User {user_id}: No CF candidates. "
                "Using popularity fallback."
            )

            return self.recommend_popular(
                top_n=top_n,
                exclude_movie_ids=seen_movie_ids
            )

        recommendations = recommendations.rename(
            columns={
                "predicted_rating": "recommendation_score"
            }
        )

        recommendations["recommendation_source"] = (
            "collaborative"
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "recommendation_score",
                "recommendation_source"
            ]
        ].reset_index(drop=True)

    # ==========================================
    # REGISTERED USER RECOMMENDATIONS
    # ==========================================

    def recommend_for_rated_movies(
        self,
        user_ratings,
        top_n=10
    ):

        self._check_fitted()

        # Movie IDs already rated by the registered user
        seen_movie_ids = {
            movie_id
            for movie_id, rating in user_ratings
        }

        # Cold-start fallback
        if len(user_ratings) < 2:

            print(
                "Registered user: Insufficient rating history. "
                "Using popularity fallback."
            )

            return self.recommend_popular(
                top_n=top_n,
                exclude_movie_ids=seen_movie_ids
            )

        # Generate recommendations using existing item-item model
        recommendations = (
            self.collaborative_model.recommend_for_rated_movies(
                user_ratings=user_ratings,
                top_n=top_n
            )
        )

        # Fallback if collaborative model cannot find candidates
        if recommendations.empty:

            print(
                "Registered user: No CF candidates. "
                "Using popularity fallback."
            )

            return self.recommend_popular(
                top_n=top_n,
                exclude_movie_ids=seen_movie_ids
            )

        recommendations = recommendations.rename(
            columns={
                "predicted_rating": "recommendation_score"
            }
        )

        recommendations["recommendation_source"] = (
            "collaborative"
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "recommendation_score",
                "recommendation_source"
            ]
        ].reset_index(drop=True)

    # ==========================================
    # SIMILAR MOVIES
    # ==========================================

    def recommend_similar_movies(
        self,
        movie_id,
        top_n=10
    ):

        self._check_fitted()

        recommendations = self.content_model.recommend(
            movie_id=movie_id,
            top_n=top_n
        )

        recommendations["recommendation_source"] = (
            "content_based"
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "similarity_score",
                "recommendation_source"
            ]
        ].reset_index(drop=True)

    # ==========================================
    # ENGINE INFORMATION
    # ==========================================

    def get_model_status(self):

        return {
            "is_fitted": self.is_fitted,
            "collaborative": (
                self.collaborative_model is not None
            ),
            "popularity": (
                self.popularity_model is not None
            ),
            "content_based": (
                self.content_model is not None
            )
        }
