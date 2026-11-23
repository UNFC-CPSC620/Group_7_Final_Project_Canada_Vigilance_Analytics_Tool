"""Load prepared Canada Vigilance CSVs and record their coverage."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from canada_vigilance.processing import ages_in_years, received_dates
from canada_vigilance.validation import DISTINCT_REPORTS, SOURCE_ROWS, ValidationCount, valid_keys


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


class DataError(ValueError):
    """A required input is missing, unreadable, or lacks required columns."""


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
        missing = set(columns) - set(header.columns)
        if missing:
            raise DataError(f"{path.name} is missing required columns: {', '.join(sorted(missing))}")
        columns += tuple(name for name in ANALYSIS_COLUMNS[path.name] if name in header.columns)
        table = pd.read_csv(path, usecols=columns, dtype="string", keep_default_na=False,
                            encoding="utf-8-sig")
    except pd.errors.EmptyDataError as error:
        raise DataError(f"{path.name} has no header or data rows.") from error
    except (OSError, UnicodeError, pd.errors.ParserError) as error:
        raise DataError(f"Could not read {path.name}: {error}") from error
    if table.empty:
        raise DataError(f"{path.name} has no data rows.")

    for column in columns:
        clean = table[column].str.strip()
        table[column] = clean.mask(clean.eq(""))
    return table


def _load_reports(path: Path, diagnostics: list[ValidationCount]) -> pd.DataFrame:
    reports = valid_keys(_read_table(path), "REPORT_ID", "Reports", diagnostics)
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
    reports = reports.loc[~duplicate].drop(columns="_version").sort_index().copy()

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
    rows = valid_keys(_read_table(path), "REPORT_ID", dataset, diagnostics)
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
    rows = rows.loc[~duplicate].reset_index(drop=True)
    diagnostics.append(ValidationCount(
        dataset, term_label, int(rows[term].isna().sum()), SOURCE_ROWS,
        "Retained the report link. Excluded the blank term from named-term filters.",
    ))
    return rows


def load_reports(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load the report table with one row per valid report ID."""
    return _load_reports(directory / "reports.csv", [])


def load_drugs(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load drug rows linked to valid prepared reports."""
    report_ids = load_reports(directory)["REPORT_ID"]
    return _load_child(directory / "report_drugs.csv", "Report drugs", "REPORT_DRUG_ID",
                       "DRUGNAME", "Missing product name", report_ids, [])


def load_reactions(directory: Path = DEFAULT_DATA_DIRECTORY) -> pd.DataFrame:
    """Load reaction rows linked to valid prepared reports."""
    report_ids = load_reports(directory)["REPORT_ID"]
    return _load_child(directory / "reactions.csv", "Reactions", "REACTION_ID",
                       "PT_NAME_ENG", "Missing reaction term", report_ids, [])


def load_all_data(directory: Path = DEFAULT_DATA_DIRECTORY) -> VigilanceData:
    """Load all prepared tables once and return them with validation counts."""
    reports_path, drugs_path, reactions_path = input_paths(directory)
    diagnostics: list[ValidationCount] = []
    reports = _load_reports(reports_path, diagnostics)
    report_ids = reports["REPORT_ID"]
    drugs = _load_child(drugs_path, "Report drugs", "REPORT_DRUG_ID", "DRUGNAME",
                        "Missing product name", report_ids, diagnostics)
    reactions = _load_child(reactions_path, "Reactions", "REACTION_ID", "PT_NAME_ENG",
                            "Missing reaction term", report_ids, diagnostics)
    return VigilanceData(reports, drugs, reactions, tuple(diagnostics))


def load_data(directory: Path) -> VigilanceData:
    """Load all data using the original dashboard entry point."""
    return load_all_data(directory)
