import pandas as pd
import pytest

from canada_vigilance import data_loader
from canada_vigilance.data_loader import DataError, load_data


def write_inputs(path, dirty=False):
    reports = [
        ["001", "1", "01-JAN-24", "No", "Female", "6", "", "Months"],
        ["2", "0", "2025-04-07", "Yes", "Male", "65", "65", "Years"],
    ]
    drugs = [["10", "1", "Example A"], ["11", "001", "Example B"]]
    reactions = [["20", " 0001 ", "Example symptom"], ["21", "2", "Other symptom"]]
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


def test_us01_highest_version_wins_over_later_receipt_date(tmp_path):
    write_inputs(tmp_path, dirty=True)
    path = tmp_path / "reports.csv"
    reports = pd.read_csv(path, dtype="string")
    # Version 0 has a newer date and occurs first in the input.
    reports.loc[2, "DATINTRECEIVED"] = "07-APR-25"
    reports.iloc[[2, 0, 1, 3, 4]].to_csv(path, index=False)

    retained = load_data(tmp_path).reports.set_index("REPORT_ID").loc["1"]
    assert retained["VERSION_NO"] == "1"
    assert retained["DATINTRECEIVED"] == pd.Timestamp("2024-01-01")


def test_us01_missing_and_unparseable_versions_sort_last(tmp_path):
    write_inputs(tmp_path)
    path = tmp_path / "reports.csv"
    report = pd.read_csv(path, dtype="string").iloc[[0]]
    versions = pd.concat(
        [
            report.assign(REPORT_ID=report_id, VERSION_NO=version, DATINTRECEIVED=date)
            for report_id, version, date in (
                ("1", "", "2025-01-01"),
                ("1", "invalid", "2025-01-02"),
                ("1", "0", "2024-01-01"),
                ("2", "invalid", "2024-02-01"),
                ("2", "", "2025-02-01"),
                ("3", "2", "2024-03-01"),
                ("3", "2", "2025-03-01"),
            )
        ],
        ignore_index=True,
    )
    versions.to_csv(path, index=False)

    retained = load_data(tmp_path).reports.set_index("REPORT_ID")
    assert retained["VERSION_NO"].to_dict() == {"1": "0", "2": "invalid", "3": "2"}
    assert retained["DATINTRECEIVED"].tolist() == [
        pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-01"),
    ]


def test_us01_missing_files_and_columns_name_the_problem(tmp_path):
    with pytest.raises(DataError, match="reports.csv.*report_drugs.csv.*reactions.csv"):
        load_data(tmp_path)
    write_inputs(tmp_path)
    (tmp_path / "reactions.csv").write_text("REPORT_ID,PT_NAME_ENG\n1,Test\n", encoding="utf-8")
    with pytest.raises(DataError, match="reactions.csv.*REACTION_ID"):
        load_data(tmp_path)


@pytest.mark.parametrize("name", ["reports.csv", "report_drugs.csv", "reactions.csv"])
def test_us01_rejects_header_only_inputs(tmp_path, name):
    write_inputs(tmp_path)
    path = tmp_path / name
    path.write_text(path.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    with pytest.raises(DataError, match=rf"{name}.*no data rows"):
        load_data(tmp_path)


def test_us01_public_loaders_match_combined_loader_and_preserve_analysis_fields(tmp_path):
    write_inputs(tmp_path, dirty=True)
    for name, columns in (
        ("reports.csv", {"REPORT_NO": "000015", "OUTCOME_ENG": "Recovered"}),
        ("report_drugs.csv", {"DRUGINVOLV_ENG": "Suspect"}),
        ("reactions.csv", {"SOC_NAME_ENG": "Nervous system disorders"}),
    ):
        path = tmp_path / name
        pd.read_csv(path, dtype="string").assign(**columns).to_csv(path, index=False)

    data = data_loader.load_all_data(tmp_path)
    pd.testing.assert_frame_equal(data_loader.load_reports(tmp_path), data.reports)
    pd.testing.assert_frame_equal(data_loader.load_drugs(tmp_path), data.drugs)
    pd.testing.assert_frame_equal(data_loader.load_reactions(tmp_path), data.reactions)
    assert data.reports["REPORT_NO"].eq("000015").all()
    assert data.reports["OUTCOME_ENG"].eq("Recovered").all()
    assert data.drugs["DRUGINVOLV_ENG"].eq("Suspect").all()
    assert data.reactions["SOC_NAME_ENG"].eq("Nervous system disorders").all()


def test_us01_keeps_diagnostics_when_all_report_keys_are_invalid(tmp_path):
    write_inputs(tmp_path)
    path = tmp_path / "reports.csv"
    pd.read_csv(path, dtype="string").assign(REPORT_ID="invalid").to_csv(path, index=False)

    data = data_loader.load_all_data(tmp_path)
    assert data.reports.empty and data.drugs.empty and data.reactions.empty
    assert any(item.check == "Invalid report ID" and item.count == 2 for item in data.diagnostics)


def test_us01_dirty_and_clean_loader_diagnostics(tmp_path):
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
