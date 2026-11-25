
"""Dashboard integration and data preparation for US-04."""

from dataclasses import dataclass

import pandas as pd

from canada_vigilance.analytics.trends import monthly_report_summary
from canada_vigilance.analytics.rankings import (
    rank_products,
    rank_reactions,
)


@dataclass(frozen=True)
class DashboardData:
    """Prepared results used by the Streamlit interface."""

    unique_reports: int
    drug_records: int
    reaction_records: int
    monthly: pd.DataFrame
    product_rankings: pd.DataFrame
    reaction_rankings: pd.DataFrame


def _validate_controls(start_date, end_date, top_n):
    """Validate the selected reporting period and ranking limit."""

    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError("Top-N must be a positive integer")

    try:
        start = pd.Timestamp(start_date).normalize()
        end = pd.Timestamp(end_date).normalize()

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(
            "Start and end dates must be valid"
        ) from exc

    if pd.isna(start) or pd.isna(end):
        raise ValueError("Start and end dates must be valid")

    if start > end:
        raise ValueError(
            "Start date must not be after end date"
        )

    return start, end


def _select_reports(reports, start, end):
    """Select reports using their initial receipt dates."""

    received = pd.to_datetime(
        reports["DATINTRECEIVED"],
        errors="coerce",
    ).dt.normalize()

    return reports.loc[
        received.between(start, end)
    ].copy()


def _unique_report_ids(reports):
    """Return unique, non-missing report identifiers."""

    return reports["REPORT_ID"].dropna().unique()


def _select_child_rows(children, report_ids):
    """Keep child records associated with selected reports."""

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
):
    """Combine existing analytics into dashboard-ready results."""

    # 1. Validate input controls
    start, end = _validate_controls(
        start_date, end_date, top_n
    )

    # 2. Filter the report population
    selected_reports = _select_reports(
        reports, start, end
    )

    report_ids = _unique_report_ids(selected_reports)

    # 3. Filter related records
    selected_drugs = _select_child_rows(
        drugs, report_ids
    )

    selected_reactions = _select_child_rows(
        reactions, report_ids
    )

    # 4. Reuse Millicent's monthly trend analysis
    monthly = monthly_report_summary(
        selected_reports, start, end
    )

    # 5. Reuse Basil's ranking functions
    product_rankings = (
        rank_products(selected_drugs)
        .head(top_n)
        .copy()
    )

    reaction_rankings = (
        rank_reactions(selected_reactions)
        .head(top_n)
        .copy()
    )

    # 6. Return the dashboard results
    return DashboardData(
        unique_reports=len(report_ids),
        drug_records=len(selected_drugs),
        reaction_records=len(selected_reactions),
        monthly=monthly,
        product_rankings=product_rankings,
        reaction_rankings=reaction_rankings,
    )
