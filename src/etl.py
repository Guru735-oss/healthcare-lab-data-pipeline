from pathlib import Path
import pandas as pd

# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Your latest report shows this filename.
# The alternative supports your earlier filename too.
possible_files = [
    RAW_DIR / "laboratory_tests.csv",
    RAW_DIR / "laboratory_tests.csv"
]

FILE_PATH = next(
    (path for path in possible_files if path.exists()),
    None
)

OUTPUT_PATH = PROCESSED_DIR / "laboratory_tests_clean.csv"

# =====================================================
# 2. EXTRACT
# =====================================================

def extract_data():

    print("\n[EXTRACT] Reading raw laboratory dataset...")

    if FILE_PATH is None:
        raise FileNotFoundError(
            f"No CSV found in {RAW_DIR}. "
            "Expected laboratory_tests.csv or lab_tests.csv."
        )

    df = pd.read_csv(FILE_PATH)

    print("Source file:", FILE_PATH.name)
    print("Records extracted:", len(df))

    return df


# =====================================================
# 3. TRANSFORM
# =====================================================

def transform_data(df):

    print("\n[TRANSFORM] Starting data cleaning...")

    df = df.copy()

    # Preserve original CSV row number for traceability.
    df.insert(
        0,
        "source_row_number",
        range(1, len(df) + 1)
    )

    # -------------------------------------------------
    # A. Standardize text columns
    # -------------------------------------------------

    text_columns = [
        "record_id",
        "sample_id",
        "test_type",
        "status",
        "department",
        "sample_quality",
        "result_unit"
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # -------------------------------------------------
    # B. Validate mandatory identifiers
    # -------------------------------------------------

    required_columns = [
        "record_id",
        "sample_id",
        "test_type",
        "collection_datetime",
        "received_datetime",
        "status"
    ]

    missing_required = df[required_columns].isna().any(axis=1)

    if missing_required.any():
        print(
            "\nERROR: Mandatory fields are missing in "
            f"{missing_required.sum()} records."
        )

        print(
            df.loc[missing_required, required_columns]
        )

        raise ValueError(
            "Fix missing mandatory fields before loading."
        )

    # -------------------------------------------------
    # C. Handle duplicate record IDs
    # -------------------------------------------------

    df["duplicate_record_id"] = df.duplicated(
        subset=["record_id"],
        keep=False
    )

    duplicate_count = df[
        "duplicate_record_id"
    ].sum()

    print("Rows with duplicate record IDs:", duplicate_count)

    # Keep all records. Do not delete duplicates.
    # source_row_number identifies each original row.

    # -------------------------------------------------
    # D. Standardize status values
    # -------------------------------------------------

    valid_statuses = {
        "completed": "Completed",
        "pending": "Pending",
        "in progress": "In Progress",
        "rejected": "Rejected"
    }

    normalized_status = df["status"].str.lower()

    df["unknown_status"] = ~normalized_status.isin(
        valid_statuses.keys()
    )

    df["status"] = normalized_status.map(
        valid_statuses
    ).fillna("Unknown")

    print(
        "Unknown status records:",
        df["unknown_status"].sum()
    )

    # -------------------------------------------------
    # E. Handle missing departments
    # -------------------------------------------------

    missing_department = df["department"].isna().sum()

    df["missing_department"] = (
        df["department"].isna()
    )

    df["department"] = df["department"].fillna(
        "Unassigned"
    )

    print(
        "Departments replaced with Unassigned:",
        missing_department
    )

    # -------------------------------------------------
    # F. Convert datetime columns
    # -------------------------------------------------

    date_columns = [
        "collection_datetime",
        "received_datetime",
        "result_datetime"
    ]

    for column in date_columns:

        original_values = df[column].copy()

        parsed_values = pd.to_datetime(
            original_values,
            errors="coerce"
        )

        # Flag invalid non-empty values separately
        df[f"invalid_{column}"] = (
            original_values.notna() &
            parsed_values.isna()
        )

        df[column] = parsed_values

        print(
            f"Invalid {column}:",
            df[f"invalid_{column}"].sum()
        )

    # Collection date is mandatory for this project.
    if df["collection_datetime"].isna().any():

        raise ValueError(
            "Invalid or missing collection timestamps found. "
            "Investigate before continuing."
        )

    # -------------------------------------------------
    # G. Check chronological consistency
    # -------------------------------------------------

    df["received_before_collection"] = (
        df["received_datetime"].notna() &
        (
            df["received_datetime"] <
            df["collection_datetime"]
        )
    )

    df["result_before_received"] = (
        df["result_datetime"].notna() &
        df["received_datetime"].notna() &
        (
            df["result_datetime"] <
            df["received_datetime"]
        )
    )

    # -------------------------------------------------
    # H. Convert result values to numeric
    # -------------------------------------------------

    original_results = df["result_value"].copy()

    df["result_value"] = pd.to_numeric(
        original_results,
        errors="coerce"
    )

    df["invalid_result_value"] = (
        original_results.notna() &
        df["result_value"].isna()
    )

    df["negative_result_value"] = (
        df["result_value"].notna() &
        (df["result_value"] < 0)
    )

    # -------------------------------------------------
    # I. Calculate turnaround time
    # -------------------------------------------------

    df["turnaround_hours"] = (
        df["result_datetime"] -
        df["received_datetime"]
    ).dt.total_seconds() / 3600

    df["negative_turnaround"] = (
        df["turnaround_hours"].notna() &
        (df["turnaround_hours"] < 0)
    )

    # Do not retain negative turnaround values.
    df.loc[
        df["negative_turnaround"],
        "turnaround_hours"
    ] = pd.NA

    # -------------------------------------------------
    # J. Derive collection date
    # -------------------------------------------------

    df["collection_date"] = (
        df["collection_datetime"].dt.date
    )

    # -------------------------------------------------
    # K. Create overall quality flag
    # -------------------------------------------------

    flag_columns = [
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
        "negative_turnaround"
    ]

    df["requires_review"] = df[flag_columns].any(axis=1)

    print("\nTransformation completed.")

    return df


# =====================================================
# 4. LOAD TO PROCESSED CSV
# =====================================================

def save_processed_data(df):

    print("\n[LOAD] Saving transformed dataset...")

    df.to_csv(
        OUTPUT_PATH,
        index=False,
        na_rep=""
    )

    print("Processed file:", OUTPUT_PATH)
    print("Records saved:", len(df))


# =====================================================
# 5. FINAL ETL SUMMARY
# =====================================================

def print_summary(df):

    print("\n" + "=" * 60)
    print("ETL TRANSFORMATION SUMMARY")
    print("=" * 60)

    print("Total records:", len(df))
    print(
        "Unique record IDs:",
        df["record_id"].nunique()
    )

    print(
        "Duplicate record ID rows:",
        df["duplicate_record_id"].sum()
    )

    print(
        "Unknown statuses:",
        df["unknown_status"].sum()
    )

    print(
        "Unassigned departments:",
        df["missing_department"].sum()
    )

    print(
        "Invalid received timestamps:",
        df["invalid_received_datetime"].sum()
    )

    print(
        "Records requiring review:",
        df["requires_review"].sum()
    )

    print(
        "Records with calculated turnaround:",
        df["turnaround_hours"].notna().sum()
    )

    print("\nStatus distribution:")
    print(df["status"].value_counts().to_string())

    print("\nProcessed dataset preview:")
    print(df.head().to_string(index=False))

    print("\nETL transformation completed successfully.")
    print("=" * 60)


# =====================================================
# 6. MAIN EXECUTION
# =====================================================

def main():

    raw_df = extract_data()

    transformed_df = transform_data(raw_df)

    save_processed_data(transformed_df)

    print_summary(transformed_df)


if __name__ == "__main__":
    main()
