
from pathlib import Path
from contextlib import closing
import json
import os
import sqlite3
from datetime import datetime, timezone

import pandas as pd


# Project directories
ENGLISH_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ENGLISH_DIR / "data" / "processed"
DATABASE_DIR = ENGLISH_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "procurement.db"

EXPECTED_FILES = [
    "awards.csv",
    "award_series.csv",
    "awards_with_series.csv",
    "company_events.csv",
    "licenses.csv",
    "programme_contracts.csv",
    "programme_payees.csv",
]

IDENTIFIER_COLUMNS = {
    "houjin_bangou",
    "last_houjin",
}


def table_name_for_file(filename):
    """Convert a CSV filename into a safe SQLite table name."""
    return Path(filename).stem.lower()


def read_processed_csv(file_path):
    """Read a processed CSV while preserving corporate identifiers."""
    dtype_mapping = {
        column: "string"
        for column in IDENTIFIER_COLUMNS
    }

    return pd.read_csv(
        file_path,
        encoding="utf-8-sig",
        dtype=dtype_mapping,
        low_memory=False,
    )


def create_metadata_table(connection):
    """Create a table describing the datasets loaded into SQLite."""
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS ingestion_metadata (
            dataset_name TEXT PRIMARY KEY,
            table_name TEXT NOT NULL,
            row_count INTEGER NOT NULL,
            column_count INTEGER NOT NULL,
            columns_json TEXT NOT NULL,
            loaded_at_utc TEXT NOT NULL
        )
        """
    )


def load_dataset(connection, file_path):
    """Load one processed CSV into its corresponding SQLite table."""
    dataframe = read_processed_csv(file_path)
    table_name = table_name_for_file(file_path.name)

    dataframe.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False,
        chunksize=10000,
    )

    connection.execute(
        """
        INSERT OR REPLACE INTO ingestion_metadata (
            dataset_name,
            table_name,
            row_count,
            column_count,
            columns_json,
            loaded_at_utc
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            file_path.name,
            table_name,
            len(dataframe),
            len(dataframe.columns),
            json.dumps(list(dataframe.columns)),
            datetime.now(timezone.utc).isoformat(),
        ),
    )

    return {
        "dataset": file_path.name,
        "table": table_name,
        "rows": len(dataframe),
        "columns": len(dataframe.columns),
    }


def build_database(
    processed_data_dir=PROCESSED_DATA_DIR,
    database_path=DATABASE_PATH,
):
    """Build a fresh SQLite database from all expected processed files."""
    processed_data_dir = Path(processed_data_dir)
    database_path = Path(database_path)

    missing_files = [
        filename
        for filename in EXPECTED_FILES
        if not (processed_data_dir / filename).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Missing processed datasets: "
            + ", ".join(missing_files)
        )

    database_path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = database_path.with_name(
        database_path.stem + ".tmp" + database_path.suffix
    )

    if temporary_path.exists():
        try:
            temporary_path.unlink()
        except PermissionError as error:
            raise PermissionError(
                f"Cannot remove the previous temporary database: "
                f"{temporary_path}. Close any application using it "
                "and run the script again."
            ) from error

    results = []

    try:
        # Explicitly close the connection before replacing the file.
        with closing(sqlite3.connect(temporary_path)) as connection:
            with connection:
                create_metadata_table(connection)

                for filename in EXPECTED_FILES:
                    file_path = processed_data_dir / filename
                    result = load_dataset(connection, file_path)
                    results.append(result)

                integrity_result = connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0]

                if integrity_result != "ok":
                    raise RuntimeError(
                        "SQLite integrity check failed: "
                        f"{integrity_result}"
                    )

        # At this point the SQLite connection is closed.
        try:
            os.replace(temporary_path, database_path)
        except PermissionError as error:
            raise PermissionError(
                f"Windows could not replace {database_path}. "
                "Close any database viewer, SQLite extension, or other "
                "program using procurement.db, then run the script again."
            ) from error

    except Exception:
        # Do not let a cleanup error hide the original error.
        if temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass
        raise

    return results


def main():
    print("\nDATABASE BUILD")
    print("=" * 60)

    results = build_database()

    total_rows = 0

    for result in results:
        total_rows += result["rows"]

        print(
            f'{result["dataset"]}: '
            f'{result["rows"]:,} rows, '
            f'{result["columns"]} columns '
            f'-> {result["table"]}'
        )

    print("=" * 60)
    print(f"Datasets loaded: {len(results)}")
    print(f"Total rows loaded: {total_rows:,}")
    print(f"Database: {DATABASE_PATH}")
    print("SQLite integrity check: PASSED")


if __name__ == "__main__":
    main()