from datetime import date
from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.testing.v1 import AppTest

from canada_vigilance import data_loader
from test_data_loader import write_inputs


APP = Path(__file__).resolve().parents[1] / "app.py"


def test_us10_downloads_match_filtered_ranking_tables(tmp_path, monkeypatch):
    write_inputs(tmp_path, dirty=True)
    data = data_loader.load_all_data(tmp_path)
    monkeypatch.setattr(data_loader, "load_all_data", lambda: data)
    st.cache_data.clear()

    downloads = {}
    download_button = st.download_button

    def capture_download(label, data, **options):
        downloads[label] = (data, options)
        return download_button(label, data, **options)

    monkeypatch.setattr(st, "download_button", capture_download)
    app = AppTest.from_file(str(APP), default_timeout=45).run()
    assert not app.exception
    app.sidebar.selectbox[0].set_value("Example A")
    app.sidebar.selectbox[1].set_value("Example symptom")
    app.sidebar.slider[0].set_value(1)
    app.sidebar.date_input[0].set_value((date(2024, 1, 1), date(2024, 1, 1)))
    downloads.clear()
    app.run()
    assert not app.exception

    for name, category, expected_term in (
        ("Product", "DRUGNAME", "Example A"),
        ("Reaction", "PT_NAME_ENG", "Example symptom"),
    ):
        label = f"Download {name.lower()} ranking CSV"
        payload, options = downloads[label]
        assert options["mime"] == "text/csv"
        assert options["disabled"] is False
        exported = pd.read_csv(StringIO(payload))
        ranking = next(expander.dataframe[0].value for expander in app.expander
                       if expander.label == f"View {name} Ranking Data")
        pd.testing.assert_frame_equal(exported[[category, "report_count"]],
                                      ranking, check_dtype=False)
        assert exported.to_dict("records") == [{
            category: expected_term,
            "report_count": 1,
            "start_date": "2024-01-01",
            "end_date": "2024-01-01",
            "product_filter": "Example A",
            "reaction_filter": "Example symptom",
            "top_n": 1,
        }]

    app.sidebar.date_input[0].set_value((date(2025, 4, 7), date(2025, 4, 7)))
    downloads.clear()
    app.run()
    assert not app.exception
    assert downloads["Download product ranking CSV"][1]["disabled"] is True
    assert downloads["Download reaction ranking CSV"][1]["disabled"] is True
