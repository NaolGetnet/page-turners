import streamlit as st
import pandas as pd
import plotly.express as px

from src.analysis import books

# Four plots: time, Bayesian ratings, popularity, authors

COLORS = ["#B84A4A", "#C66A58", "#BA795B", "#A77B83",
          "#82749B", "#637DA5", "#426A91"]
CONTINUOUS = "RdBu"

# Apply one consistent style to every chart
def style_chart(fig, height=430):
    fig.update_layout(
        template="simple_white",
        height=height,
        font=dict(family="Arial", color="#493D35"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=25, r=25, t=45, b=35),
        hoverlabel=dict(bgcolor="#493D35", font_color="white"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="left", x=0)
    )
    fig.update_xaxes(showgrid=True, zeroline=False, showline=False)
    fig.update_yaxes(
        showgrid=True, gridcolor="rgba(120, 105, 95, 0.10)",
        zeroline=False, showline=False
    )
    return fig

# Display a chart with the same toolbar settings.
def show_chart(fig, key):
    st.plotly_chart(
        fig, width="stretch", key=key,
        config={"displayModeBar": True, "scrollZoom": True,
                "displaylogo": False}
    )


def prepare_data():
    """Copy the books data and make sure analysis columns are numeric."""
    if books is None or books.empty:
        st.error("The books dataset is empty. Check src/analysis.py.")
        return None

    df = books.copy()

    # Convert numeric columns; invalid values become missing values.
    for column in ["average_rating", "ratings_count",
                   "original_publication_year"]:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    # A book without an average rating cannot be used in these analyses.
    df = df.dropna(subset=["average_rating"])

    if df.empty:
        st.warning("No valid book ratings were found.")
        return None

    return df


def show_books_through_time(df):
    """Show how the number of books changes across years or decades."""
    st.subheader("01. Books Through Time")
    st.caption("How has book publishing evolved throughout history?")

    # Remove books without a publication year.
    data = df.dropna(subset=["original_publication_year"]).copy()

    if data.empty:
        st.info("There is not enough publication-year data.")
        return

    data["year"] = data["original_publication_year"].astype(int)

    # Let users select a range of publication years.
    first_year, last_year = int(data["year"].min()), int(data["year"].max())
    if first_year < last_year:
        selected_years = st.slider(
            "Select publication period", first_year, last_year,
            (first_year, last_year), key="time_year_filter"
        )
        data = data[data["year"].between(*selected_years)]

    # Group the books either by individual year or by decade.
    grouping = st.radio(
        "Group results by", ["Year", "Decade"],
        horizontal=True, key="time_grouping"
    )

    if grouping == "Decade":
        data["period"] = data["year"] // 10 * 10
    else:
        data["period"] = data["year"]

    # Count the number of books in each selected period.
    counts = data.groupby("period").size().reset_index(name="books")

    fig = px.line(
        counts, x="period", y="books", markers=True,
        color_discrete_sequence=COLORS,
        labels={"period": "Publication period", "books": "Number of books"}
    )
    fig.update_traces(line_width=3, marker_size=7)
    style_chart(fig)
    show_chart(fig, "chart_time")
    st.caption(f"{len(data):,} books in the selected period.")


