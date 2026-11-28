
"""Shared report cohort selection for US-05."""

import pandas as pd


def select_report_cohort(
    reports,
    drugs,
    reactions,
    start_date,
    end_date,
    product=None,
    reaction=None,
):
    """"
    Select reports matching date, product and reaction.

    Product and reaction filters operate on REPORT_ID.

    When both are selected, reports must contain both
    terms, but not necessarily in the same child row.

    This does not imply that a product caused a reaction.
    """

    # 1. Validate date boundaries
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

    # 2. Select reports inside the date range
    received = pd.to_datetime(
        reports["DATINTRECEIVED"],
        errors="coerce",
    ).dt.normalize()

    selected_reports = reports.loc[
        received.between(start, end)
    ].copy()

    # 3. Filter by product if selected
    if product is not None:

        product_ids = (
            drugs.loc[
                drugs["DRUGNAME"].eq(product),
                "REPORT_ID",
            ]
            .dropna()
            .unique()
        )

        selected_reports = selected_reports.loc[
            selected_reports["REPORT_ID"].isin(product_ids)
        ].copy()

    # 4. Filter by reaction if selected
    if reaction is not None:

        reaction_ids = (
            reactions.loc[
                reactions["PT_NAME_ENG"].eq(reaction),
                "REPORT_ID",
            ]
            .dropna()
            .unique()
        )

        selected_reports = selected_reports.loc[
            selected_reports["REPORT_ID"].isin(reaction_ids)
        ].copy()

    # 5. Return each qualifying report only once
    return selected_reports.drop_duplicates(
        subset=["REPORT_ID"]
    ).copy()
