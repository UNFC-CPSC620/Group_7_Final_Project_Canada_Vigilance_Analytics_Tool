"""Prepare dates and ages used by the report-level analytics."""

import pandas as pd


AGE_DIVISORS = {
    "years": 1,
    "months": 12,
    "weeks": 365.25 / 7,
    "days": 365.25,
    "hours": 365.25 * 24,
}


def received_dates(values: pd.Series) -> pd.Series:
    # The course CSVs use dates such as 02-JAN-24. Also accept ISO dates.
    iso = pd.to_datetime(values, format="ISO8601", errors="coerce")
    course = pd.to_datetime(values, format="%d-%b-%y", errors="coerce")
    return iso.fillna(course)


def ages_in_years(reports: pd.DataFrame) -> pd.Series:
    standard = pd.to_numeric(reports["AGE_Y"], errors="coerce").astype("Float64")
    standard = standard.where(standard.ge(0) & standard.lt(float("inf")))
    raw = pd.to_numeric(reports["AGE"], errors="coerce").astype("Float64")
    raw = raw.where(raw.ge(0) & raw.lt(float("inf")))
    divisor = reports["AGE_UNIT_ENG"].str.lower().map(AGE_DIVISORS).astype("Float64")
    return standard.fillna(raw.div(divisor))
