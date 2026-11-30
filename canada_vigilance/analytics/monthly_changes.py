"""US-09: Monthly reaction reporting comparison."""

import re

import pandas as pd

from canada_vigilance.analytics.rankings import (
    rank_reactions,
)


def _validate_month(month):
    """Validate a month in YYYY-MM format."""

    if (
        not isinstance(month, str)
        or not re.fullmatch(
            r"\d{4}-(0[1-9]|1[0-2])",
            month,
        )
    ):
        raise ValueError(
            "Month must be in YYYY-MM format."
        )

    return pd.Period(month, freq="M")


def _get_month_reaction_counts(
    reports,
    reactions,
    month,
):
    """Count distinct reports per reaction in one month."""

    # Convert receipt dates into monthly periods
    received_months = pd.to_datetime(
        reports["DATINTRECEIVED"],
        errors="coerce",
    ).dt.to_period("M")

    # Select qualifying report IDs for the month
    month_report_ids = (
        reports.loc[
            received_months.eq(month),
            "REPORT_ID",
        ]
        .dropna()
        .unique()
    )

    # Keep reactions associated with those reports
    month_reactions = reactions.loc[
        reactions["REPORT_ID"].isin(month_report_ids)
    ].copy()

    # Handle months without matching reaction records
    if month_reactions.empty:
        return pd.Series(
            dtype="int64",
            name="report_count",
            index=pd.Index(
                [],
                name="PT_NAME_ENG",
            ),
        )

    # Reuse the existing distinct-report ranking logic
    rankings = rank_reactions(month_reactions)

    return rankings.set_index(
        "PT_NAME_ENG"
    )["report_count"]


def compare_reaction_months(
    reports,
    reactions,
    month_a,
    month_b,
):
    """
    Compare distinct reaction-report counts across two months.

    The reports argument contains the already-filtered
    report cohort selected using US-05.

    Returns a DataFrame with:
        PT_NAME_ENG
        month_a_reports
        month_b_reports
        difference

    Difference = Month B count - Month A count.

    These counts do not establish causality or incidence.
    """

    # 1. Validate both months
    period_a = _validate_month(month_a)
    period_b = _validate_month(month_b)

    # 2. Calculate distinct reaction-report counts
    counts_a = _get_month_reaction_counts(
        reports,
        reactions,
        period_a,
    )

    counts_b = _get_month_reaction_counts(
        reports,
        reactions,
        period_b,
    )

    # 3. Combine reaction terms from both months
    comparison = pd.concat(
        [
            counts_a.rename("month_a_reports"),
            counts_b.rename("month_b_reports"),
        ],
        axis=1,
    )

    # 4. Replace absent reactions with zero
    comparison = comparison.fillna(0)

    count_columns = [
        "month_a_reports",
        "month_b_reports",
    ]

    comparison[count_columns] = (
        comparison[count_columns].astype(int)
    )

    # 5. Calculate signed changes
    comparison["difference"] = (
        comparison["month_b_reports"]
        - comparison["month_a_reports"]
    )

    # 6. Sort terms and restore column structure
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
