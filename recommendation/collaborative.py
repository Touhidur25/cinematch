
import numpy as np
import pandas as pd

from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors


class ItemBasedCollaborativeRecommender:

    def __init__(
        self,
        k_neighbors=50,
        shrinkage=10.0,
        similarity_shrinkage=10.0,
        min_co_raters=2
    ):

        self.k_neighbors = k_neighbors
        self.shrinkage = shrinkage
        self.similarity_shrinkage = similarity_shrinkage
        self.min_co_raters = min_co_raters

        self.user_item_matrix = None
        self.item_user_matrix = None
        self.binary_item_user = None

        self.user_means = None

        self.user_to_index = {}
        self.movie_to_index = {}
        self.index_to_movie = {}

        self.neighbors = {}
        self.movies = None

    def fit(self, ratings, movies):

        self.movies = movies.copy()

        users = ratings["userId"].unique()
        movie_ids = ratings["movieId"].unique()

        self.user_to_index = {
            user_id: index
            for index, user_id in enumerate(users)
        }

        self.movie_to_index = {
            movie_id: index
            for index, movie_id in enumerate(movie_ids)
        }

        self.index_to_movie = {
            index: movie_id
            for movie_id, index in self.movie_to_index.items()
        }

        self.user_means = (
            ratings.groupby("userId")["rating"].mean()
        )

        centered_ratings = ratings.copy()

        centered_ratings["rating"] = (
            centered_ratings["rating"]
            - centered_ratings["userId"].map(self.user_means)
        )

        row_indices = centered_ratings["userId"].map(
            self.user_to_index
        )

        col_indices = centered_ratings["movieId"].map(
            self.movie_to_index
        )

        self.user_item_matrix = csr_matrix(
            (
                centered_ratings["rating"].to_numpy(),
                (row_indices, col_indices)
            ),
            shape=(len(users), len(movie_ids))
        )

        self.item_user_matrix = self.user_item_matrix.T.tocsr()

        binary_row_indices = ratings["movieId"].map(
            self.movie_to_index
        )

        binary_col_indices = ratings["userId"].map(
            self.user_to_index
        )

        self.binary_item_user = csr_matrix(
            (
                np.ones(len(ratings)),
                (binary_row_indices, binary_col_indices)
            ),
            shape=(len(movie_ids), len(users))
        )

        n_movies = self.item_user_matrix.shape[0]

        n_neighbors = min(
            self.k_neighbors + 1,
            n_movies
        )

        model = NearestNeighbors(
            n_neighbors=n_neighbors,
            metric="cosine",
            algorithm="brute",
            n_jobs=-1
        )

        model.fit(self.item_user_matrix)

        distances, indices = model.kneighbors(
            self.item_user_matrix
        )

        for movie_index in range(n_movies):

            movie_neighbors = []

            for distance, neighbor_index in zip(
                distances[movie_index],
                indices[movie_index]
            ):

                if movie_index == neighbor_index:
                    continue

                raw_similarity = 1 - distance

                if raw_similarity <= 0:
                    continue

                co_rated = self.binary_item_user[
                    movie_index
                ].multiply(
                    self.binary_item_user[neighbor_index]
                ).sum()

                if co_rated < self.min_co_raters:
                    continue

                adjusted_similarity = (
                    raw_similarity
                    * co_rated
                    / (
                        co_rated
                        + self.similarity_shrinkage
                    )
                )

                if adjusted_similarity <= 0:
                    continue

                movie_neighbors.append(
                    (
                        neighbor_index,
                        adjusted_similarity,
                        int(co_rated),
                        raw_similarity
                    )
                )

            self.neighbors[movie_index] = movie_neighbors

        return self

    # ==========================================
    # EXISTING MOVIELENS USER RECOMMENDATIONS
    # ==========================================

    def recommend(
        self,
        user_id,
        top_n=10,
        ratings=None
    ):

        if self.user_item_matrix is None:
            raise ValueError("Call fit() before recommend().")

        if user_id not in self.user_to_index:
            raise ValueError(f"User ID {user_id} not found.")

        if ratings is None:
            raise ValueError("User ratings must be provided.")

        user_ratings = ratings[
            ratings["userId"] == user_id
        ]

        if user_ratings.empty:
            raise ValueError("No rating history found for this user.")

        user_mean = self.user_means[user_id]

        scores = {}
        similarity_sums = {}

        seen_movies = set(user_ratings["movieId"])

        for row in user_ratings.itertuples():

            movie_id = row.movieId
            rating = row.rating

            if movie_id not in self.movie_to_index:
                continue

            movie_index = self.movie_to_index[movie_id]

            rating_deviation = rating - user_mean

            for (
                neighbor_index,
                similarity,
                co_rated,
                raw_similarity
            ) in self.neighbors[movie_index]:

                candidate_movie = self.index_to_movie[
                    neighbor_index
                ]

                if candidate_movie in seen_movies:
                    continue

                scores[candidate_movie] = (
                    scores.get(candidate_movie, 0)
                    + similarity * rating_deviation
                )

                similarity_sums[candidate_movie] = (
                    similarity_sums.get(candidate_movie, 0)
                    + similarity
                )

        recommendations = []

        for movie_id, weighted_score in scores.items():

            denominator = similarity_sums[movie_id]

            if denominator <= 0:
                continue

            raw_prediction = user_mean + (
                weighted_score
                / (denominator + self.shrinkage)
            )

            predicted_rating = np.clip(
                raw_prediction,
                0.5,
                5.0
            )

            recommendations.append({
                "movieId": movie_id,
                "predicted_rating": predicted_rating,
                "raw_prediction": raw_prediction,
                "similarity_sum": denominator
            })

        recommendations = pd.DataFrame(recommendations)

        if recommendations.empty:
            return recommendations

        recommendations = recommendations.sort_values(
            ["predicted_rating", "similarity_sum"],
            ascending=False
        )

        recommendations = recommendations.merge(
            self.movies[
                ["movieId", "clean_title", "year", "genres"]
            ],
            on="movieId",
            how="left"
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "predicted_rating",
                "raw_prediction",
                "similarity_sum"
            ]
        ].head(top_n).reset_index(drop=True)

    # ==========================================
    # REGISTERED USER RECOMMENDATIONS
    # ==========================================

    def recommend_for_rated_movies(
        self,
        user_ratings,
        top_n=10
    ):

        if self.user_item_matrix is None:
            raise ValueError("Call fit() before recommending.")

        if not user_ratings:
            return pd.DataFrame()

        ratings_df = pd.DataFrame(
            user_ratings,
            columns=["movieId", "rating"]
        )

        if ratings_df["movieId"].duplicated().any():
            raise ValueError("Duplicate movie ratings found.")

        if (
            ratings_df["rating"].isna().any()
            or not ratings_df["rating"].between(1.0, 5.0).all()
        ):
            raise ValueError("Ratings must be between 1 and 5.")

        user_mean = ratings_df["rating"].mean()

        scores = {}
        similarity_sums = {}

        seen_movies = set(ratings_df["movieId"])

        for row in ratings_df.itertuples():

            movie_id = row.movieId
            rating = row.rating

            if movie_id not in self.movie_to_index:
                continue

            movie_index = self.movie_to_index[movie_id]

            rating_deviation = rating - user_mean

            for (
                neighbor_index,
                similarity,
                co_rated,
                raw_similarity
            ) in self.neighbors[movie_index]:

                candidate_movie = self.index_to_movie[
                    neighbor_index
                ]

                if candidate_movie in seen_movies:
                    continue

                scores[candidate_movie] = (
                    scores.get(candidate_movie, 0)
                    + similarity * rating_deviation
                )

                similarity_sums[candidate_movie] = (
                    similarity_sums.get(candidate_movie, 0)
                    + similarity
                )

        recommendations = []

        for movie_id, weighted_score in scores.items():

            denominator = similarity_sums[movie_id]

            if denominator <= 0:
                continue

            raw_prediction = user_mean + (
                weighted_score
                / (denominator + self.shrinkage)
            )

            predicted_rating = np.clip(
                raw_prediction,
                0.5,
                5.0
            )

            recommendations.append({
                "movieId": movie_id,
                "predicted_rating": float(predicted_rating),
                "raw_prediction": float(raw_prediction),
                "similarity_sum": float(denominator)
            })

        recommendations = pd.DataFrame(recommendations)

        if recommendations.empty:
            return recommendations

        recommendations = recommendations.sort_values(
            ["predicted_rating", "similarity_sum"],
            ascending=False
        )

        recommendations = recommendations.merge(
            self.movies[
                ["movieId", "clean_title", "year", "genres"]
            ],
            on="movieId",
            how="left"
        )

        return recommendations[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "predicted_rating",
                "raw_prediction",
                "similarity_sum"
            ]
        ].head(top_n).reset_index(drop=True)
