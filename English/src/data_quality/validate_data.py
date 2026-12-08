
from pathlib import Path
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ENGLISH_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = ENGLISH_DIR / "data" / "raw"
OUTPUT_DIR = ENGLISH_DIR / "outputs"


# --------------------------------------------------
# 2. EXPECTED SOURCE STRUCTURE
# --------------------------------------------------

EXPECTED_COLUMNS = {
    "awards.csv": [
        "case_no", "case_name", "award_date", "price_yen",
        "ministry_cd", "method_cd", "supplier_name",
        "houjin_bangou", "fiscal_year"
    ],

    "award_series.csv": [
        "series_id", "ministry_cd", "sample_title", "awards",
        "fiscal_years", "first_award", "last_award",
        "gap_years", "confidence", "typical_month",
        "next_expected", "expected_notice", "last_supplier",
        "last_houjin", "last_price_yen", "median_price_yen",
        "min_price_yen", "max_price_yen", "no_bid_ratio",
        "awards_per_fy", "in_radar"
    ],

    "awards_with_series.csv": [
        "award_id", "case_no", "ministry_cd", "title",
        "title_normalised", "series_key", "award_date",
        "price_yen", "supplier", "houjin_bangou",
        "method_cd", "no_bid", "fiscal_year", "series_id"
    ],

    "company_events.csv": [
        "date", "houjin_bangou", "process_code", "correction",
        "name", "old_name", "pref", "city", "old_pref",
        "old_city", "kind", "close_cause", "successor"
    ],

    "licenses.csv": [
        "houjin_bangou", "license_type", "target",
        "division", "ministry", "date", "source"
    ],

    "programme_contracts.csv": [
        "sheet_year", "programme_id", "block", "payee",
        "houjin_bangou", "contract", "amount_yen",
        "method", "method_detail", "bidders",
        "winning_ratio_pct"
    ],

    "programme_payees.csv": [
        "sheet_year", "spending_fy", "programme_id",
        "programme", "ministry", "bureau", "block",
        "block_name", "role", "payee", "houjin_bangou",
        "prefecture", "kind_code", "is_other", "amount_yen"
    ]
}


# --------------------------------------------------
# 3. RULE CONFIGURATION
# --------------------------------------------------

IDENTIFIER_COLUMNS = {
    "awards.csv": ["houjin_bangou"],
    "award_series.csv": ["last_houjin"],
    "awards_with_series.csv": ["houjin_bangou"],
    "company_events.csv": ["houjin_bangou"],
    "licenses.csv": ["houjin_bangou"],
    "programme_contracts.csv": ["houjin_bangou"],
    "programme_payees.csv": ["houjin_bangou"]
}

DATE_COLUMNS = {
    "awards.csv": ["award_date"],
    "award_series.csv": [
        "first_award", "last_award",
        "next_expected", "expected_notice"
    ],
    "awards_with_series.csv": ["award_date"],
    "company_events.csv": ["date"],
    "licenses.csv": ["date"]
}

RULE_REGISTER = [
    {
        "rule_id": "DQ001",
        "rule_name": "MISSING_CORPORATE_IDENTIFIER",
        "severity": "WARNING",
        "status": "ACTIVE"
    },
    {
        "rule_id": "DQ002",
        "rule_name": "EXACT_DUPLICATE_ROW",
        "severity": "WARNING",
        "status": "ACTIVE"
    },
    {
        "rule_id": "DQ003",
        "rule_name": "INVALID_DATE",
        "severity": "WARNING",
        "status": "ACTIVE"
    },
    {
        "rule_id": "DQ004",
        "rule_name": "MISSING_EXPECTED_COLUMN",
        "severity": "CRITICAL",
        "status": "ACTIVE"
    },
    {
        "rule_id": "DQ007",
        "rule_name": "MISSING_SOURCE_FILE",
        "severity": "CRITICAL",
        "status": "ACTIVE"
    }
]


# --------------------------------------------------
# 4. READ SOURCE DATA
# --------------------------------------------------

def read_csv_file(file_path):
    encodings = ["utf-8-sig", "cp932"]

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
                low_memory=False,
                dtype={
                    "houjin_bangou": "string",
                    "last_houjin": "string"
                }
            )
        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Unable to read file encoding: {file_path.name}"
    )


# --------------------------------------------------
# 5. SHARED VALIDATION FUNCTIONS
# --------------------------------------------------

exceptions = []
column_completeness = []


def is_missing(series):
    """Treat null, empty and whitespace-only values as missing."""
    return (
        series.isna()
        | series.astype("string").str.strip().eq("")
    ).fillna(False)


def add_exception(
    file_name,
    row_number,
    rule,
    severity,
    column_name,
    value,
    details
):
    exceptions.append({
        "file_name": file_name,
        "row_number": row_number,
        "rule": rule,
        "severity": severity,
        "column_name": column_name,
        "value": str(value),
        "details": details
    })


def record_column_completeness(file_name, df):
    for column in df.columns:
        missing_count = int(is_missing(df[column]).sum())

        missing_percentage = (
            missing_count / len(df) * 100
            if len(df) > 0 else 0
        )

        column_completeness.append({
            "file_name": file_name,
            "column_name": column,
            "total_records": len(df),
            "missing_count": missing_count,
            "missing_percentage": round(missing_percentage, 2),
            "completeness_percentage": round(
                100 - missing_percentage, 2
            )
        })


# --------------------------------------------------
# 6. VALIDATE INDIVIDUAL DATASETS
# --------------------------------------------------

