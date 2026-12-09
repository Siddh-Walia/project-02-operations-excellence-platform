
import sqlite3

import pandas as pd
import pytest

from English.src.database.build_database import (
    EXPECTED_FILES,
    build_database,
    read_processed_csv,
    table_name_for_file,
)


def create_sample_datasets(directory):
    """Create small test CSVs for all seven expected datasets."""
    directory.mkdir(parents=True, exist_ok=True)

    for filename in EXPECTED_FILES:
        dataframe = pd.DataFrame(
            {
                "houjin_bangou": ["0012345678901", None],
                "amount_yen": [100000, 200000],
                "description": [" Sample record ", "Second record"],
            }
        )

        dataframe.to_csv(
            directory / filename,
            index=False,
            encoding="utf-8-sig",
        )


def test_table_name_uses_filename_without_extension():
    assert table_name_for_file("programme_contracts.csv") == (
        "programme_contracts"
    )


def test_reader_preserves_leading_zero_identifier(tmp_path):
    csv_path = tmp_path / "sample.csv"

    pd.DataFrame(
        {
            "houjin_bangou": ["0012345678901"],
            "amount_yen": [100000],
        }
    ).to_csv(csv_path, index=False)

    dataframe = read_processed_csv(csv_path)

    assert dataframe.loc[0, "houjin_bangou"] == "0012345678901"


def test_database_contains_all_expected_tables(tmp_path):
    processed_dir = tmp_path / "processed"
    database_path = tmp_path / "database" / "test.db"

    create_sample_datasets(processed_dir)

    results = build_database(
        processed_data_dir=processed_dir,
        database_path=database_path,
    )

    assert len(results) == 7
    assert database_path.exists()

    with sqlite3.connect(database_path) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            )
        }

    expected_tables = {
        filename.removesuffix(".csv")
        for filename in EXPECTED_FILES
    }

    assert expected_tables.issubset(tables)
    assert "ingestion_metadata" in tables


def test_database_row_counts_match_source_csvs(tmp_path):
    processed_dir = tmp_path / "processed"
    database_path = tmp_path / "database" / "test.db"

    create_sample_datasets(processed_dir)

    build_database(
        processed_data_dir=processed_dir,
        database_path=database_path,
    )

    with sqlite3.connect(database_path) as connection:
        for filename in EXPECTED_FILES:
            table_name = filename.removesuffix(".csv")

            actual_count = connection.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            source_count = len(
                pd.read_csv(processed_dir / filename)
            )

            assert actual_count == source_count


def test_missing_processed_dataset_stops_database_build(tmp_path):
    processed_dir = tmp_path / "processed"
    database_path = tmp_path / "database" / "test.db"

    processed_dir.mkdir(parents=True)

    with pytest.raises(FileNotFoundError):
        build_database(
            processed_data_dir=processed_dir,
            database_path=database_path,
        )

    assert not database_path.exists()