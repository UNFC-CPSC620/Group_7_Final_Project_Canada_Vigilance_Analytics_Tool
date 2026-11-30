"""US-09: Monthly reaction reporting comparison."""

import re

import pandas as pd

from canada_vigilance.analytics.rankings import rank_reactions


def _validate_month(month):
    """Validate a month in YYYY-MM format."""

    if (
        not isinstance(month, str)
        or not re.fullmatch(
            r"[0-9]{4}-(0[1-9]|1[0-2])",
            month,
        )
    ):
        raise ValueError(
            "Month must be in YYYY-MM format."
        )

    return pd.Period(month, freq="M")


def _report_ids_for_month(reports, received_months, month):
    """Identify distinct report IDs for a selected month."""

    return (
        reports.loc[
            received_months.eq(month),
            "REPORT_ID",
        ]
        .dropna()
        .unique()
    )


def _reaction_counts_for_ids(reactions, report_ids):
    """Count distinct reports mentioning each reaction."""

    selected_reactions = reactions.loc[
        reactions["REPORT_ID"].isin(report_ids)
    ]

    if selected_reactions.empty:
        return pd.Series(
            dtype="int64",
            name="report_count",
            index=pd.Index([], name="PT_NAME_ENG"),
        )

    rankings = rank_reactions(selected_reactions)

    return rankings.set_index(
        "PT_NAME_ENG"
    )["report_count"]


def compare_reaction_months(
    reports,
    reactions,
    month_a,
    month_b,
):
    """Compare distinct reaction-report counts across two months.

    Reports must already represent the selected US-05 cohort.

    Difference = Month B reports - Month A reports.

    Results are reporting patterns, not incidence or causality.
    """

    # Validate both selected months
    period_a = _validate_month(month_a)
    period_b = _validate_month(month_b)

    # Convert dates once for both comparison months
    received_months = pd.to_datetime(
        reports["DATINTRECEIVED"],
        errors="coerce",
    ).dt.to_period("M")

    # Select distinct report IDs for each month
    ids_a = _report_ids_for_month(
        reports, received_months, period_a
    )
    ids_b = _report_ids_for_month(
        reports, received_months, period_b
    )

    # Reuse the existing reaction ranking logic
    counts_a = _reaction_counts_for_ids(reactions, ids_a)
    counts_b = _reaction_counts_for_ids(reactions, ids_b)

    # Align reaction terms from either month
    comparison = pd.concat(
        [
            counts_a.rename("month_a_reports"),
            counts_b.rename("month_b_reports"),
        ],
        axis=1,
    ).fillna(0)

    count_columns = [
        "month_a_reports",
        "month_b_reports",
    ]

    comparison[count_columns] = (
        comparison[count_columns].astype(int)
    )

    # Calculate signed changes
    comparison["difference"] = (
        comparison["month_b_reports"]
        - comparison["month_a_reports"]
    )

    # Return consistent columns and alphabetical ordering
    comparison = (
        comparison
        .sort_index()
        .rename_axis("PT_NAME_ENG")
        .reset_index()
    )

    return comparison[
        [
            "PT_NAME_ENG",
            "month_a_reports",
            "month_b_reports",
            "difference",
        ]
    ]
