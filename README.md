# Netflix Catalogue Analysis

![CI](https://github.com/ajityadav99/netflix-catalog-analysis/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![pandas](https://img.shields.io/badge/pandas-analysis-150458)

An exploratory analysis of the **7,787 movies and TV shows listed on Netflix in January 2021**: what is in the catalogue, where it comes from, and how the titles added changed between 2016 and 2020.

## Key findings

- **TV is regaining share.** TV shows were 26% of the titles added in 2018 and 35% of those added in 2020.
- **Movies and TV moved in opposite directions on newness.** The share of added movies that were new (released that year or the year before) fell from 75% in 2016 to 45% in 2020. For TV shows it rose from 50% to 77%.
- **Countries play different roles.** The United States is credited on 45% of titles with a known country. India is second and almost all movies (8% TV), while South Korea (74%) and Japan (64%) are mostly TV.
- **Maturity ratings vary widely by country.** 78% of Spanish titles are rated for adults, against 25% of Indian titles and 45% overall.
- **Movies in the catalogue got shorter.** Median length fell from 106 minutes for 2010 releases to 94 for 2020. The same 12-minute drop appears within dramas alone, so a changing genre mix doesn't explain all of it.

![Additions by year](reports/figures/additions_by_year.png)
![Freshness](reports/figures/freshness.png)
![Top countries](reports/figures/top_countries.png)
![Adult share](reports/figures/adult_share.png)
![Movie length](reports/figures/movie_length.png)
![Genres](reports/figures/genres.png)

## What the data can't tell you

- **It is a snapshot, not a history.** Titles that left before January 2021 are missing. Additions for earlier years are undercounted, and part of any trend by year added may reflect which titles stayed.
- **It counts titles, not viewing.** A large share of the catalogue doesn't mean a large share of watch time.
- **Release year is less clear for TV.** A show has many seasons but only one release year in the data, so treat TV newness as approximate.
- **Country and genre overlap.** A co-production counts once for each country, and most titles have several genres, so those shares add up to more than 100%.

## Data cleaning

- Multi-value country and genre fields are split into one row per value, and blank entries are dropped.
- 12 titles have an added date earlier than their release year. Their age is treated as unknown rather than negative.
- Missing countries (507), dates (10) and ratings (7) are left out of the charts that need them, not guessed.
- The download is checked against a pinned SHA-256 checksum, and the cleaning rules have tests.

## Reproduce

```bash
git clone https://github.com/ajityadav99/netflix-catalog-analysis.git
cd netflix-catalog-analysis
pip install -r requirements.txt
pytest -q
python -m src.analysis        # downloads 3 MB on first run, then writes reports/
```

## Project structure

```
├── src/data.py          download, checksum and cleaning
├── src/analysis.py      charts and written summary
├── tests/test_data.py   tests for the cleaning rules
└── reports/             figures and summary.md
```

## Data source

Netflix Movies and TV Shows (Shivam Bansal, Kaggle), as published by [TidyTuesday, 20 April 2021](https://github.com/rfordatascience/tidytuesday/tree/main/data/2021/2021-04-20). This is an independent project, not affiliated with Netflix.

## License

MIT (code only)
