"""Dashboard data preparation tests for US-06."""

import pandas as pd
import pytest

from canada_vigilance.dashboard import (
    prepare_comparison_table,
)


@pytest.fixture
def comparison_data():
    """Synthetic comparison results."""

    return pd.DataFrame({
        "PT_NAME_ENG": [
            "Headache",
            "Fatigue",
            "Nausea",
        ],
        "cohort_a_count": [3, 1, 2],
        "cohort_a_percentage": [75.0, 25.0, 50.0],
        "cohort_b_count": [1, 2, 0],
        "cohort_b_percentage": [50.0, 100.0, 0.0],
    })


def test_us06_dashboard_limits_displayed_terms(
    comparison_data,
):
    result = prepare_comparison_table(
        comparison_data,
        top_n=2,
    )

    assert len(result) == 2


def test_us06_dashboard_prioritizes_reported_terms(
    comparison_data,
):
    result = prepare_comparison_table(
        comparison_data,
        top_n=2,
    )

    assert result["PT_NAME_ENG"].tolist() == [
        "Headache",
        "Fatigue",
    ]


def test_us06_dashboard_preserves_percentages(
    comparison_data,
):
    result = prepare_comparison_table(
        comparison_data,
        top_n=3,
    ).set_index("PT_NAME_ENG")

    assert result.loc[
        "Headache", "cohort_a_percentage"
    ] == pytest.approx(75.0)

    assert result.loc[
        "Headache", "cohort_b_percentage"
    ] == pytest.approx(50.0)


def test_us06_dashboard_preserves_empty_cohort(
    comparison_data,
):
    comparison_data["cohort_b_count"] = 0
    comparison_data["cohort_b_percentage"] = float("nan")

    result = prepare_comparison_table(
        comparison_data,
        top_n=3,
    )

    assert result["cohort_b_count"].eq(0).all()
    assert result["cohort_b_percentage"].isna().all()


def test_us06_dashboard_handles_empty_table(
    comparison_data,
):
    empty_data = comparison_data.iloc[0:0].copy()

    result = prepare_comparison_table(
        empty_data,
        top_n=10,
    )

    assert result.empty
    assert list(result.columns) == list(
        comparison_data.columns
    )


def test_us06_dashboard_preserves_input(
    comparison_data,
):
    original = comparison_data.copy(deep=True)

    prepare_comparison_table(
        comparison_data,
        top_n=2,
    )

    pd.testing.assert_frame_equal(
        comparison_data,
        original,
    )


@pytest.mark.parametrize("top_n", [0, -1])
def test_us06_dashboard_rejects_invalid_top_n(
    comparison_data,
    top_n,
):
    with pytest.raises(ValueError):
        prepare_comparison_table(
            comparison_data,
            top_n=top_n,
        )