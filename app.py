"""Streamlit entry point for Canada Vigilance data quality."""

import os
from pathlib import Path

import streamlit as st

from canada_vigilance.data_loader import DEFAULT_DATA_DIRECTORY, DataError, VigilanceData, input_paths, load_all_data
from canada_vigilance.diagnostics import show_diagnostics


@st.cache_resource(show_spinner="Loading and validating the prepared CSVs…")
def cached_data(directory: Path, revision: tuple[tuple[int, int], ...]) -> VigilanceData:
    # The file sizes and modification times refresh the cache when the input changes.
    return load_all_data(directory)


def main() -> None:
    st.set_page_config(page_title="Canada Vigilance Analytics Tool", layout="wide")
    st.title("Canada Vigilance Analytics Tool")
    st.info(
        "These reports describe suspected reactions and cannot establish drug causation "
        "or estimate incidence."
    )
    directory = Path(os.environ.get("CANADA_VIGILANCE_DATA", DEFAULT_DATA_DIRECTORY))
    try:
        stats = [path.stat() for path in input_paths(directory)]
        data = cached_data(directory, tuple((item.st_size, item.st_mtime_ns) for item in stats))
    except (DataError, OSError) as error:
        st.error(str(error))
        return

    st.metric("Distinct reports in the prepared dataset", f"{len(data.reports):,}")
    show_diagnostics(data.diagnostics)


if __name__ == "__main__":
    main()
