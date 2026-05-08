# Food Safety Intel Platform

A local-first data project built on the **City of Chicago Food Inspections** open dataset. The goal is to ingest raw inspection events, structure them into bronze / silver / gold analytical layers, extract signal from violation text, and expose risk-oriented insights through reproducible analytics and a lightweight dashboard.

## Date
2026-05-08

## What this project does
- pulls raw inspection records from the Chicago open data API
- stores raw extracts in Parquet
- loads curated tables into DuckDB
- prepares analytical marts for food-safety monitoring
- supports risk scoring, repeat-failure analysis, and hotspot dashboards

## Why this project
This project intentionally avoids overlap with the main public themes already on your GitHub: energy forecasting, churn, credit risk, fraud, taxi fare prediction, retail demand forecasting, and Formula 1 analytics.

Instead, it showcases:
- public-sector analytics
- operational monitoring
- geospatial segmentation
- text mining of inspection violations
- local-first analytical engineering

## Dataset
- **Source:** City of Chicago open data
- **Dataset:** Food Inspections (`4ijn-s7e5`)
- **Coverage:** 2010 to present
- **API style:** Socrata endpoint

## Repository layout
```
food-safety-intel-platform/
├── app/                         # Streamlit dashboard skeleton
├── data/                        # local-first raw/bronze/silver/gold/warehouse folders
├── docs/                        # specs, architecture, plan, Kanban pipeline
├── scripts/                     # thin CLI entrypoints
├── sql/                         # DuckDB SQL models
├── src/food_safety_intel/
│   ├── config.py
│   ├── io/chicago_api.py
│   ├── pipelines/ingest_food_inspections.py
│   └── transforms/warehouse.py
└── tests/
```

## Original multi-agent pipeline
This repo follows the original data-project specialist flow you chose earlier:

```text
dataanalyst -> dataengineer -> datascientist -> bi -> reviewer
```

Role mapping:
- `dataanalyst`: KPI framing, reporting grain, business rules
- `dataengineer`: ingestion, schemas, bronze/silver/gold pipeline
- `datascientist`: EDA, features, baseline models, text/risk analysis
- `bi`: dashboard and stakeholder-facing reporting views
- `reviewer`: quality gate across metrics, leakage, clarity, and usefulness

## Quick start
### 1. Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -e '.[dev]'
```

### 3. Configure environment
```bash
cp .env.example .env
```

### 4. Run the raw ingest
```bash
python scripts/run_ingest.py --limit 5000
```

For reproducible snapshots, pin the extraction query and ingestion timestamp:
```bash
python scripts/run_ingest.py \
  --limit 5000 \
  --order "inspection_date DESC, inspection_id DESC" \
  --ingested-at "2026-05-08T00:00:00+00:00"
```
This writes both the Parquet snapshot and a sidecar manifest at `data/raw/food_inspections_raw.manifest.json` with row count, query parameters, and SHA256 hashes.

### 5. Build the DuckDB warehouse
```bash
python scripts/build_warehouse.py
```

### 6. Launch the Streamlit skeleton
```bash
streamlit run app/streamlit_app.py
```

## Current scaffold status
Included in this scaffold:
- project structure
- raw ingest pipeline skeleton
- DuckDB warehouse build skeleton
- starter SQL models
- Streamlit dashboard placeholder
- architecture and implementation-plan docs
- KPI contract and reporting-grain doc
- Kanban pipeline doc for profile-based execution

Not built yet:
- mature data validation suite
- geocoding / map layer
- baseline predictive model
- production scheduling

Now included beyond the first scaffold:
- starter `bridge_inspection_violation` parsing model
- repeat-failure establishment marts for monitoring and ranking

## Core deliverables planned
- reproducible raw pull from API
- bronze/silver/gold transformations
- inspection-level and aggregate marts
- structured violation parsing layer
- repeat-failure establishment monitoring marts
- exploratory + modeling notebooks
- dashboard views for failures, hotspots, and repeated-risk patterns

## Documentation
- `docs/project-spec.md`
- `docs/architecture.md`
- `docs/implementation-plan.md`
- `docs/kanban-pipeline.md`
- `docs/next-data-projects.md`
- `notebooks/README.md`
- `notebooks/eda_starter.py`
