CREATE OR REPLACE TABLE silver.fct_inspection AS
WITH ranked AS (
    SELECT
        *,
        row_number() OVER (
            PARTITION BY COALESCE(CAST(inspection_id_bigint AS VARCHAR), inspection_id)
            ORDER BY inspection_timestamp DESC NULLS LAST, ingested_at DESC NULLS LAST
        ) AS record_rank
    FROM bronze.food_inspections_raw
)
SELECT
    COALESCE(CAST(inspection_id_bigint AS VARCHAR), inspection_id) AS inspection_id,
    md5(
        lower(trim(COALESCE(dba_name, aka_name, 'unknown')))
        || '|'
        || COALESCE(address, '')
    ) AS establishment_id,
    lower(trim(COALESCE(dba_name, aka_name, 'unknown'))) AS establishment_name_normalized,
    facility_type,
    CASE
        WHEN lower(trim(COALESCE(risk, ''))) LIKE 'risk 1%' THEN 'high'
        WHEN lower(trim(COALESCE(risk, ''))) LIKE 'risk 2%' THEN 'medium'
        WHEN lower(trim(COALESCE(risk, ''))) LIKE 'risk 3%' THEN 'low'
        ELSE 'unknown'
    END AS risk_level,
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
FROM ranked
WHERE record_rank = 1;