def validate_dataset(file_path):
    file_name = file_path.name

    print(f"\nValidating: {file_name}")

    initial_exception_count = len(exceptions)
    df = read_csv_file(file_path)

    record_column_completeness(file_name, df)

    expected = EXPECTED_COLUMNS[file_name]

    # DQ004: Check expected columns.
    missing_columns = [
        column for column in expected
        if column not in df.columns
    ]

    for column in missing_columns:
        add_exception(
            file_name,
            "",
            "DQ004",
            "CRITICAL",
            column,
            "",
            "Expected column is missing from the source file."
        )

    # Do not run row-level checks against an incomplete schema.
    if missing_columns:
        return {
            "file_name": file_name,
            "row_count": len(df),
            "exceptions_found": len(exceptions) - initial_exception_count,
            "critical_count": len(missing_columns),
            "warning_count": 0,
            "status": "STRUCTURE_REVIEW_REQUIRED"
        }

    # DQ001: Missing corporate identifiers.
    for column in IDENTIFIER_COLUMNS[file_name]:
        missing_mask = is_missing(df[column])

        for index in df.index[missing_mask]:
            add_exception(
                file_name,
                index + 2,
                "DQ001",
                "WARNING",
                column,
                "",
                "Corporate identifier is missing. Manual review may be required."
            )

    # DQ002: Exact duplicate rows.
    # All rows in a duplicate group are flagged.
    # No records are automatically deleted.
    duplicate_mask = df.duplicated(keep=False)

    for index in df.index[duplicate_mask]:
        add_exception(
            file_name,
            index + 2,
            "DQ002",
            "WARNING",
            "",
            "",
            "Record belongs to a group of identical rows. No records were deleted."
        )

    # DQ003: Non-empty dates that cannot be parsed.
    for column in DATE_COLUMNS.get(file_name, []):
        non_missing_mask = ~is_missing(df[column])

        parsed_dates = pd.to_datetime(
            df.loc[non_missing_mask, column],
            errors="coerce"
        )

        invalid_dates = parsed_dates.isna()

        for index in parsed_dates.index[invalid_dates]:
            add_exception(
                file_name,
                index + 2,
                "DQ003",
                "WARNING",
                column,
                df.at[index, column],
                "Non-empty date value could not be interpreted."
            )

    # Dataset-level result.
    dataset_exceptions = exceptions[initial_exception_count:]

    critical_count = sum(
        item["severity"] == "CRITICAL"
        for item in dataset_exceptions
    )

    warning_count = sum(
        item["severity"] == "WARNING"
        for item in dataset_exceptions
    )

    return {
        "file_name": file_name,
        "row_count": len(df),
        "exceptions_found": len(dataset_exceptions),
        "critical_count": critical_count,
        "warning_count": warning_count,
        "status": (
            "REVIEW_REQUIRED"
            if dataset_exceptions else "PASSED"
        )
    }


# --------------------------------------------------
# 7. RUN VALIDATION FOR ALL DATASETS
# --------------------------------------------------

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    validation_results = []

    for file_name in EXPECTED_COLUMNS:
        file_path = RAW_DATA_DIR / file_name

        if not file_path.exists():
            add_exception(
                file_name,
                "",
                "DQ007",
                "CRITICAL",
                "",
                "",
                "Expected source dataset was not found."
            )

            validation_results.append({
                "file_name": file_name,
                "row_count": 0,
                "exceptions_found": 1,
                "critical_count": 1,
                "warning_count": 0,
                "status": "SOURCE_FILE_MISSING"
            })

            continue

        result = validate_dataset(file_path)
        validation_results.append(result)

    # --------------------------------------------------
    # 8. BUILD OUTPUT REPORTS
    # --------------------------------------------------

    validation_summary = pd.DataFrame(validation_results)

    exception_columns = [
        "file_name",
        "row_number",
        "rule",
        "severity",
        "column_name",
        "value",
        "details"
    ]

    exception_report = pd.DataFrame(
        exceptions,
        columns=exception_columns
    )

    completeness_report = pd.DataFrame(
        column_completeness,
        columns=[
            "file_name",
            "column_name",
            "total_records",
            "missing_count",
            "missing_percentage",
            "completeness_percentage"
        ]
    )

    rule_register_report = pd.DataFrame(RULE_REGISTER)

    validation_summary.to_csv(
        OUTPUT_DIR / "validation_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    exception_report.to_csv(
        OUTPUT_DIR / "exception_records.csv",
        index=False,
        encoding="utf-8-sig"
    )

    completeness_report.to_csv(
        OUTPUT_DIR / "column_completeness.csv",
        index=False,
        encoding="utf-8-sig"
    )

    rule_register_report.to_csv(
        OUTPUT_DIR / "active_validation_rules.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------
    # 9. PRINT EXECUTION SUMMARY
    # --------------------------------------------------

    print("\n--------------------------------")
    print("DATA VALIDATION COMPLETED")
    print("--------------------------------")

    print(f"Datasets checked: {len(validation_results)}")
    print(f"Total exceptions: {len(exceptions)}")

    if not exception_report.empty:
        print("\nSeverity breakdown:")
        print(exception_report["severity"].value_counts())

        print("\nRule breakdown:")
        print(exception_report["rule"].value_counts())

    print("\nDataset status:")
    print(
        validation_summary[
            ["file_name", "status", "exceptions_found"]
        ].to_string(index=False)
    )

    print(f"\nReports saved in: {OUTPUT_DIR}")


# --------------------------------------------------
# 10. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    main()
