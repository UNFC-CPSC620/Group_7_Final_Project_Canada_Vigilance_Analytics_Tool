
"""Canada Vigilance Adverse Reaction Analytics Dashboard."""

import plotly.express as px
import streamlit as st

from canada_vigilance.data_loader import (
    load_all_data,
    DataError,
)

from canada_vigilance.dashboard import (
    build_dashboard_data,
)

from canada_vigilance.charts import (
    create_ranking_chart,
)


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Canada Vigilance Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("Canada Vigilance Analytics Tool")

st.write(
    "Explore suspected adverse reaction reporting "
    "patterns in Canada during 2024–2025."
)

st.caption(
    "Data source: Health Canada, Canada Vigilance. "
    "These reports describe suspected adverse reactions "
    "and do not establish drug causation or "
    "adverse-reaction probabilities."
)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

@st.cache_data(show_spinner="Loading datasets...")
def get_data():
    """Load and cache the validated datasets."""
    return load_all_data()


try:
    data = get_data()

except DataError as error:
    st.error(f"Unable to load datasets: {error}")
    st.info(
        "Check that reports.csv, report_drugs.csv, "
        "and reactions.csv are inside data/raw/."
    )
    st.stop()


reports = data.reports
drugs = data.drugs
reactions = data.reactions


# --------------------------------------------------
# 3. AVAILABLE DATE RANGE
# --------------------------------------------------

valid_dates = reports["DATINTRECEIVED"].dropna()

if valid_dates.empty:
    st.error(
        "No valid initial receipt dates are available."
    )
    st.stop()

min_date = valid_dates.min().date()
max_date = valid_dates.max().date()


# --------------------------------------------------
# 4. SIDEBAR CONTROLS
# --------------------------------------------------

st.sidebar.header("Dashboard Controls")

