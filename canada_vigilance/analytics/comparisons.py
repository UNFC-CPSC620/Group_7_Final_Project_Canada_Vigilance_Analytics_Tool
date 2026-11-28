
"""Product cohort comparison analytics for US-06."""

from dataclasses import dataclass

import pandas as pd

from canada_vigilance.cohorts import select_report_cohort
from canada_vigilance.analytics.rankings import rank_reactions


@dataclass(frozen=True)
class ProductComparison:
    """Results of comparing two product report cohorts."""

    product_a: str
    product_b: str
    cohort_a_count: int
    cohort_b_count: int
    overlap_count: int
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    comparison: pd.DataFrame


def _get_cohort_reactions(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    product,
):
    """Return distinct cohort IDs and reaction report counts."""

    cohort = select_report_cohort(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date=start_date,
        end_date=end_date,
        product=product,
    )

    report_ids = set(cohort["REPORT_ID"].dropna())

    cohort_reactions = reactions.loc[
        reactions["REPORT_ID"].isin(report_ids)
    ].copy()

    rankings = rank_reactions(cohort_reactions)

    return report_ids, rankings


def _calculate_percentage(reaction_counts, cohort_count):
    """Calculate report shares using the cohort denominator.

    Empty cohorts return unavailable percentages.
    """

    if cohort_count == 0:
        return pd.Series(
            float("nan"),
            index=reaction_counts.index,
            dtype=float,
        )

    return reaction_counts / cohort_count * 100


def compare_product_cohorts(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    product_a,
    product_b,
):
    """Compare reported reaction patterns across two products.

    Both cohorts use the same inclusive date range.
    Reports may belong to both cohorts.

    Percentages represent shares of submitted reports,
    not adverse reaction incidence or evidence of causality.

    Empty cohorts have unavailable percentages.
    """

    # Select cohorts and obtain reaction rankings
    ids_a, rankings_a = _get_cohort_reactions(
        reports,
        drugs,
        reactions,
        start_date,
        end_date,
        product_a,
    )

    ids_b, rankings_b = _get_cohort_reactions(
        reports,
        drugs,
        reactions,
        start_date,
        end_date,
        product_b,
    )

    # Calculate distinct cohort sizes and overlap
    count_a = len(ids_a)
    count_b = len(ids_b)
    overlap_count = len(ids_a.intersection(ids_b))

    # Rename reaction count columns
    rankings_a = rankings_a.rename(
        columns={"report_count": "cohort_a_count"}
    )

    rankings_b = rankings_b.rename(
        columns={"report_count": "cohort_b_count"}
    )

    # Retain reaction terms from either cohort
    comparison = rankings_a.merge(
        rankings_b,
        on="PT_NAME_ENG",
        how="outer",
    )

    # Replace missing reaction counts with zero
    count_columns = [
        "cohort_a_count",
        "cohort_b_count",
    ]

    comparison[count_columns] = (
        comparison[count_columns]
        .fillna(0)
        .astype(int)
    )

    # Calculate percentages independently
    comparison["cohort_a_percentage"] = (
        _calculate_percentage(
            comparison["cohort_a_count"],
            count_a,
        )
    )

    comparison["cohort_b_percentage"] = (
        _calculate_percentage(
            comparison["cohort_b_count"],
            count_b,
        )
    )

    # Maintain a consistent output structure
    comparison = comparison[
        [
            "PT_NAME_ENG",
            "cohort_a_count",
            "cohort_a_percentage",
            "cohort_b_count",
            "cohort_b_percentage",
        ]
    ]

    comparison = comparison.sort_values(
        "PT_NAME_ENG"
    ).reset_index(drop=True)

    return ProductComparison(
        product_a=product_a,
        product_b=product_b,
        cohort_a_count=count_a,
        cohort_b_count=count_b,
        overlap_count=overlap_count,
        start_date=pd.Timestamp(start_date).normalize(),
        end_date=pd.Timestamp(end_date).normalize(),
        comparison=comparison,
    )
