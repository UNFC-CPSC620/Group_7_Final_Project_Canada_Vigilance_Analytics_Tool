import pandas as pd

from canada_vigilance.dashboard import build_dashboard_data


def test_seriousness_reconciles_after_cohort_filters():
    reports = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "4", "5", "6", "7"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-10", "2024-01-10", "2024-01-31", "2024-03-15",
            "2024-03-15", "2024-04-01", "2024-03-15", None,
        ]),
        "SERIOUSNESS_ENG": [
            " Serious ", "Not Serious", "not serious", None,
            "unexpected", "Serious", "Serious", "Serious",
        ],
    })
    drugs = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "4", "5", "6", "7"],
        "DRUGNAME": ["A", "A", "A", "A", "A", "A", "B", "A"],
    })
    reactions = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5", "6", "7"],
        "PT_NAME_ENG": ["R", "R", "R", "S", "R", "R", "R"],
    })

    def view(product=None, reaction=None):
        return build_dashboard_data(
            reports, drugs, reactions, "2024-01-10", "2024-03-15",
            product=product, reaction=reaction,
        )

    baseline = view()
    filtered = view("A", "R")
    empty = view("B", "S")
    for result in (baseline, filtered, empty):
        breakdown = result.monthly_seriousness
        assert breakdown["month"].tolist() == result.monthly["month"].tolist()
        assert breakdown[["Serious", "Not Serious", "Unknown"]].sum(axis=1).tolist() == (
            result.monthly["unique_reports"].tolist()
        )

    assert baseline.monthly_seriousness[["Serious", "Not Serious", "Unknown"]].values.tolist() == [
        [1, 1, 0], [0, 0, 0], [1, 0, 2],
    ]
    assert filtered.monthly_seriousness[["Serious", "Not Serious", "Unknown"]].values.tolist() == [
        [1, 1, 0], [0, 0, 0], [0, 0, 1],
    ]
    assert empty.unique_reports == 0
