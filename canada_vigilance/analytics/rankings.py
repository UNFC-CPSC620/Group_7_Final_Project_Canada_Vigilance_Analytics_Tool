"""Rank terms in the validated child rows for the selected reports."""


def rank_products(drugs):
    """Count distinct reports mentioning each named product."""
    named = drugs.dropna(subset=["REPORT_ID"]).copy()
    named["DRUGNAME"] = named["DRUGNAME"].astype("string").str.strip()
    return (
        named.loc[named["DRUGNAME"].ne("")]
        .groupby("DRUGNAME")["REPORT_ID"].nunique().reset_index(name="report_count")
        .sort_values(["report_count", "DRUGNAME"], ascending=[False, True], ignore_index=True)
    )


def rank_reactions(reactions):
    """Count distinct reports mentioning each named reaction term."""
    named = reactions.dropna(subset=["REPORT_ID"]).copy()
    named["PT_NAME_ENG"] = named["PT_NAME_ENG"].astype("string").str.strip()
    return (
        named.loc[named["PT_NAME_ENG"].ne("")]
        .groupby("PT_NAME_ENG")["REPORT_ID"].nunique().reset_index(name="report_count")
        .sort_values(["report_count", "PT_NAME_ENG"], ascending=[False, True], ignore_index=True)
    )
