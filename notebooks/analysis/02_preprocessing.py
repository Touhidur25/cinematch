
import pandas as pd
from pathlib import Path

# Project paths
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
movies = pd.read_csv(RAW_DIR / "movies.csv")
ratings = pd.read_csv(RAW_DIR / "ratings.csv")

# 1. Validate data types
print("--- Original Data Types ---")
print(movies.dtypes)
print(ratings.dtypes)

# 2. Extract release year from title
movies["year"] = movies["title"].str.extract(
    r"\((\d{4})\)\s*$"
)

movies["year"] = pd.to_numeric(
    movies["year"], errors="coerce"
).astype("Int64")

# 3. Clean movie titles
movies["clean_title"] = (
    movies["title"]
    .str.replace(r"\s*\(\d{4}\)\s*$", "", regex=True)
    .str.strip()
)

# 4. Convert genres into lists
movies["genres_list"] = movies["genres"].apply(
    lambda x: x.split("|") if x != "(no genres listed)" else []
)

# 5. Prepare ratings
ratings["timestamp"] = pd.to_datetime(
    ratings["timestamp"], unit="s", utc=True
)

# 6. Save processed datasets
movies.to_pickle(PROCESSED_DIR / "movies_processed.pkl")
ratings.to_pickle(PROCESSED_DIR / "ratings_processed.pkl")

# 7. Preview
print("\n--- Processed Movies ---")
print(
    movies[
        ["movieId", "clean_title", "year", "genres_list"]
    ].head()
)

print("\n--- Processed Ratings ---")
print(ratings.head())

print("\nPreprocessing completed successfully!")
