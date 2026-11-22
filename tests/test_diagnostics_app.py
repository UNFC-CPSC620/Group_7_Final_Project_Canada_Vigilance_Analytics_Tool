from pathlib import Path

from streamlit.testing.v1 import AppTest

from canada_vigilance.data_loader import load_data
from test_assigned_stories import write_inputs


APP = Path(__file__).resolve().parents[1] / "app.py"


def test_us08_panel_uses_loader_counts_and_stays_dataset_wide(tmp_path, monkeypatch):
    write_inputs(tmp_path, dirty=True)
    monkeypatch.setenv("CANADA_VIGILANCE_DATA", str(tmp_path))
    app = AppTest.from_file(str(APP), default_timeout=25).run()
    assert not app.exception
    assert app.metric[0].value == "3"
    assert any("Dataset-wide" in item.label for item in app.expander)
    diagnostics = app.dataframe[1].value
    results = load_data(tmp_path).diagnostics
    assert diagnostics["Count"].tolist() == [item.count for item in results]
    assert set(diagnostics["Unit"]) == {"Source rows", "Distinct reports"}

    app.multiselect(key="products").set_value(["Example A", "Example B"]).run()
    assert not app.exception
    assert app.metric[0].value == "1"
    assert app.dataframe[0].value["Distinct reports"].sum() == 1
    assert app.dataframe[1].value.equals(diagnostics)


def test_us08_clean_inputs_show_zero_flags(tmp_path, monkeypatch):
    write_inputs(tmp_path)
    monkeypatch.setenv("CANADA_VIGILANCE_DATA", str(tmp_path))
    app = AppTest.from_file(str(APP), default_timeout=25).run()
    assert not app.exception
    assert app.dataframe[1].value["Count"].eq(0).all()

