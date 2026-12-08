# Healthcare Laboratory Data Engineering and Analytics Pipeline

An end-to-end portfolio project demonstrating a Python ETL pipeline, data quality checks, PostgreSQL loading, SQL analytics views, and Power BI reporting using **fictional synthetic laboratory operations data**.

> This is an educational analytics project. It does not use real patient data, provide diagnoses, or support clinical decisions.

## Architecture

CSV source -> Python extraction/validation/transformation -> PostgreSQL -> SQL views -> Power BI.

## Features

- Generates a reproducible synthetic laboratory dataset.
- Extracts CSV data with Pandas.
- Validates required fields, statuses, duplicate record IDs, timestamps, and completed-result fields.
- Writes accepted and rejected records to separate CSV files.
- Loads accepted rows into PostgreSQL using an upsert keyed by `record_id`.
- Creates SQL views for daily and department-level operational metrics.
- Logs pipeline activity to `logs/pipeline.log`.

## 1. Prerequisites

- Python 3.11 or later
- PostgreSQL 14 or later
- Power BI Desktop (optional, for the dashboard stage)

## 2. Create a virtual environment

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Create the PostgreSQL database

In pgAdmin, create a database named `lab_analytics`.

Alternatively, from `psql`:

```sql
CREATE DATABASE lab_analytics;
```

Copy `.env.example` to `.env` and set your local PostgreSQL username and password. Do not commit `.env` to GitHub.

## 4. Generate synthetic source data

From the project root:

```bash
python -m src.generate_data
```

This creates `data/raw/laboratory_tests.csv` with 500 fictional records and a few intentional data-quality issues for testing.

## 5. Run the ETL pipeline

```bash
python -m src.main
```

Expected outputs:

- `data/processed/cleaned_laboratory_tests.csv`
- `data/processed/rejected_laboratory_tests.csv`
- `logs/pipeline.log`
- PostgreSQL table `lab_tests`
- PostgreSQL views `vw_daily_lab_metrics` and `vw_department_metrics`

The accepted/rejected counts are calculated at runtime; they are not hard-coded.

## 6. Verify the database

Run these queries in pgAdmin or `psql`:

```sql
SELECT COUNT(*) AS total_loaded FROM lab_tests;

SELECT status, COUNT(*) AS test_count
FROM lab_tests
GROUP BY status
ORDER BY test_count DESC;

SELECT *
FROM vw_daily_lab_metrics
ORDER BY collection_date;

SELECT *
FROM vw_department_metrics
ORDER BY department;
```

## 7. Power BI dashboard

In Power BI Desktop:

1. Select **Get Data -> PostgreSQL database**.
2. Server: `localhost`
3. Database: `lab_analytics`
4. Choose Import mode for the first version.
5. Load `lab_tests`, `vw_daily_lab_metrics`, and `vw_department_metrics`.
6. Build the dashboard pages described below.

Suggested report pages:

### Executive Overview
- Total Tests
- Completed Tests
- Pending Tests
- Rejected Tests
- Average Turnaround Time (completed tests)
- Daily test volume trend

### Department Performance
- Test volume by department
- Completed vs rejected tests by department
- Average turnaround time by department

### Quality and Status
- Status distribution
- Sample quality distribution
- Rejection trend
- Department and date slicers

Suggested DAX measures (adjust table/column names if Power BI changes them):

```dax
Total Tests = COUNTROWS(lab_tests)

Completed Tests =
CALCULATE([Total Tests], lab_tests[status] = "Completed")

Pending Tests =
CALCULATE([Total Tests], lab_tests[status] = "Pending")

Rejected Tests =
CALCULATE([Total Tests], lab_tests[status] = "Rejected")

Completion Rate =
DIVIDE([Completed Tests], [Total Tests], 0)

Rejection Rate =
DIVIDE([Rejected Tests], [Total Tests], 0)

Average Turnaround Hours =
CALCULATE(
    AVERAGE(lab_tests[turnaround_hours]),
    lab_tests[status] = "Completed"
)
```

Format Completion Rate and Rejection Rate as percentages.

## Data dictionary

| Column | Meaning |
|---|---|
| record_id | Unique synthetic record key |
| sample_id | Synthetic sample reference |
| test_type | Laboratory test category |
| collection_datetime | Sample collection timestamp |
| received_datetime | Laboratory receipt timestamp |
| result_datetime | Result timestamp; blank until completed |
| status | Completed, Pending, In Progress, or Rejected |
| department | Processing department |
| sample_quality | Synthetic sample quality category |
| result_value | Fictional numeric value; not medically meaningful |
| result_unit | Fictional unit label |
| turnaround_hours | Hours between receipt and result |
| collection_date | Date extracted from collection timestamp |

## Data-quality rules

The pipeline rejects rows with missing required fields, invalid statuses, duplicate record IDs, invalid collection/receipt timestamps, receipt before collection, completed records without a result timestamp or numeric result, and result timestamps before receipt.

Rejected rows are retained in a separate CSV with a `rejection_reason` column so issues can be investigated rather than silently discarded.

## Limitations and next improvements

This first version is a local batch pipeline. Useful next iterations include incremental file ingestion, configurable validation rules, automated tests, a scheduled run, a cloud storage source, and a cloud-hosted database. Do not describe these as implemented until they are built and tested.

## Suggested GitHub description

End-to-end healthcare laboratory operations analytics pipeline using Python, Pandas, PostgreSQL, SQL, and Power BI. Includes synthetic data generation, ETL, data quality validation, rejected-record reporting, and operational analytics views.
