"""Streamlit dashboard for the prepared Canada Vigilance data."""

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from canada_vigilance.analytics.comparisons import age_group_counts
from canada_vigilance.data_loader import DataError, VigilanceData, input_paths, load_data
from canada_vigilance.filters import filter_reports


DEFAULT_DATA = Path(__file__).resolve().parent / "data" / "raw"


@st.cache_resource(show_spinner="Loading and validating the prepared CSVs…")
def cached_data(directory: Path, revision: tuple[tuple[int, int], ...]) -> VigilanceData:
    # Including input sizes and modification times refreshes the cache after replacement.
    return load_data(directory)


def select_reports(data: VigilanceData) -> pd.DataFrame:
    available_years = data.reports["DATINTRECEIVED"].dropna().dt.year
    years = None
    with st.sidebar:
        st.header("Filters")
        if not available_years.empty and st.checkbox("Filter by initial received year"):
            start, end = int(available_years.min()), int(available_years.max())
            years = (start, end)
            if start < end:
                years = st.slider("Received year", start, end, years)
            else:
                st.caption(f"Available year · {start}")
        seriousness = st.multiselect(
            "Seriousness", sorted(data.reports["SERIOUSNESS_ENG"].unique()),
        )
        products = st.multiselect(
            "Reported products", sorted(data.drugs["DRUGNAME"].dropna().unique()),
            key="products",
        )
        reactions = st.multiselect(
            "Reaction terms", sorted(data.reactions["PT_NAME_ENG"].dropna().unique()),
            key="reactions",
        )
    return filter_reports(data, years=years, seriousness=seriousness,
                          products=products, reactions=reactions)


def show_diagnostics(data: VigilanceData) -> None:
    with st.expander("Dataset-wide data-quality diagnostics", expanded=True):
        st.caption(
            "These counts cover all three input files before dashboard filters."
            " A retained report can be flagged by more than one rule."
        )
        rows = [
            {"Dataset": item.dataset, "Check": item.check, "Count": item.count,
             "Unit": item.unit, "Treatment": item.treatment}
            for item in data.diagnostics
        ]
        if all(item.count == 0 for item in data.diagnostics):
            st.success("All validation flags are zero.")
        st.dataframe(pd.DataFrame(rows), hide_index=True)


def main() -> None:
    st.set_page_config(page_title="Canada Vigilance Analytics Tool", layout="wide")
    st.title("Canada Vigilance Analytics Tool")
    st.info("These reports describe suspected reactions and cannot establish drug causation or estimate incidence.")
    directory = Path(os.environ.get("CANADA_VIGILANCE_DATA", DEFAULT_DATA))
    try:
        stats = [path.stat() for path in input_paths(directory)]
        data = cached_data(directory, tuple((item.st_size, item.st_mtime_ns) for item in stats))
    except (DataError, OSError) as error:
        st.error(str(error))
        return

    selected = select_reports(data)
    counts = age_group_counts(selected)
    st.metric("Selected distinct reports", f"{len(selected):,}")
    st.subheader("Reports by age group")
    st.caption("Each selected report belongs to one age group, including Unknown.")
    if selected.empty:
        st.info("No reports match the selected filters.")
    table = counts.reset_index()
    st.bar_chart(table, x="Age group", y="Distinct reports", sort=False, color="#247A7B")
    st.dataframe(table, hide_index=True)
    show_diagnostics(data)


if __name__ == "__main__":
    main()
