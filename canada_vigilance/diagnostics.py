"""Render validation counts from the prepared data loader."""

from collections.abc import Sequence

import pandas as pd
import streamlit as st

from canada_vigilance.validation import ValidationCount


def show_diagnostics(diagnostics: Sequence[ValidationCount]) -> None:
    """Display dataset-wide validation counts for a loaded dataset."""
    with st.expander("Dataset-wide data-quality diagnostics", expanded=True):
        if not diagnostics:
            st.info("No diagnostic results are available for this dataset.")
            return
        st.caption(
            "These counts cover the three prepared input files before dashboard filters. "
            "A retained report can be flagged by more than one rule."
        )
        rows = [
            {
                "Dataset": item.dataset,
                "Check": item.check,
                "Count": item.count,
                "Unit": item.unit,
                "Treatment": item.treatment,
            }
            for item in diagnostics
        ]
        if all(item.count == 0 for item in diagnostics):
            st.success("All validation flags are zero.")
        st.dataframe(pd.DataFrame(rows), hide_index=True)
