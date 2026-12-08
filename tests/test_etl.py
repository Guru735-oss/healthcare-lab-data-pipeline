import pandas as pd
from pathlib import Path

# Locate processed dataset
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "laboratory_tests_clean.csv"
)


def load_data():
    assert DATA_FILE.exists(), "Processed CSV file not found"
    return pd.read_csv(DATA_FILE)


def test_total_records():
    df = load_data()
    assert len(df) == 500


def test_source_rows_are_unique():
    df = load_data()
    assert df["source_row_number"].nunique() == 500


def test_duplicate_record_ids_are_preserved():
    df = load_data()

    duplicate_rows = df["duplicate_record_id"].sum()

    assert duplicate_rows == 2


def test_unknown_status_is_identified():
    df = load_data()

    unknown_count = (df["status"] == "Unknown").sum()

    assert unknown_count == 1


def test_missing_department_is_handled():
    df = load_data()

    assert (df["department"] == "Unassigned").sum() == 1


def test_invalid_received_datetime_is_flagged():
    df = load_data()

    assert df["invalid_received_datetime"].sum() == 1


def test_records_requiring_review():
    df = load_data()

    assert df["requires_review"].sum() == 5


def test_turnaround_time_calculation():
    df = load_data()

    assert df["turnaround_hours"].notna().sum() == 349


def test_missing_result_timestamps():
    df = load_data()

    assert df["result_datetime"].isna().sum() == 150
