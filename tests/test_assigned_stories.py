import pandas as pd
import pytest

from canada_vigilance.analytics.comparisons import age_group_counts
from canada_vigilance.data_loader import DataError, load_data
from canada_vigilance.filters import filter_reports


def write_inputs(path, dirty=False):
    reports = [
        ["001", "1", "01-JAN-24", "No", "Female", "6", "", "Months"],
        ["2", "0", "2025-04-07", "Yes", "Male", "65", "65", "Years"],
    ]
    drugs = [["10", "1", "Example A"], ["11", "001", "Example B"]]
    reactions = [["20", "0001", "Example symptom"], ["21", "2", "Other symptom"]]
    if dirty:
        reports.extend([
            ["1.0", "0", "01-JAN-24", "No", "Female", "62", "62", "Years"],
            ["", "0", "01-JAN-24", "No", "Female", "50", "50", "Years"],
            ["3", "0", "bad date", "", "", "6", "", "Unknown unit"],
        ])
        drugs.extend([
            ["12", "800", "Orphan"], ["13", "", "No report"], ["11.0", "1", "Duplicate"],
            ["", "2", "No drug ID"], ["14", "2", ""],
        ])
        reactions.append(["22", "800", "Orphan"])
    for name, columns, rows in (
        ("reports.csv", ["REPORT_ID", "VERSION_NO", "DATINTRECEIVED", "SERIOUSNESS_ENG", "GENDER_ENG",
                         "AGE", "AGE_Y", "AGE_UNIT_ENG"], reports),
        ("report_drugs.csv", ["REPORT_DRUG_ID", "REPORT_ID", "DRUGNAME"], drugs),
        ("reactions.csv", ["REACTION_ID", "REPORT_ID", "PT_NAME_ENG"], reactions),
    ):
        pd.DataFrame(rows, columns=columns).to_csv(path / name, index=False)


def test_us01_canonical_keys_keep_one_to_many_and_drop_orphans(tmp_path):
    write_inputs(tmp_path, dirty=True)
    data = load_data(tmp_path)
    assert data.reports["REPORT_ID"].tolist() == ["1", "2", "3"]
    assert data.reports["VERSION_NO"].tolist() == ["1", "0", "0"]
    assert data.drugs["REPORT_DRUG_ID"].tolist() == ["10", "11", "14"]
    assert data.drugs["REPORT_ID"].tolist() == ["1", "1", "2"]
    assert data.reactions["REPORT_ID"].tolist() == ["1", "2"]
    assert filter_reports(data, products=["Orphan"]).empty


def test_us01_missing_files_and_columns_name_the_problem(tmp_path):
    with pytest.raises(DataError, match="reports.csv.*report_drugs.csv.*reactions.csv"):
        load_data(tmp_path)
    write_inputs(tmp_path)
    (tmp_path / "reactions.csv").write_text("REPORT_ID,PT_NAME_ENG\n1,Test\n", encoding="utf-8")
    with pytest.raises(DataError, match="reactions.csv.*REACTION_ID"):
        load_data(tmp_path)


def test_us08_dirty_and_clean_loader_diagnostics(tmp_path):
    write_inputs(tmp_path, dirty=True)
    data = load_data(tmp_path)
    dirty = {(item.dataset, item.check): item.count for item in data.diagnostics}
    for key, expected in {
        ("Reports", "Missing report ID"): 1,
        ("Reports", "Duplicate primary key"): 1,
        ("Reports", "Invalid received date"): 1,
        ("Reports", "Unknown age group"): 1,
        ("Report drugs", "Missing primary key"): 1,
        ("Report drugs", "Missing report ID"): 1,
        ("Report drugs", "Duplicate primary key"): 1,
        ("Report drugs", "Unmatched report ID"): 1,
        ("Report drugs", "Missing product name"): 1,
        ("Reactions", "Unmatched report ID"): 1,
    }.items():
        assert dirty[key] == expected

    write_inputs(tmp_path)
    clean = load_data(tmp_path)
    assert clean.diagnostics
    assert all(item.count == 0 for item in clean.diagnostics)


def test_us11_bands_match_filtered_distinct_reports(tmp_path):
    write_inputs(tmp_path, dirty=True)
    data = load_data(tmp_path)
    totals = age_group_counts(data.reports)
    assert totals.to_dict() == {"0–17": 1, "18–44": 0, "45–64": 0, "65+": 1, "Unknown": 1}
    selected = filter_reports(data, years=(2024, 2024), products=["Example A", "Example B"])
    counts = age_group_counts(selected)
    assert counts["0–17"] == 1
    assert counts.sum() == selected["REPORT_ID"].nunique() == 1

