CREATE OR REPLACE TABLE silver.fct_inspection AS
SELECT
    COALESCE(CAST(inspection_id_bigint AS VARCHAR), inspection_id) AS inspection_id,
    lower(trim(COALESCE(dba_name, aka_name, 'unknown'))) AS establishment_name_normalized,
    facility_type,
    risk AS risk_raw,
    CASE
        WHEN lower(COALESCE(results, '')) = 'fail' THEN 'fail'
        WHEN lower(COALESCE(results, '')) = 'pass' THEN 'pass'
        WHEN lower(COALESCE(results, '')) LIKE 'pass w%' THEN 'pass_with_conditions'
        ELSE 'other'
    END AS result_normalized,
    results AS result_raw,
    inspection_type,
    CAST(inspection_timestamp AS DATE) AS inspection_date,
    address,
    city,
    state,
    zip,
    violations,
    ingested_at,
    source_dataset_id
FROM bronze.food_inspections_raw;
