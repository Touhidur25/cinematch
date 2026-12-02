import pandas as pd
import matplotlib.pyplot as plt

# Load datasets
movies = pd.read_csv("data/raw/movies.csv")
ratings = pd.read_csv("data/raw/ratings.csv")

# 1. User activity
user_activity = ratings.groupby("userId").size()

plt.figure(figsize=(10, 5))
plt.hist(user_activity, bins=40)
plt.title("User Activity Distribution")
plt.xlabel("Number of Ratings")
plt.ylabel("Number of Users")
plt.tight_layout()
plt.savefig("data/processed/user_activity.png")
plt.show()

# 2. Movie popularity
movie_popularity = ratings.groupby("movieId").size()

plt.figure(figsize=(10, 5))
plt.hist(movie_popularity, bins=50)
plt.title("Movie Popularity Distribution")
plt.xlabel("Number of Ratings")
plt.ylabel("Number of Movies")
plt.tight_layout()
plt.savefig("data/processed/movie_popularity.png")
plt.show()

# 3. Rating distribution
plt.figure(figsize=(10, 5))
ratings["rating"].value_counts().sort_index().plot(kind="bar")
plt.title("Rating Distribution")
plt.xlabel("Rating")
plt.ylabel("Number of Ratings")
plt.tight_layout()
plt.savefig("data/processed/rating_distribution.png")
plt.show()

print("EDA completed successfully!")
