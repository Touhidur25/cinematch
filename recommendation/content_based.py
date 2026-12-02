
import pandas as pd

from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ContentBasedRecommender:

    def __init__(
        self,
        movies,
        tags,
        genre_weight=0.7,
        tag_weight=0.3
    ):

        self.movies = movies.reset_index(drop=True).copy()
        self.tags = tags.copy()

        self.genre_weight = genre_weight
        self.tag_weight = tag_weight

        self.encoder = MultiLabelBinarizer()
        self.tfidf = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1
        )

        self.genre_similarity = None
        self.tag_similarity = None
        self.similarity_matrix = None

    def fit(self):

        # 1. Genre vectors
        genre_matrix = self.encoder.fit_transform(
            self.movies["genres_list"]
        )

        self.genre_similarity = cosine_similarity(
            genre_matrix
        )

        # 2. Combine all tags belonging to each movie
        movie_tags = (
            self.tags.groupby("movieId")["tag"]
            .apply(lambda x: " ".join(x))
            .to_dict()
        )

        self.movies["tag_text"] = (
            self.movies["movieId"]
            .map(movie_tags)
            .fillna("")
        )

        # 3. Convert tag text into TF-IDF vectors
        tag_matrix = self.tfidf.fit_transform(
            self.movies["tag_text"]
        )

        # 4. Calculate tag similarity
        self.tag_similarity = cosine_similarity(
            tag_matrix
        )

        # 5. Create hybrid similarity matrix
        has_tags = self.movies["tag_text"].ne("").to_numpy()

        both_have_tags = (
            has_tags[:, None] & has_tags[None, :]
        )

        only_genre = self.genre_similarity.copy()

        hybrid = (
            self.genre_weight * self.genre_similarity
            + self.tag_weight * self.tag_similarity
        )

        self.similarity_matrix = only_genre

        self.similarity_matrix[both_have_tags] = (
            hybrid[both_have_tags]
        )

        return self

    def recommend(self, movie_id, top_n=10):

        if self.similarity_matrix is None:
            raise ValueError("Call fit() before recommend().")

        movie_indices = self.movies.index[
            self.movies["movieId"] == movie_id
        ].tolist()

        if not movie_indices:
            raise ValueError(f"Movie ID {movie_id} not found.")

        movie_index = movie_indices[0]

        scores = self.similarity_matrix[movie_index]

        similar_indices = scores.argsort()[::-1]

        similar_indices = [
            i for i in similar_indices
            if i != movie_index
        ][:top_n]

        recommendations = self.movies.iloc[
            similar_indices
        ][
            ["movieId", "clean_title", "year", "genres"]
        ].copy()

        recommendations["similarity_score"] = (
            scores[similar_indices]
        )

        return recommendations.reset_index(drop=True)
