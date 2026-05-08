CREATE OR REPLACE TABLE silver.bridge_inspection_violation AS
WITH source AS (
    SELECT
        inspection_id,
        violations
    FROM silver.fct_inspection
    WHERE violations IS NOT NULL
      AND trim(violations) <> ''
),
split_items AS (
    SELECT
        inspection_id,
        unnest(string_split(violations, ' | ')) AS violation_item
    FROM source
),
cleaned AS (
    SELECT
        inspection_id,
        trim(violation_item) AS violation_item
    FROM split_items
    WHERE trim(violation_item) <> ''
)
SELECT
    inspection_id,
    row_number() OVER (PARTITION BY inspection_id ORDER BY violation_item) AS violation_sequence,
    regexp_extract(violation_item, '^(\d+)\.', 1) AS violation_code,
    trim(regexp_replace(violation_item, '^(\d+)\.', '')) AS violation_text,
    CASE
        WHEN lower(violation_item) LIKE '%priority%' THEN 'priority'
        WHEN lower(violation_item) LIKE '%foundation%' THEN 'foundation'
        WHEN lower(violation_item) LIKE '%core%' THEN 'core'
        ELSE 'uncategorized'
    END AS severity_hint,
    CASE
        WHEN lower(violation_item) LIKE '%handwash%' OR lower(violation_item) LIKE '%hand washing%' THEN 'handwashing'
        WHEN lower(violation_item) LIKE '%temperature%' OR lower(violation_item) LIKE '%cold%' OR lower(violation_item) LIKE '%hot%' THEN 'temperature_control'
        WHEN lower(violation_item) LIKE '%sanitize%' OR lower(violation_item) LIKE '%sanitiz%' THEN 'sanitation'
        WHEN lower(violation_item) LIKE '%certificate%' OR lower(violation_item) LIKE '%manager%' THEN 'certification_management'
        WHEN lower(violation_item) LIKE '%pest%' OR lower(violation_item) LIKE '%rodent%' OR lower(violation_item) LIKE '%insect%' THEN 'pest_control'
        WHEN lower(violation_item) LIKE '%food contact%' OR lower(violation_item) LIKE '%cross-contam%' THEN 'cross_contamination'
        ELSE 'other'
    END AS violation_theme
FROM cleaned;
