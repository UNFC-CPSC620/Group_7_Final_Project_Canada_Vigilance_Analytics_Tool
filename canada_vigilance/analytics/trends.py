
import pandas as pd


def monthly_report_summary(
    reports: pd.DataFrame,
    start_date,
    end_date
) -> pd.DataFrame:
    """
    Return chronological monthly counts of distinct REPORT_IDs
    based on the initial receipt date (DATINTRECEIVED).

    Both start_date and end_date are inclusive.
    Invalid or missing receipt dates are excluded from the time series.
    Months without reports are included with a count of zero.

    Parameters
    ----------
        reports : pd.DataFrame
        Prepared report data returned by the shared data loader.
        The DataFrame must contain REPORT_ID and DATINTRECEIVED
        columns. DATINTRECEIVED is expected to contain dates
        already parsed into a pandas datetime data type by
        the shared loader.

        Raw date strings with mixed formats should be processed
        by the shared loader before calling this function.
        Missing or invalid receipt dates are excluded from
        the monthly time series.

    start_date : str or datetime
        Start of the selected date window.
    end_date : str or datetime
        End of the selected date window.

    Returns
    -------
    pd.DataFrame
        Columns: month and unique_reports.
        Each month is represented by its first calendar day.

    Raises
    ------
    ValueError
        If either date boundary is missing, cannot be converted
        to a valid timestamp, or if the start date occurs
        after the end date.
    """

    # 1. Convert and validate the selected date boundaries
    try:
        start = pd.Timestamp(start_date)
        end = pd.Timestamp(end_date)

        if pd.isna(start) or pd.isna(end):
            raise ValueError("Missing date boundary.")

        start = start.normalize()
        end = end.normalize()

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(
            "Start and end dates must be valid."
        ) from exc

    if start > end:
        raise ValueError(
            "Start date must not be after end date."
        )

    # 2. Copy the required columns to avoid modifying the input
    data = reports[["REPORT_ID", "DATINTRECEIVED"]].copy()

    # 3. Convert receipt dates and exclude invalid or missing values
    data["DATINTRECEIVED"] = pd.to_datetime(
        data["DATINTRECEIVED"],
        errors="coerce"
    ).dt.normalize()

    data = data.dropna(
        subset=["REPORT_ID", "DATINTRECEIVED"]
    )

    # 4. Filter reports within the selected date window
    data = data.loc[
        data["DATINTRECEIVED"].between(
            start,
            end,
            inclusive="both"
        )
    ].copy()

    # 5. Convert each receipt date to its calendar month
    data["month"] = (
        data["DATINTRECEIVED"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # 6. Count distinct reports per month
    monthly_counts = (
        data.groupby("month")["REPORT_ID"]
        .nunique()
    )

    # 7. Generate all months within the selected date window
    all_months = pd.date_range(
        start=start.to_period("M").to_timestamp(),
        end=end.to_period("M").to_timestamp(),
        freq="MS"
    )

    # 8. Include zero-count months and label the output
    summary = (
        monthly_counts
        .reindex(all_months, fill_value=0)
        .rename_axis("month")
        .reset_index(name="unique_reports")
    )

    summary["unique_reports"] = (
        summary["unique_reports"].astype(int)
    )

    return summary


def monthly_seriousness_summary(reports, start_date, end_date):
    """Count each prepared cohort report in its recorded seriousness group."""
    labels = reports.reindex(columns=["SERIOUSNESS_ENG"])["SERIOUSNESS_ENG"]
    seriousness = (
        labels.astype("string").str.strip().str.casefold()
        .map({"serious": "Serious", "not serious": "Not Serious"})
        .fillna("Unknown")
    )
    counts = {
        group: monthly_report_summary(
            reports.loc[seriousness.eq(group)], start_date, end_date
        ).set_index("month")["unique_reports"]
        for group in ("Serious", "Not Serious", "Unknown")
    }
    return pd.DataFrame(counts).reset_index()
