# Netflix Content Analysis

I analysed the Netflix titles catalogue dataset. It has 8,807 titles,
6,131 movies (70%) and 2,676 TV shows (30%). Additions in the data go
up to September 2021, so this is not the current Netflix catalogue.

One important thing in this dataset: genres, countries, directors and
cast are stored as comma separated text. I split them before counting,
otherwise genre and country numbers come out wrong. That also means
genre counts add up to more than 8,807 because one title can have
more than one genre.

## Dashboard pages

![Catalogue Overview](assets/01-catalogue-overview.png)

![Genres](assets/02-genres.png)

![Countries](assets/03-countries.png)

![Ratings and Duration](assets/04-ratings-and-duration.png)

![People and Descriptions](assets/05-people-and-descriptions.png)

## Things I found

1. Additions peaked around 2019 with about 2,000 titles added that
   year. 2021 looks lower because the data stops in September.

2. International Movies (2,752) and Dramas (2,427) are the biggest
   genre labels. Comedies are third with 1,674.

3. United States has the most titles with 3,689, then India with
   1,046 and United Kingdom with 804. In total 127 countries appear
   after splitting co-productions. About 15% of titles list more
   than one country. Country is missing for 831 titles.

4. India is strong in International Movies, Japan is strong in
   International TV Shows. The country and genre heatmap on page 3
   shows this clearly.

5. Most content is for adults and teens. TV-MA alone is 3,207 titles.
   I grouped ratings into Kids, Family/PG, Teen, Adult and Not rated
   so movies and TV shows can be compared together.

6. Median movie duration is about 98 minutes. Most TV shows have
   only 1 season (1,793 of them).

7. Median time from release year to being added on Netflix is about
   1 year, so the catalogue is mostly recent content.

8. Rajiv Chilaka has the most director credits with 22 titles.
   Anupam Kher has the most cast appearances with 43.

## Notes on the code

- src/data.py loads and cleans the data, splits genres and countries,
  groups ratings, and extracts movie minutes and TV seasons.
- A few rows have duration written in the rating column. I treat
  those ratings as missing.
- src/dashboard.py makes the five dashboard images in assets/.
- Summary tables are saved in data/ when the script runs.
- The old visualize_content.py and notebooks are still in the project
  for the original exploration.

## Running the code

```
pip install -r requirements.txt
python scripts/build_dashboard.py
python -m unittest discover -s tests -v
```

## Folder structure

```
assets/            dashboard pages
data/              summary tables made by the script
netflix_titles.csv/  original dataset folder
notebooks/         exploration notebooks
scripts/           build_dashboard.py
src/               data and dashboard code
tests/             checks for counts and cleaning
```

## Tools used

Python, pandas, matplotlib

Mohammed Ismail Pasha
GitHub: https://github.com/ISMAILPASHA
LinkedIn: https://www.linkedin.com/in/ismail-pasha-368722378
