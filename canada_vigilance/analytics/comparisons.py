"""Age groups for the selected distinct-report population."""

import pandas as pd


AGE_GROUPS = ("0–17", "18–44", "45–64", "65+")
UNKNOWN_AGE = "Unknown"


def age_group_counts(reports: pd.DataFrame) -> pd.Series:
    groups = pd.cut(
        reports["AGE_YEARS"], [0, 18, 45, 65, float("inf")],
        right=False, labels=AGE_GROUPS,
    ).cat.add_categories([UNKNOWN_AGE]).fillna(UNKNOWN_AGE)
    counts = reports.groupby(groups, observed=False)["REPORT_ID"].nunique()
    return counts.rename_axis("Age group").rename("Distinct reports")
