
from datetime import date

import pandas as pd
import pytest

from canada_vigilance.analytics.comparisons import (
    compare_product_cohorts,
)


@pytest.fixture
def sample_data():
    """Synthetic data for overlapping product cohorts."""

    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5", "6"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-01",
            "2024-01-20",
            "2024-02-03",
            "2024-02-29",
            "2024-02-15",
            "2024-03-01",
        ]),
    })

    drugs = pd.DataFrame({
        "REPORT_ID": [
            "1", "1", "2", "3", "3", "4", "5", "6"
        ],
        "DRUGNAME": [
            "Drug A",
            "Drug A",
            "Drug A",
            "Drug A",
            "Drug B",
            "Drug B",
            "Drug A",
            "Drug A",
        ],
    })

    reactions = pd.DataFrame({
        "REPORT_ID": [
            "1", "1", "2", "3", "4", "5", "5", "6"
        ],
        "PT_NAME_ENG": [
            "Headache",
            "Headache",
            "Nausea",
            "Headache",
            "Fatigue",
            "Headache",
            "Fatigue",
            "Dizziness",
        ],
    })

    return reports, drugs, reactions


def compare(
    sample_data,
    product_a="Drug A",
    product_b="Drug B",
):
    """Run comparison using a common date range."""

    reports, drugs, reactions = sample_data

    return compare_product_cohorts(
        reports=reports,
        drugs=drugs,
        reactions=reactions,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 2, 29),
        product_a=product_a,
        product_b=product_b,
    )


# Test 1: Different cohort denominators
def test_us06_distinct_cohort_counts(sample_data):
    """Each cohort has its own distinct report count."""

    result = compare(sample_data)

    assert result.cohort_a_count == 4
    assert result.cohort_b_count == 2


# Test 2: Overlapping cohorts
def test_us06_overlapping_cohorts(sample_data):
    """A report can belong to both product cohorts."""

    result = compare(sample_data)

    assert result.overlap_count == 1
    assert result.cohort_a_count == 4
    assert result.cohort_b_count == 2


# Test 3: Correct reaction counts and percentages
def test_us06_reaction_counts_and_percentages(sample_data):
    """Reaction percentages use their own cohort denominator."""

    result = compare(sample_data)

    table = result.comparison.set_index("PT_NAME_ENG")

    assert table.loc["Headache", "cohort_a_count"] == 3
    assert table.loc["Headache", "cohort_b_count"] == 1

    assert table.loc[
        "Headache", "cohort_a_percentage"
    ] == pytest.approx(75.0)

    assert table.loc[
        "Headache", "cohort_b_percentage"
    ] == pytest.approx(50.0)

    assert table.loc["Fatigue", "cohort_a_count"] == 1
    assert table.loc["Fatigue", "cohort_b_count"] == 1

    assert table.loc[
        "Fatigue", "cohort_a_percentage"
    ] == pytest.approx(25.0)

    assert table.loc[
        "Fatigue", "cohort_b_percentage"
    ] == pytest.approx(50.0)


# Test 4: Reaction absent from a nonempty cohort
def test_us06_absent_reaction_returns_zero(sample_data):
    """An absent reaction in a nonempty cohort is zero."""

    result = compare(sample_data)

    table = result.comparison.set_index("PT_NAME_ENG")

    assert table.loc["Nausea", "cohort_a_count"] == 1

    assert table.loc[
        "Nausea", "cohort_a_percentage"
    ] == pytest.approx(25.0)

    assert table.loc["Nausea", "cohort_b_count"] == 0
    assert table.loc["Nausea", "cohort_b_percentage"] == 0.0


# Test 5: One empty cohort
def test_us06_empty_cohort_returns_unavailable(sample_data):
    """An empty cohort has unavailable percentages."""

    result = compare(
        sample_data,
        product_a="Drug A",
        product_b="Drug C",
    )

    assert result.cohort_a_count == 4
    assert result.cohort_b_count == 0
    assert result.overlap_count == 0

    assert not result.comparison.empty

    assert (
        result.comparison["cohort_b_count"] == 0
    ).all()

    assert result.comparison[
        "cohort_b_percentage"
    ].isna().all()


# Test 6: Common date range
def test_us06_common_date_range(sample_data):
    """Both cohorts use the same inclusive date range."""

    result = compare(sample_data)

    assert result.cohort_a_count == 4
    assert result.cohort_b_count == 2

    assert "Dizziness" not in (
        result.comparison["PT_NAME_ENG"].tolist()
    )

    assert result.start_date == pd.Timestamp("2024-01-01")
    assert result.end_date == pd.Timestamp("2024-02-29")


# Test 7: Both cohorts empty
def test_us06_both_cohorts_empty(sample_data):
    """Two empty cohorts return an empty comparison."""

    result = compare(
        sample_data,
        product_a="Drug C",
        product_b="Drug D",
    )

    assert result.cohort_a_count == 0
    assert result.cohort_b_count == 0
    assert result.overlap_count == 0
    assert result.comparison.empty


# Test 8: Selected product information
def test_us06_selected_products_are_preserved(sample_data):
    """Comparison results identify the selected products."""

    result = compare(sample_data)

    assert result.product_a == "Drug A"
    assert result.product_b == "Drug B"
