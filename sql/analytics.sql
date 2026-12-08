
USE lab_analytics;


-- =====================================================
-- 1. OVERALL LABORATORY PERFORMANCE
-- =====================================================

SELECT
    COUNT(*) AS total_tests,

    SUM(CASE
        WHEN status = 'Completed' THEN 1
        ELSE 0
    END) AS completed_tests,

    SUM(CASE
        WHEN status = 'Pending' THEN 1
        ELSE 0
    END) AS pending_tests,

    SUM(CASE
        WHEN status = 'In Progress' THEN 1
        ELSE 0
    END) AS in_progress_tests,

    SUM(CASE
        WHEN status = 'Rejected' THEN 1
        ELSE 0
    END) AS rejected_tests,

    ROUND(
        100.0 * SUM(
            CASE WHEN status = 'Completed' THEN 1 ELSE 0 END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS completion_rate

FROM lab_tests_etl;


-- =====================================================
-- 2. TEST STATUS DISTRIBUTION
-- =====================================================

SELECT
    status,
    COUNT(*) AS total_tests,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM lab_tests_etl),
        2
    ) AS percentage

FROM lab_tests_etl
GROUP BY status
ORDER BY total_tests DESC;


-- =====================================================
-- 3. TURNAROUND TIME ANALYSIS
-- =====================================================

SELECT
    COUNT(turnaround_hours) AS tests_with_tat,

    ROUND(AVG(turnaround_hours), 2)
        AS average_tat_hours,

    ROUND(MIN(turnaround_hours), 2)
        AS minimum_tat_hours,

    ROUND(MAX(turnaround_hours), 2)
        AS maximum_tat_hours,

    ROUND(AVG(turnaround_hours) / 24, 2)
        AS average_tat_days

FROM lab_tests_etl
WHERE status = 'Completed';


-- =====================================================
-- 4. TURNAROUND TIME CATEGORIES
-- =====================================================

SELECT
    CASE
        WHEN turnaround_hours <= 12 THEN '0-12 Hours'
        WHEN turnaround_hours <= 24 THEN '12-24 Hours'
        WHEN turnaround_hours <= 36 THEN '24-36 Hours'
        ELSE 'Above 36 Hours'
    END AS turnaround_category,

    COUNT(*) AS total_tests

FROM lab_tests_etl

WHERE status = 'Completed'
  AND turnaround_hours IS NOT NULL

GROUP BY turnaround_category
ORDER BY MIN(turnaround_hours);


-- =====================================================
-- 5. DEPARTMENT-WISE PERFORMANCE
-- CORRECTED QUERY
-- =====================================================

SELECT
    department,

    COUNT(*) AS total_tests,

    SUM(
        CASE
            WHEN status = 'Completed' THEN 1
            ELSE 0
        END
    ) AS completed_tests,

    ROUND(
        AVG(
            CASE
                WHEN status = 'Completed'
                THEN turnaround_hours
                ELSE NULL
            END
        ),
        2
    ) AS average_tat_hours

FROM lab_tests_etl

GROUP BY department

ORDER BY total_tests DESC;


-- =====================================================
-- 6. DAILY LABORATORY TEST VOLUME
-- =====================================================

SELECT
    collection_date,

    COUNT(*) AS total_tests,

    SUM(
        CASE
            WHEN status = 'Completed' THEN 1
            ELSE 0
        END
    ) AS completed_tests

FROM lab_tests_etl

GROUP BY collection_date

ORDER BY collection_date;


-- =====================================================
-- 7. DATA QUALITY SUMMARY
-- =====================================================

SELECT
    COUNT(*) AS total_records,

    SUM(duplicate_record_id)
        AS duplicate_record_rows,

    SUM(unknown_status)
        AS unknown_status_records,

    SUM(missing_department)
        AS missing_department_records,

    SUM(invalid_received_datetime)
        AS invalid_received_dates,

    SUM(requires_review)
        AS records_requiring_review

FROM lab_tests_etl;
