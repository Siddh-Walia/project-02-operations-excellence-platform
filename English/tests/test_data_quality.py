from pathlib import Path
import sys

import pandas as pd
import pytest


# Make the project's src directory available to the test runner.
ENGLISH_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ENGLISH_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from data_quality import validate_data as validator


@pytest.fixture(autouse=True)
def reset_validation_state():
    """Keep tests independent by clearing shared report lists."""
    validator.exceptions.clear()
    validator.column_completeness.clear()


def test_is_missing_detects_null_blank_and_whitespace():
    values = pd.Series([None, "", "   ", "ABC"])

    result = validator.is_missing(values)

    assert result.tolist() == [True, True, True, False]


def test_column_completeness_calculates_missing_percentage():
    sample = pd.DataFrame({
        "identifier": ["A", "", "C", None]
    })

    validator.record_column_completeness("sample.csv", sample)

    result = validator.column_completeness[0]

    assert result["file_name"] == "sample.csv"
    assert result["column_name"] == "identifier"
    assert result["total_records"] == 4
    assert result["missing_count"] == 2
    assert result["missing_percentage"] == 50.0
    assert result["completeness_percentage"] == 50.0


def test_validator_detects_identifier_duplicates_and_invalid_dates(
    tmp_path,
    monkeypatch
):
    sample = pd.DataFrame({
        "identifier": ["", "A", "A"],
        "date": [
            "2024-01-01",
            "not-a-date",
            "not-a-date"
        ]
    })

    file_path = tmp_path / "sample.csv"
    sample.to_csv(file_path, index=False)

    monkeypatch.setattr(
        validator,
        "EXPECTED_COLUMNS",
        {"sample.csv": ["identifier", "date"]}
    )

    monkeypatch.setattr(
        validator,
        "IDENTIFIER_COLUMNS",
        {"sample.csv": ["identifier"]}
    )

    monkeypatch.setattr(
        validator,
        "DATE_COLUMNS",
        {"sample.csv": ["date"]}
    )

    result = validator.validate_dataset(file_path)

    rules_found = [
        item["rule"] for item in validator.exceptions
    ]

    assert rules_found.count("DQ001") == 1
    assert rules_found.count("DQ002") == 2
    assert rules_found.count("DQ003") == 2

    assert result["row_count"] == 3
    assert result["exceptions_found"] == 5
    assert result["critical_count"] == 0
    assert result["warning_count"] == 5
    assert result["status"] == "REVIEW_REQUIRED"


def test_missing_expected_column_is_critical(
    tmp_path,
    monkeypatch
):
    sample = pd.DataFrame({
        "identifier": ["A", "B"]
    })

    file_path = tmp_path / "sample.csv"
    sample.to_csv(file_path, index=False)

    monkeypatch.setattr(
        validator,
        "EXPECTED_COLUMNS",
        {"sample.csv": ["identifier", "date"]}
    )

    monkeypatch.setattr(
        validator,
        "IDENTIFIER_COLUMNS",
        {"sample.csv": ["identifier"]}
    )

    monkeypatch.setattr(
        validator,
        "DATE_COLUMNS",
        {"sample.csv": ["date"]}
    )

    result = validator.validate_dataset(file_path)

    assert result["status"] == "STRUCTURE_REVIEW_REQUIRED"
    assert result["critical_count"] == 1
    assert result["warning_count"] == 0

    assert validator.exceptions[0]["rule"] == "DQ004"
    assert validator.exceptions[0]["severity"] == "CRITICAL"
    assert validator.exceptions[0]["column_name"] == "date"


def test_csv_rule_register_matches_implemented_active_rules():
    register_path = (
        ENGLISH_DIR
        / "src"
        / "data_quality"
        / "validation_rules.csv"
    )

    assert register_path.exists(), "Validation rule register is missing."

    register = pd.read_csv(register_path)

    active_register = register[
        register["status"] == "ACTIVE"
    ]

    register_ids = set(active_register["rule_id"])

    implemented_ids = {
        rule["rule_id"]
        for rule in validator.RULE_REGISTER
    }

    assert register_ids == implemented_ids

    register_severities = dict(
        zip(
            active_register["rule_id"],
            active_register["severity"]
        )
    )

    implemented_severities = {
        rule["rule_id"]: rule["severity"]
        for rule in validator.RULE_REGISTER
    }

    assert register_severities == implemented_severities
