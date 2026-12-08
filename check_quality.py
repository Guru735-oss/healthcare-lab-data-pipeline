
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "data" / "raw" / "laboratory_tests.csv"

# ==========================================
# 2. LOAD DATASET
# ==========================================

print("=" * 60)
print("HEALTHCARE LAB DATA - DATA QUALITY REPORT")
print("=" * 60)

if not FILE_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {FILE_PATH}"
    )

df = pd.read_csv(FILE_PATH)

print("\n[1] DATASET INFORMATION")
print("-" * 60)

print("File:", FILE_PATH.name)
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print("Columns:", df.columns.tolist())

# ==========================================
# 3. DATASET PREVIEW
# ==========================================

print("\n[2] DATASET PREVIEW")
print("-" * 60)

print(df.head(10).to_string(index=False))

# ==========================================
# 4. MISSING VALUE ANALYSIS
# ==========================================

print("\n[3] MISSING VALUE ANALYSIS")
print("-" * 60)

missing_values = df.isnull().sum()

missing_report = pd.DataFrame({
    "Column": missing_values.index,
    "Missing_Count": missing_values.values,
    "Missing_Percentage": (
        missing_values.values / len(df) * 100
    ).round(2)
})

print(missing_report.to_string(index=False))

# ==========================================
# 5. DUPLICATE RECORD ANALYSIS
# ==========================================

print("\n[4] DUPLICATE RECORD ANALYSIS")
print("-" * 60)

duplicate_records = df[
    df.duplicated(subset=["record_id"], keep=False)
].sort_values("record_id")

print("Duplicate record ID count:",
      df.duplicated(subset=["record_id"]).sum())

if not duplicate_records.empty:
    print("\nDuplicate records:")
    print(duplicate_records.to_string(index=False))
else:
    print("No duplicate record IDs found.")

# ==========================================
# 6. STATUS DISTRIBUTION
# ==========================================

print("\n[5] STATUS DISTRIBUTION")
print("-" * 60)

print(
    df["status"]
    .value_counts(dropna=False)
    .to_string()
)

# ==========================================
# 7. MISSING RESULTS BY STATUS
# ==========================================

print("\n[6] RESULT COMPLETENESS BY STATUS")
print("-" * 60)

result_completeness = df.groupby(
    "status",
    dropna=False
).agg(
    total_records=("record_id", "count"),
    missing_result_datetime=(
        "result_datetime",
        lambda x: x.isna().sum()
    ),
    missing_result_value=(
        "result_value",
        lambda x: x.isna().sum()
    )
)

print(result_completeness.to_string())

# ==========================================
# 8. MISSING RECEIVED DATETIME
# ==========================================

print("\n[7] MISSING RECEIVED DATETIME")
print("-" * 60)

missing_received = df[
    df["received_datetime"].isna()
]

print("Missing received datetime count:",
      len(missing_received))

if not missing_received.empty:
    print(missing_received.to_string(index=False))
else:
    print("No missing received timestamps.")

# ==========================================
# 9. COMPLETED RECORD VALIDATION
# ==========================================

print("\n[8] COMPLETED RECORDS WITH MISSING RESULTS")
print("-" * 60)

completed_missing = df[
    (df["status"].str.strip().str.lower() == "completed") &
    (
        df["result_datetime"].isna() |
        df["result_value"].isna()
    )
]

print("Problematic completed records:",
      len(completed_missing))

if not completed_missing.empty:
    print(completed_missing.to_string(index=False))
else:
    print("All completed records have result dates and values.")

# ==========================================
# 10. INVALID STATUS ANALYSIS
# ==========================================

print("\n[9] INVALID OR UNKNOWN STATUS")
print("-" * 60)

valid_statuses = [
    "Completed",
    "Pending",
    "In Progress",
    "Rejected"
]

invalid_status = df[
    ~df["status"].str.strip().isin(valid_statuses)
]

print("Invalid/unknown status count:",
      len(invalid_status))

if not invalid_status.empty:
    print(invalid_status.to_string(index=False))
else:
    print("All statuses are valid.")

# ==========================================
# 11. DATE VALIDATION
# ==========================================

print("\n[10] DATE VALIDATION")
print("-" * 60)

date_columns = [
    "collection_datetime",
    "received_datetime",
    "result_datetime"
]

parsed_dates = {}

for column in date_columns:
    parsed_dates[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )

    invalid_count = (
        df[column].notna() &
        parsed_dates[column].isna()
    ).sum()

    print(f"{column} invalid values: {invalid_count}")

collection = parsed_dates["collection_datetime"]
received = parsed_dates["received_datetime"]
result = parsed_dates["result_datetime"]

# Received timestamp before collection timestamp
received_before_collection = (
    collection.notna() &
    received.notna() &
    (received < collection)
)

print(
    "Received before collection:",
    received_before_collection.sum()
)

# Result timestamp before received timestamp
result_before_received = (
    received.notna() &
    result.notna() &
    (result < received)
)

print(
    "Result before received:",
    result_before_received.sum()
)

# ==========================================
# 12. INVALID RESULT VALUES
# ==========================================

print("\n[11] RESULT VALUE VALIDATION")
print("-" * 60)

numeric_results = pd.to_numeric(
    df["result_value"],
    errors="coerce"
)

invalid_result_values = (
    df["result_value"].notna() &
    numeric_results.isna()
)

negative_results = (
    numeric_results.notna() &
    (numeric_results < 0)
)

print(
    "Non-numeric result values:",
    invalid_result_values.sum()
)

print(
    "Negative result values:",
    negative_results.sum()
)

# ==========================================
# 13. DATA TYPE INFORMATION
# ==========================================

print("\n[12] DATA TYPES")
print("-" * 60)

print(df.dtypes.to_string())

# ==========================================
# 14. FINAL QUALITY SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("FINAL DATA QUALITY SUMMARY")
print("=" * 60)

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print(
    "Duplicate record IDs:",
    df.duplicated(subset=["record_id"]).sum()
)

print("Total missing values:", df.isnull().sum().sum())

print("Missing departments:", df["department"].isna().sum())

print("Missing received timestamps:", df["received_datetime"].isna().sum())

print("Unknown/invalid statuses:", len(invalid_status))

print("Invalid date values:", sum(
    (
        df[column].notna() &
        parsed_dates[column].isna()
    ).sum()
    for column in date_columns
))

print(
    "Received before collection:",
    received_before_collection.sum()
)

print(
    "Result before received:",
    result_before_received.sum()
)

print("\nDATA QUALITY CHECK COMPLETED")
print("=" * 60)