selected_dates = st.sidebar.date_input(
    "Initial Receipt Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

top_n = st.sidebar.slider(
    "Top-N Products and Reactions",
    min_value=1,
    max_value=20,
    value=10,
    step=1,
)

# --------------------------------------------------
# US-05: PRODUCT AND REACTION COHORT FILTERS
# --------------------------------------------------

# Build dropdown options from the validated datasets.
product_names = sorted(
    term
    for term in drugs["DRUGNAME"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
    if term
)

reaction_names = sorted(
    term
    for term in reactions["PT_NAME_ENG"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
    if term
)

# Product selector
selected_product = st.sidebar.selectbox(
    "Reported Product",
    options=[None] + product_names,
    format_func=lambda value: (
        "All products" if value is None else value
    ),
    help="Select reports mentioning this product.",
)

# Reaction selector
selected_reaction = st.sidebar.selectbox(
    "Reported Reaction",
    options=[None] + reaction_names,
    format_func=lambda value: (
        "All reactions" if value is None else value
    ),
    help="Select reports mentioning this reaction.",
)

st.sidebar.caption(
    "Selecting both filters keeps reports mentioning "
    "both the product and reaction. Co-reporting does "
    "not establish causation."
)

st.sidebar.divider()

st.sidebar.caption(
    "All dashboard summaries use the selected "
    "initial receipt date range."
)


# --------------------------------------------------
# 5. VALIDATE DATE SELECTION
# --------------------------------------------------

if (
    not isinstance(selected_dates, (tuple, list))
    or len(selected_dates) != 2
):
    st.warning(
        "Please select both a start date and an end date."
    )
    st.stop()

start_date, end_date = selected_dates


# --------------------------------------------------
# 6. BUILD DASHBOARD RESULTS
# --------------------------------------------------

try:
    view = build_dashboard_data(
    reports=reports,
    drugs=drugs,
    reactions=reactions,
    start_date=start_date,
    end_date=end_date,
    top_n=top_n,
    product=selected_product,
    reaction=selected_reaction,
)

except ValueError as error:
    st.error(f"Invalid dashboard selection: {error}")
    st.stop()


# --------------------------------------------------
# 7. SUMMARY METRICS
# --------------------------------------------------

st.header("Reporting Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Unique Reports",
        f"{view.unique_reports:,}",
    )

with col2:
    st.metric(
        "Drug Association Records",
        f"{view.drug_records:,}",
    )

with col3:
    st.metric(
        "Reaction Records",
        f"{view.reaction_records:,}",
    )

st.caption(
    "Drug and reaction records are associations, "
    "not distinct report counts. A single report "
    "can contain multiple drugs and reactions."
)


# --------------------------------------------------
# 8. EMPTY RESULT HANDLING
# --------------------------------------------------


if view.unique_reports == 0:
    st.warning(
        "No reports match the selected filters. "
        "Try changing the date range or clearing "
        "a product or reaction filter."
    )
    st.stop()



# --------------------------------------------------
# 9. DASHBOARD NAVIGATION
# --------------------------------------------------

overview_tab, trends_tab, rankings_tab = st.tabs([
    "Overview",
    "Monthly Trends",
    "Product & Reaction Rankings",
])


# --------------------------------------------------
# 10. OVERVIEW TAB
# --------------------------------------------------



with overview_tab:

    st.subheader("Dataset Overview")

    st.write(
        "This dashboard summarizes suspected adverse "
        "reaction reports using the selected filters."
    )

    # Active filter information
    st.markdown("### Active Filters")

    st.write(
        f"**Date range:** "
        f"{start_date:%B %d, %Y} to "
        f"{end_date:%B %d, %Y}"
    )

    st.write(
        f"**Product:** "
        f"{selected_product or 'All products'}"
    )

    st.write(
        f"**Reaction:** "
        f"{selected_reaction or 'All reactions'}"
    )

    st.write(
        f"**Unique reports:** {view.unique_reports:,}"
    )

    st.caption(
        "When a product and reaction are selected, "
        "the dashboard includes reports mentioning both. "
        "Other co-reported products and reactions may "
        "appear in the rankings. Co-reporting does "
        "not establish causation."
    )

    st.write(
        "Explore the Monthly Trends and Rankings tabs "
        "for more detailed reporting patterns."
    )




# --------------------------------------------------
# 11. MONTHLY TRENDS TAB
# --------------------------------------------------

with trends_tab:

    st.subheader("Monthly Reporting Trends")

    st.write(
        "Number of distinct reports grouped by "
        "the month they were initially received."
    )

    monthly_chart_data = (
        view.monthly.set_index("month")
    )

    st.line_chart(
        monthly_chart_data[["unique_reports"]],
        x_label="Month of initial receipt",
        y_label="Unique reports",
    )

    with st.expander("View Monthly Data"):
        st.dataframe(
            view.monthly,
            hide_index=True,
            use_container_width=True,
        )


    st.subheader("Monthly Reporting Trends by Seriousness")
    st.caption(
        "Counts use the recorded report classification. Unknown includes missing "
        "or unrecognized classifications."
    )
    seriousness_chart = px.line(
        view.monthly_seriousness,
        x="month",
        y=["Serious", "Not Serious", "Unknown"],
        markers=True,
        labels={
            "month": "Month of initial receipt",
            "value": "Unique reports",
            "variable": "Recorded seriousness",
        },
    )
    st.plotly_chart(seriousness_chart, width="stretch")

    with st.expander("View Monthly Counts by Seriousness"):
        st.dataframe(view.monthly_seriousness, hide_index=True, width="stretch")


# --------------------------------------------------
# 12. PRODUCT AND REACTION RANKINGS
# --------------------------------------------------

with rankings_tab:

    st.subheader("Most Frequently Reported Terms")

    st.write(
        "The rankings count distinct reports "
        "mentioning each named product or reaction."
    )

    st.caption(
        f"Displaying up to {top_n} terms per ranking."
    )

    product_tab, reaction_tab = st.tabs([
        "Products",
        "Reactions",
    ])

    # Product rankings
    with product_tab:

        product_chart = create_ranking_chart(
            view.product_rankings,
            category="DRUGNAME",
            title="Top Reported Products",
            top_n=top_n,
        )

        st.plotly_chart(
            product_chart,
            width="stretch",
        )

        with st.expander("View Product Ranking Data"):
            st.dataframe(
                view.product_rankings,
                hide_index=True,
                width="stretch",
            )

    # Reaction rankings
    with reaction_tab:

        reaction_chart = create_ranking_chart(
            view.reaction_rankings,
            category="PT_NAME_ENG",
            title="Top Reported Reactions",
            top_n=top_n,
        )

        st.plotly_chart(
            reaction_chart,
            width="stretch",
        )

        with st.expander("View Reaction Ranking Data"):
            st.dataframe(
                view.reaction_rankings,
                hide_index=True,
                width="stretch",
            )


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Canada Vigilance Adverse Reaction Analytics Tool "
    "| CPSC 620 Agile Software Development"
)
