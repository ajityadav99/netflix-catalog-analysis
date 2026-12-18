"""What is in the Netflix catalogue, and how did additions change from 2016 to 2020?

Run:  python -m src.analysis   (downloads the data first if needed)
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.data import clean, download, explode_list

REPORTS = Path(__file__).resolve().parents[1] / "reports"
FIG = REPORTS / "figures"
INK, INK_2, GRID = "#191919", "#666666", "#e6e6e6"
COLORS = {"Movie": "#257de0", "TV Show": "#f47230"}
LABELS = {"Movie": "Movies", "TV Show": "TV shows"}
YEARS = range(2016, 2021)  # complete years with more than 400 additions each


def style(ax, grid_axis="y") -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(INK_2)
    ax.tick_params(colors=INK_2)
    ax.title.set_color(INK)
    ax.xaxis.label.set_color(INK_2)
    ax.yaxis.label.set_color(INK_2)
    ax.grid(axis=grid_axis, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def save(fig, name: str) -> None:
    fig.text(0.01, 0.01, "Source: Netflix titles listed in January 2021, via TidyTuesday / Kaggle",
             fontsize=7, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def stacked(ax, table: pd.DataFrame, horizontal: bool = False) -> None:
    base = pd.Series(0, index=table.index)
    for kind, color in COLORS.items():
        if horizontal:
            ax.barh(table.index, table[kind], left=base, color=color, label=LABELS[kind],
                    height=0.65, edgecolor="white", linewidth=1.5)
        else:
            ax.bar(table.index, table[kind], bottom=base, color=color, label=LABELS[kind],
                   width=0.65, edgecolor="white", linewidth=1.5)
        base = base + table[kind]
    ax.legend(frameon=False, labelcolor=INK)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    df = clean(pd.read_csv(download()))
    recent = df[df.year_added.isin(YEARS)].astype({"year_added": int})

    # 1. Additions by year
    added = recent.groupby(["year_added", "type"]).size().unstack()
    tv_share = added["TV Show"] / added.sum(axis=1)
    fig, ax = plt.subplots(figsize=(7, 4))
    stacked(ax, added)
    for year, total in added.sum(axis=1).items():
        ax.text(year, total + 30, f"{total:,}\n{tv_share[year]:.0%} TV", ha="center", fontsize=8, color=INK)
    ax.set_ylim(0, added.sum(axis=1).max() * 1.18)
    ax.set_title("Titles still listed in January 2021, by year added")
    style(ax)
    save(fig, "additions_by_year.png")

    # 2. Countries (a co-production counts once for each country)
    by_country = explode_list(df, "country")
    country = by_country.groupby(["country", "type"]).size().unstack(fill_value=0)
    country["total"] = country.sum(axis=1)
    top = country.nlargest(10, "total")
    fig, ax = plt.subplots(figsize=(7, 4.4))
    stacked(ax, top.iloc[::-1], horizontal=True)
    for name, row in top.iterrows():
        ax.text(row.total + 25, name, f"{row['TV Show'] / row.total:.0%} TV", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, top.total.max() * 1.12)
    ax.set_title("Top 10 producing countries (number of titles)")
    style(ax, "x")
    save(fig, "top_countries.png")

    # 3. Genres
    genres = explode_list(df, "listed_in")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, kind in zip(axes, COLORS):
        share = (genres[genres.type == kind].listed_in.value_counts() / (df.type == kind).sum() * 100).head(8)[::-1]
        bars = ax.barh(share.index, share.values, color=COLORS[kind], height=0.65)
        ax.bar_label(bars, fmt="%.0f%%", fontsize=8, color=INK, padding=2)
        ax.set_title(f"{LABELS[kind]}: % tagged with each genre", fontsize=10)
        style(ax, "x")
    save(fig, "genres.png")

    # 4. How new are titles when they are added?
    known = recent.dropna(subset=["age_when_added"])
    fresh = (known.age_when_added <= 1).groupby([known.year_added, known.type]).mean().unstack() * 100
    fig, ax = plt.subplots(figsize=(7, 4))
    for kind, color in COLORS.items():
        ax.plot(fresh.index, fresh[kind], color=color, lw=2, marker="o", ms=7)
        ax.annotate(f"{LABELS[kind]} {fresh[kind].iloc[-1]:.0f}%", (fresh.index[-1], fresh[kind].iloc[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_xlim(2015.8, 2020.9)
    ax.set_xticks(list(YEARS))
    ax.set_ylim(0, 100)
    ax.set_xlabel("Year added")
    ax.set_title("% of added titles released the same year or the year before")
    style(ax)
    save(fig, "freshness.png")

    # 5. Adult-rated share by country
    rated = by_country[by_country.country.isin(top.index)].dropna(subset=["adult"])
    adult = (rated.groupby("country").adult.mean().astype(float) * 100).sort_values()
    overall = float(df.adult.dropna().mean() * 100)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.barh(adult.index, adult.values, color=COLORS["Movie"], height=0.65)
    for name, value in adult.items():
        ax.text(1, name, f"{value:.0f}%", fontsize=9, color="white", va="center")
    ax.axvline(overall, color=INK_2, ls="--", lw=1)
    ax.text(overall, -0.95, f" all titles {overall:.0f}%", fontsize=8, color=INK_2, va="center")
    ax.set_ylim(-1.3, len(adult) - 0.4)
    ax.set_title("% of titles rated for adults (TV-MA, R or NC-17)")
    style(ax, "x")
    save(fig, "adult_share.png")

    # 6. Are movies getting shorter, or is the mix changing? Check within dramas too.
    movies = df[(df.type == "Movie") & df.release_year.between(2010, 2020)]
    dramas = movies[movies.listed_in.str.contains(r"\bDramas\b")]
    length = pd.DataFrame({"All movies": movies.groupby("release_year").minutes.median(),
                           "Dramas only": dramas.groupby("release_year").minutes.median()})
    fig, ax = plt.subplots(figsize=(7, 4))
    for (name, s), color in zip(length.items(), COLORS.values()):
        ax.plot(s.index, s.values, color=color, lw=2, marker="o", ms=5)
        ax.annotate(name, (s.index[-1], s.iloc[-1]), xytext=(8, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK)
    ax.set_xlim(2009.7, 2021.8)
    ax.set_xticks(range(2010, 2021, 2))
    ax.set_ylim(0, 130)
    ax.set_xlabel("Release year")
    ax.set_title("Median movie length (minutes)")
    style(ax)
    save(fig, "movie_length.png")

    known_country = df.country.notna().sum()
    us = country.loc["United States", "total"] / known_country
    lines = [
        "# Results summary (auto-generated by src/analysis.py)", "",
        f"- Catalogue: {len(df):,} titles, {(df.type == 'Movie').mean():.0%} movies and {(df.type == 'TV Show').mean():.0%} TV shows.",
        f"- TV share of additions: {tv_share[2018]:.0%} in 2018, {tv_share[2020]:.0%} in 2020 (2016: {tv_share[2016]:.0%}).",
        f"- The United States is credited on {us:.0%} of titles with a known country; India is second with {country.loc['India', 'total']:,} titles.",
        f"- TV share by country: South Korea {country.loc['South Korea', 'TV Show'] / country.loc['South Korea', 'total']:.0%}, "
        f"Japan {country.loc['Japan', 'TV Show'] / country.loc['Japan', 'total']:.0%}, India {country.loc['India', 'TV Show'] / country.loc['India', 'total']:.0%}.",
        f"- New when added (released that year or the year before): movies {fresh.loc[2016, 'Movie']:.0f}% in 2016, {fresh.loc[2020, 'Movie']:.0f}% in 2020; "
        f"TV shows {fresh.loc[2016, 'TV Show']:.0f}% in 2016, {fresh.loc[2020, 'TV Show']:.0f}% in 2020.",
        f"- Rated for adults: {overall:.0f}% of all titles; {adult.index[-1]} {adult.iloc[-1]:.0f}%, {adult.index[0]} {adult.iloc[0]:.0f}%.",
        f"- Median movie length, 2010 to 2020 releases: all movies {length.iloc[0, 0]:.0f} to {length.iloc[-1, 0]:.0f} min; "
        f"dramas only {length.iloc[0, 1]:.0f} to {length.iloc[-1, 1]:.0f} min.",
    ]
    (REPORTS / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
