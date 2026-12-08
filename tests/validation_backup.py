import pandas as pd
from src.etl import transform_and_validate

def test_duplicate_record_is_rejected(tmp_path, monkeypatch):
    from src import etl
    monkeypatch.setattr(etl, "CLEAN_FILE", tmp_path / "clean.csv")
    monkeypatch.setattr(etl, "REJECTED_FILE", tmp_path / "reject.csv")

    df = pd.DataFrame([
        {
            "record_id": "R1", "sample_id": "S1", "test_type": "CBC",
            "collection_datetime": "2026-01-01 08:00:00",
            "received_datetime": "2026-01-01 09:00:00",
            "result_datetime": "2026-01-01 12:00:00",
            "status": "Completed", "department": "Hematology",
            "sample_quality": "Acceptable", "result_value": 10, "result_unit": "g/dL",
        },
        {
            "record_id": "R1", "sample_id": "S2", "test_type": "CBC",
            "collection_datetime": "2026-01-01 08:00:00",
            "received_datetime": "2026-01-01 09:00:00",
            "result_datetime": "2026-01-01 12:00:00",
            "status": "Completed", "department": "Hematology",
            "sample_quality": "Acceptable", "result_value": 11, "result_unit": "g/dL",
        },
    ])
    clean, rejected = transform_and_validate(df)
    assert len(clean) == 1
    assert len(rejected) == 1
    assert "duplicate_record_id" in rejected.iloc[0]["rejection_reason"]
