from dataclasses import replace
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from canada_vigilance import data_loader
from test_data_loader import write_inputs


APP = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture
def dashboard(tmp_path, monkeypatch):
    def run(dirty, *, invalid_dates=False, empty_diagnostics=False):
        write_inputs(tmp_path, dirty=dirty)
        if invalid_dates:
            reports_path = tmp_path / "reports.csv"
            reports = pd.read_csv(reports_path, dtype="string")
            reports["DATINTRECEIVED"] = "invalid-date"
            reports.to_csv(reports_path, index=False)
        data = data_loader.load_all_data(tmp_path)
        if empty_diagnostics:
            data = replace(data, diagnostics=())
        monkeypatch.setattr(data_loader, "load_all_data", lambda: data)
        st.cache_data.clear()
        return AppTest.from_file(str(APP), default_timeout=45).run(), data

    return run


def test_us08_panel_matches_dataset_wide_loader_results(dashboard):
    app, data = dashboard(dirty=True)
    assert not app.exception
    tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    assert "Dataset-wide" in tab.expander[0].label
    assert "before dashboard filters" in tab.caption[0].value
    table = tab.dataframe[0].value
    assert table.to_dict("records") == [
        {"Dataset": item.dataset, "Check": item.check, "Count": item.count,
         "Unit": item.unit, "Treatment": item.treatment}
        for item in data.diagnostics
    ]
    assert set(table["Unit"]) == {"Source rows", "Distinct reports"}
    assert table["Count"].gt(0).any()

    app.sidebar.date_input[0].set_value((date(2025, 4, 7), date(2025, 4, 7)))
    app.sidebar.selectbox[0].set_value("Example A").run()
    assert not app.exception
    assert any("No reports match the overview filters" in item.value for item in app.warning)
    filtered_tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    pd.testing.assert_frame_equal(filtered_tab.dataframe[0].value, table)


def test_us08_clean_data_shows_zero_flags(dashboard):
    app, _ = dashboard(dirty=False)
    assert not app.exception
    tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    assert tab.success[0].value == "All validation flags are zero."
    assert tab.dataframe[0].value["Count"].eq(0).all()


def test_us08_empty_diagnostics_show_an_information_message(dashboard):
    app, _ = dashboard(dirty=False, empty_diagnostics=True)
    assert not app.exception
    tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    assert tab.info[0].value == "No diagnostic results are available for this dataset."
    assert not tab.dataframe
    assert not tab.success


def test_us08_reaction_filter_does_not_change_diagnostics(dashboard):
    app, _ = dashboard(dirty=True)
    assert not app.exception
    assert next(metric.value for metric in app.metric if metric.label == "Unique Reports") == "2"
    tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    expected = tab.dataframe[0].value

    reaction = next(widget for widget in app.sidebar.selectbox if widget.label == "Reported Reaction")
    reaction.set_value("Other symptom").run()
    assert not app.exception
    assert next(metric.value for metric in app.metric if metric.label == "Unique Reports") == "1"
    filtered_tab = next(tab for tab in app.tabs if tab.label == "Data Quality")
    pd.testing.assert_frame_equal(filtered_tab.dataframe[0].value, expected)


def test_us08_shows_diagnostics_when_all_receipt_dates_are_invalid(dashboard):
    app, _ = dashboard(dirty=False, invalid_dates=True)
    assert not app.exception
    assert [item.value for item in app.error] == [
        "No valid initial receipt dates are available."
    ]
    assert app.dataframe
    table = app.dataframe[0].value
    invalid_dates = table.loc[table["Check"].eq("Invalid received date")]
    assert invalid_dates[["Count", "Unit"]].values.tolist() == [[2, "Distinct reports"]]
