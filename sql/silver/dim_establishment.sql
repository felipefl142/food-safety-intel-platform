CREATE OR REPLACE TABLE silver.dim_establishment AS
WITH ranked AS (
    SELECT
        establishment_id,
        establishment_name_normalized,
        address,
        city,
        state,
        zip,
        facility_type,
        inspection_date,
        inspection_id,
        row_number() OVER (
            PARTITION BY establishment_id
            ORDER BY inspection_date DESC NULLS LAST, inspection_id DESC
        ) AS establishment_rank
    FROM silver.fct_inspection
)
SELECT
    establishment_id,
    establishment_name_normalized,
    address,
    city,
    state,
    zip,
    facility_type
FROM ranked
WHERE establishment_rank = 1;
