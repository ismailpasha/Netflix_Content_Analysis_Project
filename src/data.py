"""Loading and cleaning the Netflix catalogue.

Genres, countries, directors and cast come as comma separated text,
so I split them into one row per value before counting anything.
Counting the raw text would give wrong genre and country numbers.
"""
import re
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# the csv sits in a folder with the same name in the original project
CANDIDATES = [ROOT / "netflix_titles.csv" / "netflix_titles.csv",
              ROOT / "data" / "netflix_titles.csv",
              ROOT / "netflix_titles.csv"]

RATING_GROUPS = {
    "Kids": ["TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "G"],
    "Family / PG": ["TV-PG", "PG"],
    "Teen": ["TV-14", "PG-13"],
    "Adult": ["TV-MA", "R", "NC-17"],
    "Not rated": ["NR", "UR"],
}
STOPWORDS = set("the a an and or of to in is are with for on his her their he she "
                "they this that from as at by who when after into one two new "
                "life world story".split())


def find_csv():
    for path in CANDIDATES:
        if path.exists() and path.is_file():
            return path
    raise FileNotFoundError("netflix_titles.csv not found")


def load_data(path=None):
    df = pd.read_csv(path or find_csv())
    df["date_added"] = pd.to_datetime(df["date_added"].astype(str).str.strip(),
                                      errors="coerce")
    df["year_added"] = df["date_added"].dt.year
    df["lag_years"] = df["year_added"] - df["release_year"]
    # a few rows have duration in the rating column, treat those as missing
    df.loc[df["rating"].astype(str).str.contains("min|Season", na=False), "rating"] = None
    rating_to_group = {r: g for g, ratings in RATING_GROUPS.items() for r in ratings}
    df["rating_group"] = df["rating"].map(rating_to_group).fillna("Not rated")
    movies = df["type"] == "Movie"
    df["duration_min"] = pd.Series(index=df.index, dtype="float64")
    df["seasons"] = pd.Series(index=df.index, dtype="float64")
    df.loc[movies, "duration_min"] = pd.to_numeric(
        df.loc[movies, "duration"].astype(str).str.extract(r"(\d+)")[0], errors="coerce")
    df.loc[~movies, "seasons"] = pd.to_numeric(
        df.loc[~movies, "duration"].astype(str).str.extract(r"(\d+)")[0], errors="coerce")
    df["country_count"] = df["country"].fillna("").apply(
        lambda x: 0 if x == "" else len(x.split(", ")))
    df["is_coproduction"] = df["country_count"] > 1
    return df


def explode_column(df, column):
    out = df.dropna(subset=[column]).copy()
    out[column] = out[column].str.split(", ")
    return out.explode(column)


def description_keywords(df, top=15):
    words = Counter()
    for text in df["description"].dropna():
        for word in re.findall(r"[a-z]{3,}", text.lower()):
            if word not in STOPWORDS:
                words[word] += 1
    return pd.Series(dict(words.most_common(top)))
