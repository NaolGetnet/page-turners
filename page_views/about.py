
import streamlit as st


def show_about():

    st.title("About Page Turners")

    st.write(
        """
        **Page Turners** is a data exploration and visualisation project
        developed as part of the Python programming exam assignment.

        The project was designed to apply programming and data analysis
        concepts to a real-world dataset, using books and reader ratings
        as the subject of study.

        Its main purpose is to make the data easier to explore,
        understand and interpret through interactive visualisations.
        """
    )

    st.divider()

    st.subheader("The Project")

    st.write(
        """
        The project uses the Goodbooks-10k dataset, which contains
        information about thousands of books, their authors, publication
        years, reader ratings and genre-related tags.

        Page Turners provides different ways to explore this information,
        from searching for individual books to identifying broader
        patterns in reading preferences, popularity and ratings.
        """
    )

    st.subheader("What Can Be Explored?")

    st.markdown(
        """
        - **Book Discovery:** Search, filter and sort books by title,
          author, genre and average rating.
        - **Genre Exploration:** Compare genres and discover books
          associated with different categories.
        - **Author Exploration:** Browse books by popular authors.
        - **Reading Insights:** Investigate publication trends,
          rating distributions, popularity and author performance.
        """
    )

    st.divider()

    st.subheader("Data Analysis and Methods")

    st.write(
        """
        Several data analysis techniques were applied to transform
        the raw dataset into useful information.
        """
    )

    st.markdown(
        """
        - **Data Cleaning:** Handling missing values, converting data
          types and preparing datasets for analysis.
        - **Filtering and Sorting:** Selecting relevant records based
          on user preferences and analytical criteria.
        - **Grouping and Aggregation:** Calculating averages, counts,
          medians and other summary statistics.
        - **Bayesian Rating:** Adjusting book ratings according to
          the number of user ratings and the overall dataset average.
        - **Spearman Correlation:** Studying the relationship between
          book popularity and average reader ratings.
        - **Descriptive Statistics:** Examining distributions,
          averages and publication trends.
        """
    )

    st.divider()

    st.subheader("Libraries and Technologies")

    st.markdown(
        """
        - **Python:** Main programming language.
        - **Pandas:** Data cleaning, manipulation, merging,
          filtering and aggregation.
        - **Streamlit:** Interactive web application and user interface.
        - **Plotly Express:** Interactive charts and data visualisations.
        - **Matplotlib:** Data visualisation and statistical plotting.
        """
    )

    st.divider()

    st.subheader("Academic Purpose")

    st.write(
        """
        Beyond presenting book information, the project demonstrates
        how programming, statistics and data visualisation can be
        combined to investigate a dataset.

        The application serves as an interactive tool for studying
        the data, identifying patterns and communicating analytical
        findings in a clear and accessible way.

        It represents the practical application of concepts covered
        throughout the Python programming course and its exam assignment.
        """
    )

    st.divider()

    st.caption("Page Turners | Discover more than just books.")


show_about()
