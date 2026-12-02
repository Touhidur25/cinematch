import pandas as pd

# Load tags
tags = pd.read_csv("data/raw/tags.csv")

# Basic cleaning
tags["tag"] = (
    tags["tag"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# Remove empty tags
tags = tags[tags["tag"] != ""]

# Remove duplicate user-movie-tag combinations
tags = tags.drop_duplicates(
    subset=["userId", "movieId", "tag"]
)

# Analysis
print("Total Tag Records:", len(tags))
print("Unique Tags:", tags["tag"].nunique())
print("Movies with Tags:", tags["movieId"].nunique())

print("\nMost Used Tags:")
print(tags["tag"].value_counts().head(20))

# Number of tags per movie
tags_per_movie = (
    tags.groupby("movieId")["tag"]
    .count()
)

print("\nTags Per Movie Statistics:")
print(tags_per_movie.describe())

# Save cleaned tags
tags.to_pickle("data/processed/tags_processed.pkl")

print("\nCleaned tags saved successfully!")
