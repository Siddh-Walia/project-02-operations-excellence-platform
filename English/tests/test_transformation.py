
from pathlib import Path
import sys

import pandas as pd


ENGLISH_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ENGLISH_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from transformation import transform_data as pipeline


def test_transform_trims_whitespace_and_converts_blanks():
    sample = pd.DataFrame({
        "supplier": ["  Company A  ", "   ", None],
        "houjin_bangou": ["0012345678901", "  ", "0098765432109"],
        "amount_yen": [100, 200, 300]
    })

    result = pipeline.transform_dataframe(sample)

    assert result.loc[0, "supplier"] == "Company A"
    assert pd.isna(result.loc[1, "supplier"])
    assert pd.isna(result.loc[2, "supplier"])

    assert result.loc[0, "houjin_bangou"] == "0012345678901"
    assert pd.isna(result.loc[1, "houjin_bangou"])
    assert result.loc[2, "houjin_bangou"] == "0098765432109"

    assert result["amount_yen"].tolist() == [100, 200, 300]


def test_transform_preserves_row_count_and_column_order():
    sample = pd.DataFrame({
        "first": [" A ", "B"],
        "second": [100, 200],
        "third": ["X", "Y"]
    })

    result = pipeline.transform_dataframe(sample)

    assert len(result) == len(sample)
    assert list(result.columns) == list(sample.columns)


def test_source_reader_preserves_leading_zero_identifiers(tmp_path):
    source_path = tmp_path / "sample.csv"

    source_path.write_text(
        "houjin_bangou,supplier\n"
        "0012345678901,Company A\n"
        "0098765432109,Company B\n",
        encoding="utf-8"
    )

    result, encoding = pipeline.read_source_csv(source_path)

    assert result["houjin_bangou"].dtype.name == "string"
    assert result.loc[0, "houjin_bangou"] == "0012345678901"
    assert result.loc[1, "houjin_bangou"] == "0098765432109"


def test_processed_csv_is_written_without_index(tmp_path):
    sample = pd.DataFrame({
        "supplier": ["Company A", "Company B"],
        "amount_yen": [100, 200]
    })

    output_path = tmp_path / "processed.csv"

    pipeline.write_processed_csv(sample, output_path)

    assert output_path.exists()

    result = pd.read_csv(output_path)

    assert list(result.columns) == ["supplier", "amount_yen"]
    assert len(result) == 2
    assert result.loc[0, "supplier"] == "Company A"


def test_source_hash_is_consistent(tmp_path):
    source_path = tmp_path / "source.csv"
    source_path.write_text(
        "sample,data\nA,1\n",
        encoding="utf-8"
    )

    first_hash = pipeline.calculate_sha256(source_path)
    second_hash = pipeline.calculate_sha256(source_path)

    assert len(first_hash) == 64
    assert first_hash == second_hash