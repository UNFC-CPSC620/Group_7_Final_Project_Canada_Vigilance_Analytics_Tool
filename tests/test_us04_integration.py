
from datetime import date

import pandas as pd
import pytest

from canada_vigilance.dashboard import build_dashboard_data
from canada_vigilance.charts import create_ranking_chart


@pytest.fixture
def sample_data():
    """Small prepared datasets representing real relationships."""

    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-05",
            "2024-01-25",
            "2024-02-10",
            "2024-04-30",
            None,
        ]),
    })

    drugs = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "3", "4", "5"],
        "DRUGNAME": [
            "Alpha", "Alpha", "Beta",
            "Beta", "Gamma", "Gamma", "Ghost"
        ],
    })

    reactions = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "4", "5"],
        "PT_NAME_ENG": [
            "Headache", "Headache", "Fatigue",
            "Headache", "Nausea", "Ghost"
        ],
    })

    return reports, drugs, reactions


def build_view(sample_data, start, end, top_n=10):
    reports, drugs, reactions = sample_data

    return build_dashboard_data(
        reports,
        drugs,
        reactions,
        start,
        end,
        top_n,
    )


def test_us04_integrates_all_analytics(sample_data):
    """Dashboard must combine US-01, US-02 and US-03."""

    view = build_view(
        sample_data,
        date(2024, 1, 1),
        date(2024, 4, 30),
        top_n=2,
    )

    # Report totals
    assert view.unique_reports == 4
    assert view.drug_records == 6
    assert view.reaction_records == 5

    # Monthly trends, including March with zero reports
    assert view.monthly["unique_reports"].tolist() == [
        2, 1, 0, 1
    ]

    # Product rankings
    assert view.product_rankings["DRUGNAME"].tolist() == [
        "Beta", "Gamma"
    ]

    assert view.product_rankings["report_count"].tolist() == [
        2, 2
    ]

    # Reaction rankings count distinct reports
    assert view.reaction_rankings["PT_NAME_ENG"].iloc[0] == (
        "Headache"
    )

    assert view.reaction_rankings["report_count"].iloc[0] == 2


def test_us04_date_selection_updates_results(sample_data):
    """Date changes must update every dashboard component."""

    view = build_view(
        sample_data,
        date(2024, 2, 1),
        date(2024, 3, 31),
    )

    assert view.unique_reports == 1
    assert view.drug_records == 2
    assert view.reaction_records == 1

    # February has one report, March has zero.
    assert view.monthly["unique_reports"].tolist() == [1, 0]

    assert set(
        view.product_rankings["DRUGNAME"]
    ) == {"Beta", "Gamma"}

    assert view.reaction_rankings["PT_NAME_ENG"].tolist() == [
        "Headache"
    ]


def test_us04_top_n_limits_rankings(sample_data):
    """Top-N must affect both product and reaction rankings."""

    view = build_view(
        sample_data,
        date(2024, 1, 1),
        date(2024, 4, 30),
        top_n=1,
    )

    assert len(view.product_rankings) == 1
    assert len(view.reaction_rankings) == 1

    assert view.product_rankings["DRUGNAME"].iloc[0] == "Beta"
    assert view.reaction_rankings["PT_NAME_ENG"].iloc[0] == (
        "Headache"
    )


def test_us04_handles_empty_date_results(sample_data):
    """Empty selections should return valid empty summaries."""

    view = build_view(
        sample_data,
        date(2024, 3, 1),
        date(2024, 3, 31),
    )

    assert view.unique_reports == 0
    assert view.drug_records == 0
    assert view.reaction_records == 0

    assert view.monthly["unique_reports"].tolist() == [0]

    assert view.product_rankings.empty
    assert view.reaction_rankings.empty


def test_us04_rejects_invalid_controls(sample_data):
    """Date boundaries and Top-N values must be validated."""

    with pytest.raises(ValueError, match="Start date"):
        build_view(
            sample_data,
            date(2024, 4, 1),
            date(2024, 1, 1),
        )

    with pytest.raises(ValueError, match="Top-N"):
        build_view(
            sample_data,
            date(2024, 1, 1),
            date(2024, 4, 30),
            top_n=0,
        )


def test_us04_ranking_outputs_create_charts(sample_data):
    """Existing chart functions must accept dashboard results."""

    view = build_view(
        sample_data,
        date(2024, 1, 1),
        date(2024, 4, 30),
        top_n=2,
    )

    figure = create_ranking_chart(
        view.product_rankings,
        "DRUGNAME",
        "Top Reported Products",
        top_n=2,
    )

    assert len(figure.data) == 1
    assert len(figure.data[0].x) == 2
