"""Load prepared Canada Vigilance CSVs and record their coverage."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from canada_vigilance.processing import ages_in_years, received_dates
from canada_vigilance.validation import (
    DISTINCT_REPORTS,
    SOURCE_ROWS,
    DataError,
    ValidationCount,
    retain_child_links,
    retain_report_versions,
    validate_input_rows,
    validate_required_columns,
)


DEFAULT_DATA_DIRECTORY = Path(__file__).resolve().parents[1] / "data" / "raw"
REQUIRED = {
    "reports.csv": ("REPORT_ID", "VERSION_NO", "DATINTRECEIVED", "SERIOUSNESS_ENG",
                    "GENDER_ENG", "AGE", "AGE_Y", "AGE_UNIT_ENG"),
    "report_drugs.csv": ("REPORT_DRUG_ID", "REPORT_ID", "DRUGNAME"),
    "reactions.csv": ("REACTION_ID", "REPORT_ID", "PT_NAME_ENG"),
}
ANALYSIS_COLUMNS = {
    "reports.csv": ("REPORT_NO", "OUTCOME_ENG"),
    "report_drugs.csv": ("DRUGINVOLV_ENG",),
    "reactions.csv": ("SOC_NAME_ENG",),
}


@dataclass(frozen=True)
class VigilanceData:
    reports: pd.DataFrame
    drugs: pd.DataFrame
    reactions: pd.DataFrame
    diagnostics: tuple[ValidationCount, ...]


def input_paths(directory: Path) -> tuple[Path, ...]:
    paths = tuple(directory / name for name in REQUIRED)
    missing = [path.name for path in paths if not path.is_file()]
    if missing:
        raise DataError(f"Missing required files in {directory}: {', '.join(missing)}")
    return paths


def _read_table(path: Path) -> pd.DataFrame:
    columns = REQUIRED[path.name]
    try:
        header = pd.read_csv(path, encoding="utf-8-sig", nrows=0)
        validate_required_columns(path.name, header.columns, columns)
        columns += tuple(name for name in ANALYSIS_COLUMNS[path.name] if name in header.columns)
        table = pd.read_csv(path, usecols=columns, dtype="string", keep_default_na=False,
                            encoding="utf-8-sig")
    except pd.errors.EmptyDataError as error:
        raise DataError(f"{path.name} has no header or data rows.") from error
    except (OSError, UnicodeError, pd.errors.ParserError) as error:
        raise DataError(f"Could not read {path.name}: {error}") from error
    validate_input_rows(path.name, table)

    for column in columns:
        clean = table[column].str.strip()
        table[column] = clean.mask(clean.eq(""))
    return table


def _load_reports(path: Path, diagnostics: list[ValidationCount]) -> pd.DataFrame:
    reports = retain_report_versions(_read_table(path), diagnostics)

    raw_dates = reports["DATINTRECEIVED"]
    dates = received_dates(raw_dates)
    reports["DATINTRECEIVED"] = dates
    reports["AGE_YEARS"] = ages_in_years(reports)
    for check, mask, treatment in (
        ("Missing received date", raw_dates.isna(), "Retained. Excluded from analyses limited by year."),
        ("Invalid received date", raw_dates.notna() & dates.isna(),
         "Retained. Excluded from analyses limited by year."),
        ("Unknown age group", reports["AGE_YEARS"].isna(),
         "Retained in the Unknown age group. Includes missing ages and unsupported units."),
        ("Missing seriousness", reports["SERIOUSNESS_ENG"].isna(), "Retained as Unknown seriousness."),
        ("Missing gender", reports["GENDER_ENG"].isna(), "Retained as Unknown gender."),
    ):
        diagnostics.append(ValidationCount("Reports", check, int(mask.sum()), DISTINCT_REPORTS, treatment))
    for column in ("SERIOUSNESS_ENG", "GENDER_ENG"):
        reports[column] = reports[column].fillna("Unknown")
    return reports.reset_index(drop=True)


def _load_child(
    path: Path,
    dataset: str,
    key: str,
    term: str,
    term_label: str,
    report_ids: pd.Series,
    diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    rows = retain_child_links(_read_table(path), dataset, key, report_ids, diagnostics)
    diagnostics.append(ValidationCount(
        dataset, term_label, int(rows[term].isna().sum()), SOURCE_ROWS,
        "Retained the report link. Excluded the blank term from named-term filters.",
    ))
    return rows


def _load_drugs(
    path: Path, report_ids: pd.Series, diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    return _load_child(path, "Report drugs", "REPORT_DRUG_ID", "DRUGNAME",
                       "Missing product name", report_ids, diagnostics)


def _load_reactions(
    path: Path, report_ids: pd.Series, diagnostics: list[ValidationCount],
) -> pd.DataFrame:
    return _load_child(path, "Reactions", "REACTION_ID", "PT_NAME_ENG",
                       "Missing reaction term", report_ids, diagnostics)


def load_reports(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load the report table with one row per valid report ID."""
    return _load_reports(directory / "reports.csv", [])


def load_drugs(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load drug rows linked to valid prepared reports."""
    report_ids = load_reports(directory)["REPORT_ID"]
    return _load_drugs(directory / "report_drugs.csv", report_ids, [])


def load_reactions(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load reaction rows linked to valid prepared reports."""
    report_ids = load_reports(directory)["REPORT_ID"]
    return _load_reactions(directory / "reactions.csv", report_ids, [])


def load_all_data(directory: Path = DEFAULT_DATA_DIRECTORY) -> VigilanceData:
    """Load all prepared tables once and return them with validation counts."""
    reports_path, drugs_path, reactions_path = input_paths(directory)
    diagnostics: list[ValidationCount] = []
    reports = _load_reports(reports_path, diagnostics)
    report_ids = reports["REPORT_ID"]
    drugs = _load_drugs(drugs_path, report_ids, diagnostics)
    reactions = _load_reactions(reactions_path, report_ids, diagnostics)
    return VigilanceData(reports, drugs, reactions, tuple(diagnostics))


def load_data(directory: Path) -> VigilanceData:
    """Load all data using the original dashboard entry point."""
    return load_all_data(directory)
