"""Generate a fictional laboratory operations dataset for portfolio use."""
import numpy as np
import pandas as pd
from src.config import INPUT_FILE

def generate_dataset(rows: int = 500, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    departments = ["Hematology", "Biochemistry", "Microbiology", "Immunology"]
    tests = ["CBC", "Lipid Profile", "Thyroid Panel", "Glucose", "Vitamin D", "Culture"]
    units = ["mg/dL", "g/dL", "U/L", "ng/mL", "10^9/L"]
    statuses = ["Completed", "Pending", "In Progress", "Rejected"]

    start = pd.Timestamp("2026-01-01")
    collection = start + pd.to_timedelta(rng.integers(0, 330 * 24, rows), unit="h")
    received = collection + pd.to_timedelta(rng.integers(1, 5, rows), unit="h")
    status = rng.choice(statuses, rows, p=[0.72, 0.12, 0.10, 0.06])
    turnaround = rng.integers(2, 48, rows)
    result_time = received + pd.to_timedelta(turnaround, unit="h")

    result_values = rng.normal(75, 22, rows).round(2).astype(object)
    for i, item in enumerate(status):
        if item != "Completed":
            result_values[i] = None
    result_time_values = result_time.astype(str).to_numpy(dtype=object)
    for i, item in enumerate(status):
        if item != "Completed":
            result_time_values[i] = None

    df = pd.DataFrame({
        "record_id": [f"REC{i:05d}" for i in range(1, rows + 1)],
        "sample_id": [f"SMP{i:05d}" for i in range(1, rows + 1)],
        "test_type": rng.choice(tests, rows),
        "collection_datetime": collection.astype(str),
        "received_datetime": received.astype(str),
        "result_datetime": result_time_values,
        "status": status,
        "department": rng.choice(departments, rows),
        "sample_quality": rng.choice(["Acceptable", "Hemolyzed", "Insufficient", "Clotted"], rows,
                                     p=[0.88, 0.05, 0.04, 0.03]),
        "result_value": result_values,
        "result_unit": rng.choice(units, rows),
    })

    # Add a few deliberate data-quality issues for the validation stage to detect.
    if rows >= 10:
        df.loc[2, "department"] = None
        df.loc[4, "status"] = "Unknown Status"
        df.loc[6, "received_datetime"] = "not-a-date"
        df.loc[8, "record_id"] = df.loc[7, "record_id"]  # duplicate key
    df.to_csv(INPUT_FILE, index=False)
    print(f"Generated {len(df)} synthetic rows at: {INPUT_FILE}")

if __name__ == "__main__":
    generate_dataset()
