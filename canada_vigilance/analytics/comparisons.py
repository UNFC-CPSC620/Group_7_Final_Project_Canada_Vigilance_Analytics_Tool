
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

    # 1. Select the first product cohort
    cohort_a = select_report_cohort(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date=start_date,
        end_date=end_date,
        product=product_a,
    )

    # 2. Select the second product cohort
    cohort_b = select_report_cohort(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date=start_date,
        end_date=end_date,
        product=product_b,
    )

    # 3. Identify distinct report IDs
    ids_a = set(cohort_a["REPORT_ID"].dropna())
    ids_b = set(cohort_b["REPORT_ID"].dropna())

    count_a = len(ids_a)
    count_b = len(ids_b)

    # 4. Calculate overlapping reports
    overlap_count = len(ids_a.intersection(ids_b))

    # 5. Select reactions associated with each cohort
    reactions_a = reactions.loc[
        reactions["REPORT_ID"].isin(ids_a)
    ].copy()

    reactions_b = reactions.loc[
        reactions["REPORT_ID"].isin(ids_b)
    ].copy()

    # 6. Count distinct reports per reaction
    rankings_a = rank_reactions(reactions_a).rename(
        columns={"report_count": "cohort_a_count"}
    )

    rankings_b = rank_reactions(reactions_b).rename(
        columns={"report_count": "cohort_b_count"}
    )

    # 7. Combine reaction terms from both cohorts
    comparison = rankings_a.merge(
        rankings_b,
        on="PT_NAME_ENG",
        how="outer",
    )

    # 8. Replace missing reaction counts with zero
    comparison["cohort_a_count"] = (
        comparison["cohort_a_count"]
        .fillna(0)
        .astype(int)
    )

    comparison["cohort_b_count"] = (
        comparison["cohort_b_count"]
        .fillna(0)
        .astype(int)
    )

    # 9. Calculate percentages using separate denominators
    if count_a > 0:
        comparison["cohort_a_percentage"] = (
            comparison["cohort_a_count"] / count_a * 100
        )
    else:
        comparison["cohort_a_percentage"] = float("nan")

    if count_b > 0:
        comparison["cohort_b_percentage"] = (
            comparison["cohort_b_count"] / count_b * 100
        )
    else:
        comparison["cohort_b_percentage"] = float("nan")

    # 10. Arrange columns consistently
    comparison = comparison[
        [
            "PT_NAME_ENG",
            "cohort_a_count",
            "cohort_a_percentage",
            "cohort_b_count",
            "cohort_b_percentage",
        ]
    ]

    # 11. Sort reaction terms alphabetically
    comparison = comparison.sort_values(
        "PT_NAME_ENG"
    ).reset_index(drop=True)

    # 12. Return the comparison results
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
