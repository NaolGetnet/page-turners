
from pathlib import Path
import pandas as pd
import numpy as np


# ==================================================
# PATHS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"


# ==================================================
# LOAD DATASETS
# ==================================================

books = pd.read_csv(DATA_DIR / "books_clean.csv")
book_tags = pd.read_csv(DATA_DIR / "book_tags_clean.csv")
ratings = pd.read_csv(DATA_DIR / "ratings.csv")
tags = pd.read_csv(DATA_DIR / "tags.csv")
to_read = pd.read_csv(DATA_DIR / "to_read.csv")


# ==================================================
# GENRE MAPPING
# ==================================================

genre_mapping = {
    "fiction": "Fiction",
    "fantasy": "Fantasy",
    "urban-fantasy": "Fantasy",
    "romance": "Romance",
    "mystery": "Mystery",
    "horror": "Horror",
    "classics": "Classics",
    "young-adult": "Young Adult",
    "ya": "Young Adult",
    "historical-fiction": "Historical Fiction",
    "science-fiction": "Science Fiction",
    "sci-fi": "Science Fiction",
    "paranormal": "Paranormal",
    "contemporary": "Contemporary",
    "non-fiction": "Non-fiction",
    "nonfiction": "Non-fiction"
}


# ==================================================
# 1. HIDDEN GEMS
# ==================================================

def get_hidden_gems():

    C = np.mean(ratings["rating"])
    m = np.median(books["ratings_count"])

    to_read_count = to_read.groupby("book_id").size()

    hidden_gems = books.copy()

    hidden_gems["to_read_count"] = (
        hidden_gems["book_id"].map(to_read_count).fillna(0)
    )

    v = hidden_gems["ratings_count"]
    R = hidden_gems["average_rating"]

    hidden_gems["bayesian_rating"] = (
        (v / (v + m)) * R +
        (m / (v + m)) * C
    )

    threshold = np.percentile(
        hidden_gems["ratings_count"], 25
    )

    hidden_gems = hidden_gems[
        hidden_gems["ratings_count"] <= threshold
    ].copy()

    hidden_gems = hidden_gems.sort_values(
        by=["bayesian_rating", "to_read_count"],
        ascending=[False, False]
    )

    return hidden_gems


# ==================================================
# 2. TOP-RATED BOOKS
# ==================================================

def get_top_rated():

    C = np.mean(ratings["rating"])
    m = np.median(books["ratings_count"])

    top_rated = books.copy()

    v = top_rated["ratings_count"]
    R = top_rated["average_rating"]

    top_rated["bayesian_rating"] = (
        (v / (v + m)) * R +
        (m / (v + m)) * C
    )

    threshold = np.percentile(
        top_rated["ratings_count"], 75
    )

    top_rated = top_rated[
        top_rated["ratings_count"] >= threshold
    ].copy()

    top_rated = top_rated.sort_values(
        by=["bayesian_rating", "average_rating"],
        ascending=[False, False]
    )

    return top_rated


# ==================================================
# 3. BOOKS THROUGH TIME
# ==================================================

def get_books_through_time():

    books_by_time = books.dropna(
        subset=["original_publication_year"]
    ).copy()

    books_by_time["decade"] = (
        np.floor(
            books_by_time["original_publication_year"] / 10
        ) * 10
    ).astype(int)

    rating_stats = (
        ratings.groupby("book_id")["rating"]
        .agg(["mean", "count"])
    )

    books_by_time["average_rating"] = (
        books_by_time["book_id"].map(rating_stats["mean"])
    )

    books_by_time["rating_count"] = (
        books_by_time["book_id"].map(rating_stats["count"])
    )

    time_stats = (
        books_by_time.groupby("decade")
        .agg(
            book_count=("book_id", "count"),
            total_ratings=("rating_count", "sum"),
            average_rating=("average_rating", "mean")
        )
        .reset_index()
        .sort_values("decade")
    )

    return time_stats


# ==================================================
# 4. AUTHOR EXPLORER
# ==================================================

