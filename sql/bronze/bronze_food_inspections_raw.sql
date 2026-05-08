CREATE OR REPLACE TABLE bronze.food_inspections_raw AS
SELECT
    *,
    TRY_CAST(inspection_id AS BIGINT) AS inspection_id_bigint,
    TRY_CAST(inspection_date AS TIMESTAMP) AS inspection_timestamp
FROM raw_food_inspections;
