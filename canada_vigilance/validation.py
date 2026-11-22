"""Report keys and the diagnostics produced as rows are validated."""

from dataclasses import dataclass

import pandas as pd


SOURCE_ROWS = "Source rows"
DISTINCT_REPORTS = "Distinct reports"


@dataclass(frozen=True)
class ValidationCount:
    dataset: str
    check: str
    count: int
    unit: str
    treatment: str


def normalise_id(values: pd.Series) -> pd.Series:
    """Canonicalize non-negative integer IDs without floating-point conversion."""
    digits = values.str.strip().str.extract(r"^([0-9]+)(?:\.0+)?$", expand=False)
    return digits.str.replace(r"^0+(?=[0-9])", "", regex=True)


def valid_keys(
    frame: pd.DataFrame, column: str, dataset: str, diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    raw = frame[column].str.strip()
    ids = normalise_id(raw)
    missing = raw.isna() | raw.eq("")
    label = "report ID" if column == "REPORT_ID" else "primary key"
    for check, mask in (
        (f"Missing {label}", missing),
        (f"Invalid {label}", ~missing & ids.isna()),
    ):
        diagnostics.append(ValidationCount(
            dataset, check, int(mask.sum()), SOURCE_ROWS, "Excluded from the analytical tables.",
        ))
    valid = frame.loc[ids.notna()].copy()
    valid[column] = ids.loc[valid.index]
    return valid
