# Healthcare Laboratory Data Engineering and Analytics Pipeline

An end-to-end data engineering and analytics portfolio project demonstrating data extraction, transformation, validation, MySQL database loading, SQL analytics, and Power BI reporting using 500 fictional laboratory operational records.

**This is an educational project using entirely synthetic data. It does not use real patient information, provide diagnoses, or support clinical decisions.**

## Project Architecture

```text
Synthetic CSV Dataset (500 Records)
              |
              v
       Python ETL Pipeline
       (Pandas + NumPy)
              |
              v
     Data Cleaning & Validation
              |
              v
       MySQL Database
        (lab_analytics)
              |
       +------+------+
       |             |
       v             v
   SQL Analytics   Power BI
    Queries        Dashboard
```

## Key Features

- Synthetic laboratory dataset containing 500 records.
- Python-based ETL pipeline using Pandas and NumPy.
- Data cleaning, standardization, and timestamp validation.
- Duplicate record identification while retaining source records.
- Data quality flags and records requiring review.
- MySQL database integration using SQLAlchemy and PyMySQL.
- Seven SQL analytics queries covering operational performance and data quality.
- Automated pipeline execution with timestamped log files.
- Automated ETL validation using pytest.
- Interactive Power BI dashboard with operational KPIs and visualizations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | MySQL 8.0 |
| Database Connectivity | SQLAlchemy, PyMySQL |
| Analytics | SQL |
| Visualization | Power BI |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Dataset Description

The project uses a synthetic dataset containing 500 laboratory operational records.

**Source file:** `data/raw/laboratory_tests.csv`

Main columns:

- `record_id`
- `sample_id`
- `test_type`
- `collection_datetime`
- `received_datetime`
- `result_datetime`
- `status`
- `department`
- `sample_quality`
- `result_value`
- `result_unit`

Additional fields are derived during ETL, including turnaround time, collection date, data-quality flags, and review indicators.

## ETL Pipeline

The pipeline follows three main stages:

1. **Extract:** Reads laboratory records from the source CSV file.
2. **Transform:** Standardizes values, validates timestamps, identifies duplicates, handles missing values, calculates turnaround hours, and generates quality flags.
3. **Load:** Loads the transformed records into the MySQL `lab_tests_etl` table.

The pipeline is orchestrated using `run_pipeline.py`, which executes the ETL and database loading scripts and records execution details in timestamped log files.

## Data Quality and Validation

The pipeline identifies:

- Duplicate record IDs.
- Unknown status values.
- Missing department information.
- Invalid received timestamps.
- Missing or inconsistent date information.
- Records requiring manual quality review.

Records are retained for analysis, with appropriate flags used to identify potential data-quality issues.

### Validation Results

| Metric | Result |
|---|---:|
| Total source records | 500 |
| Records loaded | 500 |
| Unique record IDs | 499 |
| Duplicate record ID rows | 2 |
| Unknown status records | 1 |
| Missing department records | 1 |
| Invalid received timestamps | 1 |
| Records requiring review | 5 |
| Records with calculated turnaround time | 349 |

## SQL Analytics

The project includes seven SQL analytics queries covering:

1. Overall laboratory operational KPIs.
2. Test status distribution.
3. Average, minimum, and maximum turnaround time.
4. Turnaround time distribution.
5. Department-wise performance.
6. Daily laboratory test volume.
7. Data quality summary.

SQL scripts are available in `sql/analytics.sql`.

## Power BI Dashboard

The Power BI dashboard contains five visualizations:

- Test status distribution.
- Daily laboratory test volume.
- Department-wise test performance.
- Test turnaround time distribution.
- Records requiring quality review.

### Key Performance Indicators

| KPI | Value |
|---|---:|
| Total Tests | 500 |
| Completed Tests | 349 |
| Pending Tests | 58 |
| Records Requiring Review | 5 |

## Automated Testing

The project uses pytest to validate ETL outputs and data-quality rules.

The current test suite contains **9 passing tests**, covering record counts, duplicate identification, invalid values, missing departments, quality flags, and turnaround-time calculations.

Run the tests using:

```bash
python -m pytest -v
```

## Getting Started

### Prerequisites

- Python 3.11 or later.
- MySQL Server 8.0.
- MySQL Workbench.
- Power BI Desktop (optional).

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/healthcare-lab-data-pipeline.git
cd healthcare-lab-data-pipeline
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure database credentials

Create a MySQL database named `lab_analytics`.

Copy `.env.example` to `.env` and configure your local MySQL connection details:

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_NAME=lab_analytics
DB_USER=root
DB_PASSWORD=your_mysql_password
```

Never commit your `.env` file or database credentials to GitHub.

### 5. Run the complete pipeline

From the project root:

```bash
python run_pipeline.py
```

The script runs the ETL and database loading processes sequentially and generates execution logs.

### 6. Run automated tests

```bash
python -m pytest -v
```

### 7. Execute SQL analytics

Open `sql/analytics.sql` in MySQL Workbench and execute the queries against `lab_analytics`.

## Project Structure

```text
healthcare-lab-data-pipeline/
│
├── data/
│   ├── raw/
│   │   └── laboratory_tests.csv
│   └── processed/
│
├── src/
│   ├── config.py
│   ├── etl.py
│   ├── database.py
│   └── load_data.py
│
├── sql/
│   └── analytics.sql
│
├── tests/
│   ├── test_etl
