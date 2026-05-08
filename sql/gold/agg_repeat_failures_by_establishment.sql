CREATE OR REPLACE TABLE gold.agg_repeat_failures_by_establishment AS
WITH base AS (
    SELECT
        md5(COALESCE(establishment_name_normalized, '') || '|' || COALESCE(address, '')) AS establishment_id,
        establishment_name_normalized,
        address,
        city,
        state,
        zip,
        facility_type,
        inspection_date,
        result_normalized
    FROM silver.fct_inspection
),
failed AS (
    SELECT *
    FROM base
    WHERE result_normalized = 'fail'
)
SELECT
    establishment_id,
    establishment_name_normalized,
    address,
    city,
    state,
    zip,
    facility_type,
    COUNT(*) AS failed_inspections,
    MIN(inspection_date) AS first_failed_inspection_date,
    MAX(inspection_date) AS most_recent_failed_inspection_date
FROM failed
GROUP BY 1, 2, 3, 4, 5, 6, 7
HAVING COUNT(*) >= 2;
