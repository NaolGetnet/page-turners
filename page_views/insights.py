import streamlit as st
import pandas as pd
import plotly.express as px

from src.analysis import books


# The four analyses displayed on the Insights page.

COLORS = ["#B84A4A", "#C66A58", "#BA795B", "#A77B83",
          "#82749B", "#637DA5", "#426A91"]
CONTINUOUS = "RdBu"

# A shared style keeps all charts consistent.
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

# This function displays each chart with the same settings.
def show_chart(fig, key):
    st.plotly_chart(
        fig, width="stretch", key=key,
        config={"displayModeBar": True, "scrollZoom": False,
                "displaylogo": False}
    )

# Prepare a clean copy of the books data before analysing it.
def prepare_data():
    
    if books is None or books.empty:
        st.error("The books dataset is empty. Check src/analysis.py.")
        return None

    df = books.copy()

    # Convert these columns to numbers for the calculations.
    for column in ["average_rating", "ratings_count",
                   "original_publication_year"]:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    # Remove books without an average rating.
    df = df.dropna(subset=["average_rating"])

    if df.empty:
        st.warning("No valid book ratings were found.")
        return None

    return df

    # Show how many books were published over time.
def show_books_through_time(df):
    st.subheader("01. Books Through Time")
    st.caption("How has book publishing evolved throughout history?")

    # Remove books without a publication year.
    data = df.dropna(subset=["original_publication_year"]).copy()

    if data.empty:
        st.info("There is not enough publication-year data.")
        return

    data["year"] = data["original_publication_year"].astype(int)

    # Let users choose the publication years to include.
    first_year, last_year = int(data["year"].min()), int(data["year"].max())
    if first_year < last_year:
        selected_years = st.slider(
            "Select publication period", first_year, last_year,
            (first_year, last_year), key="time_year_filter"
        )
        data = data[data["year"].between(*selected_years)]

    # Group the results by year or decade.
    grouping = st.radio(
        "Group results by", ["Year", "Decade"],
        horizontal=True, key="time_grouping"
    )

    if grouping == "Decade":
        data["period"] = data["year"] // 10 * 10
    else:
        data["period"] = data["year"]

    # Count the books in each year or decade.
    counts = data.groupby("period").size().reset_index(name="books")

    fig = px.line(
        counts, x="period", y="books", markers=True,
        color_discrete_sequence=COLORS,
        labels={"period": "Publication period", "books": "Number of books"},
        hover_data={
            "period": ":.0f",
            "books": ":,.0f"
        }
    )
    fig.update_traces(line_width=3, marker_size=7)
    style_chart(fig)
    show_chart(fig, "chart_time")
    st.caption(f"{len(data):,} books in the selected period.")


def show_bayesian_ratings(df):
    st.subheader("02. Bayesian Book Ratings")
    st.caption("Compare average ratings while accounting for rating counts.")

    # Keep books with both an average rating and a rating count.
    data = df.dropna(subset=["average_rating", "ratings_count"]).copy()
    data = data[data["ratings_count"] >= 0]

    if data.empty:
        st.info("There is no rating data to display.")
        return

    # C is the overall average rating, and m is the median rating count.
    # R and v contain each book's own rating and number of ratings.
    C = data["average_rating"].mean()
    m = data["ratings_count"].median()
    R, v = data["average_rating"], data["ratings_count"]

    # Combine each book's rating with the overall average to calculate its Bayesian score.
    # Books with more ratings get more weight from their own average rating.
    data["bayesian_rating"] = (v / (v + m)) * R + (m / (v + m)) * C

    # Let users choose how to rank and filter the books.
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

    # Keep only books that match the selected filters.
    filtered = data[
        (data["ratings_count"] >= minimum_ratings)
        & (data["average_rating"] >= rating_range[0])
        & (data["average_rating"] <= rating_range[1])
    ].copy()

    # Match the dropdown choice to the correct DataFrame column.
    ranking_columns = {
        "Most user ratings": "ratings_count",
        "Bayesian rating": "bayesian_rating",
        "Average rating": "average_rating"
    }
    sort_column = ranking_columns[ranking]
    filtered = filtered.sort_values(sort_column, ascending=False)

    # Show summary statistics for the filtered books.
    c1, c2, c3 = st.columns(3)
    c1.metric("Books matching filters", f"{len(filtered):,}")
    c2.metric("Total user ratings", f"{filtered['ratings_count'].sum():,.0f}")
    c3.metric(
        "Highest average rating",
        f"{filtered['average_rating'].max():.2f} / 5"
        if not filtered.empty else "—"
    )

    # Group books into rating ranges and count each group.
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
                "book_count": "Number of books"},
        hover_data={
            "book_count": ":,.0f"
        }
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    style_chart(fig)
    show_chart(fig, "chart_book_rating_distribution")

    # Display the top books using the selected ranking.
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
    st.subheader("03. Popularity vs. Quality")
    st.caption("Do the most popular books also receive the highest ratings?")

    # Keep books with a publication year, rating count and average rating.
    data = df.dropna(
        subset=["ratings_count", "average_rating",
                "original_publication_year"]
    ).copy()

    data = data[data["ratings_count"] > 0]

    if data.empty:
        st.info("There is not enough data for this comparison.")
        return

    data["year"] = data["original_publication_year"].astype(int)

    # let users choose which publication years to compare.
    first_year = int(data["year"].min())
    last_year = int(data["year"].max())

    if first_year < last_year:
        selected_years = st.slider(
            "Publication year range",
            first_year,
            last_year,
            (first_year, last_year),
            key="pop_year_range"
        )

        data = data[data["year"].between(*selected_years)]

    # Provide filters for rating count, average rating and author.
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

    # Apply all selected filters.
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

    # Calculate Spearman correlation using the ranked values.
    correlation = data["ratings_count"].rank().corr(
        data["average_rating"].rank()
    )

    # Format the values shown when hovering over a point.
    hover_data = {
        "year": ":.0f",
        "ratings_count": ":,.0f",
        "average_rating": ":.2f"
    }

    if "authors" in data.columns:
        hover_data["authors"] = True

    # Plot popularity against average rating; each point represents a book.
    fig = px.scatter(
        data,
        x="ratings_count",
        y="average_rating",
        hover_name="title",
        hover_data=hover_data,
        color="average_rating",
        color_continuous_scale=CONTINUOUS,
        size="ratings_count",
        size_max=16,
        log_x=True,
        labels={
            "ratings_count": "Number of ratings",
            "average_rating": "Average rating",
            "year": "Publication year"
        }
    )

    # Display the correlation result inside the chart.
    correlation_text = (
        f"Spearman correlation: {correlation:.3f}"
        if pd.notna(correlation)
        else "Spearman correlation: N/A"
    )

    style_chart(fig)

    fig.add_annotation(
        text=correlation_text,
        x=0.98,
        y=0.02,
        xref="paper",
        yref="paper",
        xanchor="right",
        yanchor="bottom",
        showarrow=False,
        bgcolor="rgba(0, 0, 0, 0.85)",
        bordercolor="rgba(255,255,255,0.15)",
        borderwidth=1,
        borderpad=8,
        font=dict(
            size=12,
            color="white"
        )
    )

    show_chart(fig, "chart_popularity")


