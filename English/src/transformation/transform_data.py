
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os

import pandas as pd


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

ENGLISH_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = ENGLISH_DIR / "data" / "raw"
PROCESSED_DATA_DIR = ENGLISH_DIR / "data" / "processed"
OUTPUT_DIR = ENGLISH_DIR / "outputs"

MANIFEST_PATH = OUTPUT_DIR / "ingestion_manifest.csv"

EXPECTED_FILES = [
    "awards.csv",
    "award_series.csv",
    "awards_with_series.csv",
    "company_events.csv",
    "licenses.csv",
    "programme_contracts.csv",
    "programme_payees.csv"
]

IDENTIFIER_COLUMNS = {
    "houjin_bangou",
    "last_houjin"
}


# --------------------------------------------------
# 2. SOURCE FILE UTILITIES
# --------------------------------------------------

def calculate_sha256(file_path):
    """Calculate a SHA-256 fingerprint of a source file."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as source_file:
        for chunk in iter(
            lambda: source_file.read(1024 * 1024),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def read_source_csv(file_path):
    """Read a source CSV while preserving corporate identifiers."""

    encodings = ["utf-8-sig", "cp932"]

    for encoding in encodings:
        try:
            dataframe = pd.read_csv(
                file_path,
                encoding=encoding,
                low_memory=False,
                dtype={
                    column: "string"
                    for column in IDENTIFIER_COLUMNS
                }
            )

            return dataframe, encoding

        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Unsupported source encoding: {file_path.name}"
    )


# --------------------------------------------------
# 3. DATA STANDARDISATION
# --------------------------------------------------

def transform_dataframe(dataframe):
    """
    Apply conservative standardisation.

    - Trim whitespace in text columns.
    - Convert empty and whitespace-only strings to missing values.
    - Preserve identifier columns as strings.
    - Do not delete records or infer missing values.
    - Do not modify date formats.
    """

    transformed = dataframe.copy()

    for column in transformed.columns:

        if (
            column in IDENTIFIER_COLUMNS
            or pd.api.types.is_string_dtype(transformed[column])
            or transformed[column].dtype == object
        ):

            transformed[column] = (
                transformed[column]
                .astype("string")
                .str.strip()
            )

            transformed[column] = transformed[column].replace(
                "",
                pd.NA
            )

    return transformed


# --------------------------------------------------
# 4. SAFE OUTPUT WRITING
# --------------------------------------------------

def write_processed_csv(dataframe, output_path):
    """Write to a temporary file before replacing the final output."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = output_path.with_name(
        output_path.name + ".tmp"
    )

    try:
        dataframe.to_csv(
            temporary_path,
            index=False,
            encoding="utf-8-sig"
        )

        os.replace(
            temporary_path,
            output_path
        )

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


# --------------------------------------------------
# 5. PROCESS ONE DATASET
# --------------------------------------------------

def process_dataset(file_name):

    source_path = RAW_DATA_DIR / file_name
    output_path = PROCESSED_DATA_DIR / file_name

    run_timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    result = {
        "file_name": file_name,
        "run_timestamp_utc": run_timestamp,
        "source_path": str(source_path.relative_to(ENGLISH_DIR)),
        "output_path": str(output_path.relative_to(ENGLISH_DIR)),
        "source_sha256": "",
        "source_encoding": "",
        "source_rows": 0,
        "processed_rows": 0,
        "source_columns": 0,
        "processed_columns": 0,
        "status": "FAILED",
        "details": ""
    }

    if not source_path.exists():
        result["details"] = "Source file does not exist."
        return result

    try:
        result["source_sha256"] = calculate_sha256(
            source_path
        )

        source_df, encoding = read_source_csv(
            source_path
        )

        result["source_encoding"] = encoding
        result["source_rows"] = len(source_df)
        result["source_columns"] = len(source_df.columns)

        processed_df = transform_dataframe(
            source_df
        )

        result["processed_rows"] = len(processed_df)
        result["processed_columns"] = len(processed_df.columns)

        if len(source_df) != len(processed_df):
            raise ValueError(
                "Row count changed during transformation."
            )

        if list(source_df.columns) != list(processed_df.columns):
            raise ValueError(
                "Column structure changed during transformation."
            )

        write_processed_csv(
            processed_df,
            output_path
        )

        result["status"] = "SUCCESS"
        result["details"] = (
            "Standardisation completed. "
            "Source row count and column structure preserved."
        )

    except Exception as error:
        result["details"] = (
            f"{type(error).__name__}: {error}"
        )

    return result


# --------------------------------------------------
# 6. RUN THE FULL PIPELINE
# --------------------------------------------------

def main():

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    print("\n====================================")
    print("DATA INGESTION AND TRANSFORMATION")
    print("====================================")

    for file_name in EXPECTED_FILES:

        print(f"\nProcessing: {file_name}")

        result = process_dataset(file_name)
        results.append(result)

        print(f"Status: {result['status']}")
        print(f"Source rows: {result['source_rows']}")
        print(f"Processed rows: {result['processed_rows']}")

        if result["details"]:
            print(f"Details: {result['details']}")

    manifest = pd.DataFrame(results)

    manifest.to_csv(
        MANIFEST_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    success_count = sum(
        item["status"] == "SUCCESS"
        for item in results
    )

    failed_count = len(results) - success_count

    print("\n====================================")
    print("PIPELINE SUMMARY")
    print("====================================")

    print(f"Datasets expected: {len(EXPECTED_FILES)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {failed_count}")

    print(f"\nManifest: {MANIFEST_PATH}")
    print(f"Processed data: {PROCESSED_DATA_DIR}")

    if failed_count:
        raise SystemExit(
            "Pipeline finished with failures. "
            "Review the ingestion manifest."
        )


if __name__ == "__main__":
    main()