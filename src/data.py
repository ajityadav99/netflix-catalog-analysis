"""Download, verify and clean the Netflix titles dataset."""
from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.getenv("NETFLIX_DATA_DIR", ROOT / "data" / "raw"))
DATA_PATH = RAW / "netflix_titles.csv"
URL = ("https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/"
       "data/2021/2021-04-20/netflix_titles.csv")
SHA256 = "7a3aaf076348237cef99e678025d2fed84b9212fddde5c09370e2a10cb9fc143"
ADULT_RATINGS = {"TV-MA", "R", "NC-17"}


def download() -> Path:
    if not DATA_PATH.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, DATA_PATH)
    digest = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()
    if digest != SHA256:
        raise RuntimeError(f"Checksum mismatch for {DATA_PATH} ({digest})")
    return DATA_PATH


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["added"] = pd.to_datetime(df.date_added.str.strip(), format="%B %d, %Y", errors="coerce")
    df["year_added"] = df.added.dt.year
    # A few titles are dated before their release year; their age is unknown, not negative
    age = df.year_added - df.release_year
    df["age_when_added"] = age.where(age >= 0)
    minutes = df.duration.str.extract(r"^(\d+) min$")[0].astype(float)
    df["minutes"] = minutes.where(df.type == "Movie")
    df["adult"] = df.rating.isin(ADULT_RATINGS).where(df.rating.notna())
    return df


def explode_list(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """One row per listed value ('India, France' becomes two rows), ignoring blanks and repeats."""
    out = df.dropna(subset=[column]).assign(**{column: lambda d: d[column].str.split(",")}).explode(column)
    out[column] = out[column].str.strip()
    return out[out[column] != ""].drop_duplicates(["show_id", column])