def show_author_performance(df):
    st.subheader("04. Author Performance")
    st.caption("Compare authors based on their books and reader ratings.")

    if "authors" not in df.columns:
        st.info("The authors column is not available.")
        return

    # Prepare the author data and separate multiple contributors.
    author_data = df[["authors", "average_rating"]].dropna().copy()
    author_data["authors"] = author_data["authors"].str.split(",")
    author_data = author_data.explode("authors")
    author_data["authors"] = author_data["authors"].str.strip()

    # Calculate each author's average rating and number of books.
    stats = (
        author_data.groupby("authors")
        .agg(
            average_rating=("average_rating", "mean"),
            number_of_books=("average_rating", "count")
        )
        .reset_index()
    )

    if stats.empty:
        st.info("There is no author data to display.")
        return

    # Set the minimum and maximum book count and ranking method.
    available_max_books = int(stats["number_of_books"].max())

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        min_books = st.number_input(
            "Minimum books",
            min_value=1,
            max_value=available_max_books,
            value=min(3, available_max_books),
            key="author_min_books"
        )

    with c2:
        max_books = st.number_input(
            "Maximum books",
            min_value=1,
            max_value=available_max_books,
            value=available_max_books,
            key="author_max_books"
        )

    with c3:
        ranking = st.selectbox(
            "Rank authors by",
            ["Average rating", "Number of books"],
            key="author_ranking"
        )

    with c4:
        number_to_show = st.number_input(
            "Authors to show",
            min_value=1,
            max_value=1000,
            value=10,
            step=10,
            key="author_number_to_show"
        )

    search = st.text_input(
        "Find an author",
        placeholder="Search author...",
        key="author_search"
    )

    if min_books > max_books:
        st.warning(
            "The minimum number of books cannot be greater than the maximum."
        )
        return

    # Apply the selected filters.
    stats = stats[
        stats["number_of_books"].between(min_books, max_books)
    ]

    if search:
        stats = stats[
            stats["authors"].str.contains(
                search, case=False, na=False
            )
        ]

    if stats.empty:
        st.info("No authors match your filters.")
        return

    # Select the ranking column and keep the top authors.
    sort_column = (
        "average_rating"
        if ranking == "Average rating"
        else "number_of_books"
    )

    stats = stats.sort_values(
        sort_column, ascending=False
    ).head(number_to_show).sort_values(sort_column, ascending=True)

    # Create a horizontal bar chart.
    fig = px.bar(
        stats.sort_values(sort_column),
        x=sort_column,
        y="authors",
        orientation="h",
        color="average_rating",
        color_continuous_scale=CONTINUOUS,
        hover_data={
            "average_rating": ":.2f",
            "number_of_books": ":,.0f"
        },
        labels={
            "authors": "Author",
            "average_rating": "Average rating",
            "number_of_books": "Number of books"
        }
    )

    # Adjust the horizontal scale based on the selected ranking.
    if ranking == "Number of books":
        fig.update_xaxes(
            type="log",
            tickmode="auto",
            nticks=8,
            title="Number of books (log scale)"
        )
    else:
        min_rating = stats["average_rating"].min()
        max_rating = stats["average_rating"].max()

        padding = max((max_rating - min_rating) * 0.15, 0.05)

        fig.update_xaxes(
            range=[
                max(0, min_rating - padding),
                min(5, max_rating + padding)
            ],
            tickmode="auto",
            nticks=8,
            title="Average rating"
        )

    # Keep the chart compact and inside a scrollable container.
    chart_height = max(400, min(400 + len(stats) * 8, 1200))    

    style_chart(fig, height=chart_height)

    fig.update_layout(
        margin=dict(l=10, r=20, t=10, b=10),
        bargap=0.15
    )

    with st.container(height=450, border=True):
        show_chart(fig, "chart_authors")

def show_insights():
    st.title("Reading Insights.")
    st.write(
        "Explore the patterns, preferences and stories "
        "hidden within thousands of books."
    )
    st.divider()

    # Prepare the data once and pass it to all four analyses.
    df = prepare_data()
    if df is None:
        return

    # Show overall statistics before the detailed charts.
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

    # Display each analysis on the page.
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
