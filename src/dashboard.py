"""Makes the five dashboard images in assets.

Black and red cinema style for this project. Different layout from
the other projects: red title strip on the left, poster style blocks.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .data import ROOT, description_keywords, explode_column

ASSETS = ROOT / "assets"
BG = "#0B0B0F"
PANEL = "#17171D"
TEXT = "#F5F5F1"
MUTED = "#A7A7B3"
RED = "#E50914"
DARKRED = "#8F060D"
GREY = "#3A3A44"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": TEXT,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GREY})


def page(title, subtitle):
    fig = plt.figure(figsize=(16, 9), dpi=200)
    fig.patch.set_facecolor(BG)
    # red strip down the left side, like a cinema poster edge
    fig.patches.append(plt.Rectangle((0, 0), 0.018, 1, transform=fig.transFigure,
                                     facecolor=RED, edgecolor="none", zorder=0))
    # heading band with the project name, then the page title under it
    fig.patches.append(plt.Rectangle((0.018, 0.905), 0.982, 0.095, transform=fig.transFigure,
                                     facecolor="#14141A", edgecolor="none", zorder=0))
    fig.patches.append(plt.Rectangle((0.018, 0.898), 0.982, 0.007, transform=fig.transFigure,
                                     facecolor=RED, edgecolor="none", zorder=0))
    fig.text(0.04, 0.978, "NETFLIX CONTENT ANALYSIS", fontsize=15, fontweight="bold",
             color=RED, va="top")
    fig.text(0.04, 0.945, title, fontsize=24, fontweight="bold", color=TEXT, va="top")
    fig.text(0.965, 0.955, "8,807 titles  -  up to Sep 2021", fontsize=11, color=MUTED,
             ha="right", va="top")
    fig.text(0.04, 0.878, subtitle, fontsize=12, color=MUTED, va="top")
    fig.text(0.04, 0.025, "Data: Netflix titles catalogue, 8,807 titles, additions up to Sep 2021. Genres and countries are split before counting.",
             fontsize=9.5, color=MUTED)
    return fig


def style(ax, title=None):
    ax.set_facecolor(PANEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.grid(color=GREY, lw=0.6); ax.set_axisbelow(True)
    ax.tick_params(labelsize=10)
    if title:
        ax.set_title(title, fontsize=13, fontweight="bold", color=TEXT, loc="left", pad=12)


def kpi(fig, x, label, value, note):
    fig.patches.append(plt.Rectangle((x, 0.705), 0.145, 0.115, transform=fig.transFigure,
                                     facecolor=PANEL, edgecolor=GREY, zorder=0))
    fig.patches.append(plt.Rectangle((x, 0.705), 0.145, 0.01, transform=fig.transFigure,
                                     facecolor=RED, edgecolor="none", zorder=1))
    fig.text(x + 0.012, 0.800, label.upper(), fontsize=9.5, color=MUTED, fontweight="bold")
    fig.text(x + 0.012, 0.772, value, fontsize=20, fontweight="bold", color=TEXT)
    fig.text(x + 0.012, 0.735, note, fontsize=9.5, color=MUTED)


def save(fig, name):
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / name
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def page_overview(df):
    fig = page("Catalogue Overview", "What is in the catalogue, and how fast Netflix added titles")
    movies = (df["type"] == "Movie").sum()
    shows = (df["type"] == "TV Show").sum()
    countries = explode_column(df, "country")["country"].nunique()
    cards = [("Total titles", f"{len(df):,}", "movies + TV shows"),
             ("Movies", f"{movies:,}", f"{movies / len(df) * 100:.0f}% of catalogue"),
             ("TV shows", f"{shows:,}", f"{shows / len(df) * 100:.0f}% of catalogue"),
             ("Countries", f"{countries}", "after splitting co-productions"),
             ("Median lag", f"{df['lag_years'].median():.0f} year", "release to added"),
             ("Data ends", "Sep 2021", "not current catalogue")]
    for i, (label, value, note) in enumerate(cards):
        kpi(fig, 0.04 + i * 0.155, label, value, note)

    added = (df[df["year_added"].between(2014, 2021)]
             .groupby(["year_added", "type"]).size().unstack(fill_value=0))
    ax = fig.add_axes([0.06, 0.375, 0.50, 0.255]); style(ax, "Titles added per year, stacked by type (2021 is partial)")
    ax.fill_between(added.index, added["Movie"], color=RED, alpha=0.85, label="Movies")
    ax.fill_between(added.index, added["Movie"], added["Movie"] + added["TV Show"],
                    color="#F5F5F1", alpha=0.75, label="TV shows")
    ax.set_ylabel("Titles added"); ax.legend(frameon=False, fontsize=10, labelcolor=TEXT)
    ax.set_xticks(added.index)

    ax = fig.add_axes([0.62, 0.36, 0.17, 0.29]); ax.set_facecolor(PANEL)
    ax.set_title("Movies vs TV", fontsize=13, fontweight="bold", color=TEXT, loc="left", pad=12)
    wedges, _ = ax.pie([movies, shows], colors=[RED, GREY], startangle=90,
                       counterclock=False, wedgeprops=dict(width=0.45, edgecolor=BG, linewidth=2))
    ax.text(0, 0, f"{movies / len(df) * 100:.0f}%\nmovies", ha="center", va="center",
            fontsize=12, fontweight="bold", color=TEXT)

    release = df[df["release_year"].between(1990, 2021)].groupby(["release_year", "type"]).size().unstack(fill_value=0)
    ax = fig.add_axes([0.83, 0.375, 0.135, 0.255]); style(ax, "By release year")
    ax.plot(release.index, release["Movie"], color=RED, lw=2.4, label="Movies")
    ax.plot(release.index, release["TV Show"], color=TEXT, lw=2.4, label="TV")
    ax.legend(frameon=False, fontsize=8.5, labelcolor=TEXT)
    ax.tick_params(labelsize=8.5)

    monthly = (df[df["date_added"] >= "2018-01-01"]
               .groupby(df["date_added"].dt.to_period("M")).size())
    ax = fig.add_axes([0.06, 0.10, 0.50, 0.22]); style(ax, "Monthly additions since 2018, with 6 month average")
    x = monthly.index.to_timestamp()
    ax.bar(x, monthly.values, width=22, color=GREY)
    ax.plot(x, monthly.rolling(6).mean().values, color=RED, lw=2.6)
    ax.set_ylabel("Titles per month")

    fig.text(0.62, 0.305, "What I noticed", fontsize=13, fontweight="bold", color=TEXT)
    fig.text(0.62, 0.275,
             "- Additions peaked around 2019, then slowed.\n"
             "- TV share grew over time but movies are still\n  about 70% of the catalogue.\n"
             "- Most titles were released recently. Median lag\n  from release to Netflix is about 1 year.\n"
             "- 2021 looks low because the data stops in Sep.",
             fontsize=11, color=MUTED, va="top")
    return save(fig, "01-catalogue-overview.png")


def page_genres(df):
    fig = page("Genres", "Genres are split first, one title can belong to more than one genre")
    genres = explode_column(df, "listed_in")
    top = genres["listed_in"].value_counts().head(12)
    ax = fig.add_axes([0.06, 0.465, 0.50, 0.355]); ax.axis("off"); ax.set_facecolor(PANEL)
    ax.set_title("Top genres, block size = number of titles", fontsize=13,
                 fontweight="bold", color=TEXT, loc="left", pad=12)
    blocks = list(top.items())
    rows = [blocks[:3], blocks[3:7], blocks[7:]]
    y, heights = 0.68, [0.32, 0.30, 0.30]
    for row, h in zip(rows, heights):
        total = sum(v for _, v in row); x = 0
        for j, (name, v) in enumerate(row):
            w = v / total
            ax.add_patch(plt.Rectangle((x, y), w - 0.008, h - 0.02,
                                       facecolor=[RED, DARKRED, GREY, "#5A0A0E"][j % 4],
                                       edgecolor=BG, linewidth=2))
            if w > 0.14:
                ax.text(x + w / 2, y + h / 2, f"{name}\n{v:,}", ha="center", va="center",
                        color=TEXT, fontsize=9.5, fontweight="bold")
            x += w
        y -= h
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    top5 = genres["listed_in"].value_counts().head(5).index
    trend = (genres[genres["listed_in"].isin(top5) & genres["year_added"].between(2015, 2020)]
             .groupby(["year_added", "listed_in"]).size().unstack(fill_value=0))
    ax = fig.add_axes([0.62, 0.465, 0.345, 0.355]); style(ax, "Genre additions trend, 2015-2020")
    for col in trend.columns:
        ax.plot(trend.index, trend[col], marker="o", lw=2.2, label=col)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=TEXT)
    ax.set_ylabel("Titles added")

    matrix = (genres.groupby(["listed_in", "type"]).size().unstack(fill_value=0)
              .loc[top.head(10).index])
    matrix_pct = matrix.div(matrix.sum(axis=1), axis=0) * 100
    ax = fig.add_axes([0.17, 0.10, 0.39, 0.28]); style(ax, "Genre mix by type, % movie vs TV")
    y = range(len(matrix_pct))
    ax.barh(y, matrix_pct["Movie"], color=RED, label="Movie")
    ax.barh(y, matrix_pct["TV Show"], left=matrix_pct["Movie"], color=GREY, label="TV show")
    ax.set_yticks(list(y), matrix_pct.index, fontsize=9)
    ax.invert_yaxis(); ax.set_xlabel("% of titles in genre")
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXT, loc="lower right")

    fig.text(0.62, 0.365, "Reading this page", fontsize=13, fontweight="bold", color=TEXT)
    fig.text(0.62, 0.335,
             "- International Movies and Dramas are the\n  biggest genre labels.\n\n"
             "- Genre counts add up to more than 8,807\n  because titles have multiple genres.\n\n"
             "- That is why I show shares inside each\n  genre instead of one total pie chart.",
             fontsize=11, color=MUTED, va="top")
    return save(fig, "02-genres.png")


def page_countries(df):
    fig = page("Countries and Co-productions", "Countries are split first, so co-productions count for each country")
    countries = explode_column(df, "country")
    top = countries["country"].value_counts().head(12)
    ax = fig.add_axes([0.14, 0.465, 0.42, 0.355]); style(ax, "Top countries by number of titles")
    vals = top.values[::-1]
    ax.hlines(top.index[::-1], 0, vals, color=RED, lw=2.6)
    ax.plot(vals, top.index[::-1], "o", color=RED, ms=8)
    for i, v in enumerate(vals):
        ax.text(v + 60, i, f"{v:,}", va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(0, top.max() * 1.18); ax.set_xlabel("Titles")
    ax.tick_params(labelsize=9.5)

    coprod = (df.groupby(df["year_added"].between(2014, 2020).map({True: "2014-2020", False: "other"}))
              ["is_coproduction"].mean() * 100)
    by_year = df[df["year_added"].between(2014, 2020)].groupby("year_added")["is_coproduction"].mean() * 100
    ax = fig.add_axes([0.62, 0.465, 0.345, 0.355]); style(ax, "Co-production share of additions %")
    ax.fill_between(by_year.index, by_year.values, color=RED, alpha=0.25)
    ax.plot(by_year.index, by_year.values, color=RED, lw=2.8, marker="o", ms=6)
    for x, v in zip(by_year.index, by_year.values):
        ax.text(x, v + 0.5, f"{v:.0f}%", ha="center", fontsize=9.5, color=TEXT)
    ax.set_ylabel("% with 2+ countries"); ax.set_ylim(0, by_year.max() * 1.3)
    ax.set_xticks(by_year.index)

    genres = explode_column(df, "listed_in")
    both = explode_column(genres, "country")
    top_countries = top.head(6).index
    top_genres = genres["listed_in"].value_counts().head(6).index
    matrix = (both[both["country"].isin(top_countries) & both["listed_in"].isin(top_genres)]
              .groupby(["country", "listed_in"]).size().unstack(fill_value=0)
              .reindex(index=top_countries, columns=top_genres, fill_value=0))
    ax = fig.add_axes([0.14, 0.10, 0.42, 0.28]); ax.set_facecolor(PANEL)
    ax.set_title("Country x genre, number of titles", fontsize=13, fontweight="bold",
                 color=TEXT, loc="left", pad=12)
    ax.imshow(matrix.values, cmap="Reds", aspect="auto")
    ax.set_xticks(range(len(matrix.columns)), matrix.columns, rotation=20, ha="right", fontsize=8.5)
    ax.set_yticks(range(len(matrix.index)), matrix.index, fontsize=9.5)
    for i in range(len(matrix.index)):
        for j in range(len(matrix.columns)):
            v = matrix.values[i, j]
            ax.text(j, i, f"{v}", ha="center", va="center", fontsize=9,
                    color=TEXT if v > matrix.values.max() * 0.45 else "#14141A",
                    fontweight="bold")

    missing_country = df["country"].isna().sum()
    fig.text(0.62, 0.365, "What I noticed", fontsize=13, fontweight="bold", color=TEXT)
    fig.text(0.62, 0.335,
             f"- United States is first with {top.iloc[0]:,} titles,\n  then India and United Kingdom.\n\n"
             f"- About {df['is_coproduction'].mean() * 100:.0f}% of titles list more than\n  one country.\n\n"
             f"- Country is missing for {missing_country:,} titles,\n  so country shares are of known titles only.",
             fontsize=11, color=MUTED, va="top")
    return save(fig, "03-countries.png")


def page_ratings(df):
    fig = page("Ratings, Duration and Lag", "Who the content is for, how long it is, and how old it was when added")
    order = ["Kids", "Family / PG", "Teen", "Adult", "Not rated"]
    mix = (df.groupby(["type", "rating_group"]).size().unstack(fill_value=0)
           .reindex(columns=order, fill_value=0))
    mix_pct = mix.div(mix.sum(axis=1), axis=0) * 100
    ax = fig.add_axes([0.06, 0.465, 0.50, 0.355]); style(ax, "Audience rating mix by type, %")
    colours = ["#7BD88F", "#F5C518", "#F2762E", RED, GREY]
    left = np.zeros(len(mix_pct))
    for col, colour in zip(order, colours):
        ax.barh(mix_pct.index, mix_pct[col], left=left, color=colour, label=col)
        for i, (v, l) in enumerate(zip(mix_pct[col], left)):
            if v > 6:
                ax.text(l + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                        fontsize=10, fontweight="bold", color="#14141A")
        left += mix_pct[col].values
    ax.set_xlabel("% of titles"); ax.legend(frameon=False, fontsize=9, labelcolor=TEXT,
                                           ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16))

    movies = df[df["type"] == "Movie"]["duration_min"].dropna()
    ax = fig.add_axes([0.62, 0.465, 0.345, 0.355]); style(ax, "Movie duration distribution")
    counts, edges = np.histogram(movies.clip(upper=200), bins=30)
    centres = (edges[:-1] + edges[1:]) / 2
    ax.fill_between(centres, counts, color=RED, alpha=0.3)
    ax.plot(centres, counts, color=RED, lw=2.6)
    ax.axvline(movies.median(), color=TEXT, ls="--", lw=2,
               label=f"Median {movies.median():.0f} min")
    ax.set_xlabel("Minutes (capped at 200)"); ax.set_ylabel("Movies")
    ax.legend(frameon=False, fontsize=9.5, labelcolor=TEXT)

    seasons = df[df["type"] == "TV Show"]["seasons"].value_counts().sort_index().head(8)
    ax = fig.add_axes([0.06, 0.10, 0.50, 0.28]); style(ax, "TV shows by number of seasons")
    ax.bar(seasons.index.astype(int).astype(str), seasons.values, color=RED)
    for i, v in enumerate(seasons.values):
        ax.text(i, v + 35, f"{v:,}", ha="center", fontsize=9.5, color=TEXT)
    ax.set_xlabel("Seasons"); ax.set_ylabel("TV shows")
    ax.set_ylim(0, seasons.max() * 1.18)

    lag = df["lag_years"].clip(lower=0, upper=30).dropna()
    ax = fig.add_axes([0.62, 0.10, 0.345, 0.28]); style(ax, "Years from release to being added")
    counts, edges = np.histogram(lag, bins=30)
    centres = (edges[:-1] + edges[1:]) / 2
    ax.bar(centres, counts, width=0.85, color=GREY)
    ax.axvline(lag.median(), color=RED, lw=2.6, label=f"Median {lag.median():.0f} year")
    ax.set_xlabel("Lag in years (capped at 30)"); ax.set_ylabel("Titles")
    ax.legend(frameon=False, fontsize=9.5, labelcolor=TEXT)
    return save(fig, "04-ratings-and-duration.png")


def page_people(df):
    fig = page("Directors, Cast and Descriptions", "People with the most titles, and words used most in descriptions")
    directors = explode_column(df, "director")["director"].value_counts().head(10)
    ax = fig.add_axes([0.15, 0.465, 0.41, 0.355]); style(ax, "Directors with most titles")
    vals = directors.values[::-1]
    ax.hlines(directors.index[::-1], 0, vals, color=RED, lw=2.6)
    ax.plot(vals, directors.index[::-1], "o", color=RED, ms=8)
    for i, v in enumerate(vals):
        ax.text(v + 0.4, i, f"{v}", va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(0, directors.max() * 1.2); ax.set_xlabel("Titles")
    ax.tick_params(labelsize=9.5)

    cast = explode_column(df, "cast")["cast"].value_counts().head(10)
    ax = fig.add_axes([0.72, 0.465, 0.245, 0.355]); style(ax, "Cast with most titles")
    ax.barh(cast.index[::-1], cast.values[::-1], color=GREY)
    for i, v in enumerate(cast.values[::-1]):
        ax.text(v + 0.7, i, f"{v}", va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(0, cast.max() * 1.22); ax.set_xlabel("Titles")
    ax.tick_params(labelsize=9)

    keywords = description_keywords(df, top=14)
    ax = fig.add_axes([0.06, 0.10, 0.50, 0.28]); style(ax, "Most common words in descriptions (stopwords removed)")
    ax.bar(keywords.index, keywords.values, color=RED)
    ax.tick_params(axis="x", rotation=35, labelsize=9.5)
    ax.set_ylabel("Mentions")

    recent = (df.sort_values("date_added", ascending=False)
              [["title", "type", "release_year", "rating"]].head(6))
    ax = fig.add_axes([0.62, 0.10, 0.345, 0.28]); ax.axis("off"); ax.set_facecolor(PANEL)
    ax.set_title("Most recently added titles in this data", fontsize=13,
                 fontweight="bold", color=TEXT, loc="left", pad=14)
    cell_text = [[str(r.title)[:34], r.type, str(int(r.release_year)), str(r.rating)]
                 for r in recent.itertuples()]
    tbl = ax.table(cellText=cell_text, colLabels=["Title", "Type", "Released", "Rating"],
                   loc="center")
    tbl.auto_set_font_size(False); tbl.set_fontsize(9.5); tbl.scale(1, 1.65)
    for (row_i, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(GREY); cell.set_text_props(color=TEXT)
        cell.set_facecolor("#0B0B0F" if row_i == 0 else PANEL)
        if row_i == 0:
            cell.set_text_props(color=RED, fontweight="bold")
    return save(fig, "05-people-and-descriptions.png")


def build_all(df):
    return [page_overview(df), page_genres(df), page_countries(df),
            page_ratings(df), page_people(df)]
