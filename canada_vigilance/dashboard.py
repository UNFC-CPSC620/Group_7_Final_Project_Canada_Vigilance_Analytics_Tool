
"""Dashboard integration and data preparation."""

from dataclasses import dataclass

import pandas as pd

from canada_vigilance.cohorts import (
    select_report_cohort,
)

from canada_vigilance.analytics.trends import (
    monthly_report_summary,
    monthly_seriousness_summary,
)

from canada_vigilance.analytics.rankings import (
    rank_products,
    rank_reactions,
)


@dataclass(frozen=True)
class DashboardData:
    """Results displayed by the Streamlit dashboard."""

    unique_reports: int
    drug_records: int
    reaction_records: int
    monthly: pd.DataFrame
    product_rankings: pd.DataFrame
    reaction_rankings: pd.DataFrame
    monthly_seriousness: pd.DataFrame


def _validate_top_n(top_n):
    """Validate the requested ranking limit."""

    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError(
            "Top-N must be a positive integer"
        )


def _unique_report_ids(reports):
    """Return unique non-missing report identifiers."""

    return reports["REPORT_ID"].dropna().unique()


def _select_child_rows(children, report_ids):
    """Keep child records linked to selected reports."""

    return children.loc[
        children["REPORT_ID"].isin(report_ids)
    ].copy()


def build_dashboard_data(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    top_n=10,
    product=None,
    reaction=None,
):
    """Create all dashboard outputs for one report cohort."""

    # 1. Validate the Top-N selection
    _validate_top_n(top_n)

    # 2. Select the report population
    selected_reports = select_report_cohort(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date=start_date,
        end_date=end_date,
        product=product,
        reaction=reaction,
    )

    # 3. Find the qualifying report IDs
    report_ids = _unique_report_ids(selected_reports)

    # 4. Keep all associated drug and reaction rows
    selected_drugs = _select_child_rows(
        drugs,
        report_ids,
    )

    selected_reactions = _select_child_rows(
        reactions,
        report_ids,
    )

    # 5. Calculate monthly reporting trends
    monthly = monthly_report_summary(
        selected_reports,
        start_date,
        end_date,
    )

    # 6. Calculate product rankings
    product_rankings = (
        rank_products(selected_drugs)
        .head(top_n)
        .copy()
    )

    # 7. Calculate reaction rankings
    reaction_rankings = (
        rank_reactions(selected_reactions)
        .head(top_n)
        .copy()
    )

    # 8. Return dashboard-ready results
    return DashboardData(
        unique_reports=len(report_ids),
        drug_records=len(selected_drugs),
        reaction_records=len(selected_reactions),
        monthly=monthly,
        product_rankings=product_rankings,
        reaction_rankings=reaction_rankings,
        monthly_seriousness=monthly_seriousness_summary(
            selected_reports, start_date, end_date
        ),
    )


def prepare_comparison_table(comparison, top_n=10):
    """Select the most frequently mentioned reaction terms.

    The sum of cohort counts is used only as a sorting
    score because product cohorts may overlap.
    """

    _validate_top_n(top_n)

    ranked = comparison.assign(
        _display_score=(
            comparison["cohort_a_count"]
            + comparison["cohort_b_count"]
        )
    )

    return (
        ranked.sort_values(
            ["_display_score", "PT_NAME_ENG"],
            ascending=[False, True],
        )
        .head(top_n)
        .drop(columns="_display_score")
        .reset_index(drop=True)
    )