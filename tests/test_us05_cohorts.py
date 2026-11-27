from datetime import date

import pandas as pd
import pytest

from canada_vigilance.cohorts import select_report_cohort
from canada_vigilance.dashboard import build_dashboard_data


@pytest.fixture
def sample_data():
    """Small datasets with overlapping report associations."""

    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-10",
            "2024-01-20",
            "2024-02-03",
            "2024-02-15",
            "2024-03-05",
        ]),
    })

    drugs = pd.DataFrame({
        "REPORT_ID": ["1", "1", "1", "2", "3", "4", "5"],
        "DRUGNAME": [
            "Drug A",
            "Drug A",
            "Companion",
            "Drug A",
            "Drug B",
            "Drug A",
            "Drug A",
        ],
    })

    reactions = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "4", "4", "5"],
        "PT_NAME_ENG": [
            "Headache",
            "Headache",
            "Nausea",
            "Headache",
            "Headache",
            "Fatigue",
            "Headache",
        ],
    })

    return reports, drugs, reactions


def select_cohort(sample_data, product=None, reaction=None):
    reports, drugs, reactions = sample_data

    return select_report_cohort(
        reports,
        drugs,
        reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        product=product,
        reaction=reaction,
    )


def test_us05_product_and_reaction_intersection(sample_data):
    """Only reports mentioning BOTH selected terms qualify."""

    cohort = select_cohort(
        sample_data,
        product="Drug A",
        reaction="Headache",
    )

    assert cohort["REPORT_ID"].tolist() == ["1", "4"]
    assert cohort["REPORT_ID"].is_unique


def test_us05_individual_filters(sample_data):
    """Product and reaction filters work independently."""

    all_reports = select_cohort(sample_data)

    product_only = select_cohort(
        sample_data,
        product="Drug A",
    )

    reaction_only = select_cohort(
        sample_data,
        reaction="Headache",
    )

    assert all_reports["REPORT_ID"].tolist() == [
        "1", "2", "3", "4"
    ]

    assert product_only["REPORT_ID"].tolist() == [
        "1", "2", "4"
    ]

    assert reaction_only["REPORT_ID"].tolist() == [
        "1", "3", "4"
    ]


def test_us05_combined_filters_update_all_analytics(sample_data):
    """All dashboard outputs must use the same cohort."""

    reports, drugs, reactions = sample_data

    view = build_dashboard_data(
        reports,
        drugs,
        reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        top_n=3,
        product="Drug A",
        reaction="Headache",
    )

    # Only reports 1 and 4 qualify.
    assert view.unique_reports == 2

    # Retain all associations of those two reports.
    assert view.drug_records == 4
    assert view.reaction_records == 4

    # One qualifying report in January and one in February.
    assert view.monthly["unique_reports"].tolist() == [1, 1]

    # Duplicated drug rows must not inflate report counts.
    assert view.product_rankings["DRUGNAME"].iloc[0] == (
        "Drug A"
    )
    assert view.product_rankings["report_count"].iloc[0] == 2

    # Rankings can include other co-reported terms.
    assert "Companion" in view.product_rankings["DRUGNAME"].tolist()
    assert "Fatigue" in view.reaction_rankings["PT_NAME_ENG"].tolist()


def test_us05_zero_matches_show_empty_results(sample_data):
    """Incompatible filters should return an empty cohort."""

    reports, drugs, reactions = sample_data

    view = build_dashboard_data(
        reports,
        drugs,
        reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        product="Drug B",
        reaction="Nausea",
    )

    assert view.unique_reports == 0
    assert view.drug_records == 0
    assert view.reaction_records == 0

    assert view.monthly["unique_reports"].tolist() == [0, 0]
    assert view.product_rankings.empty
    assert view.reaction_rankings.empty



def test_us05_clearing_filters_restores_baseline(sample_data):
    """Clearing active filters restores the original results."""

    reports, drugs, reactions = sample_data

    # Original dashboard without product/reaction filters
    baseline = build_dashboard_data(
        reports, drugs, reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
    )

    # Apply both filters
    filtered = build_dashboard_data(
        reports, drugs, reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        product="Drug A",
        reaction="Headache",
    )

    # Confirm that filtering changed the population
    assert filtered.unique_reports == 2
    assert filtered.unique_reports < baseline.unique_reports

    # Simulate clearing both filters
    cleared = build_dashboard_data(
        reports, drugs, reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        product=None,
        reaction=None,
    )

    # The original results must be restored
    assert cleared.unique_reports == baseline.unique_reports

    pd.testing.assert_frame_equal(
        cleared.monthly,
        baseline.monthly,
    )

    pd.testing.assert_frame_equal(
        cleared.product_rankings,
        baseline.product_rankings,
    )

    pd.testing.assert_frame_equal(
        cleared.reaction_rankings,
        baseline.reaction_rankings,
    )


def test_us05_inclusive_date_boundaries(sample_data):
    """Reports on both date boundaries must be included."""

    reports, drugs, reactions = sample_data

    cohort = select_report_cohort(
        reports,
        drugs,
        reactions,
        date(2024, 1, 10),
        date(2024, 2, 15),
    )

    assert cohort["REPORT_ID"].tolist() == [
        "1", "2", "3", "4"
    ]


def test_us05_reaction_ranking_counts_distinct_reports(
    sample_data,
):
    """Repeated reactions within a report count only once."""

    reports, drugs, reactions = sample_data

    view = build_dashboard_data(
        reports,
        drugs,
        reactions,
        date(2024, 1, 1),
        date(2024, 2, 29),
        product="Drug A",
        reaction="Headache",
    )

    headache_count = view.reaction_rankings.loc[
        view.reaction_rankings["PT_NAME_ENG"] == "Headache",
        "report_count",
    ].iloc[0]

    assert headache_count == 2
