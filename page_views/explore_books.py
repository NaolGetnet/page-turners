import streamlit as st

from src.analysis import (
    get_top_genres_with_books,
    get_top_authors_with_books,
    book_tags,
    tags,
    genre_mapping
)


def show_explore_books(books):

    st.title("Explore Books")
    st.write("Discover and browse books.")

    st.divider()

    # Search input
    search = st.text_input(
        "Search books",
        placeholder="Enter a book title or author..."
    )

    # Genre filter
    genre_options = ["All genres"] + sorted(set(genre_mapping.values()))

    selected_genre = st.selectbox(
        "Filter by genre",
        genre_options
    )

    # Rating filter
    min_rating = st.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=5.0,
        value=0.0,
        step=0.5
    )

    # Sorting option
    sort_option = st.selectbox(
        "Sort by",
        ["Highest rating", "Lowest rating", "Title (A–Z)"]
    )

    # Reset pagination when search or filters change
    current_settings = (search, selected_genre, min_rating, sort_option)

    if st.session_state.get("search_settings") != current_settings:
        st.session_state.search_page = 0
        st.session_state.search_settings = current_settings

    # Search results
    if search.strip() or selected_genre != "All genres":

        filtered_books = books[
            books["title"].str.contains(
                search.strip(), case=False, na=False, regex=False
            ) |
            books["authors"].str.contains(
                search.strip(), case=False, na=False, regex=False
            )
        ]

        # Apply genre filter
        if selected_genre != "All genres":

            tag_analysis = book_tags.merge(
                tags,
                on="tag_id",
                how="left"
            )

            genre_ids = tag_analysis[
                tag_analysis["tag_name"].map(genre_mapping) == selected_genre
            ]["goodreads_book_id"].unique()

            filtered_books = filtered_books[
                filtered_books["goodreads_book_id"].isin(genre_ids)
            ]

        # Apply rating filter
        filtered_books = filtered_books[
            filtered_books["average_rating"] >= min_rating
        ]

        # Sort results
        if sort_option == "Highest rating":
            filtered_books = filtered_books.sort_values(
                "average_rating", ascending=False
            )

        elif sort_option == "Lowest rating":
            filtered_books = filtered_books.sort_values(
                "average_rating", ascending=True
            )

        else:
            filtered_books = filtered_books.sort_values(
                "title", ascending=True
            )

        total_books = len(filtered_books)
        books_per_page = 10
        total_pages = max(1, (total_books + books_per_page - 1) // books_per_page)

        # Keep page number within valid range
        page = st.session_state.search_page
        page = min(page, total_pages - 1)

        st.caption(f"{total_books:,} books found")

        # Get books for the current page
        start = page * books_per_page
        end = start + books_per_page
        page_books = filtered_books.iloc[start:end]

        # Display books
        for _, book in page_books.iterrows():

            col1, col2 = st.columns([1, 8], gap="small")

            with col1:
                st.image(book["image_url"], width=45)

            with col2:
                st.markdown(f"**{book['title']}**")
                st.caption(
                    f"{book['authors']}  ·  ⭐ {book['average_rating']:.2f}"
                )

        # Pagination controls
        if total_books > books_per_page:

            st.divider()

            col1, col2, col3 = st.columns([1, 2, 1])

            with col1:
                if st.button("Previous", disabled=(page == 0)):
                    st.session_state.search_page -= 1
                    st.rerun()

            with col2:
                st.caption(
                    f"Page {page + 1} of {total_pages}"
                )

            with col3:
                if st.button("Next", disabled=(page >= total_pages - 1)):
                    st.session_state.search_page += 1
                    st.rerun()

    else:
        st.caption("Start typing to discover books.")


    
    
    
    
    # ==================================================
    # EXPLORE GENRES
    # ==================================================

    st.divider()

    st.markdown("""
        <style>
        div[data-testid="stHorizontalBlock"] {
            scrollbar-width: none;
            -ms-overflow-style: none;
        }
        div[data-testid="stHorizontalBlock"]::-webkit-scrollbar {
            display: none;
        }
        </style>
    """, unsafe_allow_html=True)

    st.subheader("Explore Genres")

    # Get the top 5 genres and their 20 best books
    genre_books = get_top_genres_with_books(
        genre_count=4,
        book_count=20
    )

    # Display each genre
    for genre, genre_list in genre_books.items():

        # Smaller genre heading
        st.markdown(
            f"<p style='font-size:15px; font-weight:600; "
            f"margin-top:8px; margin-bottom:8px;'>{genre}</p>",
            unsafe_allow_html=True
        )

        # Horizontal scrolling row
        with st.container(horizontal=True, wrap=False, gap="small"):

            for _, book in genre_list.iterrows():

                with st.container(width=95, gap=6):

                    st.image(
                        book["image_url"],
                        width=75
                    )

                    title = book["title"]

                    if len(title) > 22:
                        title = title[:19] + "..."

                    st.markdown(
                        f"<div style='height:3em; line-height:1.1em; "
                        f"font-size:10px;'><b>{title}</b></div>",
                        unsafe_allow_html=True
                    )

                    st.caption(
                        f"⭐ {book['average_rating']:.1f}"
                    )


    # ==================================================
    # EXPLORE AUTHORS
    # ==================================================

    st.divider()

    st.subheader("Explore Authors")

    author_books = get_top_authors_with_books(
        author_count=4,
        book_count=20
    )

    for author, author_list in author_books.items():

        st.markdown(
            f"<p style='font-size:15px; font-weight:600; "
            f"margin-top:8px; margin-bottom:8px;'>{author}</p>",
            unsafe_allow_html=True
        )

        with st.container(horizontal=True, wrap=False, gap="small"):

            for _, book in author_list.iterrows():

                with st.container(width=95, gap=6):

                    st.image(book["image_url"], width=75)

                    title = book["title"]

                    if len(title) > 22:
                        title = title[:19] + "..."

                    st.markdown(
                        f"<div style='height:3em; line-height:1.1em; "
                        f"font-size:10px;'><b>{title}</b></div>",
                        unsafe_allow_html=True
                    )

                    st.caption(f"⭐ {book['average_rating']:.1f}")


        