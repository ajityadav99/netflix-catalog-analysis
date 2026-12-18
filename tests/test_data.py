import pandas as pd
import pytest

from src.data import clean, explode_list


@pytest.fixture
def raw():
    return pd.DataFrame({
        "show_id": ["s1", "s2", "s3"], "type": ["Movie", "TV Show", "Movie"],
        "country": ["India, France", ", Japan", None],
        "date_added": [" August 14, 2020", "May 1, 2018", None],
        "release_year": [2018, 2019, 2000], "rating": ["R", "TV-Y", None],
        "duration": ["95 min", "2 Seasons", "80 min"],
    })


def test_dates_and_age(raw):
    df = clean(raw)
    assert df.year_added[0] == 2020 and df.age_when_added[0] == 2
    assert pd.isna(df.age_when_added[1])  # added before release: unknown, not negative
    assert pd.isna(df.year_added[2])


def test_minutes_only_for_movies(raw):
    minutes = clean(raw).minutes
    assert minutes[0] == 95 and pd.isna(minutes[1])


def test_missing_rating_stays_missing(raw):
    adult = clean(raw).adult
    assert adult[0] and not adult[1] and pd.isna(adult[2])


def test_explode_ignores_blanks_and_missing(raw):
    assert explode_list(raw, "country").country.tolist() == ["India", "France", "Japan"]
