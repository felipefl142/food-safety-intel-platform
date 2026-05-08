CREATE OR REPLACE TABLE gold.establishment_repeat_failure_summary AS
WITH inspection_counts AS (
    SELECT
        md5(COALESCE(establishment_name_normalized, '') || '|' || COALESCE(address, '')) AS establishment_id,
        COUNT(*) AS total_inspections,
        SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections
    FROM silver.fct_inspection
    GROUP BY 1
),
repeat_failures AS (
    SELECT
        establishment_id,
        failed_inspections,
        first_failed_inspection_date,
        most_recent_failed_inspection_date
    FROM gold.agg_repeat_failures_by_establishment
)
SELECT
    i.establishment_id,
    d.establishment_name_normalized,
    d.address,
    d.city,
    d.state,
    d.zip,
    d.facility_type,
    i.total_inspections,
    i.failed_inspections,
    CASE WHEN i.total_inspections = 0 THEN 0.0 ELSE i.failed_inspections * 1.0 / i.total_inspections END AS failure_rate,
    CASE WHEN r.establishment_id IS NULL THEN false ELSE true END AS has_repeat_failures,
    r.first_failed_inspection_date,
    r.most_recent_failed_inspection_date
FROM inspection_counts i
LEFT JOIN gold.agg_repeat_failures_by_establishment r
    ON i.establishment_id = r.establishment_id
LEFT JOIN silver.dim_establishment d
    ON i.establishment_id = d.establishment_id;
