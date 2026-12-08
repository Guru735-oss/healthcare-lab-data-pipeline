from pathlib import Path
import pandas as pd

file_path = (
    Path(__file__).resolve().parent
    / "data"
    / "processed"
    / "laboratory_tests_clean.csv"
)

df = pd.read_csv(file_path)

print("\n--- ETL Verification ---")

print("Total rows:", len(df))
print("Unique source rows:", df["source_row_number"].nunique())

print("\n--- Duplicate record IDs ---")
print(
    df[df["record_id"].duplicated(keep=False)][
        ["source_row_number", "record_id", "sample_id", "status"]
    ].to_string(index=False)
)

print("\n--- Records requiring review ---")
print(
    df.loc[
        df["requires_review"],
        [
            "source_row_number",
            "record_id",
            "sample_id",
            "status",
            "invalid_received_datetime",
            "missing_department",
            "unknown_status",
            "requires_review"
        ]
    ].to_string(index=False)
)

print("\n--- REC00004 check ---")
print(
    df.loc[
        df["record_id"] == "REC00004",
        [
            "collection_datetime",
            "received_datetime",
            "result_datetime",
            "collection_date",
            "turnaround_hours",
            "requires_review"
        ]
    ].to_string(index=False)
)

print("\n--- Turnaround time summary ---")
print(df["turnaround_hours"].describe())

print("\n--- Final checks ---")
print("Missing collection dates:", df["collection_date"].isna().sum())
print("Negative turnaround:", (df["turnaround_hours"] < 0).sum())
print("Missing result timestamps:", df["result_datetime"].isna().sum())
