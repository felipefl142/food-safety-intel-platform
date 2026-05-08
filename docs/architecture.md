# Architecture

Date: 2026-05-08

## 1. Overview
The project uses a local-first analytics architecture centered on **Parquet for file storage** and **DuckDB for transformations and marts**. The design keeps the stack lightweight while still expressing a medallion-style pipeline suitable for data engineering, exploratory analytics, and BI delivery.

## 2. Architectural goals
- Keep ingestion and transformation reproducible on a laptop
- Preserve raw source fidelity before applying business logic
- Make downstream marts auditable and easy to inspect
- Separate source extraction, semantic cleanup, and stakeholder-facing aggregates
- Leave a clean path for later modeling and dashboard layers

## 3. High-level flow
```text
Chicago Food Inspections API
        ↓
  raw Parquet export
        ↓
 bronze_food_inspections_raw
        ↓
 silver inspection + establishment models
        ↓
 gold monitoring marts + risk-ready features
        ↓
 dashboard / notebooks / modeling
```

## 4. Layers
### Raw
Purpose:
- persist minimally transformed API pulls
- provide a recoverable source snapshot
- enable repeatable warehouse rebuilds

Artifacts:
- `data/raw/food_inspections_raw.parquet`

### Bronze
Purpose:
- standardize base column names and types
- retain close fidelity to source records
- add load metadata and ingestion timestamps

Primary model:
- `bronze_food_inspections_raw`

### Silver
Purpose:
- normalize results, risk levels, dates, and identifiers
- derive establishment keys and usable analytical dimensions
- preserve raw violation text while preparing parsed structures

Primary models:
- `fct_inspection`
- `dim_establishment`
- `bridge_inspection_violation`

`bridge_inspection_violation` is the first structured layer derived from the raw `violations` text. It splits the pipe-delimited violation narrative into inspection-level child rows and assigns lightweight theme and severity hints for downstream analysis.

### Gold
Purpose:
- publish monitoring marts and KPI aggregates
- support dashboard slices and baseline modeling
- make geography, facility type, and repeat-failure analysis easy

Primary models:
- `fct_food_safety_monitoring`
- `agg_food_safety_geo_daily`
- `agg_food_safety_facility_type_daily`
- `agg_repeat_failures_by_establishment`
- `establishment_repeat_failure_summary`
- `agg_violation_themes`
- `establishment_risk_score`

## 5. Code structure
### `src/food_safety_intel/config.py`
Configuration and path management.

### `src/food_safety_intel/io/chicago_api.py`
Chicago API client for raw extraction.

### `src/food_safety_intel/pipelines/ingest_food_inspections.py`
Pipeline entrypoint for extracting raw records and writing Parquet.

### `src/food_safety_intel/transforms/warehouse.py`
DuckDB build helper that loads raw Parquet and applies SQL models.

### `sql/`
SQL models organized by layer.

### `app/streamlit_app.py`
Dashboard skeleton for health checks and future stakeholder views.

## 6. Recommended data contracts
### Event grain
Canonical inspection grain:
- one row per `inspection_id`

### Establishment grain
Canonical establishment grain:
- one row per normalized establishment key

### Aggregate grains
- date × facility type
- date × ZIP
- violation theme × period

## 7. Modeling and analytics path
The architecture supports three downstream analysis tracks:
1. **Operational analytics** — failures, repeat failures, hotspot counts, facility-type comparisons
2. **Text analytics** — violation theme extraction, keyword frequency, text feature generation
3. **Risk modeling** — baseline failure prediction or heuristic risk scoring

## 8. Dashboard path
Early dashboard screens should answer:
- How many inspections happened recently?
- Where are failure rates highest?
- Which facility types fail most often?
- Which violation themes appear most often in failed inspections?
- Which establishments repeatedly fail?

## 9. Trade-offs
Why this stack now:
- DuckDB + Parquet is fast and simple for local use
- SQL models keep transformations transparent
- Python handles API extraction and orchestration cleanly

Why not heavier orchestration yet:
- v1 is about reproducibility and clarity, not infra complexity
- no immediate need for Spark, Airflow, or cloud warehouse machinery

## 10. Future extensions
- incremental ingestion windows
- data quality checks / expectation suite
- geocoding and map tiles
- richer violation parsing NLP pipeline
- model registry / experiment tracking
- cron refresh and profile-based Kanban automation
