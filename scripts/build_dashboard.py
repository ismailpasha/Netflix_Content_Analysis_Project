"""Builds the dashboard images and summary tables.

Run: python scripts/build_dashboard.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.dashboard import build_all
from src.data import ROOT, explode_column, load_data


def main():
    df = load_data()
    print(f"Titles: {len(df):,} | Movies: {(df['type'] == 'Movie').sum():,} | "
          f"TV shows: {(df['type'] == 'TV Show').sum():,}")
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    explode_column(df, "listed_in")["listed_in"].value_counts().rename_axis("genre").to_csv(
        out / "genre_summary.csv", header=["titles"])
    explode_column(df, "country")["country"].value_counts().rename_axis("country").to_csv(
        out / "country_summary.csv", header=["titles"])
    df.groupby(["year_added", "type"]).size().rename("titles").to_csv(out / "added_by_year.csv")
    for path in build_all(df):
        print("Wrote", path)


if __name__ == "__main__":
    main()
