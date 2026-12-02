
"""Canada Vigilance Adverse Reaction Analytics Dashboard."""

import pandas as pd
import plotly.express as px
import streamlit as st

from canada_vigilance.data_loader import (
    load_all_data,
    DataError,
)

from canada_vigilance.dashboard import (
    build_dashboard_data,
    prepare_comparison_table,
)

from canada_vigilance.analytics.comparisons import (
    compare_product_cohorts,
)

from canada_vigilance.charts import (
    create_ranking_chart,
)
from canada_vigilance.diagnostics import show_diagnostics

from canada_vigilance.analytics.monthly_changes import (
    compare_reaction_months,
)

from canada_vigilance.cohorts import (
    select_report_cohort,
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
    show_diagnostics(data.diagnostics)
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
        "No reports match the overview filters. "
        "Try changing the date range or clearing "
        "a product or reaction filter. "
        "Product cohort comparison remains available."
    )



# --------------------------------------------------
# 9. DASHBOARD NAVIGATION
# --------------------------------------------------

(
    overview_tab,
    trends_tab,
    rankings_tab,
    comparison_tab,
    drilldown_tab,
    diagnostics_tab,
) = st.tabs([
    "Overview",
    "Monthly Trends",
    "Product & Reaction Rankings",
    "Product Cohort Comparison",
    "Monthly Change Drilldown",
    "Data Quality",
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
            width="stretch",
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

    ranking_filters = {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "product_filter": selected_product,
        "reaction_filter": selected_reaction,
        "top_n": top_n,
    }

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

        st.download_button(
            "Download product ranking CSV",
            view.product_rankings[["DRUGNAME", "report_count"]]
            .assign(**ranking_filters)
            .to_csv(index=False),
            file_name="product_ranking.csv",
            mime="text/csv",
            disabled=view.product_rankings.empty,
            on_click="ignore",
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

        st.download_button(
            "Download reaction ranking CSV",
            view.reaction_rankings[["PT_NAME_ENG", "report_count"]]
            .assign(**ranking_filters)
            .to_csv(index=False),
            file_name="reaction_ranking.csv",
            mime="text/csv",
            disabled=view.reaction_rankings.empty,
            on_click="ignore",
        )


# --------------------------------------------------
# US-06: PRODUCT COHORT COMPARISON
# --------------------------------------------------

with comparison_tab:

    st.subheader("Compare Product Cohorts")

    st.write(
        "Compare reported reaction patterns across "
        "two selected product cohorts."
    )

    st.caption(
        "Each reaction percentage uses the distinct "
        "report count of its own product cohort "
        "as the denominator."
    )

    if not product_names:

        st.warning(
            "No named products are available "
            "for comparison."
        )

    else:

        # Default product selections
        default_a = (
            product_names.index("PREDNISONE")
            if "PREDNISONE" in product_names
            else 0
        )

        default_b = (
            product_names.index("METHOTREXATE")
            if "METHOTREXATE" in product_names
            else min(1, len(product_names) - 1)
        )

        # Independent product selection controls
        product_col_a, product_col_b = st.columns(2)

        with product_col_a:

            product_a = st.selectbox(
                "Product A",
                options=product_names,
                index=default_a,
                key="us06_product_a",
            )

        with product_col_b:

            product_b = st.selectbox(
                "Product B",
                options=product_names,
                index=default_b,
                key="us06_product_b",
            )

        comparison_top_n = st.slider(
            "Number of reaction terms to display",
            min_value=1,
            max_value=20,
            value=10,
            step=1,
            key="us06_top_n",
        )

        # Explicit comparison filter information
        st.markdown("### Active Comparison Filters")

        st.write(
            f"**Common date range:** "
            f"{start_date:%B %d, %Y} to "
            f"{end_date:%B %d, %Y}"
        )

        st.write(f"**Product A:** {product_a}")
        st.write(f"**Product B:** {product_b}")

        st.caption(
            "The sidebar product, reaction and Top-N "
            "controls do not apply to this comparison. "
            "The comparison uses the common date range "
            "and its own product selections. "
            "The comparison Top-N control limits "
            "displayed terms only."
        )

        if product_a == product_b:

            st.info(
                "The same product is selected in both "
                "cohorts. Their results will be identical."
            )

        # Run the tested comparison analytics
        comparison_result = compare_product_cohorts(
            reports=reports,
            drugs=drugs,
            reactions=reactions,
            start_date=start_date,
            end_date=end_date,
            product_a=product_a,
            product_b=product_b,
        )

        # Display distinct cohort report counts
        st.markdown("### Cohort Summary")

        metric_a, metric_b, metric_overlap = (
            st.columns(3)
        )

        with metric_a:

            st.metric(
                "Cohort A: Distinct Reports",
                f"{comparison_result.cohort_a_count:,}",
            )

            st.caption(product_a)

        with metric_b:

            st.metric(
                "Cohort B: Distinct Reports",
                f"{comparison_result.cohort_b_count:,}",
            )

            st.caption(product_b)

        with metric_overlap:

            st.metric(
                "Overlapping Reports",
                f"{comparison_result.overlap_count:,}",
            )

        st.caption(
            "Product cohorts can overlap because a "
            "single report may mention both products."
        )

        # Empty cohort handling
        if comparison_result.cohort_a_count == 0:

            st.warning(
                f"No reports were found for {product_a} "
                "within the selected date range. "
                "Cohort A percentages are unavailable."
            )

        if comparison_result.cohort_b_count == 0:

            st.warning(
                f"No reports were found for {product_b} "
                "within the selected date range. "
                "Cohort B percentages are unavailable."
            )

        # Prepare the Top-N comparison table
        comparison_table = prepare_comparison_table(
            comparison_result.comparison,
            top_n=comparison_top_n,
        )

        st.markdown("### Reaction Comparison")

        if comparison_table.empty:

            st.info(
                "No reaction terms are available "
                "for the selected cohorts."
            )

        else:

            display_table = comparison_table.copy()

            # Format percentages for display only
            for column in [
                "cohort_a_percentage",
                "cohort_b_percentage",
            ]:

                display_table[column] = (
                    display_table[column].map(
                        lambda value: (
                            "N/A"
                            if pd.isna(value)
                            else f"{value:.2f}%"
                        )
                    )
                )

            display_table = display_table.rename(
                columns={
                    "PT_NAME_ENG": "Reaction Term",
                    "cohort_a_count": "Cohort A Reports",
                    "cohort_a_percentage": "Cohort A %",
                    "cohort_b_count": "Cohort B Reports",
                    "cohort_b_percentage": "Cohort B %",
                }
            )

            st.caption(
                f"Displaying {len(display_table)} of "
                f"{len(comparison_result.comparison):,} "
                "available reaction terms."
            )

            st.caption(
                "Terms are prioritized by the sum of "
                "their two cohort report counts. "
                "This sorting score is not a combined "
                "distinct report count."
            )

            st.dataframe(
                display_table,
                hide_index=True,
                width="stretch",
            )

            with st.expander(
                "View All Reaction Comparison Data"
            ):

                full_display_table = (
                    comparison_result.comparison.copy()
                )

                for column in [
                    "cohort_a_percentage",
                    "cohort_b_percentage",
                ]:

                    full_display_table[column] = (
                        full_display_table[column].map(
                            lambda value: (
                                "N/A"
                                if pd.isna(value)
                                else f"{value:.2f}%"
                            )
                        )
                    )

                full_display_table = full_display_table.rename(
                    columns={
                        "PT_NAME_ENG": "Reaction Term",
                        "cohort_a_count": "Cohort A Reports",
                        "cohort_a_percentage": "Cohort A %",
                        "cohort_b_count": "Cohort B Reports",
                        "cohort_b_percentage": "Cohort B %",
                    }
                )

                st.dataframe(
                    full_display_table,
                    hide_index=True,
                    width="stretch",
                )

        # Analytical interpretation disclaimer
        st.info(
            "Product cohorts may overlap. Percentages "
            "represent shares of submitted reports "
            "within each cohort, not adverse reaction "
            "incidence, probability, relative risk "
            "or evidence of drug causation. "
            "A report may mention multiple reactions."
        )


# --------------------------------------------------
# US-09: MONTHLY CHANGE DRILLDOWN
# --------------------------------------------------

with drilldown_tab:

    st.subheader("Monthly Change Drilldown")

    st.write(
        "Compare reaction reporting patterns between "
        "two selected months within the same filtered "
        "report population."
    )

    st.caption(
        "Counts represent distinct reports mentioning "
        "each reaction. Changes do not establish "
        "adverse-reaction incidence or causality."
    )

    # 1. Build months from the selected date window
    available_months = pd.period_range(
        start=pd.Timestamp(start_date).to_period("M"),
        end=pd.Timestamp(end_date).to_period("M"),
        freq="M",
    )

    month_options = [
        str(month) for month in available_months
    ]

    if len(month_options) < 2:
        st.info(
            "Select a date range covering at least "
            "two calendar months to compare changes."
        )

    else:
        # 2. Allow users to choose two months
        month_col_a, month_col_b = st.columns(2)

        with month_col_a:
            month_a = st.selectbox(
                "Month A (Baseline)",
                options=month_options,
                index=0,
                key="us09_month_a",
            )

        with month_col_b:
            month_b = st.selectbox(
                "Month B (Comparison)",
                options=month_options,
                index=len(month_options) - 1,
                key="us09_month_b",
            )

        # 3. Allow users to choose display size
        change_top_n = st.slider(
            "Number of reaction terms to display",
            min_value=1,
            max_value=20,
            value=10,
            step=1,
            key="us09_top_n",
        )

        # 4. Show the active filter context
        st.markdown("### Active Comparison Filters")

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
            f"**Comparison:** {month_a} vs. {month_b}"
        )

        st.caption(
            "The selected date, product and reaction "
            "filters are applied to both months. "
            "Boundary months may be partial if the "
            "date range begins or ends mid-month."
        )

       
        if month_a == month_b:
            st.info(
                "You selected the same month twice. "
                "All differences will be zero."
            )

        # Warn users about partial-month comparisons
        selected_periods = {
            month_a: pd.Period(month_a, freq="M"),
            month_b: pd.Period(month_b, freq="M"),
        }

        partial_months = [
            label
            for label, period in selected_periods.items()
            if (
                start_date > period.start_time.date()
                or end_date < period.end_time.date()
            )
        ]

        if partial_months:
            st.warning(
                "Partial-month comparison: "
                f"{', '.join(partial_months)} "
                "is not fully covered by the selected date range. "
                "Report-count differences may reflect unequal "
                "reporting periods. Consider selecting complete "
                "calendar months for a more comparable analysis."
            )


        # 5. Reuse US-05 report cohort filtering
        selected_cohort = select_report_cohort(
            reports=reports,
            drugs=drugs,
            reactions=reactions,
            start_date=start_date,
            end_date=end_date,
            product=selected_product,
            reaction=selected_reaction,
        )

        # 6. Run the tested US-09 comparison
        comparison = compare_reaction_months(
            reports=selected_cohort,
            reactions=reactions,
            month_a=month_a,
            month_b=month_b,
        )

        # 7. Display the results
        st.markdown("### Reaction Reporting Changes")

        if comparison.empty:
            st.info(
                "No reaction records were found "
                "for the selected months and filters."
            )

        else:
            # Rank by absolute change, largest first
            ranked = comparison.assign(
                absolute_change=(
                    comparison["difference"].abs()
                )
            ).sort_values(
                ["absolute_change", "PT_NAME_ENG"],
                ascending=[False, True],
            )

            top_changes = (
                ranked
                .head(change_top_n)
                .drop(columns="absolute_change")
                .copy()
            )

            # Display user-friendly column names
            display_table = top_changes.rename(
                columns={
                    "PT_NAME_ENG": "Reaction",
                    "month_a_reports": (
                        f"{month_a} Reports"
                    ),
                    "month_b_reports": (
                        f"{month_b} Reports"
                    ),
                    "difference": "Change (B - A)",
                }
            )

            st.dataframe(
                display_table,
                hide_index=True,
                width="stretch",
            )

            st.caption(
                "Positive changes indicate more reports "
                "in Month B. Negative changes indicate "
                "fewer reports. Terms are ordered by "
                "the absolute size of the difference."
            )

            # 8. Provide the full comparison table
            with st.expander(
                "View All Monthly Reaction Changes"
            ):
                st.dataframe(
                    comparison,
                    hide_index=True,
                    width="stretch",
                )

        st.info(
            "Changes describe differences in submitted "
            "suspected adverse reaction reports. "
            "They do not establish changes in medication "
            "safety, risk or causality."
        )




# --------------------------------------------------
# 13. DATA QUALITY TAB
# --------------------------------------------------

with diagnostics_tab:
    show_diagnostics(data.diagnostics)


# --------------------------------------------------
# 14. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Canada Vigilance Adverse Reaction Analytics Tool "
    "| CPSC 620 Agile Software Development"
)