def show_bayesian_ratings(df):
    """Calculate Bayesian ratings and let users explore ranked books."""
    st.subheader("02. Bayesian Book Ratings")
    st.caption("Compare average ratings while accounting for rating counts.")

    # Only books with both values can be included in the calculation.
    data = df.dropna(subset=["average_rating", "ratings_count"]).copy()
    data = data[data["ratings_count"] >= 0]

    if data.empty:
        st.info("There is no rating data to display.")
        return

    # C = overall average rating; m = median number of ratings.
    # R = this book's average rating; v = this book's rating count.
    C = data["average_rating"].mean()
    m = data["ratings_count"].median()
    R, v = data["average_rating"], data["ratings_count"]

    # The Bayesian score balances a book's rating with the overall average.
    # More user ratings means more weight is given to the book's own rating.
    data["bayesian_rating"] = (v / (v + m)) * R + (m / (v + m)) * C

    # User controls: ranking method, minimum rating count, and rating range.
    col1, col2 = st.columns(2)
    with col1:
        ranking = st.selectbox(
            "Rank books by",
            ["Most user ratings", "Bayesian rating", "Average rating"],
            key="rating_ranking"
        )
    with col2:
        minimum_ratings = st.number_input(
            "Minimum number of user ratings", min_value=0,
            value=0, step=100, key="minimum_ratings"
        )

    rating_range = st.slider(
        "Average rating range", 0.0, 5.0, (0.0, 5.0), 0.1,
        key="average_rating_range"
    )

    # Apply all filters chosen by the user.
    filtered = data[
        (data["ratings_count"] >= minimum_ratings)
        & (data["average_rating"] >= rating_range[0])
        & (data["average_rating"] <= rating_range[1])
    ].copy()

    # Convert the ranking label into the column used for sorting.
    ranking_columns = {
        "Most user ratings": "ratings_count",
        "Bayesian rating": "bayesian_rating",
        "Average rating": "average_rating"
    }
    sort_column = ranking_columns[ranking]
    filtered = filtered.sort_values(sort_column, ascending=False)

    # Summary metrics describe the books remaining after filtering.
    c1, c2, c3 = st.columns(3)
    c1.metric("Books matching filters", f"{len(filtered):,}")
    c2.metric("Total user ratings", f"{filtered['ratings_count'].sum():,.0f}")
    c3.metric(
        "Highest average rating",
        f"{filtered['average_rating'].max():.2f} / 5"
        if not filtered.empty else "—"
    )

    # Put each book into a rating band, then count books in each band.
    st.markdown("**How many books fall into each rating range?**")
    filtered["rating_group"] = pd.cut(
        filtered["average_rating"],
        bins=[0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.01],
        labels=["Below 2.5", "2.5–2.99", "3.0–3.49",
                "3.5–3.99", "4.0–4.49", "4.5–5.0"],
        right=False
    )
    rating_counts = (
        filtered.groupby("rating_group", observed=False)
        .size().reset_index(name="book_count")
    )
    rating_counts["rating_group"] = rating_counts["rating_group"].astype(str)

    fig = px.bar(
        rating_counts, x="rating_group", y="book_count",
        color="book_count", color_continuous_scale=CONTINUOUS,
        text="book_count",
        labels={"rating_group": "Average book rating",
                "book_count": "Number of books"}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    style_chart(fig)
    show_chart(fig, "chart_book_rating_distribution")

    # Show the highest-ranked books in a table.
    st.markdown(f"**Books ranked by {ranking.lower()}**")
    number_of_books = st.selectbox(
        "Number of books to display", [10, 20, 50, 100],
        key="number_of_ranked_books"
    )
    columns = ["title", "authors", "average_rating",
               "ratings_count", "bayesian_rating"]
    table = filtered[columns].head(number_of_books).copy()
    table = table.rename(columns={
        "title": "Book", "authors": "Author",
        "average_rating": "Average rating",
        "ratings_count": "User ratings",
        "bayesian_rating": "Bayesian rating"
    })
    table[["Average rating", "Bayesian rating"]] = (
        table[["Average rating", "Bayesian rating"]].round(2)
    )
    with st.expander("Explore book rating details"):
        st.dataframe(table, width="stretch", hide_index=True)


def show_popularity_vs_quality(df):
    """Compare how often books are rated with the ratings they receive."""
    st.subheader("03. Popularity vs. Quality")
    st.caption("Do the most popular books also receive the highest ratings?")

    # Each point needs a positive rating count and an average rating.
    data = df.dropna(subset=["ratings_count", "average_rating"]).copy()
    data = data[data["ratings_count"] > 0]

    if data.empty:
        st.info("There is not enough data for this comparison.")
        return

    # Let users narrow the chart by popularity, rating, and author.
    c1, c2 = st.columns(2)
    with c1:
        minimum_ratings = st.number_input(
            "Minimum ratings", min_value=0, value=100,
            step=100, key="pop_min_ratings"
        )
    with c2:
        minimum_average = st.slider(
            "Minimum average rating", 0.0, 5.0, 0.0, 0.1,
            key="pop_min_average"
        )

    author_search = st.text_input(
        "Search author", placeholder="Enter an author name...",
        key="pop_author_search"
    )

    data = data[
        (data["ratings_count"] >= minimum_ratings)
        & (data["average_rating"] >= minimum_average)
    ]
    if author_search and "authors" in data.columns:
        data = data[data["authors"].str.contains(
            author_search, case=False, na=False
        )]

    if data.empty:
        st.info("No books match these filters.")
        return

    # One dot represents one book. The x-axis is logarithmic because
    # book rating counts vary greatly in size.
    fig = px.scatter(
        data, x="ratings_count", y="average_rating",
        hover_name="title",
        hover_data=["authors"] if "authors" in data.columns else None,
        color="average_rating", color_continuous_scale=CONTINUOUS,
        size="ratings_count", size_max=16, log_x=True,
        labels={"ratings_count": "Number of ratings",
                "average_rating": "Average rating"}
    )
    style_chart(fig)
    show_chart(fig, "chart_popularity")


def show_author_performance(df):
    """Compare authors by average rating and number of books."""
    st.subheader("04. Author Performance")
    st.caption("Compare authors based on their books and reader ratings.")

    if "authors" not in df.columns:
        st.info("The authors column is not available.")
        return

    # Split comma-separated contributor names so each person is counted.
    author_data = df[["authors", "average_rating"]].dropna().copy()
    author_data["authors"] = author_data["authors"].str.split(",")
    author_data = author_data.explode("authors")
    author_data["authors"] = author_data["authors"].str.strip()

    # Calculate each person's average book rating and number of books.
    stats = (
        author_data.groupby("authors")
        .agg(
            average_rating=("average_rating", "mean"),
            number_of_books=("average_rating", "count")
        )
        .reset_index()
    )

    # Let users filter the list and choose how authors are ranked.
    c1, c2 = st.columns(2)
    with c1:
        min_books = st.number_input(
            "Minimum books per author", min_value=1, value=3,
            key="author_min_books"
        )
    with c2:
        ranking = st.selectbox(
            "Rank authors by", ["Average rating", "Number of books"],
            key="author_ranking"
        )

    search = st.text_input(
        "Find an author", placeholder="Search author...",
        key="author_search"
    )

    stats = stats[stats["number_of_books"] >= min_books]
    if search:
        stats = stats[stats["authors"].str.contains(
            search, case=False, na=False
        )]

    # Select the correct column for the chosen ranking.
    sort_column = (
        "average_rating" if ranking == "Average rating"
        else "number_of_books"
    )
    stats = stats.sort_values(sort_column, ascending=False).head(20)

    if stats.empty:
        st.info("No authors match your filters.")
        return

    # Horizontal bars make author names easier to read.
    fig = px.bar(
        stats.sort_values(sort_column),
        x=sort_column, y="authors", orientation="h",
        color="average_rating", color_continuous_scale=CONTINUOUS,
        hover_data=["average_rating", "number_of_books"],
        labels={"authors": "Author",
                "average_rating": "Average rating",
                "number_of_books": "Number of books"}
    )
    style_chart(fig, height=600)
    show_chart(fig, "chart_authors")


def show_insights():
    """Prepare the page and display the four main analyses."""
    st.title("Reading Insights.")
    st.write(
        "Explore the patterns, preferences and stories "
        "hidden within thousands of books."
    )
    st.divider()

    # Prepare the dataset once and reuse it in every analysis.
    df = prepare_data()
    if df is None:
        return

    # Overview metrics give context before users explore the charts.
    st.subheader("The bigger picture")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total books", f"{len(df):,}")
    k2.metric("Average rating", f"{df['average_rating'].mean():.2f} / 5")

    if "ratings_count" in df.columns:
        k3.metric("Total ratings", f"{df['ratings_count'].sum():,.0f}")
    else:
        k3.metric("Total ratings", "N/A")

    if "original_publication_year" in df.columns:
        years = df["original_publication_year"].dropna()
        median_year = f"{int(years.median())}" if not years.empty else "N/A"
        k4.metric("Median publication year", median_year)
    else:
        k4.metric("Publication year", "N/A")

    st.divider()

    # Call each function to display one analysis section.
    show_books_through_time(df)
    st.divider()
    show_bayesian_ratings(df)
    st.divider()
    show_popularity_vs_quality(df)
    st.divider()
    show_author_performance(df)

    st.divider()
    st.caption("Page Turners | Discover more than just books.")


# Run the Insights page.
show_insights()
