CREATE OR REPLACE TABLE silver.dim_establishment AS
SELECT DISTINCT
    md5(COALESCE(establishment_name_normalized, '') || '|' || COALESCE(address, '')) AS establishment_id,
    establishment_name_normalized,
    address,
    city,
    state,
    zip,
    facility_type
FROM silver.fct_inspection;
