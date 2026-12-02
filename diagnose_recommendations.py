
from sqlalchemy import select

from backend.app.db.database import SessionLocal
from backend.app.models import MovieRating
from backend.app.services.recommendation_service import recommendation_service


def main():

    print("\nLoading recommendation engine...")

    engine = recommendation_service.load_engine()

    model = engine.collaborative_model

    model_movie_ids = set(model.movie_to_index.keys())

    db = SessionLocal()

    try:

        ratings = db.scalars(
            select(MovieRating)
            .order_by(MovieRating.user_id, MovieRating.created_at.desc())
        ).all()

        print("\n========== DATABASE SUMMARY ==========")

        print(f"Total ratings: {len(ratings)}")

        user_ids = sorted({
            rating.user_id
            for rating in ratings
        })

        print(f"Total users with ratings: {len(user_ids)}")

        for user_id in user_ids:

            user_ratings = [
                rating
                for rating in ratings
                if rating.user_id == user_id
            ]

            matched = [
                rating
                for rating in user_ratings
                if rating.movie_id in model_movie_ids
            ]

            unmatched = [
                rating
                for rating in user_ratings
                if rating.movie_id not in model_movie_ids
            ]

            print(f"\n========== USER {user_id} ==========")

            print(f"Total MySQL ratings: {len(user_ratings)}")
            print(f"Matched model movies: {len(matched)}")
            print(f"Unmatched model movies: {len(unmatched)}")

            print(
                "Matched movie IDs:",
                [rating.movie_id for rating in matched]
            )

            print(
                "Unmatched movie IDs:",
                [rating.movie_id for rating in unmatched]
            )

            recommendations = engine.recommend_for_rated_movies(
                user_ratings=[
                    (rating.movie_id, rating.rating)
                    for rating in user_ratings
                ],
                top_n=20
            )

            print(
                "\nRecommendation movie IDs:",
                recommendations["movieId"].tolist()
            )

    finally:
        db.close()


if __name__ == "__main__":
    main()
