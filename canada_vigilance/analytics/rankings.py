"""Rank terms in the validated child rows for the selected reports."""


def _rank_distinct_reports(data, category):
    named = data.loc[data["REPORT_ID"].notna(), ["REPORT_ID", category]].copy()
    named[category] = named[category].astype("string").str.strip()
    return (
        named.loc[named[category].ne("")]
        .groupby(category)["REPORT_ID"]
        .nunique()
        .reset_index(name="report_count")
        .sort_values(["report_count", category], ascending=[False, True], ignore_index=True)
    )


def rank_products(drugs):
    """Count distinct reports mentioning each named product."""
    return _rank_distinct_reports(drugs, "DRUGNAME")


def rank_reactions(reactions):
    """Count distinct reports mentioning each named reaction term."""
    return _rank_distinct_reports(reactions, "PT_NAME_ENG")