def get_author_stats():

    author_books = books.assign(
        author=books["authors"].str.split(",")
    ).explode("author")

    author_books["author"] = (
        author_books["author"].str.strip()
    )

    author_stats = (
        author_books.groupby("author")
        .agg(
            book_count=("book_id", "nunique"),
            average_rating=("average_rating", "mean"),
            total_ratings=("ratings_count", "sum")
        )
        .reset_index()
    )

    author_stats = author_stats.sort_values(
        "total_ratings",
        ascending=False
    )

    return author_stats


# ==================================================
# 5. READING INTERESTS / GENRES
# ==================================================

def get_genre_stats(genre_mapping):

    tag_analysis = book_tags.merge(
        tags,
        on="tag_id",
        how="left"
    )

    tag_analysis["genre"] = (
        tag_analysis["tag_name"].map(genre_mapping)
    )

    genre_books = (
        tag_analysis.dropna(subset=["genre"])
        .merge(
            books[
                ["goodreads_book_id", "average_rating", "ratings_count"]
            ],
            on="goodreads_book_id",
            how="left"
        )
    )

    genre_stats = (
        genre_books.groupby("genre")
        .agg(
            book_count=("goodreads_book_id", "nunique"),
            tag_frequency=("count", "sum"),
            average_rating=("average_rating", "mean"),
            average_ratings_per_book=("ratings_count", "mean"),
            total_ratings=("ratings_count", "sum")
        )
        .sort_values("tag_frequency", ascending=False)
        .reset_index()
    )

    return genre_stats


# ==================================================
# 6. TOP GENRES AND THEIR BOOKS
# ==================================================

def get_top_genres_with_books(genre_count=4, book_count=20):

    # Get genre statistics and select the top genres
    top_genres = (
        get_genre_stats(genre_mapping)
        .sort_values("book_count", ascending=False)
        .head(genre_count)
    )

    # Connect tags with their book IDs and genres
    tag_analysis = book_tags.merge(
        tags,
        on="tag_id",
        how="left"
    )

    tag_analysis["genre"] = (
        tag_analysis["tag_name"].map(genre_mapping)
    )

    # Store the books for each genre
    genre_books = {}

    for genre in top_genres["genre"]:

        # Find books belonging to this genre
        genre_ids = tag_analysis.loc[
            tag_analysis["genre"] == genre,
            "goodreads_book_id"
        ].unique()

        selected_books = books[
            books["goodreads_book_id"].isin(genre_ids)
        ]

        # Sort by rating and number of ratings
        selected_books = selected_books.sort_values(
            ["average_rating", "ratings_count"],
            ascending=[False, False]
        )

        # Store the requested number of books
        genre_books[genre] = selected_books.head(book_count)

    return genre_books



# ==================================================
# 7. TOP AUTHORS AND THEIR BOOKS
# ==================================================

def get_top_authors_with_books(author_count=4, book_count=20):

    # Get books with only the first listed author
    author_books_data = books.copy()

    author_books_data["author"] = (
        author_books_data["authors"]
        .str.split(",")
        .str[0]
        .str.strip()
    )

    # Calculate statistics for individual authors
    author_stats = (
        author_books_data.groupby("author")
        .agg(
            book_count=("book_id", "nunique"),
            average_rating=("average_rating", "mean"),
            total_ratings=("ratings_count", "sum")
        )
        .reset_index()
    )

    # Keep authors with at least 7 books
    author_stats = author_stats[
        author_stats["book_count"] >= 7
    ].copy()

    # Bayesian rating parameters
    C = books["average_rating"].mean()
    m = author_stats["total_ratings"].quantile(0.75)

    # Calculate Bayesian rating
    author_stats["bayesian_rating"] = (
        (author_stats["total_ratings"] /
         (author_stats["total_ratings"] + m))
        * author_stats["average_rating"]
        +
        (m /
         (author_stats["total_ratings"] + m))
        * C
    )

    # Select top authors by Bayesian rating
    top_authors = author_stats.sort_values(
        "bayesian_rating",
        ascending=False
    ).head(author_count)

    # Store books for each author
    author_books = {}

    for author in top_authors["author"]:

        # Get books belonging to this author
        selected_books = author_books_data[
            author_books_data["author"] == author
        ].copy()

        # Sort books by average rating
        selected_books = selected_books.sort_values(
            ["average_rating", "ratings_count"],
            ascending=[False, False]
        )

        author_books[author] = selected_books.head(book_count)

    return author_books