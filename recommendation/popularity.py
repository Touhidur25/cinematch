
import pandas as pd


class PopularityRecommender:

    def __init__(self, ratings, movies):
        self.ratings = ratings
        self.movies = movies
        self.popular_movies = None

    def fit(self, min_ratings=20):

        # Calculate movie rating statistics
        movie_stats = (
            self.ratings
            .groupby("movieId")["rating"]
            .agg(["count", "mean"])
            .reset_index()
        )

        movie_stats.columns = [
            "movieId",
            "rating_count",
            "average_rating"
        ]

        # Global average rating
        global_average = self.ratings["rating"].mean()

        # Minimum rating threshold
        m = min_ratings

        # Weighted rating calculation
        movie_stats["weighted_rating"] = (
            (movie_stats["rating_count"] /
             (movie_stats["rating_count"] + m))
            * movie_stats["average_rating"]
            +
            (m /
             (movie_stats["rating_count"] + m))
            * global_average
        )

        # Merge movie information
        self.popular_movies = movie_stats.merge(
            self.movies[
                ["movieId", "clean_title", "year", "genres"]
            ],
            on="movieId",
            how="left"
        )

        # Sort by weighted rating
        self.popular_movies = (
            self.popular_movies
            .sort_values(
                "weighted_rating",
                ascending=False
            )
            .reset_index(drop=True)
        )

        return self

    def recommend(self, top_n=10):

        if self.popular_movies is None:
            raise ValueError("Call fit() before recommend().")

        return self.popular_movies[
            [
                "movieId",
                "clean_title",
                "year",
                "genres",
                "rating_count",
                "average_rating",
                "weighted_rating"
            ]
        ].head(top_n)
