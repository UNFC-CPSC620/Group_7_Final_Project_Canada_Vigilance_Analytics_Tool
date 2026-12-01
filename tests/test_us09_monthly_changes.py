
"""Test-first specification for US-09."""

import pandas as pd
import pytest

from canada_vigilance.cohorts import select_report_cohort
from canada_vigilance.analytics.monthly_changes import (
    compare_reaction_months,
)


@pytest.fixture
def sample_data():
    """Reports with duplicates and different monthly terms."""

    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5", "6"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-10",
            "2024-01-31",
            "2024-02-01",
            "2024-02-29",
            "2024-02-15",
            "2024-03-02",
        ]),
    })

    drugs = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5", "6"],
        "DRUGNAME": [
            "Drug A",
            "Drug A",
            "Drug A",
            "Drug A",
            "Drug B",
            "Drug A",
        ],
    })

    reactions = pd.DataFrame({
        "REPORT_ID": [
            "1", "1", "1",
            "2",
            "3", "3", "3",
            "4", "4",
            "5",
            "6",
        ],
        "PT_NAME_ENG": [
            "Headache",
            "Headache",
            "Nausea",
            "Nausea",
            "Headache",
            "Headache",
            "Fatigue",
            "Headache",
            "Fatigue",
            "Nausea",
            "Dizziness",
        ],
    })

    return reports, drugs, reactions


def select_reports(sample_data, reaction=None):
    """Use the existing US-05 filtering functionality."""

    reports, drugs, reactions = sample_data

    return select_report_cohort(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date="2024-01-01",
        end_date="2024-03-31",
        product="Drug A",
        reaction=reaction,
    )


def test_us09_distinct_counts_and_signed_changes(sample_data):
    """Duplicate reaction rows do not inflate monthly counts."""

    reports, drugs, reactions = sample_data
    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort, reactions, "2024-01", "2024-02"
    ).set_index("PT_NAME_ENG")

    # Headache: one distinct report in Jan, two in Feb.
    assert result.loc["Headache", "month_a_reports"] == 1
    assert result.loc["Headache", "month_b_reports"] == 2
    assert result.loc["Headache", "difference"] == 1

    # Nausea disappears in February for Drug A.
    assert result.loc["Nausea", "month_a_reports"] == 2
    assert result.loc["Nausea", "month_b_reports"] == 0
    assert result.loc["Nausea", "difference"] == -2

    # Fatigue appears in February.
    assert result.loc["Fatigue", "month_a_reports"] == 0
    assert result.loc["Fatigue", "month_b_reports"] == 2
    assert result.loc["Fatigue", "difference"] == 2


def test_us09_respects_existing_cohort_filters(sample_data):
    """Monthly results reflect the US-05 selected cohort."""

    reports, drugs, reactions = sample_data

    cohort = select_reports(
        sample_data,
        reaction="Headache",
    )

    result = compare_reaction_months(
        cohort, reactions, "2024-01", "2024-02"
    ).set_index("PT_NAME_ENG")

    # Only report 1 qualifies in January.
    assert result.loc["Nausea", "month_a_reports"] == 1

    # Reports 3 and 4 qualify in February.
    assert result.loc["Headache", "month_b_reports"] == 2

    # Associated reactions remain visible.
    assert result.loc["Fatigue", "month_b_reports"] == 2


def test_us09_excludes_other_months(sample_data):
    """Only the two selected months contribute reaction terms."""

    reports, drugs, reactions = sample_data
    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort, reactions, "2024-01", "2024-02"
    )

    # Dizziness appears only in March.
    assert "Dizziness" not in (
        result["PT_NAME_ENG"].tolist()
    )


def test_us09_handles_empty_comparison_month(sample_data):
    """A month without reports contributes zero counts."""

    reports, drugs, reactions = sample_data
    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort, reactions, "2024-01", "2024-04"
    ).set_index("PT_NAME_ENG")

    assert result.loc["Headache", "month_a_reports"] == 1
    assert result.loc["Headache", "month_b_reports"] == 0
    assert result.loc["Headache", "difference"] == -1

    assert result.loc["Nausea", "month_a_reports"] == 2
    assert result.loc["Nausea", "month_b_reports"] == 0
    assert result.loc["Nausea", "difference"] == -2


def test_us09_reversing_months_reverses_difference(sample_data):
    """The signed change always means Month B minus Month A."""

    reports, drugs, reactions = sample_data
    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort, reactions, "2024-02", "2024-01"
    ).set_index("PT_NAME_ENG")

    assert result.loc["Headache", "difference"] == -1
    assert result.loc["Nausea", "difference"] == 2
    assert result.loc["Fatigue", "difference"] == -2


def test_us09_rejects_invalid_month(sample_data):
    """Invalid month selections produce a useful error."""

    reports, drugs, reactions = sample_data
    cohort = select_reports(sample_data)

    with pytest.raises(ValueError, match="[Mm]onth"):
        compare_reaction_months(
            cohort, reactions, "invalid-month", "2024-02"
        )


def test_us09_both_months_have_no_reports(sample_data):
    """Two months without qualifying reports return an empty table."""

    reports, drugs, reactions = sample_data

    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort,
        reactions,
        "2024-04",
        "2024-05",
    )

    assert result.empty
    assert list(result.columns) == [
        "PT_NAME_ENG",
        "month_a_reports",
        "month_b_reports",
        "difference",
    ]


def test_us09_same_month_selected_twice(sample_data):
    """Comparing a month against itself produces zero differences."""

    reports, drugs, reactions = sample_data

    cohort = select_reports(sample_data)

    result = compare_reaction_months(
        cohort,
        reactions,
        "2024-01",
        "2024-01",
    )

    assert not result.empty

    assert (
        result["month_a_reports"]
        == result["month_b_reports"]
    ).all()

    assert (result["difference"] == 0).all()

    # Check that the comparison still returns actual counts.
    table = result.set_index("PT_NAME_ENG")

    assert table.loc["Headache", "month_a_reports"] == 1
    assert table.loc["Nausea", "month_a_reports"] == 2
