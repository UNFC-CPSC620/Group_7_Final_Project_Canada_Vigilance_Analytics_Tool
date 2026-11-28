
import pandas as pd
import pytest

from canada_vigilance.analytics.trends import monthly_report_summary


@pytest.fixture
def reports_with_children():
    """Simulate reports with multiple associated reaction records."""
    return pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "3"],
        "DATINTRECEIVED": [
            "2024-01-10",
            "2024-01-10",
            "2024-01-20",
            "2024-03-15",
            "2024-03-15"
        ],
        "REACTION_ID": ["101", "102", "103", "104", "105"]
    })


# Test 1: Count distinct reports
def test_monthly_counts_distinct_reports(reports_with_children):
    result = monthly_report_summary(
        reports_with_children,
        start_date="2024-01-01",
        end_date="2024-03-31"
    )

    assert result["unique_reports"].tolist() == [2, 0, 1]


# Test 2: Include zero-count months
def test_monthly_summary_includes_zero_count_months(
    reports_with_children
):
    result = monthly_report_summary(
        reports_with_children,
        start_date="2024-01-01",
        end_date="2024-04-30"
    )

    assert result["unique_reports"].tolist() == [2, 0, 1, 0]


# Test 3: Respect selected date boundaries
def test_monthly_summary_respects_date_boundaries():
    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5"],
        "DATINTRECEIVED": [
            "2023-12-31",
            "2024-01-01",
            "2024-01-15",
            "2024-01-31",
            "2024-02-01"
        ]
    })

    result = monthly_report_summary(
        reports,
        start_date="2024-01-01",
        end_date="2024-01-31"
    )

    assert result["unique_reports"].tolist() == [3]


# Test 4: Exclude invalid and missing dates
def test_monthly_summary_excludes_invalid_dates():
    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4"],
        "DATINTRECEIVED": [
            "2024-01-10",
            None,
            "invalid-date",
            "2024-02-15"
        ]
    })

    result = monthly_report_summary(
        reports,
        start_date="2024-01-01",
        end_date="2024-02-29"
    )

    assert result["unique_reports"].tolist() == [1, 1]


# Test 5: Return months in chronological order
def test_monthly_summary_is_chronological():
    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3"],
        "DATINTRECEIVED": [
            "2025-01-10",
            "2024-12-15",
            "2024-11-20"
        ]
    })

    result = monthly_report_summary(
        reports,
        start_date="2024-11-01",
        end_date="2025-01-31"
    )

    expected_months = pd.to_datetime([
        "2024-11-01",
        "2024-12-01",
        "2025-01-01"
    ])

    assert result["month"].tolist() == expected_months.tolist()
    assert result["unique_reports"].tolist() == [1, 1, 1]


# Test 6: Return clearly labeled output columns
def test_monthly_summary_has_expected_columns(
    reports_with_children
):
    result = monthly_report_summary(
        reports_with_children,
        start_date="2024-01-01",
        end_date="2024-03-31"
    )

    assert result.columns.tolist() == [
        "month",
        "unique_reports"
    ]


# Test 7: Handle an empty dataset
def test_monthly_summary_handles_empty_data():
    reports = pd.DataFrame(
        columns=["REPORT_ID", "DATINTRECEIVED"]
    )

    result = monthly_report_summary(
        reports,
        start_date="2024-01-01",
        end_date="2024-03-31"
    )

    assert result["unique_reports"].tolist() == [0, 0, 0]



# Test 8: Reject reversed date boundaries
def test_monthly_summary_rejects_reversed_dates(
    reports_with_children
):
    with pytest.raises(ValueError):
        monthly_report_summary(
            reports_with_children,
            start_date="2024-03-31",
            end_date="2024-01-01"
        )


# Test 9: Handle partial-month date windows
def test_monthly_summary_handles_partial_months():
    reports = pd.DataFrame({
        "REPORT_ID": ["1", "2", "3", "4", "5"],
        "DATINTRECEIVED": [
            "2024-01-10",
            "2024-01-15",
            "2024-01-31",
            "2024-02-10",
            "2024-02-20"
        ]
    })

    result = monthly_report_summary(
        reports,
        start_date="2024-01-15",
        end_date="2024-02-10"
    )

    assert result["unique_reports"].tolist() == [2, 1]


# Test 10: Ensure the original dataset is unchanged
def test_monthly_summary_preserves_input(
    reports_with_children
):
    original = reports_with_children.copy(deep=True)

    monthly_report_summary(
        reports_with_children,
        start_date="2024-01-01",
        end_date="2024-03-31"
    )

    pd.testing.assert_frame_equal(
        reports_with_children,
        original
    )

# Test 11: Reject invalid start-date inputs
@pytest.mark.parametrize(
    "invalid_date",
    [None, "", "invalid-date", "2024-02-30", [], {}]
)
def test_monthly_summary_rejects_invalid_start_date(
    reports_with_children,
    invalid_date
):
    with pytest.raises(ValueError):
        monthly_report_summary(
            reports_with_children,
            start_date=invalid_date,
            end_date="2024-03-31"
        )

# Test 12: Reject invalid end-date inputs
@pytest.mark.parametrize(
    "invalid_date",
    [None, "", "invalid-date", "2024-02-30", [], {}]
)
def test_monthly_summary_rejects_invalid_end_date(
    reports_with_children,
    invalid_date
):
    with pytest.raises(ValueError):
        monthly_report_summary(
            reports_with_children,
            start_date="2024-01-01",
            end_date=invalid_date
        )


def test_monthly_summary_accepts_preparsed_datetime_input():
    """Verify monthly counts using loader-style datetime input."""

    reports = pd.DataFrame({
        "REPORT_ID": ["1", "1", "2", "3", "4"],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-15",
            "2024-01-15",
            "2024-01-20",
            "2024-03-10",
            None
        ])
    })

    assert pd.api.types.is_datetime64_any_dtype(
        reports["DATINTRECEIVED"]
    )

    result = monthly_report_summary(
        reports,
        start_date="2024-01-01",
        end_date="2024-03-31"
    )

    assert result["month"].tolist() == [
        pd.Timestamp("2024-01-01"),
        pd.Timestamp("2024-02-01"),
        pd.Timestamp("2024-03-01")
    ]

    assert result["unique_reports"].tolist() == [2, 0, 1]