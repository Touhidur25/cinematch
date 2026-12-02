
import pandas as pd

# 1. Load processed tags
tags = pd.read_pickle(
    "data/processed/tags_processed.pkl"
)

print("Original tag records:", len(tags))

# 2. Remove unnecessary whitespace and normalize
tags["tag"] = (
    tags["tag"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# 3. Remove empty tags
tags = tags[tags["tag"] != ""].copy()

# 4. Define irrelevant tags
TAG_STOPWORDS = {
    "in netflix queue"
}

# 5. Remove irrelevant tags
before_filtering = len(tags)

tags = tags[
    ~tags["tag"].isin(TAG_STOPWORDS)
].copy()

removed_irrelevant = before_filtering - len(tags)

# 6. Remove duplicate tags for the same movie
before_deduplication = len(tags)

tags = tags.drop_duplicates(
    subset=["movieId", "tag"]
).copy()

removed_duplicates = before_deduplication - len(tags)

# 7. Reset index
tags = tags.reset_index(drop=True)

# 8. Save cleaned tags
tags.to_pickle(
    "data/processed/tags_content.pkl"
)

# 9. Generate cleaning report
print("\n========== TAG CLEANING REPORT ==========")

print("Original records:", before_filtering)
print("Irrelevant tags removed:", removed_irrelevant)
print("Duplicate movie-tags removed:", removed_duplicates)
print("Final clean records:", len(tags))

print(
    "Unique tags:",
    tags["tag"].nunique()
)

print(
    "Movies with tags:",
    tags["movieId"].nunique()
)

print("\nTop 20 tags:")
print(
    tags["tag"]
    .value_counts()
    .head(20)
)

print("\nCleaned dataset saved successfully!")
