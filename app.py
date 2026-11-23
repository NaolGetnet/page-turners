
import streamlit as st
import pandas as pd
from pathlib import Path

from page_views.explore_books import show_explore_books

from src.analysis import (
    books,
    get_hidden_gems,
    get_top_rated,
    get_books_through_time,
    get_author_stats,
    get_genre_stats
)


top_rated = get_top_rated()
hidden_gems = get_hidden_gems()
time_stats = get_books_through_time()
author_stats = get_author_stats()

PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / "data"

books = pd.read_csv(DATA_DIR / "books_clean.csv")


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Page Turners",
    page_icon="📚",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>


/* Main website background */

/* Main content spacing */
.block-container {
    padding-top: 3rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* Headings */
h1, h2, h3 {
    font-family: Georgia, serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    border-right: 1px solid #DED5C7;
}

/* Sidebar title */
[data-testid="stSidebar"] h1 {
    font-family: Georgia, serif;
}

/* Buttons */
.stButton button {
    border: none;
    border-radius: 6px;
    padding: 0.5rem 1.2rem;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

st.sidebar.title("page turners.")

st.sidebar.caption("A WORLD OF STORIES")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Explore Books", "Insights", "Authors", "About"]
)

# --------------------------------------------------
# PAGE CONTENT
# --------------------------------------------------
def display_books(book_list):

    with st.container(horizontal=True, wrap=False):

        for _, book in book_list.iterrows():

            with st.container(width=220, height=420, border=False):

                st.image(
                    book["image_url"],
                    width=190
                )

                title = book["title"]
                if len(title) > 45:
                    title = title[:42] + "..."

                st.markdown(
                    f"<div style='height: 2.6em; line-height: 1.3em;'>"
                    f"<b>{title}</b></div>",
                    unsafe_allow_html=True
                )

                st.caption(f"⭐ {book['average_rating']:.2f} / 5")

                
if page == "Home":

    st.title("A world of stories, waiting to be discovered.")

    st.write(
        "Find your next favourite book. "
        "Explore hidden gems, discover authors, "
        "and follow your reading interests."
    )


    st.divider()

    st.subheader("Popular Books")
    st.caption("Books readers can't stop rating.")

    popular_books = get_top_rated()

    display_books(popular_books.head(20))

    
    st.divider()

    st.subheader("Hidden Gems")
    st.caption("Highly rated books that deserve more attention.")

    hidden_gem_books = get_hidden_gems()

    display_books(hidden_gem_books.head(20))



    
elif page == "Explore Books":
    show_explore_books(books, display_books)

elif page == "Insights":
    st.title("Reading Insights")
    st.write("Explore interesting patterns in the data.")

elif page == "Authors":
    st.title("Discover Authors")
    st.write("Explore authors and their books.")

elif page == "About":
    st.title("About Page Turners")
    st.write("Learn more about this project.")
