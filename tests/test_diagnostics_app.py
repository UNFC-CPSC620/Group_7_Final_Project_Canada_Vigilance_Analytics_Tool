from pathlib import Path

from streamlit.testing.v1 import AppTest

from canada_vigilance.data_loader import load_all_data
from test_data_loader import write_inputs


APP = Path(__file__).resolve().parents[1] / "app.py"


def test_us08_panel_matches_dataset_wide_loader_results(tmp_path, monkeypatch):
    write_inputs(tmp_path, dirty=True)
    monkeypatch.setenv("CANADA_VIGILANCE_DATA", str(tmp_path))
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    assert app.metric[0].value == "3"
    assert "Dataset-wide" in app.expander[0].label
    assert "before dashboard filters" in app.caption[0].value
    table = app.dataframe[0].value
    expected = load_all_data(tmp_path).diagnostics
    assert table.to_dict("records") == [
        {"Dataset": item.dataset, "Check": item.check, "Count": item.count,
         "Unit": item.unit, "Treatment": item.treatment}
        for item in expected
    ]
    assert set(table["Unit"]) == {"Source rows", "Distinct reports"}
    assert table["Count"].gt(0).any()


def test_us08_clean_data_shows_zero_flags(tmp_path, monkeypatch):
    write_inputs(tmp_path)
    monkeypatch.setenv("CANADA_VIGILANCE_DATA", str(tmp_path))
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    assert app.success[0].value == "All validation flags are zero."
    assert app.dataframe[0].value["Count"].eq(0).all()
