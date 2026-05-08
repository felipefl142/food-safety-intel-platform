# Food Safety Intel Platform Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

Date: 2026-05-08

**Goal:** Build a runnable local-first Chicago Food Inspections analytics project with ingestion, DuckDB/Parquet warehouse scaffolding, core docs, and a dashboard skeleton.

**Architecture:** Use Python for extraction/orchestration, Parquet for raw snapshots, DuckDB for warehouse models, and Streamlit for the first stakeholder-facing surface. Keep the first version auditable and simple rather than over-engineered.

**Tech Stack:** Python 3.11, requests, pandas, pyarrow, DuckDB, Streamlit, pytest, Ruff.

---

## Phase 1 — Repository foundation

### Task 1: Create project skeleton
**Objective:** Create the base directory and file layout for code, docs, SQL, data, app, and tests.

**Files:**
- Create: `README.md`
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `app/streamlit_app.py`
- Create: `src/food_safety_intel/...`
- Create: `sql/...`
- Create: `tests/...`

**Verification:**
- `find . -maxdepth 3 | sort` shows expected scaffold

### Task 2: Add architecture + workflow docs
**Objective:** Document the system shape, pipeline, and execution flow before deeper implementation.

**Files:**
- Create: `docs/architecture.md`
- Create: `docs/kanban-pipeline.md`
- Create: `docs/implementation-plan.md`

**Verification:**
- docs exist and reference the canonical specialist pipeline

---

## Phase 2 — Ingestion foundation

### Task 3: Create configuration module
**Objective:** Centralize paths and env handling.

**Files:**
- Create: `src/food_safety_intel/config.py`
- Test: `tests/test_config.py`

**Verification:**
- `pytest tests/test_config.py -q` passes

### Task 4: Create Chicago API client
**Objective:** Implement a minimal reusable client for reading inspection rows from the Socrata endpoint.

**Files:**
- Create: `src/food_safety_intel/io/chicago_api.py`
- Test: `tests/test_chicago_api.py`

**Verification:**
- client builds URL / params correctly
- `pytest tests/test_chicago_api.py -q` passes

### Task 5: Create raw ingestion pipeline
**Objective:** Pull API records into a Parquet snapshot with load metadata.

**Files:**
- Create: `src/food_safety_intel/pipelines/ingest_food_inspections.py`
- Create: `scripts/run_ingest.py`

**Verification:**
- `python scripts/run_ingest.py --limit 100` writes a Parquet file

---

## Phase 3 — Warehouse foundation

### Task 6: Add bronze SQL model
**Objective:** Load raw Parquet into a bronze table with typed columns.

**Files:**
- Create: `sql/bronze/bronze_food_inspections_raw.sql`

**Verification:**
- SQL runs in DuckDB without syntax errors

### Task 7: Add silver SQL models
**Objective:** Normalize core analytical fields and establishment keys.

**Files:**
- Create: `sql/silver/fct_inspection.sql`
- Create: `sql/silver/dim_establishment.sql`

**Verification:**
- warehouse build creates both tables/views successfully

### Task 8: Add gold SQL models
**Objective:** Publish starter monitoring aggregates for dashboard use.

**Files:**
- Create: `sql/gold/agg_food_safety_facility_type_daily.sql`
- Create: `sql/gold/agg_food_safety_geo_daily.sql`

**Verification:**
- aggregate queries return results from sample data

### Task 8a: Add structured violation bridge model
**Objective:** Split raw violation text into inspection-level child rows with starter theme labels.

**Files:**
- Create: `sql/silver/bridge_inspection_violation.sql`

**Verification:**
- warehouse build produces parsed violation rows for inspections with violation text

### Task 8b: Add repeat-failure establishment marts
**Objective:** Publish establishment-level repeat-failure monitoring tables.

**Files:**
- Create: `sql/gold/agg_repeat_failures_by_establishment.sql`
- Create: `sql/gold/establishment_repeat_failure_summary.sql`

**Verification:**
- warehouse build produces establishment-level repeat-failure summaries

### Task 9: Create warehouse build helper
**Objective:** Apply SQL models in order and materialize the DuckDB warehouse.

**Files:**
- Create: `src/food_safety_intel/transforms/warehouse.py`
- Create: `scripts/build_warehouse.py`

**Verification:**
- `python scripts/build_warehouse.py` finishes successfully after raw ingest

---

## Phase 4 — Dashboard + analysis skeleton

### Task 10: Add Streamlit starter app
**Objective:** Provide a simple dashboard shell wired to the DuckDB outputs.

**Files:**
- Create: `app/streamlit_app.py`

**Verification:**
- `streamlit run app/streamlit_app.py` launches and renders data availability info

### Task 11: Add test coverage for core scaffolding
**Objective:** Verify config and simple client logic stay stable.

**Files:**
- Create: `tests/test_config.py`
- Create: `tests/test_chicago_api.py`

**Verification:**
- `pytest -q` passes

---

## Phase 5 — Next implementation slices after scaffold
1. Add violation parsing logic and a `bridge_inspection_violation` model
2. Add repeat-failure establishment marts
3. Add ZIP-level hotspot ranking view
4. Build EDA notebook for failure patterns and outcome mix
5. Train a baseline fail-vs-non-fail model
6. Expand dashboard with trend, map, and detail views
7. Add cron refresh + Kanban board execution flow

## Completion criteria
This scaffold phase is complete when:
- repo is runnable locally
- raw ingest writes Parquet
- DuckDB warehouse builds from raw data
- Streamlit app can open and inspect starter outputs
- docs clearly explain the system and next steps
