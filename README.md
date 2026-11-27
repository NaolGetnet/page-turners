# Page Turners

**Page Turners** is an interactive book exploration and data analysis application built with Python and Streamlit. It uses the Goodbooks-10k dataset to explore what makes books popular and highly rated.

The project combines data cleaning, manipulation, statistical analysis, visualisation and an interactive web interface. The goal is not only to display book information, but also to let users investigate patterns in publication history, ratings, popularity, authors and genres.

## 1. Project goals

The application explores questions such as:

- How has book publishing changed over time?
- Which books are highly rated when the number of reader ratings is considered?
- Are popular books necessarily better rated?
- Which authors have the strongest average ratings?
- Which genres contain the most books, receive the highest ratings or attract the most reader activity?

The app has three main areas:

1. **Home** – a welcoming starting page with a selection of books.
2. **Explore Books** – an interactive area for browsing books and exploring genres.
3. **Insights** – analyses and charts that investigate patterns in the dataset.

## 2. Dataset

Page Turners is based on [Goodbooks-10k](https://github.com/zygmuntz/goodbooks-10k), a public dataset containing information about 10,000 books and approximately six million user ratings.

The project uses local CSV files. The main files include:

| File | Purpose |
|---|---|
| `books_clean.csv` | Main book information, including title, authors, publication year, average rating and rating counts |
| `ratings.csv` | User ratings associated with books |
| `book_tags_clean.csv` | Relationships between books and tags |
| `tags.csv` | Tag identifiers and tag names |
| `to_read.csv` | Books users have marked as wanting to read |

Some important book-level columns are `title`, `authors`, `average_rating`, `ratings_count`, `original_publication_year` and `language_code`.

## 3. Technologies

| Library | Use |
|---|---|
| Python | Main programming language |
| Pandas | Loading, cleaning, filtering, grouping and transforming data |
| NumPy | Numerical operations where needed |
| Streamlit | Interactive web application |
| Plotly Express | Interactive charts |
| Matplotlib | Data exploration and analysis work |

## 4. Project structure

```text
page-turners/
├── app.py
├── page_views/
│   ├── explore_books.py
│   └── insights.py
├── src/
│   └── analysis.py
├── data/
│   ├── books_clean.csv
│   ├── book_tags_clean.csv
│   ├── ratings.csv
│   ├── tags.csv
│   └── to_read.csv
├── README.md
└── requirements.txt
```

- `app.py` is the entry point. It configures Streamlit and sets up navigation.
- `page_views/` contains the code that builds the pages.
- `explore_books.py` contains the book-browsing and genre-exploration interface.
- `insights.py` contains the statistical analyses and charts.
- `src/analysis.py` contains shared data loading and analysis logic. Pages import prepared data and helper functions from here.
- `data/` stores the local CSV files.
- `requirements.txt` lists the Python packages needed to run the project.

Keeping shared data preparation in `src/analysis.py` avoids repeating the same loading and preparation code on every page.

## 5. Application pages

### 5.1 Home page

The Home page is the starting point of Page Turners. It introduces the application and gives users an immediate way to start discovering books. A selection of books is displayed in a carousel, making the collection browsable without presenting a large data table immediately.

The book display is handled by the Home page's `display_books()` functionality. The Home page is mainly a discovery and navigation experience; the detailed filters and analyses live on the other pages.

### 5.2 Explore Books page

The Explore Books page lets users investigate the collection more directly through filters, rankings, visualisations and expandable data tables. Users can narrow the book collection and inspect details such as titles, authors, average ratings and rating counts.

#### Genre exploration

The genre explorer uses genre statistics prepared by the shared analysis code. It lets users:

- Choose which measure to compare genres by.
- Set a minimum number of books for a genre to be included.
- Select the genres they want to inspect.
- Compare genres using a bar chart.
- Compare genre popularity and average rating using a scatter plot.
- Open an expandable table to inspect the underlying genre statistics.

The available comparison measures include:

- **Number of books** – how many books are represented in a genre.
- **Average rating** – the mean average rating of books in that genre.
- **Tag frequency** – how frequently the genre's tags appear in the tag data.
- **Total ratings** – the total number of user ratings associated with books in that genre.

The genre comparison scatter plot uses the number of books as a measure of genre popularity and average rating as a measure of reader appreciation. Bubble size represents total ratings. The expandable table provides the numerical values behind the charts.

## 6. Insights page — analysis explained

The Insights page starts with an overview of the data and then presents four analyses. Each analysis is organised as a function that prepares its data, applies user-selected filters, performs a calculation and displays the result.

### 6.1 Shared chart styling

The page defines a colour palette and a continuous colour scale. Two helper functions keep charts consistent:

- `style_chart(fig)` applies the shared layout, font, background, margins, grid lines and legend settings.
- `show_chart(fig, key)` displays a Plotly figure in Streamlit with consistent toolbar settings and a unique key.

This avoids repeating chart-formatting code for every visualisation.

### 6.2 Data preparation

The `prepare_data()` function prepares the shared books DataFrame:

1. Check that the imported `books` DataFrame exists and is not empty.
2. Make a copy so page-level transformations do not modify the shared DataFrame.
3. Convert important columns such as average rating, rating count and publication year to numeric values.
4. Use `errors="coerce"` so values that cannot be converted become missing values rather than causing a conversion error.
5. Remove rows without an average rating, because the analyses need a valid rating.
6. Return the prepared DataFrame. If the data is unavailable, display a message and stop the page.

The prepared DataFrame is passed to the four analysis functions, avoiding repeated preparation of the base data.

### 6.3 Overview metrics

Before the detailed analyses, the page displays four summary metrics:

- Total number of books.
- Overall average rating.
- Total number of user ratings.
- Median publication year.

These figures give users context before they interpret the charts. Optional columns are checked before their metrics are calculated, so the page can display `N/A` when a required column is unavailable.

### Analysis 1 — Books Through Time

**Question:** How has book publishing evolved throughout history?

This analysis counts the number of books by publication year or decade.

**Stages:**

1. Remove rows without `original_publication_year`, because they cannot be placed on a timeline.
2. Convert the publication year to an integer.
3. Find the minimum and maximum years and use them as the limits of a year-range slider.
4. Let the user select a publication period; filter the data to that interval.
5. Let the user group results by individual year or decade using a radio button.
6. When decade grouping is selected, calculate the decade with `year // 10 * 10`. For example, 1997 becomes 1990.
7. Use `groupby("period").size()` to count the books in each period, then `reset_index()` to turn the grouped result back into a DataFrame.
8. Use Plotly Express `px.line()` to display the counts over time, with markers for each period.

The chart describes the books represented in this dataset. It should not automatically be interpreted as the complete historical number of books published worldwide.

### Analysis 2 — Bayesian Book Ratings

**Question:** Which books are highly rated when we also consider how many people rated them?

A simple average can be misleading. A book rated 5.0 by a few people may appear above a book rated 4.7 by thousands. The Bayesian rating balances each book's average with the overall average.

The formula is:

\[
\text{Bayesian Rating} = \frac{v}{v+m}R + \frac{m}{v+m}C
\]

Where:

- `R` is the book's average rating.
- `v` is the number of ratings for that book.
- `C` is the overall average rating across the books in the analysis.
- `m` is the median number of ratings across the books in the analysis.

When a book has many ratings, its own average receives more weight. When it has few ratings, the overall average has more influence.

**Stages:**

1. Keep books with both an average rating and rating count; exclude negative rating counts.
2. Calculate `C` as the mean of book average ratings and `m` as the median of book rating counts.
3. Set `R` and `v` to the corresponding Pandas Series and apply the formula to every book using vectorised operations.
4. Let users rank books by number of user ratings, Bayesian rating or ordinary average rating.
5. Let users set a minimum rating count and select an average-rating range.
6. Apply the selected conditions to create the filtered DataFrame.
7. Map the selected ranking label to its DataFrame column using a dictionary, then sort in descending order.
8. Display summary metrics: number of matching books, total user ratings and highest average rating in the filtered results.
9. Use `pd.cut()` to divide average ratings into labelled intervals. Group by the intervals and count how many books fall into each one.
10. Display the rating distribution as a bar chart.
11. Display the selected number of top books in an expandable table, including title, author, average rating, rating count and Bayesian rating.

The Bayesian score is a ranking aid, not a guarantee that a book is objectively better. Its result depends on the dataset and on the chosen values of `C` and `m`.

### Analysis 3 — Popularity vs. Quality

**Question:** Do the most popular books also receive the highest ratings?

This analysis compares the number of ratings a book has received with its average rating.

**Stages:**

1. Remove rows missing rating counts, average ratings or publication years. Keep only books with a positive rating count.
2. Convert publication years to integers.
3. Add a slider so users can select a publication-year range.
4. Add a number input for minimum ratings and a slider for minimum average rating.
5. Add an author text search. It is case-insensitive, and missing author values are treated as non-matches.
6. Apply all filters. If no books match, display a message instead of creating a chart with empty data.
7. Calculate Spearman correlation by ranking both variables and calculating the correlation between those ranks.
8. Prepare hover information for title, year, rating count, average rating and author when available.
9. Create a scatter plot: x-axis is number of ratings (popularity), y-axis is average rating (quality), bubble size represents rating count and colour represents average rating.
10. Use a logarithmic x-axis because rating counts can vary greatly between books. This makes books with smaller counts easier to see beside very popular books.
11. Add the Spearman result as an annotation inside the chart.

**Interpreting Spearman correlation:**

- Close to `+1`: books with higher popularity tend to have higher ratings.
- Close to `0`: little or no monotonic relationship.
- Close to `-1`: books with higher popularity tend to have lower ratings.

A value such as `0.079` indicates a very weak positive relationship. It is not a percentage, and it does not mean popularity causes higher ratings. The scatter plot also helps identify individual cases, such as less popular books with high average ratings or very popular books with lower ratings.

### Analysis 4 — Author Performance

**Question:** Which credited contributors have the strongest average ratings, and which have the largest number of books in the dataset?

The source `authors` field can contain several comma-separated names. The analysis separates these names so that each credited person can be included in the author-level statistics.

**Stages:**

1. Check that the `authors` column exists. If not, display a message and stop this analysis.
2. Select the author and average-rating columns, remove missing values and make a copy.
3. Use `str.split(",")` to turn each comma-separated author string into a list.
4. Use `explode()` to create one row per credited contributor.
5. Use `str.strip()` to remove extra spaces around names.
6. Group the rows by author with `groupby("authors")`.
7. Use named aggregation to calculate each person's mean average rating and number of books.
8. Let users set a minimum number of books, choose whether to rank by average rating or number of books, and search for an author.
9. Apply the minimum-book and optional name-search filters.
10. Select the correct sorting column based on the ranking choice, sort in descending order and keep up to the top 20.
11. Draw a horizontal bar chart. Bar length represents the selected ranking measure; colour represents average rating. Hover information shows the average rating and number of books.

**Data interpretation note:** The source field contains credited contributor names. Unless the dataset distinguishes contributor roles, this analysis cannot reliably separate authors from translators, illustrators or other credited contributors. A book with multiple credited names contributes to the statistics of each listed person.

## 7. How to run the application

Run the following command from the project root:

```bash
streamlit run app.py
```

### Environment setup (Windows PowerShell)

```powershell
# Create a virtual environment
python -m venv pt_venv

# Activate it
.\pt_venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start the application
streamlit run app.py
```

If PowerShell blocks activation because of its execution policy, use an activation method permitted by your system or activate the environment through your IDE. Make sure the required CSV files are in the expected `data/` directory before starting the app.

## 8. Interactivity and design choices

- **Sliders** select numeric ranges such as publication years or ratings.
- **Select boxes** choose a ranking or comparison measure.
- **Radio buttons** switch between grouping options.
- **Number inputs** set thresholds such as a minimum number of ratings.
- **Text inputs** search for authors.
- **Multiselect controls** choose several genres.
- **Metrics** summarise the currently selected data.
- **Expanders** hide detailed tables until users want to inspect them.

Plotly charts allow users to hover over points or bars to inspect additional information. Shared chart styling makes the analyses look like parts of the same application.

## 9. Notes and limitations

- The analyses describe the Goodbooks-10k dataset and are not a complete representation of every book or reader.
- Average ratings and rating counts are based on the data available in the dataset.
- Bayesian ratings balance book-level ratings with the overall average; they do not remove every possible source of bias.
- Correlation does not establish causation.
- Author-level results depend on the contributor names recorded in the source data.
- Genre results depend on the tag-to-genre mapping and the rules used to group tags.
- Some analyses exclude missing values because those rows cannot support the calculation being performed.

## 10. Data source and acknowledgement

The project uses the [Goodbooks-10k dataset](https://github.com/zygmuntz/goodbooks-10k). Refer to the original repository for its source files, description and applicable terms.

---

**Page Turners — Discover more than just books.**
