from pathlib import Path

import pandas as pd
from sqlalchemy import text

from config import engine


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "processed" / "laboratory_tests_clean.csv"

TABLE_NAME = "lab_tests_etl"

BOOLEAN_COLUMNS = [
    "duplicate_record_id",
    "unknown_status",
    "missing_department",
    "invalid_collection_datetime",
    "invalid_received_datetime",
    "invalid_result_datetime",
    "received_before_collection",
    "result_before_received",
    "invalid_result_value",
    "negative_result_value",
    "negative_turnaround",
    "requires_review",
]

DATETIME_COLUMNS = [
    "collection_datetime",
    "received_datetime",
    "result_datetime",
]

NUMERIC_COLUMNS = [
    "result_value",
    "turnaround_hours",
]

EXPECTED_COLUMNS = [
    "source_row_number",
    "record_id",
    "sample_id",
    "test_type",
    "collection_datetime",
    "received_datetime",
    "result_datetime",
    "status",
    "department",
    "sample_quality",
    "result_value",
    "result_unit",
    "turnaround_hours",
    "collection_date",
    *BOOLEAN_COLUMNS,
]


def load_data():
    print("[LOAD] Reading cleaned CSV...")

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)

    missing_columns = [
        col for col in EXPECTED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing expected CSV columns: {missing_columns}"
        )

    df = df[EXPECTED_COLUMNS].copy()

    # Convert datetime columns.
    for col in DATETIME_COLUMNS:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    # Convert date column.
    df["collection_date"] = pd.to_datetime(
        df["collection_date"], errors="coerce"
    ).dt.date

    # Convert numeric columns.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert Boolean columns.
    for col in BOOLEAN_COLUMNS:
        df[col] = (
            df[col]
            .fillna(False)
            .astype(bool)
        )

    # Convert pandas missing values to Python None for SQL NULL.
    df = df.astype(object).where(pd.notna(df), None)

    records = df.to_dict(orient="records")

    insert_sql = text("""
        INSERT INTO lab_tests_etl (
            source_row_number,
            record_id,
            sample_id,
            test_type,
            collection_datetime,
            received_datetime,
            result_datetime,
            status,
            department,
            sample_quality,
            result_value,
            result_unit,
            turnaround_hours,
            collection_date,
            duplicate_record_id,
            unknown_status,
            missing_department,
            invalid_collection_datetime,
            invalid_received_datetime,
            invalid_result_datetime,
            received_before_collection,
            result_before_received,
            invalid_result_value,
            negative_result_value,
            negative_turnaround,
            requires_review
        )
        VALUES (
            :source_row_number,
            :record_id,
            :sample_id,
            :test_type,
            :collection_datetime,
            :received_datetime,
            :result_datetime,
            :status,
            :department,
            :sample_quality,
            :result_value,
            :result_unit,
            :turnaround_hours,
            :collection_date,
            :duplicate_record_id,
            :unknown_status,
            :missing_department,
            :invalid_collection_datetime,
            :invalid_received_datetime,
            :invalid_result_datetime,
            :received_before_collection,
            :result_before_received,
            :invalid_result_value,
            :negative_result_value,
            :negative_turnaround,
            :requires_review
        )
    """)

    print("[LOAD] Connecting to MySQL...")

    # Delete and reload atomically.
    with engine.begin() as connection:
        connection.execute(text(f"DELETE FROM {TABLE_NAME}"))

        connection.execute(insert_sql, records)

        total = connection.execute(
            text(f"SELECT COUNT(*) FROM {TABLE_NAME}")
        ).scalar_one()

    print("[SUCCESS] ETL data loaded into MySQL!")
    print("Records inserted:", total)


if __name__ == "__main__":
    try:
        load_data()
    except Exception as error:
        print("[ERROR] Data loading failed:", error)
        raise
    finally:
        engine.dispose()
