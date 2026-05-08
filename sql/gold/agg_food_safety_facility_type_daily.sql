CREATE OR REPLACE TABLE gold.agg_food_safety_facility_type_daily AS
SELECT
    inspection_date,
    COALESCE(facility_type, 'Unknown') AS facility_type,
    COUNT(*) AS inspections,
    SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections,
    AVG(CASE WHEN result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate
FROM silver.fct_inspection
GROUP BY 1, 2;
