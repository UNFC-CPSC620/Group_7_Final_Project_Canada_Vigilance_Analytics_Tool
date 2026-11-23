"""Report keys and the diagnostics produced as rows are validated."""

from dataclasses import dataclass

import pandas as pd


SOURCE_ROWS = "Source rows"
DISTINCT_REPORTS = "Distinct reports"


class DataError(ValueError):
    """A required input is missing, unreadable, or does not match its schema."""


@dataclass(frozen=True)
class ValidationCount:
    dataset: str
    check: str
    count: int
    unit: str
    treatment: str


def validate_required_columns(filename: str, columns: pd.Index, required: tuple[str, ...]) -> None:
    missing = set(required) - set(columns)
    if missing:
        raise DataError(f"{filename} is missing required columns: {', '.join(sorted(missing))}")


def validate_input_rows(filename: str, frame: pd.DataFrame) -> None:
    if frame.empty:
        raise DataError(f"{filename} has no data rows.")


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


def retain_report_versions(
    frame: pd.DataFrame, diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    """Keep one version per valid report ID and record excluded source rows."""
    reports = valid_keys(frame, "REPORT_ID", "Reports", diagnostics)
    versions = pd.to_numeric(reports["VERSION_NO"], errors="coerce")
    reports = reports.assign(_version=versions).sort_values(
        "_version", ascending=False, na_position="last", kind="stable",
    )
    duplicate = reports["REPORT_ID"].duplicated()
    diagnostics.append(ValidationCount(
        "Reports", "Duplicate primary key", int(duplicate.sum()), SOURCE_ROWS,
        "Highest numeric version wins regardless of receipt date. "
        "Missing or unparseable versions sort last. Ties retain the first source row.",
    ))
    return reports.loc[~duplicate].drop(columns="_version").sort_index().copy()


def retain_child_links(
    frame: pd.DataFrame,
    dataset: str,
    key: str,
    report_ids: pd.Series,
    diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    """Keep valid child keys linked to a retained report."""
    rows = valid_keys(frame, "REPORT_ID", dataset, diagnostics)
    rows = valid_keys(rows, key, dataset, diagnostics)
    unmatched = ~rows["REPORT_ID"].isin(report_ids)
    diagnostics.append(ValidationCount(
        dataset, "Unmatched report ID", int(unmatched.sum()), SOURCE_ROWS,
        "Excluded. The report ID must match a retained report.",
    ))
    rows = rows.loc[~unmatched]
    duplicate = rows[key].duplicated()
    diagnostics.append(ValidationCount(
        dataset, "Duplicate primary key", int(duplicate.sum()), SOURCE_ROWS,
        "Retained the first eligible source row per child key.",
    ))
    return rows.loc[~duplicate].reset_index(drop=True)
