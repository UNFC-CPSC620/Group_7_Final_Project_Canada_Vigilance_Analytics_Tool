
"""Dashboard integration logic for US-04."""


def build_dashboard_data(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    top_n=10,
):
    """Prepare the data displayed in the dashboard."""
    raise 
"""Prepare dashboard-ready results for US-04."""

from dataclasses import dataclass

import pandas as pd

from canada_vigilance.analytics.trends import (
    monthly_report_summary,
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


def build_dashboard_data(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    top_n=10,
):
    """Build summaries for the selected report population."""

    # 1. Validate dashboard controls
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
        raise ValueError(
            "Start and end dates must be valid"
        )

    if start > end:
        raise ValueError(
            "Start date must not be after end date"
        )

    # 2. Select reports using initial receipt dates
    received = pd.to_datetime(
        reports["DATINTRECEIVED"],
        errors="coerce",
    ).dt.normalize()

    selected_reports = reports.loc[
        received.between(start, end)
    ].copy()

    # 3. Identify the selected report IDs
    selected_ids = (
        selected_reports["REPORT_ID"]
        .dropna()
        .unique()
    )

    # 4. Filter associated drug and reaction records
    selected_drugs = drugs.loc[
        drugs["REPORT_ID"].isin(selected_ids)
    ].copy()

    selected_reactions = reactions.loc[
        reactions["REPORT_ID"].isin(selected_ids)
    ].copy()

    # 5. Generate monthly trends using Millicent's function
    monthly = monthly_report_summary(
        selected_reports,
        start,
        end,
    )

    # 6. Generate rankings using Basil's functions
    product_rankings = rank_products(
        selected_drugs
    ).head(top_n).copy()

    reaction_rankings = rank_reactions(
        selected_reactions
    ).head(top_n).copy()

    # 7. Return all prepared dashboard results
    return DashboardData(
        unique_reports=int(
            selected_reports["REPORT_ID"].nunique()
        ),
        drug_records=len(selected_drugs),
        reaction_records=len(selected_reactions),
        monthly=monthly,
        product_rankings=product_rankings,
        reaction_rankings=reaction_rankings,
    )

