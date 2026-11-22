"""Apply filters to a cohort with one row per retained report."""

from collections.abc import Sequence

import pandas as pd

from canada_vigilance.data_loader import VigilanceData


def filter_reports(
    data: VigilanceData,
    *,
    years: tuple[int, int] | None = None,
    seriousness: Sequence[str] = (),
    products: Sequence[str] = (),
    reactions: Sequence[str] = (),
) -> pd.DataFrame:
    reports = data.reports
    if years is not None:
        reports = reports.loc[reports["DATINTRECEIVED"].dt.year.between(*years)]
    if seriousness:
        reports = reports.loc[reports["SERIOUSNESS_ENG"].isin(seriousness)]
    for terms, table, column in (
        (products, data.drugs, "DRUGNAME"),
        (reactions, data.reactions, "PT_NAME_ENG"),
    ):
        if terms:
            matching_ids = table.loc[table[column].isin(terms), "REPORT_ID"]
            reports = reports.loc[reports["REPORT_ID"].isin(matching_ids)]
    return reports
