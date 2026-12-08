
from pathlib import Path
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS AND SOURCE FILES
# --------------------------------------------------

# Locate the English project directory automatically.
ENGLISH_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = ENGLISH_DIR / "data" / "raw"
OUTPUT_DIR = ENGLISH_DIR / "outputs"

SOURCE_FILES = [
    "awards.csv",
    "award_series.csv",
    "awards_with_series.csv",
    "company_events.csv",
    "licenses.csv",
    "programme_contracts.csv",
    "programme_payees.csv",
]


# --------------------------------------------------
# 2. READ SOURCE DATA
# --------------------------------------------------

def read_csv_file(file_path):
    """Read a CSV file, trying common encodings."""

    encodings = ["utf-8-sig", "cp932"]

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
                low_memory=False
            )
        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Could not decode file: {file_path.name}"
    )


# --------------------------------------------------
# 3. PROFILE INDIVIDUAL DATASETS
# --------------------------------------------------

def profile_dataset(file_path):
    """Generate dataset-level and column-level profiles."""

    print(f"\nInspecting: {file_path.name}")

    df = read_csv_file(file_path)

    row_count, column_count = df.shape

    # Count missing values in each column.
    missing_by_column = df.isna().sum()

    # Count exact duplicate records.
    duplicate_rows = int(df.duplicated().sum())

    # Dataset-level report.
    dataset_profile = {
        "file_name": file_path.name,
        "row_count": row_count,
        "column_count": column_count,
        "duplicate_rows": duplicate_rows,
        "missing_cells": int(missing_by_column.sum()),
        "total_cells": int(df.size),
        "memory_usage_mb": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2), 2
        ),
    }

    # Column-level report.
    column_profiles = []

    for column in df.columns:
        missing_count = int(missing_by_column[column])

        missing_percentage = (
            (missing_count / row_count) * 100
            if row_count > 0 else 0
        )

        column_profiles.append({
            "file_name": file_path.name,
            "column_name": column,
            "data_type": str(df[column].dtype),
            "missing_count": missing_count,
            "missing_percentage": round(missing_percentage, 2),
            "unique_values": int(df[column].nunique()),
        })

    print(f"Rows: {row_count:,}")
    print(f"Columns: {column_count}")
    print(f"Exact duplicate rows: {duplicate_rows:,}")
    print(f"Missing cells: {missing_by_column.sum():,}")

    return dataset_profile, column_profiles


# --------------------------------------------------
# 4. PROFILE ALL SOURCE FILES
# --------------------------------------------------

def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    dataset_results = []
    column_results = []

    for file_name in SOURCE_FILES:

        file_path = RAW_DATA_DIR / file_name

        if not file_path.exists():
            print(f"\nWARNING: File not found: {file_name}")
            continue

        dataset_profile, column_profiles = profile_dataset(
            file_path
        )

        dataset_results.append(dataset_profile)
        column_results.extend(column_profiles)

    # Save reports.
    if dataset_results:

        dataset_report = pd.DataFrame(dataset_results)
        column_report = pd.DataFrame(column_results)

        dataset_report.to_csv(
            OUTPUT_DIR / "dataset_profile.csv",
            index=False
        )

        column_report.to_csv(
            OUTPUT_DIR / "column_profile.csv",
            index=False
        )

        print("\n--------------------------------")
        print("DATA PROFILING COMPLETED")
        print("--------------------------------")
        print(f"Datasets inspected: {len(dataset_results)}")
        print(f"Reports saved in: {OUTPUT_DIR}")

    else:
        print("\nNo source datasets were found.")
        print(f"Please check: {RAW_DATA_DIR}")


# --------------------------------------------------
# 5. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    main()
