CREATE TABLE IF NOT EXISTS lab_tests (
    record_id VARCHAR(30) PRIMARY KEY,
    sample_id VARCHAR(30) NOT NULL,
    test_type VARCHAR(100) NOT NULL,
    collection_datetime TIMESTAMP NOT NULL,
    received_datetime TIMESTAMP NOT NULL,
    result_datetime TIMESTAMP NULL,
    status VARCHAR(30) NOT NULL,
    department VARCHAR(100) NOT NULL,
    sample_quality VARCHAR(50) NOT NULL,
    result_value NUMERIC(12, 2) NULL,
    result_unit VARCHAR(30) NULL,
    turnaround_hours NUMERIC(12, 2) NULL,
    collection_date DATE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_lab_tests_collection_date
    ON lab_tests(collection_date);
CREATE INDEX IF NOT EXISTS idx_lab_tests_department
    ON lab_tests(department);
CREATE INDEX IF NOT EXISTS idx_lab_tests_status
    ON lab_tests(status);

CREATE OR REPLACE VIEW vw_daily_lab_metrics AS
SELECT
    collection_date,
    COUNT(*) AS total_tests,
    COUNT(*) FILTER (WHERE status = 'Completed') AS completed_tests,
    COUNT(*) FILTER (WHERE status = 'Pending') AS pending_tests,
    COUNT(*) FILTER (WHERE status = 'In Progress') AS in_progress_tests,
    COUNT(*) FILTER (WHERE status = 'Rejected') AS rejected_tests,
    ROUND(AVG(turnaround_hours) FILTER (WHERE status = 'Completed'), 2)
        AS avg_turnaround_hours
FROM lab_tests
GROUP BY collection_date;

CREATE OR REPLACE VIEW vw_department_metrics AS
SELECT
    department,
    COUNT(*) AS total_tests,
    COUNT(*) FILTER (WHERE status = 'Completed') AS completed_tests,
    COUNT(*) FILTER (WHERE status = 'Rejected') AS rejected_tests,
    ROUND(AVG(turnaround_hours) FILTER (WHERE status = 'Completed'), 2)
        AS avg_turnaround_hours
FROM lab_tests
GROUP BY department;
